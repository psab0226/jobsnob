import sys
from pathlib import Path
from datetime import date
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"tools"))
from startup import startup, preview_leads, PROFILE_FIELDS

def returning(**kw):
    d = dict(user="returning", owner_id="qa", profile={"owner_id":"qa","verified":True,"confirmed_fields":list(PROFILE_FIELDS)},
             tracker={"owner_id":"qa","owner_verified":True,"exists":True,"live":True,"revision":7})
    d.update(kw)
    return d

def linkedin(**kw):
    d=dict(opt_in=True, account_verified=True, owner_id="qa", account_label="test", alerts=["sample"],
           read_test_passed=True,tested_on=date.today().isoformat())
    d.update(kw)
    return d

def lead(id="1",channel="alerts",**kw):
    d=dict(posting_id=id,channel=channel,company="Example",title="PM",location="City")
    d.update(kw)
    return d

class StartupTests(unittest.TestCase):
    def test_returning_skips_onboarding(self):
        s=startup(returning(linkedin=linkedin()))
        self.assertEqual(s["route"],"resume")
        self.assertFalse(s["questionnaire"])
        self.assertTrue(s["may_rank"])
        self.assertEqual(s["linkedin"]["state"],"ready")
        self.assertEqual(set(s["linkedin"]["channels"]),{"alerts","recommendations","saved"})
    def test_new_onboards(self):
        s=startup(dict(user="new",owner_id="qa",confirmed_no_existing_tracker=True))
        self.assertTrue(s["questionnaire"])
        self.assertFalse(s["may_create_tracker"])
    def test_returning_stale_blocks(self):
        s=startup(returning(tracker={"exists":True,"live":False,"revision":5}))
        self.assertEqual(s["route"],"reconcile_existing_tracker")
        self.assertFalse(s["may_rank"])
        self.assertFalse(s["may_create_tracker"])
    def test_wrong_owner(self):
        d=returning(); d["tracker"]["owner_id"]="other"
        self.assertFalse(startup(d)["tracker_live"])
    def test_unverified_profile(self):
        d=returning(); d["profile"]["verified"]=False
        self.assertTrue(startup(d)["questionnaire"])
    def test_partial_profile_only_missing(self):
        d=returning(); d["profile"]["confirmed_fields"]=["goals","limits"]
        self.assertEqual(startup(d)["missing_fields"],["markets","sources","evidence"])
    def test_no_duplicate_tracker(self):
        self.assertFalse(startup(returning(user="new",confirmed_no_existing_tracker=True))["may_create_tracker"])
    def test_new_requires_storage_confirmation(self):
        self.assertEqual(startup({"user":"new"})["route"],"confirm_no_existing_tracker")
    def test_new_storage_choice_requires_confirmation(self):
        d=returning(user="new",confirmed_no_existing_tracker=True,tracker={})
        self.assertEqual(startup(d)["route"],"choose_storage")
        self.assertFalse(startup(d)["may_create_tracker"])
        d["storage"]={"mode":"cloud","confirmed":True}
        self.assertEqual(startup(d)["route"],"provision_tracker")
        self.assertTrue(startup(d)["may_create_tracker"])
    def test_new_provisioned_empty_tracker_resumes_without_duplicate(self):
        d=returning(user="new",confirmed_no_existing_tracker=True,storage={"mode":"cloud","confirmed":True})
        d["tracker"].update(revision=0,provisioned_this_onboarding=True,initial_empty_verified=True)
        s=startup(d)
        self.assertEqual(s["route"],"resume")
        self.assertTrue(s["may_rank"])
        self.assertFalse(s["may_create_tracker"])
        d["tracker"]["initial_empty_verified"]=False
        self.assertEqual(startup(d)["route"],"reconcile_existing_tracker")
    def test_portable_fallback_is_not_live(self):
        d=returning(user="new",confirmed_no_existing_tracker=True,tracker={},storage={"mode":"portable","confirmed":True})
        self.assertEqual(startup(d)["route"],"initialize_portable")
        self.assertFalse(startup(d)["may_create_tracker"])
        d["storage"].update(owner_id="qa",snapshot_confirmed=True,coverage="complete",revision="0")
        s=startup(d)
        self.assertEqual(s["route"],"resume")
        self.assertFalse(s["tracker_live"])
        self.assertTrue(s["may_compare_manually"])
        self.assertFalse(s["may_rank"])
        d["user"]="returning"
        self.assertEqual(startup(d)["route"],"resume")
        d["storage"]["owner_id"]="other"
        self.assertEqual(startup(d)["route"],"reconcile_existing_tracker")
    def test_portable_cannot_replace_existing(self):
        d=returning(user="new",confirmed_no_existing_tracker=True,storage={"mode":"portable","confirmed":True,"owner_id":"qa","snapshot_confirmed":True,"coverage":"complete","revision":0})
        self.assertEqual(startup(d)["route"],"reconcile_existing_tracker")
    def test_link_only_is_not_consent(self):
        s=startup(returning(linkedin={"url":"https://example.test/profile"}))
        self.assertEqual(s["linkedin"]["state"],"off")
        self.assertEqual(s["linkedin"]["channels"],[])
    def test_login_required(self):
        self.assertEqual(startup(returning(linkedin={"opt_in":True}))["linkedin"]["state"],"login_required")
    def test_alerts_and_test_required(self):
        for change, state in [({"alerts":None},"inspect_alerts"),({"alerts":[]},"user_setup_alerts"),
                              ({"read_test_passed":False},"read_test_required"),({"tested_on":"bad"},"read_test_required")]:
            self.assertEqual(startup(returning(linkedin=linkedin(**change)))["linkedin"]["state"],state)
    def test_no_external_changes(self):
        s=startup(returning(linkedin=linkedin()))
        self.assertFalse(s["linkedin"]["can_change_external"]);self.assertFalse(s["may_submit"])
        self.assertFalse(s["may_stage"])
        self.assertEqual(s["linkedin"]["profile_preferences"],"compare_not_override")
    def test_wrong_linkedin_account(self):
        self.assertEqual(startup(returning(linkedin=linkedin(owner_id="other")))["linkedin"]["state"],"login_required")

