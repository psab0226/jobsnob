"""Process-separated fictional startup/handoff integration, no accounts or writes."""
import json,subprocess,sys,tempfile,unittest
from pathlib import Path
from datetime import date
ROOT=Path(__file__).resolve().parents[1]
class TestSessionHandoff(unittest.TestCase):
    def test_new_manual_linkedin_and_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"input.json"
            def run(input,command="startup"):
                p.write_text(json.dumps(input))
                before=p.read_bytes()
                r=json.loads(subprocess.check_output([sys.executable,"-B",str(ROOT/"tools/startup.py"),command,str(p)],text=True))
                self.assertEqual(before,p.read_bytes())
                return r
            d={"user":"new","owner_id":"fixture","confirmed_no_existing_tracker":True}
            self.assertTrue(run(d)["questionnaire"])
            d["profile"]={"owner_id":"fixture","verified":True,"confirmed_fields":["goals","limits","markets","sources","evidence"]}
            self.assertEqual(run(d)["route"],"choose_storage")
            self.assertFalse(run(d)["may_create_tracker"])
            d["storage"]={"mode":"cloud","confirmed":True}
            self.assertTrue(run(d)["may_create_tracker"])
            d["linkedin"]={"opt_in":True}
            self.assertEqual(run(d)["linkedin"]["state"],"login_required")
            d["linkedin"].update(account_verified=True,owner_id="fixture",account_label="fixture",alerts=[])
            self.assertEqual(run(d)["linkedin"]["state"],"user_setup_alerts")
            d["linkedin"].update(alerts=["fixture alert"],read_test_passed=True,tested_on=date.today().isoformat())
            # A separately confirmed fictional tracker creation; no external access.
            d["tracker"]={"owner_id":"fixture","owner_verified":True,"exists":True,"live":True,"revision":0,"provisioned_this_onboarding":True,"initial_empty_verified":True}
            r=run(d)
            self.assertEqual(r["route"],"resume");self.assertFalse(r["questionnaire"]);self.assertEqual(r["linkedin"]["state"],"ready")
            d["user"]="returning"
            self.assertEqual(run(d)["route"],"resume")
            a={"posting_id":"123","channel":"alerts","company":"Example","title":"PM","location":"City","description":"Fictional JD","full":True}
            r=run({"rows":[a,dict(a,channel="saved")],"known_ids":[],"selected_channels":["alerts","saved"],"coverage":{"alerts":"complete","saved":"partial"}},"preview")
            self.assertEqual(len(r["items"]),1);self.assertEqual(r["items"][0]["status"],"pending_independent_review");self.assertEqual(r["writes"],0)
            d["tracker"]["live"]=False
            self.assertEqual(run(d)["route"],"reconcile_existing_tracker")
if __name__=="__main__":unittest.main()
