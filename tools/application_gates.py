"""One ordered, private, evidence-bearing application handoff. No external service."""
import argparse
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

STAGES = (
    "screening", "jd_review", "selection", "form", "clarifications",
    "research_presented", "motivation", "compensation", "draft", "review",
    "content_presented", "content_approved", "pdf_verified",
    "submission_presented", "submission_approved", "submission_started", "submission_confirmed", "recorded",
)
# A host records actual observations; a string is not proof of authenticity.
FIELDS = {
    "screening": ("jd_sha256", "eligibility", "duplicate_check", "hold_check", "base_sha256", "source"),
    "jd_review": ("reviewer", "dispatch_ref", "jd_sha256", "findings", "verdict"),
    "selection": ("user_ref",),
    "form": ("destination", "fields", "motivation_required", "salary_required", "resume_required", "motivation_field", "salary_field"),
    "clarifications": ("questions", "answers", "unresolved", "user_ref"),
    "research_presented": ("sources", "findings", "connections", "presentation_ref"),
    "motivation": ("user_ref", "answer"),
    "compensation": ("sources", "presentation_ref", "user_ref", "answer"),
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

def evidence(stage, e, prior):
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
        elif k in ("fields", "questions", "answers", "unresolved", "sources", "findings", "connections", "attachment_digests"):
            need(isinstance(v, (list, dict)) or (k == "findings" and present(v)), "Invalid structured " + k)
        elif k == "preview":
            need(isinstance(v, dict), "Missing exact preview")
        else:
            need(present(v), "Missing evidence: " + k)
    if stage == "screening":
        need(e["eligibility"] == "eligible" and e["duplicate_check"] == "clear" and e["hold_check"] == "clear", "Screening blocked")
    if stage == "jd_review":
        need(e["findings"] and e["verdict"] == "PASS" and e["jd_sha256"] == prior["screening"]["jd_sha256"], "Independent JD review pending or stale")
    if stage == "form":
        need(isinstance(e["fields"], list) and all(present(x) for x in e["fields"]) and len(e["fields"])==len(set(e["fields"])), "List actual unique form field names")
        for key in ("motivation","salary"):
            field=e[key+"_field"]
            need((field in e["fields"] or (key=="motivation" and field=="__body__")) if e[key+"_required"] else field=="","Map actual "+key+" field or mark absent")
    if stage == "clarifications":
        need(isinstance(e["questions"], list) and isinstance(e["answers"], list) and all(present(x) for x in e["questions"]+e["answers"]) and not e["unresolved"] and len(e["questions"]) == len(e["answers"]), "Unresolved clarifications")
    if stage == "research_presented":
        need(isinstance(e["sources"], list) and e["sources"] and all(present(x) for x in e["sources"]) and e["findings"], "Sourced company research must be presented")
    if stage == "motivation":
        need((e["answer"] != "not_applicable") == prior["form"]["motivation_required"], "Check actual motivation fields")
    if stage == "compensation":
        need((e["answer"] != "not_applicable") == prior["form"]["salary_required"], "Check actual salary fields")
        if prior["form"]["salary_required"]:
            need(e["sources"], "Salary research required")
    if stage == "review":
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
        evidence(stage, record["evidence"], prior)
        prior[stage] = record["evidence"]
    return prior

def advance(state, stage, payload):
    prior = validate(state)
    need(len(prior) < len(STAGES) and STAGES[len(prior)] == stage, "Next mandatory gate: " + (STAGES[len(prior)] if len(prior)<len(STAGES) else "none"))
    evidence(stage, payload, prior)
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
    if len(args)==2 and args[0]=="--gate":
        state=json.loads(Path(args[1]).read_text(encoding="utf-8"))
        prior=require(state,"content_approved")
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
        raise ValueError("Provide --gate PRIVATE_RUN.json or --local-gate JOB_ID RUN_ID")
    need(prior["draft"]["draft_sha256"]==draft_sha256 and prior["draft"]["size_pt"]==float(size_pt),"Render differs from content approval")
    return prior


def save(path, state):
    path = Path(path)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
        tmp = f.name
    os.replace(tmp, path)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("action", choices=("start", "advance", "require", "status"))
    parser.add_argument("args", nargs="*")
    a = parser.parse_args()
    if a.action == "start":
        need(not a.file.exists(), "Use a fresh run file")
        save(a.file, new(*a.args))
    else:
        state = json.loads(a.file.read_text(encoding="utf-8"))
        if a.action == "advance":
            stage, payload = a.args
            save(a.file, advance(state, stage, json.loads(Path(payload).read_text(encoding="utf-8"))))
        elif a.action == "require":
            prior=require(state, *a.args)
            if a.args==["submission_approved"]:
                need("submission_started" not in prior,"Submission already started; reconcile before retry")
        else:
            validate(state)
        print(json.dumps({"completed": list(validate(json.loads(a.file.read_text(encoding="utf-8")))), "run": state["run"]}))

if __name__ == "__main__":
    main()
