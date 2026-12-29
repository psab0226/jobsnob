"""Fictional adversarial coverage of the application gate state machine."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import application_gates as g


def fixture(*, motivation_required=True, salary_required=True, resume_required=True, job="fictional-job", run="fictional-run", eligibility_ref="fixture-eligibility"):
    jd, base, draft, pdf = (g.digest(s) for s in ("fictional JD", "fictional base", "fictional draft", "fictional PDF"))
    destination = "https://example.org/careers/FICT-123"
    fields = {"name": "Fictional Person", "motivation": "Fictional research fit", "salary": "USD 100000"}
    if not motivation_required:
        fields.pop("motivation")
    if not salary_required:
        fields.pop("salary")
    files = [pdf] if resume_required else []
    preview = dict(destination=destination, account="fictional@example.org", recipients=[],
                   fields=fields, choices={}, declarations={}, body="", attachments=[
                       dict(name="Fictional_Resume.pdf", version=1, sha256=pdf)] if resume_required else [],
                   attachment_digests=files, draft_sha256=draft, size_pt=10.5)
    form=dict(destination=destination, fields=list(fields), motivation_required=motivation_required, salary_required=salary_required, resume_required=resume_required, motivation_field="motivation" if motivation_required else "", salary_field="salary" if salary_required else "")
    clarifications=dict(questions=["name"], answers=["Fictional Person"], unresolved=[], user_ref="fictional answer decision")
    def finding(url):
        return dict(status="supported",text="Fictional sourced finding",sources=[url],as_of="2026-01-01")
    company_url="https://example.org/research"
    salary_url="https://example.org/pay"
    pay={k:finding(salary_url) for k in g.PAY_AREAS} if salary_required else {}
    research=dict(job=job,run=run,agent=g.RESEARCH_AGENT,dispatch_ref="fixture-company-call",jd_sha256=jd,base_sha256=base,form_sha256=g.digest(form),clarifications_sha256=g.digest(clarifications),sources=[company_url]+([salary_url] if salary_required else []),findings={k:finding(company_url) for k in g.COMPANY_AREAS},pay=pay)
    return {
        "screening": dict(jd_sha256=jd, duplicate_check="clear", hold_check="clear", base_sha256=base, source="fictional source",preference_rules=[]),
        "eligibility_review": dict(job=job,run=run,agent=g.RESEARCH_AGENT,dispatch_ref="fixture-eligibility-call",jd_sha256=jd,base_sha256=base,eligibility_ref=eligibility_ref,verdict="eligible",mandatory=[dict(requirement="Fictional requirement",status="verified",evidence=["inventory:fixture-evidence"])],work_authorization=dict(status="verified",finding="Fictional authorization checked",evidence=["profile:fixture-authorization"]),sources=["https://example.org/job"],unresolved=[]),
        "jd_review": dict(reviewer="Independent JD Reviewer", dispatch_ref="fixture-jd-call", jd_sha256=jd, base_sha256=base, findings="Matched fictional evidence", verdict="PASS",rules_sha256=g.feedback.packet_sha([]),rule_findings=[]),
        "selection": dict(user_ref="fictional user choice"),
        "form": form,
        "clarifications": clarifications,
        "company_research": research,
        "research_presented": dict(research_sha256=g.digest(research),sources=research["sources"], findings=research["findings"], connections=[], presentation_ref="fictional research shown"),
        "motivation": dict(user_ref="fictional motivation decision", answer="Fictional research fit" if motivation_required else "not_applicable"),
        "compensation": dict(research_sha256=g.digest(research),pay=pay,sources=[salary_url] if salary_required else [], presentation_ref="fictional salary presentation", user_ref="fictional salary decision", answer="USD 100000" if salary_required else "not_applicable"),
        "draft": dict(writer="Writer", dispatch_ref="fixture-writer-call", draft_sha256=draft, size_pt=10.5),
        "review": dict(reviewer="Independent Reviewer", dispatch_ref="fixture-reviewer-call", draft_sha256=draft, size_pt=10.5, verdict="PASS", findings="Fictional recruiter, hiring manager and candidate assessments passed"),
        "content_presented": dict(draft_sha256=draft, size_pt=10.5, presentation_ref="fictional content shown"),
        "content_approved": dict(draft_sha256=draft, size_pt=10.5, user_ref="fictional content approval"),
        "pdf_verified": dict(draft_sha256=draft, size_pt=10.5, attachment_digests=files, verification_ref="fictional verification"),
        "submission_presented": dict(preview=preview, presentation_ref="fictional form shown"),
        "submission_approved": dict(preview_sha256=g.digest(preview), user_ref="fictional submission approval"),
        "submission_started": dict(preview_sha256=g.digest(preview), dispatch_ref="fictional dispatch claim"),
        "submission_confirmed": dict(preview_sha256=g.digest(preview), receipt_ref="fictional employer confirmation"),
        "recorded": dict(application_id="fictional-attempt", readback_ref="fictional tracker readback"),
    }


def progress(payloads=None, *, before=None):
    payloads = fixture() if payloads is None else payloads
    state = g.new("fictional-job", "fictional-run")
    for stage in g.STAGES:
        if stage == before:
            break
        state = g.advance(state, stage, copy.deepcopy(payloads[stage]))
    return state


class ApplicationGates(unittest.TestCase):
    def reject(self, stage, **changed):
        payloads = fixture()
        state = progress(payloads, before=stage)
        with self.assertRaises(ValueError):
            g.advance(state, stage, {**payloads[stage], **changed})

    def test_complete_ordered_run_and_round_trip(self):
        state = progress()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "gates.json"
            g.save(path, state)
            restored = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(restored, state)
            self.assertEqual(list(g.require(restored, "recorded", job="fictional-job", run="fictional-run")), list(g.STAGES))
        with self.assertRaises(ValueError):
            g.advance(state, "recorded", fixture()["recorded"])

    def test_every_mandatory_stage_cannot_be_skipped_or_removed(self):
        payloads = fixture()
        done = progress(payloads)
        for i, stage in enumerate(g.STAGES):
            with self.subTest(stage=stage):
                state = progress(payloads, before=stage)
                with self.assertRaises(ValueError):
                    g.require(state, stage)
                for later in g.STAGES[i+1:]:
                    with self.assertRaises(ValueError):
                        g.advance(state, later, payloads[later])
                tampered = copy.deepcopy(done)
                del tampered["events"][i]
                if i < len(g.STAGES)-1:
                    with self.assertRaises(ValueError):
                        g.validate(tampered)
                else:
                    with self.assertRaises(ValueError):
                        g.require(tampered, "recorded")

    def test_identity_change_and_wrong_job_or_run(self):
        state = progress()
        for kwargs in ({"job":"different-job"}, {"run":"different-run"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                g.require(state, "submission_approved", **kwargs)
        for key in ("job", "run"):
            tampered = copy.deepcopy(state)
            tampered[key] = "different-value"
            with self.subTest(key=key), self.assertRaises(ValueError):
                g.validate(tampered)

    def test_screening_eligibility_duplicate_and_hold(self):
        for key, value in [("duplicate_check", "duplicate"), ("hold_check", "held")]:
            with self.subTest(field=key, value=value):
                self.reject("screening", **{key:value})
        self.reject("eligibility_review", verdict="unclear")
        self.reject("eligibility_review", verdict="unmet")
        self.reject("jd_review", verdict="REJECT")
        self.reject("jd_review", jd_sha256=g.digest("old JD"))

    def test_missing_evidence_each_stage(self):
        payloads = fixture()
        for stage in g.STAGES:
            state = progress(payloads, before=stage)
            for key in payloads[stage]:
                value = copy.deepcopy(payloads[stage])
                del value[key]
                with self.subTest(stage=stage, field=key), self.assertRaises(ValueError):
                    g.advance(state, stage, value)

    def test_clarifications_research_and_conditional_stages(self):
        self.reject("clarifications", unresolved=["unresolved fact"])
        self.reject("clarifications", answers=[])
        self.reject("research_presented", sources=[])
        self.reject("research_presented", findings={})
        self.reject("motivation", answer="not_applicable")
        self.reject("compensation", answer="not_applicable")
        self.reject("compensation", sources=[])
        optional = fixture(motivation_required=False, salary_required=False, resume_required=False)
        self.assertIn("recorded", g.validate(progress(optional)))
        for stage in ("motivation", "compensation"):
            state = progress(optional, before=stage)
            with self.subTest(stage=stage), self.assertRaises(ValueError):
                g.advance(state, stage, {**optional[stage], "answer":"Answer to absent field"})

    def test_independent_review_and_exact_draft_binding(self):
        payloads = fixture()
        self.reject("review", verdict="REVISE")
        self.reject("review", reviewer=payloads["draft"]["writer"])
        self.reject("review", dispatch_ref=payloads["draft"]["dispatch_ref"])
        for stage in ("review", "content_presented", "content_approved", "pdf_verified"):
            with self.subTest(stage=stage):
                self.reject(stage, draft_sha256=g.digest("changed draft"))
                self.reject(stage, size_pt=9)
        self.reject("pdf_verified", attachment_digests=[])
        self.reject("pdf_verified", attachment_digests=["not-a-digest"])

    def test_exact_outgoing_preview_and_approval(self):
        preview = fixture()["submission_presented"]["preview"]
        for key, value in [("destination", "https://example.net/wrong"), ("draft_sha256", g.digest("changed")), ("size_pt", 9), ("attachment_digests", [])]:
            with self.subTest(field=key):
                self.reject("submission_presented", preview={**preview, key:value})
        for key in preview:
            incomplete = copy.deepcopy(preview)
            del incomplete[key]
            with self.subTest(missing=key):
                self.reject("submission_presented", preview=incomplete)
        for stage in ("submission_approved", "submission_started", "submission_confirmed"):
            with self.subTest(stage=stage):
                self.reject(stage, preview_sha256=g.digest({**preview, "account":"another@example.org"}))
        state = progress()
        state["events"][g.STAGES.index("submission_presented")]["evidence"]["preview"]["fields"]["name"] = "Changed after approval"
        with self.assertRaises(ValueError):
            g.validate(state)

    def test_empty_or_wrongly_typed_preview_fields_fail_closed(self):
        preview = fixture()["submission_presented"]["preview"]
        for key, value in [("account", ""), ("account", None), ("fields", None), ("declarations", None), ("recipients", None), ("attachments", []), ("body", None), ("choices", None)]:
            with self.subTest(field=key, value=value):
                self.reject("submission_presented", preview={**preview, key:value})

    def test_preview_field_values_cannot_contradict_confirmed_form(self):
        preview = fixture()["submission_presented"]["preview"]
        for changes in ({"name":"Contradictory Name"}, {"motivation":"Unapproved motivation"}, {"salary":"USD 1"}):
            with self.subTest(changes=changes):
                self.reject("submission_presented", preview={**preview, "fields":{**preview["fields"], **changes}})

    def test_independence_and_findings_cannot_be_trivial_placeholders(self):
        self.reject("review", reviewer=" writer ")
        with self.subTest(field="dispatch_ref"):
            self.reject("review", dispatch_ref=" fixture-writer-call ")
        for stage in ("review", "jd_review"):
            with self.subTest(stage=stage):
                self.reject(stage, findings=[])
                self.reject(stage, findings={})


if __name__ == "__main__":
    unittest.main()
