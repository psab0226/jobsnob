"""One ordered, private, evidence-bearing application handoff. No external service."""
import argparse
import preference_feedback as feedback
import hashlib
import datetime as dt
import ipaddress
import json
import os
import re
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

STAGES = (
    "screening", "eligibility_review", "jd_review", "selection", "form", "clarifications",
    "company_research", "research_presented", "motivation", "compensation", "draft", "review",
    "content_presented", "content_approved", "pdf_verified",
    "submission_presented", "submission_approved", "submission_started", "submission_confirmed", "recorded",
)
# A host records actual observations; a string is not proof of authenticity.
FIELDS = {
    "screening": ("jd_sha256", "duplicate_check", "hold_check", "base_sha256", "source", "preference_rules"),
    "eligibility_review": ("job", "run", "agent", "dispatch_ref", "jd_sha256", "base_sha256", "eligibility_ref", "verdict", "mandatory", "work_authorization", "sources", "unresolved"),
    "jd_review": ("reviewer", "dispatch_ref", "jd_sha256", "base_sha256", "findings", "verdict", "rules_sha256", "rule_findings"),
    "selection": ("user_ref",),
    "form": ("destination", "fields", "motivation_required", "salary_required", "resume_required", "motivation_field", "salary_field"),
    "clarifications": ("questions", "answers", "unresolved", "user_ref"),
    "company_research": ("job", "run", "agent", "dispatch_ref", "jd_sha256", "base_sha256", "form_sha256", "clarifications_sha256", "sources", "findings", "pay"),
    "research_presented": ("research_sha256", "sources", "findings", "connections", "presentation_ref"),
    "motivation": ("user_ref", "answer"),
    "compensation": ("research_sha256", "sources", "pay", "presentation_ref", "user_ref", "answer"),
    "draft": ("writer", "dispatch_ref", "draft_sha256", "size_pt"),
    "review": ("reviewer", "dispatch_ref", "draft_sha256", "size_pt", "verdict", "findings"),
    "content_presented": ("draft_sha256", "size_pt", "presentation_ref"),
    "content_approved": ("draft_sha256", "size_pt", "user_ref"),
    "pdf_verified": ("draft_sha256", "size_pt", "attachment_digests", "verification_ref"),
    "submission_presented": ("preview", "presentation_ref"),
    "submission_approved": ("preview_sha256", "user_ref"),
    "submission_started": ("preview_sha256", "dispatch_ref"),
    "submission_confirmed": ("preview_sha256", "receipt_ref"),
    "recorded": ("application_id", "readback_ref"),
}
def need(ok, message):
    if not ok:
        raise ValueError(message)

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()

