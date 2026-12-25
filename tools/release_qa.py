"""Automated release gate. Run only from a disposable clean checkout."""
import argparse, os, pathlib, subprocess, sys, tempfile, shutil

ROOT = pathlib.Path(__file__).resolve().parents[1]
def run(cmd, cwd, env):
    print("RUN", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, env=env, check=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--component-only", action="store_true", help="Startup/source unit and cloud integration only; NOT the full release gate")
    parser.add_argument("--browser", action="store_true", help="Run real browser regression too; required before release")
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="jobsnob-qa-") as tmp:
        env={**os.environ,"JOBSNOB_HOME":str(pathlib.Path(tmp)/"profile"),"PYTHONDONTWRITEBYTECODE":"1"}
        py=sys.executable
        run([py,"-B","-m","unittest","discover","-s","tests","-v"],ROOT,env)
        run(["node","tests/test_ui.mjs"],ROOT,env)
        run(["node","tests/discovery_onboarding_acceptance.cjs"],ROOT,{**env,"JOBSNOB_STUB_DOM":"1","JOBSNOB_TEST_PYTHON":py})
        run(["node","test-cloud.mjs"],ROOT/"cloud",env)
        if args.component_only:
            print("COMPONENT TESTS PASSED — full regression and live acceptance still required")
            return
        run([py,"-B","tools/jobsnob_home.py"],ROOT,env)
        run([py,"-B","setup.py","--host","both"],ROOT,env)
        for name in ("test_storage.py","test_shortlist.py"):
            run([py,"-B","tools/"+name],ROOT,env)
        # Build in a disposable copy to avoid a real Site manifest or deployment.
        cloud=pathlib.Path(tmp)/"checkout"/"cloud"
        shutil.copytree(ROOT/"cloud",cloud,ignore=shutil.ignore_patterns("dist","node_modules","hosting.json"))
        guide=cloud.parent/"guide";guide.mkdir()
        shutil.copy2(ROOT/"guide"/"Browser_Dashboard.html",guide)
        template=cloud/".openai"/"hosting.template.json"
        shutil.copy2(template,cloud/".openai"/"hosting.json")
        run(["node","build.mjs"],cloud,env)
        assert (cloud/"dist"/"drizzle"/"0000_tracker.sql").read_bytes()==(cloud/"drizzle"/"0000_tracker.sql").read_bytes()
        assert (ROOT/"VERSION").read_text().strip() in (cloud/"dist"/"server"/"index.js").read_text()
        if args.browser:
            run(["node","tests/test_browser.cjs"],ROOT,env)
            run(["node","tests/discovery_cloud_e2e.cjs"],ROOT,env)
            run(["node","tests/discovery_onboarding_acceptance.cjs"],ROOT,{**env,"JOBSNOB_TEST_PYTHON":py})
        else:
            print("REAL BROWSER GATE NOT RUN — use --browser before release")
        print("AUTOMATED GATE PASSED — live acceptance still required")
if __name__=="__main__":
    main()
