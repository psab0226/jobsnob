"""Check the one official stable release channel, without account data or writes."""
import argparse, json, re
from pathlib import Path
from urllib import request, error
from datetime import datetime, timezone

REPO = "https://github.com/psab0226/jobsnob"
LATEST = REPO + "/releases/latest"
API = "https://api.github.com/repos/psab0226/jobsnob/releases/latest"
VERSION = Path(__file__).resolve().parents[1] / "VERSION"
PATTERN = re.compile(r"v?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-rc\.([1-9][0-9]*))?\Z")

def parse(v):
    if not isinstance(v, str):
        raise ValueError("version must be a string")
    m = PATTERN.fullmatch(v.strip())
    if not m:
        raise ValueError("unsupported version")
    a,b,c,rc=m.groups()
    return (int(a),int(b),int(c),rc is None,int(rc or 0))

def evaluate(installed, release=None, *, reason=None):
    result={"installed":installed,"stable":None,"state":"unavailable","release_url":LATEST,
            "checked_at":datetime.now(timezone.utc).isoformat(),"automatic_install":False}
    try:
        local=parse(installed)
    except (TypeError,ValueError):
        result["state"]="unknown_installed"
        return result
    if release is None:
        result["reason"]=reason or "No verified published release response"
        return result
    try:
        if not isinstance(release,dict) or release.get("draft") is not False or release.get("prerelease") is not False:
            raise ValueError("not a stable published release")
        tag=release.get("tag_name")
        remote=parse(tag)
        if not remote[3] or not tag.startswith("v"):
            raise ValueError("not a stable version tag")
        canonical=REPO+"/releases/tag/"+tag
        if release.get("html_url") != canonical:
            raise ValueError("unexpected release URL")
        result.update(stable=tag,release_url=canonical)
        result["state"]="update_available" if local<remote else "current" if local==remote else "ahead_of_stable"
        if result["state"]=="update_available":
            result["notice"]=(f"JobSnob {tag} is available (installed: {installed}). "
                              f"Release notes: {canonical}. Continue using your current version or approve an upgrade; nothing has been installed.")
    except (TypeError,ValueError,AttributeError):
        result["reason"]="Release metadata could not be verified"
    return result

class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):
        return None

def check(installed, *, opener=None, timeout=8):
    """Anonymous GET only; never read secrets or profile files."""
    opener=opener or request.build_opener(NoRedirect)
    req=request.Request(API,headers={"Accept":"application/vnd.github+json","User-Agent":"JobSnob-release-check"})
    try:
        with opener.open(req,timeout=timeout) as response:
            if response.geturl()!=API or response.status!=200:
                return evaluate(installed,reason="Release endpoint not verified")
            data=response.read(1024*1024+1)
            if len(data)>1024*1024:
                return evaluate(installed,reason="Release response too large")
            return evaluate(installed,json.loads(data))
    except (OSError,ValueError,UnicodeError,error.URLError):
        return evaluate(installed,reason="Release check unavailable; do not infer current version")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    opts=parser.add_mutually_exclusive_group()
    opts.add_argument("--offline",action="store_true",help="Do not make a network request")
    opts.add_argument("--manifest",type=Path,help="Evaluate independently verified public release metadata; no network")
    args=parser.parse_args()
    installed=VERSION.read_text(encoding="utf-8").strip()
    if args.offline:
        result=evaluate(installed,reason="Network check disabled")
    elif args.manifest:
        try:
            result=evaluate(installed,json.loads(args.manifest.read_text(encoding="utf-8")))
        except (OSError,ValueError):
            result=evaluate(installed,reason="Manifest unavailable")
    else:
        result=check(installed)
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
