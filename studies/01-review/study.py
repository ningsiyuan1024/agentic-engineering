"""Rebuild aggregate evidence from three hash-pinned AIDev-pop tables."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import shutil
from urllib.request import urlopen
import duckdb

HERE = Path(__file__).resolve().parent
REV = "b8dc67df93e7c11f6f20c84129db7232eb1ec253"
TABLES = {
    "p": ("pull_request", "a9341e2ef692ae4220830b046da228000becc623a1591c5634728d78c331c32b"),
    "r": ("pr_reviews", "e825557fb4913129dea6d76f61c2ba903eb54b26a372945258d25b4fa7a7a67b"),
    "timeline": ("pr_timeline", "12baa3224361a2cadb6e55a12e2a35e43ff2bc4e450473fcc53d676b3d49ea15"),
}


def load(db, folder, download):
    folder.mkdir(parents=True, exist_ok=True)
    for view, (name, digest) in TABLES.items():
        dest = folder / (name + ".parquet")
        if download and not dest.exists():
            url = f"https://huggingface.co/datasets/hao-li/AIDev/resolve/{REV}/{dest.name}"
            tmp = dest.with_suffix(".part")
            with urlopen(url, timeout=180) as stream, tmp.open("wb") as f:
                shutil.copyfileobj(stream, f)
            with tmp.open("rb") as f:
                if file_digest(f, "sha256").hexdigest() != digest:
                    raise ValueError(f"Bad download: {tmp}")
            tmp.replace(dest)
        with dest.open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Unexpected data revision: {name}")
        db.read_parquet(str(dest)).create_view(view)


def compute(db):
    db.execute("SET TimeZone='UTC'")
    db.execute((HERE / "cohort.sql").read_text())
    def rows(query):
        c = db.execute(query)
        columns = [d[0] for d in c.description]
        return [dict(zip(columns, row)) for row in c.fetchall()]
    counts = rows("""
        SELECT (SELECT count(*) FROM p) AS prs, (SELECT count(*) FROM r) AS reviews,
        (SELECT count(*) FROM eligible) AS merged, count(*) AS n,
        count(distinct pr) AS ids, count(distinct repo_id) AS repos,
        countif(tied) AS tied, countif(dismissed) AS dismissed
        FROM audit""")[0]
    if counts['n'] != counts['ids']:
        raise ValueError('Ambiguous merge events, inspect timeline cardinality')
    matrix = rows("""
        SELECT agent, outcome, merger, count(*) AS n
        FROM audit GROUP BY ALL ORDER BY ALL""")
    checks = {}
    for key, condition in {
        'all': 'true',
        'exact_time': 'exact_time',
        'no_dismissals': 'NOT dismissed',
        'exclude_copilot': "agent <> 'Copilot'",
        'one_request': 'rounds=1',
        'multiple_requests': 'rounds>1',
        'late_period': "requested >= TIMESTAMPTZ '2026-01-01 00:00:00+00'"
    }.items():
        checks[key] = rows(f"""
          WITH per_repo AS (
            SELECT repo_id, count(*) AS n, countif(merger='requester') AS matches
            FROM audit WHERE outcome='none' AND {condition} GROUP BY repo_id
          )
          SELECT sum(n) AS n, sum(matches) AS matches, count(*) AS repos,
            round(100*avg(matches/n),2) AS repo_mean_pct FROM per_repo""")[0]
    overlap = rows("""
      WITH paired AS (
        SELECT repo_id, countif(agent='Copilot') AS a, countif(agent!='Copilot') AS b,
          countif(agent='Copilot' AND merger='requester') AS c,
          countif(agent!='Copilot' AND merger='requester') AS d
        FROM audit WHERE outcome='none' GROUP BY repo_id HAVING a>0 AND b>0
      )
      SELECT count(*) AS repos, sum(a) AS copilot_n, sum(b) AS remaining_n,
        countif(a>=3 AND b>=3) AS min_three, countif(c*b>d*a) AS higher,
        countif(c*b=d*a) AS equal, countif(c*b<d*a) AS lower FROM paired
    """)[0]
    return dict(revision=REV, counts=counts, matrix=matrix, checks=checks, overlap=overlap)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    db = duckdb.connect(config={'threads': 4})
    load(db, args.folder, args.download)
    result = compute(db)
    snapshot = HERE / "results.json"
    if args.write:
        snapshot.write_text(json.dumps(result, indent=2) + "\n")
    elif result != json.loads(snapshot.read_text()):
        raise SystemExit("Snapshot mismatch")
    print(result["counts"], result["checks"])
