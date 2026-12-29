"""Public artifact consistency checks; no profile or live provider access."""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class OverviewParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.hrefs = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a' and 'href' in attrs:
            self.hrefs.append(attrs['href'])

class ArtifactTests(unittest.TestCase):
    def test_candidate_version_and_release_note(self):
        version = (ROOT / 'VERSION').read_text().strip()
        for name in ('JobSnob_Simple_Start.md', 'JobSnob_Project_Instructions.md',
                     'JobSnob_ChatGPT.md', 'JobSnob_Onboarding.html',
                     'guide/Browser_Dashboard.html', 'JobSnob_Overview.html'):
            self.assertIn(version, (ROOT / name).read_text(), name)
        self.assertTrue((ROOT / f'RELEASE_NOTES_{version}.md').is_file())
        self.assertTrue((ROOT / 'RELEASE_NOTES_1.2.2.md').is_file())

    def test_map_inventory_and_anchors(self):
        content = (ROOT / 'JobSnob_Overview.html').read_text()
        parser = OverviewParser()
        parser.feed(content)
        expected = {'setup', 'discovery', 'eligibility', 'jd', 'dashboard', 'form',
                    'research', 'writing', 'approvals', 'submit', 'outcomes',
                    'pass', 'resume', 'decisions', 'improvement'}
        self.assertEqual({'map-'+x for x in expected},
                         {x for x in parser.ids if x.startswith('map-') and x != 'map-heading'})
        self.assertEqual(len(parser.ids), len(set(parser.ids)))
        for href in parser.hrefs:
            if href.startswith('#'):
                self.assertIn(href[1:], parser.ids)
            elif not href.startswith('https://'):
                self.assertTrue((ROOT / href.split('#')[0]).exists(), href)
        self.assertIn('Proposed · not implemented', content)
        self.assertIn('20 ordered gates', content)

    def test_active_docs_links(self):
        names = ('README.md','User_Guide.md','JobSnob_Overview.md',
                 'JobSnob_Simple_Start.md','JobSnob_Project_Instructions.md',
                 'JobSnob_ChatGPT.md','guide/End_to_End_Workflow.md',
                 'guide/Upgrade.md','guide/Release_QA.md','Examples/Applicant_Journey.md')
        for name in names:
            p = ROOT / name
            for href in re.findall(r'\]\(([^ )]+)\)', p.read_text()):
                if href.startswith(('https://','http://','#','mailto:')):
                    continue
                target = href.split('#')[0]
                self.assertTrue((p.parent / target).exists(), (name, href))

if __name__ == '__main__':
    unittest.main()
