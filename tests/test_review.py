"""Small histories covering chronology, identity and terminal-event edge cases."""
from pathlib import Path
import unittest

import duckdb

QUERY = Path(__file__).resolve().parents[1] / "studies/01-review/cohort.sql"
ASK = "CHANGES_REQUESTED"
YES = "APPROVED"


class Audit(unittest.TestCase):
    def setUp(self):
        self.db = duckdb.connect()
        self.addCleanup(self.db.close)
        self.db.execute("""
          SET TimeZone='UTC';
          CREATE TABLE p AS SELECT 1 id, 10 repo_id, 'agent' agent, 'pr' html_url,
            '2025-01-01T00:00:00Z' created_at, '2025-01-01T00:30:00Z' merged_at;
          CREATE TABLE r(pr_id INTEGER, "user" VARCHAR, submitted_at VARCHAR, state VARCHAR, user_type VARCHAR);
          CREATE TABLE timeline(pr_id INTEGER, event VARCHAR, actor VARCHAR, created_at VARCHAR);
        """)

    def review(self, minute, state, who="dev", kind="User"):
        self.db.execute("INSERT INTO r VALUES (1,?,?,?,?)",
                        [who, f"2025-01-01T00:{minute:02}:00Z", state, kind])

    def classify(self, merger=None):
        if merger:
            self.db.execute("INSERT INTO timeline VALUES (1,'merged',?,'2025-01-01T00:30:00Z')", [merger])
        self.db.execute(QUERY.read_text())
        return self.db.execute("SELECT outcome,merger FROM audit").fetchall()

    def test_latest_request_resets_approval(self):
        self.review(1, ASK)
        self.review(2, YES)
        self.review(3, ASK, "peer")
        self.review(4, YES)
        self.assertEqual(self.classify('PEER'), [('other', 'requester')])

    def test_ignore_bots_comments_and_late_approval(self):
        self.review(1, ASK)
        self.review(2, YES, "bot", "Bot")
        self.review(5, "COMMENTED")
        self.review(31, YES)
        self.assertEqual(self.classify(), [('none', 'unknown')])

    def test_tie_is_not_later(self):
        self.review(4, ASK)
        self.review(4, YES)
        self.assertEqual(self.classify("third"), [('none', 'different')])

    def test_any_last_requester_qualifies(self):
        self.review(4, ASK)
        self.review(4, ASK, 'two')
        self.review(5, YES, "third")
        self.review(30, YES, "TWO")
        self.assertEqual(self.classify("dev"), [('same', 'requester')])

    def test_no_eligible_request(self):
        self.review(1, ASK, "bot", "Bot")
        self.review(3, "DISMISSED")
        self.assertEqual(self.classify(), [])

    def test_cutoff(self):
        self.review(2, ASK)
        self.db.execute("UPDATE p SET merged_at='2026-04-01T00:00:00Z'")
        self.assertEqual(self.classify(), [])