class PreviewRegression(unittest.TestCase):
    def test_source_dedup_and_known(self):
        r=preview_leads([lead(),lead(channel="recommendations"),lead("2")],["1"],
                       ["alerts","recommendations"],{"alerts":"complete","recommendations":"partial"})
        self.assertEqual(len(r["items"]),2);self.assertEqual(r["items"][0]["status"],"known_reconcile")
        self.assertFalse(r["may_advance_checkpoint"]);self.assertEqual(r["writes"],0)
    def test_full_jd_requires_text(self):
        r=preview_leads([lead(full=True),lead("2",full=True,description="full responsibilities")],[],["alerts"],{"alerts":"complete"})
        self.assertEqual([x["status"] for x in r["items"]],["pending_full_jd","pending_independent_review"])
    def test_failure_not_empty_success(self):
        self.assertFalse(preview_leads([],[],["alerts"],{"alerts":"failed"})["complete"])
    def test_identity_conflict(self):
        r=preview_leads([lead(),lead(company="Different")],[],["alerts"],{"alerts":"complete"})
        self.assertEqual(r["items"][0]["status"],"needs_identity_review")
        self.assertFalse(r["may_advance_checkpoint"])
    def test_duplicate_titles_not_duplicate_ids(self):
        self.assertEqual(len(preview_leads([lead(),lead("2")],[],["alerts"],{"alerts":"complete"})["items"]),2)
    def test_unselected_source_fails(self):
        with self.assertRaises(ValueError): preview_leads([lead()],[],["saved"],{"saved":"complete"})
    def test_missing_coverage_fails(self):
        with self.assertRaises(ValueError): preview_leads([],[],["saved"],{})
    def test_no_inferred_outcomes(self):
        self.assertEqual(preview_leads([],["42"],["alerts"],{"alerts":"complete"})["items"],[])

if __name__ == "__main__": unittest.main()
