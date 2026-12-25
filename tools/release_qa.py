"""Fictional-data local-first regression and browser acceptance gate."""
import argparse
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]

def run(cmd, cwd, env):
    print("RUN", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, env=env, check=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--component-only", action="store_true",
                        help="Startup and source unit tests only; not the full release gate")
    parser.add_argument("--browser", action="store_true",
                        help="Run real local-browser regression (required before merge)")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="jobsnob-local-qa-") as tmp:
        env = {**os.environ, "JOBSNOB_HOME": str(pathlib.Path(tmp) / "profile"),
               "PYTHONDONTWRITEBYTECODE": "1"}
        py = sys.executable
        run([py, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"], ROOT, env)
        run(["node", "tests/test_ui.mjs"], ROOT, env)
        run(["node", "tests/discovery_onboarding_acceptance.cjs"], ROOT,
            {**env, "JOBSNOB_STUB_DOM": "1", "JOBSNOB_TEST_PYTHON": py})
        if args.component_only:
            print("COMPONENT TESTS PASSED — full local and browser regression still required")
            return
        run([py, "-B", "tools/jobsnob_home.py"], ROOT, env)
        run([py, "-B", "setup.py", "--host", "both"], ROOT, env)
        for name in ("test_storage.py", "test_shortlist.py"):
            run([py, "-B", "tools/" + name], ROOT, env)
        if args.browser:
            run(["node", "tests/test_browser.cjs"], ROOT, env)
            run(["node", "tests/discovery_onboarding_acceptance.cjs"], ROOT,
                {**env, "JOBSNOB_TEST_PYTHON": py})
        else:
            print("REAL LOCAL BROWSER GATE NOT RUN — use --browser before merging")
        print("LOCAL AUTOMATED GATE PASSED — optional external provider integrations require their own verification")

if __name__ == "__main__":
    main()