def is_digest(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None

def present(value):
    return isinstance(value, str) and bool(value.strip())

def new(job, run):
    need(job is not None and present(str(job)) and present(run), "Missing job/run identity")
    return {"format": 1, "job": str(job), "run": run, "events": []}

RESEARCH_AGENT = "research-eligibility"
COMPANY_AREAS = ("founders", "product_philosophy", "customer_impact", "working_culture", "future_direction")
PAY_AREAS = ("market_range", "likely_offer", "suggested_answer", "negotiation_target", "walkaway_floor")

def public_url(x):
    try:
        u=urlsplit(x);host=u.hostname or ""
        if u.scheme not in ("http", "https") or not host or u.username or u.password or any(c.isspace() for c in x):
            return False
        try:
            return ipaddress.ip_address(host).is_global
        except ValueError:
            return "." in host and not host.lower().endswith((".localhost", ".local", ".internal")) and bool(re.fullmatch(r"[a-zA-Z0-9.-]+",host))
    except (AttributeError, ValueError):
        return False

def source_urls(value):
    return isinstance(value, list) and bool(value) and all(present(x) and public_url(x) for x in value) and len(set(value))==len(value)

def valid_date(value):
    try:
        return isinstance(value,str) and dt.date.fromisoformat(value).isoformat()==value and dt.date.fromisoformat(value)<=dt.date.today()
    except ValueError:
        return False

def evidence_refs(value, sources):
    return isinstance(value,list) and bool(value) and all(present(x) and
        (x in sources or any(x.startswith(p) and present(x[len(p):]) for p in ("private:", "inventory:", "profile:", "owner:"))) for x in value)

def source_finding(finding, sources):
    need(isinstance(finding, dict) and set(finding) == {"status", "text", "sources", "as_of"} and
         finding["status"] in ("supported", "unknown") and present(finding["text"]) and valid_date(finding["as_of"]) and
         isinstance(finding["sources"], list) and all(isinstance(x, str) and x in sources for x in finding["sources"]) and
         (finding["status"] == "unknown" or bool(finding["sources"])), "Missing sourced finding or explicit uncertainty")

def evidence(stage, e, prior, *, job, run):
    need(isinstance(e, dict) and set(e) == set(FIELDS[stage]), "Invalid evidence fields: " + stage)
    for k, v in e.items():
        if k.endswith("sha256"):
            need(is_digest(v), "Invalid digest: " + k)
        elif k in ("motivation_required", "salary_required", "resume_required"):
            need(type(v) is bool, "Expected boolean: " + k)
        elif k in ("motivation_field", "salary_field"):
            need(isinstance(v,str), "Invalid form field mapping")
        elif k == "size_pt":
            need(type(v) in (int, float) and v > 0, "Invalid type size")
        elif k in ("fields", "questions", "answers", "unresolved", "sources", "findings", "connections", "attachment_digests", "mandatory", "work_authorization", "pay", "preference_rules", "rule_findings"):
            need(isinstance(v, (list, dict)) or (k == "findings" and present(v)), "Invalid structured " + k)
        elif k == "preview":
            need(isinstance(v, dict), "Missing exact preview")
        else:
            need(present(v), "Missing evidence: " + k)
    if "dispatch_ref" in e:
        need(e["dispatch_ref"].strip() not in {v["dispatch_ref"].strip() for v in prior.values() if "dispatch_ref" in v},
             "Dispatch reference already used in this run")
    if stage == "screening":
        feedback.verify_packet(e["preference_rules"])
        need(e["duplicate_check"] == "clear" and e["hold_check"] == "clear", "Screening blocked")
    if stage in ("eligibility_review", "company_research"):
        need(e["agent"] == RESEARCH_AGENT and e["job"] == job and e["run"] == run,
             "Requires dedicated research-eligibility agent result for this job/run")
        need(all(e[k] == prior["screening"][k] for k in ("jd_sha256", "base_sha256")), "Research input changed")
        need(source_urls(e["sources"]), "Missing valid public source references")
    if stage == "eligibility_review":
        need(e["verdict"] == "eligible" and e["unresolved"] == [], "Unresolved or unmet eligibility")
        mandatory=e["mandatory"]
        need(isinstance(mandatory, list) and mandatory and all(isinstance(m, dict) and
             set(m) == {"requirement", "status", "evidence"} and present(m["requirement"]) and
             m["status"] in ("verified", "transferable", "not_applicable") and
             evidence_refs(m["evidence"],e["sources"]) for m in mandatory),
             "Mandatory eligibility evidence incomplete")
        need(all(m["status"] != "not_applicable" for m in mandatory) or len(mandatory)==1, "No mandatory conditions must be explicitly documented")
        auth=e["work_authorization"]
        need(isinstance(auth, dict) and set(auth) == {"status", "finding", "evidence"} and
             auth["status"] in ("verified", "not_applicable") and present(auth["finding"]) and
             evidence_refs(auth["evidence"],e["sources"]),
             "Work authorization unresolved")
    if stage == "jd_review":
        need(not feedback.check_review(prior["screening"]["preference_rules"],e["rules_sha256"],e["rule_findings"]),"Approved exclusion matched or unresolved; keep outside managed queue")
        need(e["findings"] and e["verdict"] == "PASS" and all(e[k] == prior["screening"][k] for k in ("jd_sha256", "base_sha256")) and
             e["reviewer"].strip().casefold() != RESEARCH_AGENT, "Independent JD review pending or stale")
    if stage == "form":
        need(isinstance(e["fields"], list) and all(present(x) for x in e["fields"]) and len(e["fields"])==len(set(e["fields"])), "List actual unique form field names")
        for key in ("motivation","salary"):
            field=e[key+"_field"]
            need((field in e["fields"] or (key=="motivation" and field=="__body__")) if e[key+"_required"] else field=="","Map actual "+key+" field or mark absent")
    if stage == "clarifications":
        need(isinstance(e["questions"], list) and isinstance(e["answers"], list) and all(present(x) for x in e["questions"]+e["answers"]) and not e["unresolved"] and len(e["questions"]) == len(e["answers"]), "Unresolved clarifications")
    if stage == "company_research":
        need(e["form_sha256"] == digest(prior["form"]) and e["clarifications_sha256"] == digest(prior["clarifications"]), "Research form or clarifications changed")
        need(isinstance(e["findings"], dict) and set(e["findings"]) == set(COMPANY_AREAS), "All five company research areas required")
        for finding in e["findings"].values():
            source_finding(finding, e["sources"])
        need(any(f["status"] == "supported" for f in e["findings"].values()), "Company research has no supported findings")
        if prior["form"]["salary_required"]:
            need(isinstance(e["pay"], dict) and set(e["pay"]) == set(PAY_AREAS), "Five compensation research outputs required")
            for finding in e["pay"].values():
                source_finding(finding, e["sources"])
            need(any(f["sources"] for f in e["pay"].values()), "Salary research requires checked sources even when estimates are unknown")
        else:
            need(e["pay"] == {}, "Compensation research not applicable to checked form")
    if stage == "research_presented":
        r=prior["company_research"]
        need(e["research_sha256"] == digest(r) and e["sources"] == r["sources"] and e["findings"] == r["findings"] and
             isinstance(e["connections"], list) and all(present(x) for x in e["connections"]), "Exact sourced company research must be presented")
    if stage == "motivation":
        need((e["answer"] != "not_applicable") == prior["form"]["motivation_required"], "Check actual motivation fields")
    if stage == "compensation":
        need((e["answer"] != "not_applicable") == prior["form"]["salary_required"], "Check actual salary fields")
        r=prior["company_research"]
        need(e["research_sha256"] == digest(r) and e["pay"] == r["pay"], "Compensation research changed or missing")
        pay_sources=sorted({u for f in r["pay"].values() for u in f["sources"]})
        need(e["sources"] == pay_sources, "Exact compensation research sources required")
    if stage == "draft":
        need(e["writer"].strip().casefold() != RESEARCH_AGENT, "Research agent cannot replace résumé writer")
    if stage == "review":
        need(e["reviewer"].strip().casefold() != RESEARCH_AGENT, "Research agent cannot replace independent application reviewer")
        need(e["findings"] and e["verdict"] == "PASS" and e["reviewer"].strip().casefold() != prior["draft"]["writer"].strip().casefold() and e["dispatch_ref"].strip() != prior["draft"]["dispatch_ref"].strip(), "Independent review PASS required")
    if stage in ("review", "content_presented", "content_approved", "pdf_verified"):
        need(all(e[k] == prior["draft"][k] for k in ("draft_sha256", "size_pt")), "Draft changed; repeat review and approval")
    if stage == "pdf_verified":
        a = e["attachment_digests"]
        need(isinstance(a, list) and all(is_digest(x) for x in a) and len(a) == len(set(a)), "Invalid attachment digests")
        need(bool(a) or not prior["form"]["resume_required"], "Required PDF not verified")
    if stage == "submission_presented":
        p = e["preview"]
        need(set(p) >= {"destination", "account", "recipients", "fields", "choices", "declarations", "body", "attachments", "attachment_digests", "draft_sha256", "size_pt"}, "Incomplete application preview")
        need(present(p["account"]) and isinstance(p["recipients"],list) and isinstance(p["fields"],dict) and set(p["fields"])==set(prior["form"]["fields"]) and isinstance(p["choices"],dict) and isinstance(p["declarations"],dict) and isinstance(p["body"],str) and isinstance(p["attachments"],list) and len(p["attachments"])==len(p["attachment_digests"]) and all(isinstance(a,dict) and present(a.get("name")) and present(str(a.get("version",""))) and a.get("sha256")==h for a,h in zip(p["attachments"],p["attachment_digests"])), "Preview fields or attachment names/versions incomplete")
        for question, answer in zip(prior["clarifications"]["questions"],prior["clarifications"]["answers"]):
            if question in p["fields"]:
                need(p["fields"][question]==answer,"Preview contradicts confirmed answer")
        for stage,key in (("motivation","motivation"),("compensation","salary")):
            answer=prior[stage]["answer"]
            if answer!="not_applicable":
                field=prior["form"][key+"_field"]
                actual=p["body"] if field=="__body__" else p["fields"][field]
                need(actual==answer,"Preview contradicts confirmed "+stage)
        need(p["destination"] == prior["form"]["destination"] and p["attachment_digests"] == prior["pdf_verified"]["attachment_digests"] and all(p[k] == prior["draft"][k] for k in ("draft_sha256", "size_pt")), "Preview differs from checked form/content/files")
    if stage in ("submission_approved", "submission_started", "submission_confirmed"):
        need(e["preview_sha256"] == digest(prior["submission_presented"]["preview"]), "Exact preview changed")

def validate(state):
    need(isinstance(state, dict) and set(state) == {"format", "job", "run", "events"} and state["format"] == 1, "Invalid gate state")
    need(present(state["job"]) and present(state["run"]) and isinstance(state["events"], list) and len(state["events"]) <= len(STAGES), "Invalid gate identity/events")
    prior = {}
    for i, record in enumerate(state["events"]):
        need(isinstance(record, dict) and set(record) == {"stage", "evidence", "previous", "sha256"}, "Invalid gate event")
        stage = STAGES[i]
        need(record["stage"] == stage, "Expected " + stage)
        previous = state["events"][i-1]["sha256"] if i else digest([state["job"], state["run"]])
        need(record["previous"] == previous and record["sha256"] == digest([previous, stage, record["evidence"]]), "Gate chain changed")
        evidence(stage, record["evidence"], prior, job=state["job"], run=state["run"])
        prior[stage] = record["evidence"]
    return prior

def advance(state, stage, payload):
    prior = validate(state)
    need(len(prior) < len(STAGES) and STAGES[len(prior)] == stage, "Next mandatory gate: " + (STAGES[len(prior)] if len(prior)<len(STAGES) else "none"))
    evidence(stage, payload, prior, job=state["job"], run=state["run"])
    prev = state["events"][-1]["sha256"] if prior else digest([state["job"], state["run"]])
    return {**state, "events": [*state["events"], {"stage": stage, "evidence": payload, "previous": prev, "sha256": digest([prev,stage,payload])}]}

def require(state, stage, *, job=None, run=None):
    prior = validate(state)
    need(job is None or state["job"] == str(job), "Wrong job")
    need(run is None or state["run"] == run, "Wrong run")
    need(stage in prior, "Mandatory gate pending: " + stage)
    return prior

def render_guard(args, draft_sha256, size_pt):
    """Managed CLI guard. Library functions remain available for synthetic tests."""
    if len(args)==4 and args[0]=="--gate" and args[2]=="--feedback":
        state=json.loads(Path(args[1]).read_text(encoding="utf-8"))
        prior=require(state,"content_approved")
        check_feedback(state,Path(args[3]))
    elif len(args)==3 and args[0]=="--local-gate":
        import jobs
        job=int(args[1]);run=args[2]
        jobs.command(["gate",str(job),run,"content_approved"])
        db=jobs.open_db()
        try:
            prior=jobs.gate_require(db,job,"content_approved",run)
        finally:
            db.close()
    else:
        raise ValueError("Provide --gate PRIVATE_RUN.json --feedback PRIVATE_FEEDBACK.json or --local-gate JOB_ID RUN_ID")
    need(prior["draft"]["draft_sha256"]==draft_sha256 and prior["draft"]["size_pt"]==float(size_pt),"Render differs from content approval")
    return prior


def save(path, state):
    path = Path(path)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
        tmp = f.name
    os.replace(tmp, path)

def check_feedback(state,path):
    view=feedback.replay(json.loads(path.read_text(encoding="utf-8")))
    prior=validate(state)
    # Receipts are facts even when rules change after transmission began.
    if "submission_started" in prior:
        return
    if "screening" in prior:
        need(prior["screening"]["preference_rules"]==view["rules"],"Approved screening rules changed; repeat review")
    need(not any(p["opening_id"]==state["job"] and i not in view["withdrawn"] for i,p in view["passes"].items()),"Applicant passed on opening")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("action", choices=("start", "advance", "require", "status"))
    parser.add_argument("args", nargs="*")
    parser.add_argument("--feedback",type=Path,required=True)
    a = parser.parse_args()
    if a.action == "start":
        need(not a.file.exists(), "Use a fresh run file")
        state=new(*a.args);check_feedback(state,a.feedback);save(a.file,state)
    else:
        state = json.loads(a.file.read_text(encoding="utf-8"))
        if a.action == "advance":
            stage, payload = a.args
            check_feedback(state,a.feedback)
            next_state=advance(state, stage, json.loads(Path(payload).read_text(encoding="utf-8")));check_feedback(next_state,a.feedback);save(a.file,next_state)
        elif a.action == "require":
            prior=require(state, *a.args)
            check_feedback(state,a.feedback)
            if a.args==["submission_approved"]:
                need("submission_started" not in prior,"Submission already started; reconcile before retry")
        else:
            check_feedback(state,a.feedback)
        print(json.dumps({"completed": list(validate(json.loads(a.file.read_text(encoding="utf-8")))), "run": state["run"]}))

if __name__ == "__main__":
    main()
