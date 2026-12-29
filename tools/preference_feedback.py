"""Private, applicant-approved Pass learning. No model or external calls."""
import argparse
import datetime as dt
import hashlib
import json
import os
import tempfile
from pathlib import Path
KEY="decision_feedback_v1"
EMPTY={"format":1,"events":[]}

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def text(v):
    return isinstance(v,str) and bool(v.strip())
def date(v):
    try:return isinstance(v,str) and dt.date.fromisoformat(v).isoformat()==v and dt.date.fromisoformat(v)<=dt.date.today()
    except ValueError:return False
def fields(x,keys):
    need(isinstance(x,dict) and set(x)==set(keys.split()),"Unexpected feedback evidence fields")
def rule_packet(active):
    return [active[k] for k in sorted(active)]
def packet_sha(rules):
    return digest(rules)
def replay(state):
    fields(state,"format events")
    need(state["format"]==1 and isinstance(state["events"],list),"Invalid feedback format")
    passes={}; withdrawn=set();proposals={};approved=set();active={};ids=set()
    for ev in state["events"]:
        fields(ev,"id kind date payload")
        i,k,d,p=ev["id"],ev["kind"],ev["date"],ev["payload"]
        need(text(i) and i not in ids and date(d),"Duplicate event or invalid decision date")
        ids.add(i)
        if k=="pass":
            fields(p,"opening_id company role requisition url reason user_ref origin")
            need(p["origin"]=="candidate" and all(text(p[x]) for x in ("opening_id","company","role","reason","user_ref")) and
                 isinstance(p["requisition"],str) and isinstance(p["url"],str) and (text(p["requisition"]) or p["url"].startswith(("https://","http://"))),"Only exact applicant-confirmed personal Pass evidence")
            need(not any((a["opening_id"]==p["opening_id"] or (p["url"] and a["url"]==p["url"]) or (p["requisition"] and a["company"].casefold()==p["company"].casefold() and a["requisition"].casefold()==p["requisition"].casefold())) and n not in withdrawn for n,a in passes.items()),"Opening already has a current personal Pass")
            passes[i]=p
        elif k=="reconsider":
            fields(p,"pass_id reason user_ref")
            need(p["pass_id"] in passes and p["pass_id"] not in withdrawn and text(p["reason"]) and text(p["user_ref"]),"Reconsider an existing personal Pass only")
            withdrawn.add(p["pass_id"])
        elif k=="propose":
            fields(p,"condition effect scope supporting_passes counterexamples impact supersedes base_rules_sha256")
            refs=p["supporting_passes"]
            need(isinstance(refs,list) and all(text(r) and r in passes and r not in withdrawn for r in refs) and len({passes[r]["opening_id"] for r in refs})>=2 and len(refs)==len(set(refs)),"Two distinct current candidate Pass reasons required")
            need(all(text(p[x]) for x in ("condition","scope","counterexamples","impact")) and p["effect"] in ("flag","exclude"),"Specify condition, scope, effect, counterexamples and impact")
            need(p["supersedes"] is None or p["supersedes"] in active,"Only replace a current approved rule")
            need(p["base_rules_sha256"]==packet_sha(rule_packet(active)),"Stale rule proposal")
            proposals[i]=ev
        elif k=="approve":
            fields(p,"proposal_id proposal_sha256 user_ref")
            ref=p["proposal_id"]
            need(ref in proposals and ref not in approved and text(p["user_ref"]),"Explicit unused proposal approval required")
            proposal=proposals[ref];q=proposal["payload"]
            need(p["proposal_sha256"]==digest(proposal) and q["base_rules_sha256"]==packet_sha(rule_packet(active)),"Changed or stale proposal")
            need(all(r not in withdrawn for r in q["supporting_passes"]),"A supporting Pass was reconsidered; revise proposal")
            if q["supersedes"] is not None: del active[q["supersedes"]]
            active[ref]={"id":ref,"condition":q["condition"],"scope":q["scope"],"effect":q["effect"],"approval_id":i,"proposal_sha256":p["proposal_sha256"]}
            approved.add(ref)
        elif k=="retire":
            fields(p,"rule_id rule_sha256 reason user_ref")
            ref=p["rule_id"]
            need(ref in active and digest(active[ref])==p["rule_sha256"] and text(p["reason"]) and text(p["user_ref"]),"Exact current rule and applicant retirement decision required")
            del active[ref]
        else: raise ValueError("Unsupported feedback event; employer outcomes never learn preferences")
    return {"passes":passes,"withdrawn":sorted(withdrawn),"proposals":proposals,"approved":sorted(approved),"rules":rule_packet(active)}

