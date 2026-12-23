import io,json,sys,unittest
from pathlib import Path
from urllib.error import URLError
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from release_status import evaluate,check,API,REPO

def release(tag="v1.1.0",**kw):
    return dict({"tag_name":tag,"html_url":REPO+"/releases/tag/"+tag,"draft":False,"prerelease":False},**kw)

class FakeResponse(io.BytesIO):
    status=200
    def geturl(self): return API
class FakeOpener:
    def __init__(self, data=None,fail=False):
        self.data=data;self.fail=fail
    def open(self,req,timeout):
        assert req.full_url==API and req.get_method()=="GET"
        assert req.data is None and not req.has_header("Authorization")
        if self.fail: raise URLError("blocked")
        return FakeResponse(json.dumps(self.data).encode())

class TestUpdates(unittest.TestCase):
    def test_update(self): self.assertEqual(evaluate("1.0.2",release())["state"],"update_available")
    def test_upgrade_notice(self):
        r=evaluate("1.0.2",release())
        self.assertIn("installed: 1.0.2",r["notice"])
        self.assertIn(REPO+"/releases/tag/v1.1.0",r["notice"])
        self.assertIn("nothing has been installed",r["notice"])
        self.assertNotIn("notice",evaluate("1.1.0",release()))
        self.assertNotIn("notice",evaluate("1.0.2",release(draft=True)))
    def test_current(self): self.assertEqual(evaluate("1.1.0",release())["state"],"current")
    def test_numeric_not_lexical(self): self.assertEqual(evaluate("1.9.0",release("v1.10.0"))["state"],"update_available")
    def test_candidate_to_stable(self): self.assertEqual(evaluate("1.1.0-rc.2",release())["state"],"update_available")
    def test_ahead_never_downgrade(self): self.assertEqual(evaluate("1.1.0-rc.2",release("v1.0.2"))["state"],"ahead_of_stable")
    def test_prerelease_ignored(self): self.assertEqual(evaluate("1.0.2",release("v1.1.0-rc.2",prerelease=True))["state"],"unavailable")
    def test_draft_ignored(self): self.assertEqual(evaluate("1.0.2",release(draft=True))["state"],"unavailable")
    def test_unverified_url(self): self.assertEqual(evaluate("1.0.2",release(html_url="https://example.org/"))["state"],"unavailable")
    def test_unknown_version(self): self.assertEqual(evaluate("unspecified",release())["state"],"unknown_installed")
    def test_bad_metadata(self): self.assertEqual(evaluate("1.0.2",{})["state"],"unavailable")
    def test_offline_not_current(self): self.assertEqual(evaluate("1.0.2")["state"],"unavailable")
    def test_public_get(self): self.assertEqual(check("1.0.2",opener=FakeOpener(release()))["state"],"update_available")
    def test_network_failure(self): self.assertEqual(check("1.0.2",opener=FakeOpener(fail=True))["state"],"unavailable")
    def test_never_installs(self): self.assertFalse(evaluate("1.0.2",release())["automatic_install"])
if __name__=="__main__": unittest.main()
