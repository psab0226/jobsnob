"""Isolated discovery-output and outcome ledger integration, with no accounts."""
import csv
import datetime as dt
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import jobs as j
import manage
import policy
from startup import email_readiness
from test_install import batch, ins


class DiscoveryIntake(unittest.TestCase):
    def test_external_outputs_and_confirmed_email_event(self):
        old = j.P, j.DB
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            j.P = root / "Private"
            j.DB = j.P / "Jobs.sqlite"
            db = None
            try:
                self.assertEqual(j.command(["init"])["rev"], 0)
                db = j.open_db()
                settings = policy.settings(db)
                today = dt.date.today().isoformat()
                for sid in ("agent", "csv", "feed"):
                    settings["sources"][sid] = dict(kind="file", enabled=True,
                        permission="read", schedule="off", tested_on=today)
                path = root / "settings.json"
                path.write_text(j.enc(settings))
                manage.operate(db, ("configure", str(path), j.rev(db), "--confirmed"))

                # A single verified requisition from three fictional outputs,
                # including actual CSV and JSON encoding, not mocked load calls.
                row = dict(company="Fictional Co", title="Enterprise PM",
                    location="Singapore", req_id="F-101", external_id="source-1",
                    url="https://example.org/roles/101", description="Fictional full JD", full=True)
                agent = root / "agent.json"
                agent.write_text(json.dumps([row]))
                exported = root / "jobs.csv"
                with exported.open("w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=list(row))
                    writer.writeheader()
                    writer.writerow({**row, "url": "https://example.org/roles/101?utm_source=agent"})
                feed = root / "feed.json"
                feed.write_text(json.dumps({"jobs": [{**row, "url": "https://example.net/posting/101"}]}))

                def count(table):
                    return db.execute("select count(*) from " + table).fetchone()[0]

                for sid, output in (("agent", agent), ("csv", exported), ("feed", feed)):
                    rev = j.rev(db)
                    result = manage.operate(db, ("intake", sid, str(output)))
                    self.assertTrue(result["dry_run"])
                    self.assertTrue(result["results"][0]["full"])
                    self.assertEqual(j.rev(db), rev)
                    with self.assertRaises(ValueError):
                        manage.operate(db, ("intake", sid, str(output), "--stage", rev))
                    self.assertEqual(count("jobs"), 0)

                for sid in ("agent", "csv", "feed"):
                    settings["sources"][sid]["permission"] = "stage"
                path.write_text(j.enc(settings))
                manage.operate(db, ("configure", str(path), j.rev(db), "--confirmed"))
                for sid, output in (("agent", agent), ("csv", exported), ("feed", feed)):
                    manage.operate(db, ("intake", sid, str(output), "--stage", j.rev(db)))
                self.assertEqual(count("jobs"), 1)
                self.assertEqual(count("job_listings"), 2)
                self.assertEqual(count("job_descriptions"), 1)
                self.assertEqual(db.execute("select state from jobs").fetchone()[0], "Pending")
                self.assertEqual(count("applications"), 0)

                # Email readiness does not grant any write or infer an outcome.
                for method in ("connector", "browser"):
                    result = email_readiness(dict(opt_in=True, access_method=method,
                        read_approved=True, mailbox_verified=True, tested_on=today, read_test_passed=True))
                    self.assertEqual(result["state"], "read_ready")
                    self.assertFalse(result["may_write"])
                self.assertEqual(count("application_events"), 0)

                # Test the EXISTING ledger only: a separately confirmed,
                # fictional reported submission and explicit matched rejection.
                # This does not purport to parse email or log into a mailbox.
                j.commit(db, batch(j.rev(db),
                    ins("applications", id="fixture-attempt", job_id=1),
                    ins("application_events", application_id="fixture-attempt",
                        event_type="applied", source_type="fixture", evidence="Confirmed fixture submission"),
                    dict(op="capture", table="application_snapshots",
                        values=dict(application_id="fixture-attempt", origin="reported"))))
                event = batch(j.rev(db), ins("application_events", application_id="fixture-attempt",
                    event_type="rejected", source_type="email", reference="fixture-msg-1",
                    occurred=today, evidence="Explicit rejection for F-101; matched and confirmed fixture"))
                first = j.commit(db, event)
                self.assertEqual(j.commit(db, event), first)
                self.assertEqual(count("application_events"), 2)
                self.assertEqual(db.execute("select status from application_history").fetchone()[0], "rejected")
                self.assertEqual(db.execute("select reference from application_events where event_type='rejected'").fetchone()[0], "fixture-msg-1")
                # Reimport a discovered posting after confirmed rejection:
                # status and application evidence cannot be overwritten.
                manage.operate(db, ("intake", "agent", str(agent), "--stage", j.rev(db)))
                self.assertEqual(count("jobs"), 1)
                self.assertEqual(count("applications"), 1)
                self.assertEqual(db.execute("select status from application_history").fetchone()[0], "rejected")
            finally:
                if db is not None:
                    db.close()
                j.P, j.DB = old


if __name__ == "__main__":
    unittest.main()