def advance(state,event):
    updated={"format":1,"events":[*state["events"],event]}
    replay(state);replay(updated)
    return updated

def state(d):
    row=d.execute("select value from preferences where name=?",(KEY,)).fetchone()
    return json.loads(row[0]) if row else EMPTY

def active(d):return replay(state(d))["rules"]
def current_passes(d):
    view=replay(state(d))
    return {p["opening_id"] for i,p in view["passes"].items() if i not in view["withdrawn"]}

def verify_packet(rules):
    need(isinstance(rules,list),"Invalid approved rule packet")
    for r in rules:
        fields(r,"id condition scope effect approval_id proposal_sha256")
        need(all(text(r[k]) for k in ("id","condition","scope","approval_id","proposal_sha256")) and r["effect"] in ("flag","exclude") and len(r["proposal_sha256"])==64 and all(c in "0123456789abcdef" for c in r["proposal_sha256"]),"Invalid approved rule packet")
    expected={r["id"]:r for r in rules}
    need(len(expected)==len(rules),"Duplicate approved rule")
    return expected

def check_review(rules,snapshot_sha,findings):
    """Match every approved rule exactly once. Unknown exclusion remains pending."""
    expected=verify_packet(rules)
    need(snapshot_sha==packet_sha(rules) and isinstance(findings,list),"Missing or stale approved rule snapshot")
    seen=set();blocked=[]
    for f in findings:
        fields(f,"rule_id status evidence")
        i=f["rule_id"]
        need(i in expected and i not in seen and f["status"] in ("match","no_match","unknown","not_applicable") and text(f["evidence"]),"Missing, duplicate or invalid rule finding")
        seen.add(i)
        if expected[i]["effect"]=="exclude" and f["status"] in ("match","unknown"):blocked.append(i)
    need(seen==set(expected),"Every approved rule must be assessed")
    return blocked

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file",type=Path);parser.add_argument("action",choices=("start","advance","status","rules","check-review"))
    parser.add_argument("payload",nargs="?");a=parser.parse_args()
    need(a.file.exists() or a.action=="start","Feedback journal missing; recover the current private journal")
    state=json.loads(a.file.read_text()) if a.file.exists() else EMPTY
    if a.action=="start":need(not a.file.exists(),"Feedback journal already exists")
    elif a.action=="advance":
        need(a.file.exists(),"Start feedback journal first")
        state=advance(state,json.loads(Path(a.payload).read_text()))
    elif a.action=="check-review":
        p=json.loads(Path(a.payload).read_text());rules=replay(state)["rules"]
        blocked=check_review(rules,p["rules_sha256"],p["rule_findings"])
        print(json.dumps({"blocked":blocked}));return
    if a.action in ("start","advance"):
        with tempfile.NamedTemporaryFile(mode="w",dir=a.file.parent,delete=False,encoding="utf-8") as f:
            json.dump(state,f,ensure_ascii=False,indent=2);tmp=f.name
        os.replace(tmp,a.file)
    result=replay(state);rules=result["rules"]
    print(json.dumps({"rules":rules,"rules_sha256":packet_sha(rules)} if a.action=="rules" else result,ensure_ascii=False))
if __name__=="__main__":main()
