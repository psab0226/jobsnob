import Resume_Layout as r
from pathlib import Path
from tempfile import TemporaryDirectory
import json
r.test()
with TemporaryDirectory() as root:
 d=dict(name='Sample Candidate',contact='City | sample@example.org | 000 | LinkedIn',linkedin='https://www.linkedin.com/in/example/',summary='Product manager.',skills=['Tools: SQL'],education=[['College','MS','2020']],pdf_title='Layout fixture',roles=[dict(company='Firm',title='Manager',location='City',date='2021',groups=[dict(heading='',bullets=['Delivered the example pilot.']*36)])])
 src=Path(root)/'fixture.json';out=Path(root)/'sample.pdf'
 src.write_text(json.dumps(d))
 a=r.measure(d)
 for op in ['--generate','--verify']: r.handoff(op,src,out,a['draft_sha256'],a['suggested_size'])
 print('PASS: sample rendered and reopened. Author, page, font, text, links and layout checked.')
