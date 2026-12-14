CREATE TEMP VIEW eligible AS
SELECT id AS pr, repo_id, agent, html_url, created_at::TIMESTAMPTZ AS opened, merged_at::TIMESTAMPTZ AS merged
FROM p WHERE merged_at::TIMESTAMPTZ < TIMESTAMPTZ '2026-04-01 00:00:00+00' AND merged_at::TIMESTAMPTZ >= created_at::TIMESTAMPTZ;
CREATE TEMP TABLE events AS
SELECT e.*, lower(r."user") AS actor, submitted_at::TIMESTAMPTZ AS ts, state
FROM eligible e JOIN r ON pr = pr_id
WHERE user_type = 'User' AND nullif(trim(r."user"), '') IS NOT NULL AND submitted_at::TIMESTAMPTZ BETWEEN opened AND merged;
CREATE TEMP TABLE cohort AS
WITH last_request AS (
 SELECT pr, max(ts) AS requested, count(*) AS rounds
 FROM events WHERE state='CHANGES_REQUESTED' GROUP BY pr
), flags AS (
 SELECT pr,repo_id,agent,html_url,merged,requested,rounds,
   min(ts) FILTER (WHERE state='APPROVED' AND ts>requested AND actor IN (
     SELECT y.actor FROM events y WHERE y.pr=x.pr AND y.ts=requested AND y.state='CHANGES_REQUESTED'
   )) AS same_at,
   min(ts) FILTER (WHERE state='APPROVED' AND ts>requested) AS any_at,
   bool_or(state='DISMISSED') AS dismissed,
   bool_or(state='APPROVED' AND ts=requested) AS tied,
   bool_or(state='COMMENTED' AND ts>requested) AS commented
 FROM events x JOIN last_request USING (pr)
 GROUP BY ALL
)
SELECT *, CASE WHEN same_at IS NOT NULL THEN 'same' WHEN any_at IS NOT NULL THEN 'other' ELSE 'none' END AS outcome
FROM flags;
CREATE TEMP TABLE audit AS
WITH final_actors AS (
 SELECT DISTINCT pr,actor FROM events JOIN cohort USING(pr)
 WHERE ts=requested AND state='CHANGES_REQUESTED'
), mergers AS (
 SELECT pr_id AS pr, lower(actor) AS who,created_at::TIMESTAMPTZ AS stamp
 FROM timeline WHERE event='merged'
)
SELECT c.*,CASE WHEN who IS NULL THEN 'unknown' WHEN a.actor IS NOT NULL THEN 'requester' ELSE 'different' END AS merger,
 stamp=merged AS exact_time
FROM cohort c LEFT JOIN mergers USING(pr)
LEFT JOIN final_actors a ON c.pr=a.pr AND a.actor=who;
