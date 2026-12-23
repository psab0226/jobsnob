"""Two private data roots, one codebase. No interaction with the real account."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from jobsnob_home import ROOT, checked


def run(home, *args, ok=True, override=None):
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
    env.pop('JOBSNOB_HOME', None)
    if override:
        env['JOBSNOB_HOME'] = str(override)
    p = subprocess.run([sys.executable, '-B', *args], env=env, cwd=ROOT,
                       capture_output=True, text=True)
    assert (p.returncode == 0) == ok, (args,p.stderr)
    return p.stdout


with TemporaryDirectory() as tmp:
    a,b = [Path(tmp)/s for s in ('a','b')]
    for path in (a,b):
        path.mkdir(mode=0o700)
    custom = a/'documents'
    custom.mkdir(mode=0o700)
    run(a,'tools/jobsnob_home.py','--link',str(custom))
    for home in (a,b):
        run(home,'tools/jobs.py','init')
    p = custom/'Private'
    q = b/'.local/share/jobsnob/Private'
    assert (p/'Jobs.sqlite').is_file() and (q/'Jobs.sqlite').is_file()
    (p/'Career/Judgment.md').write_text('synthetic A only')
    assert 'Judgment file found' in run(a,'tools/jobsnob_home.py')
    assert 'No judgment file' in run(b,'tools/jobsnob_home.py')
    assert str(q) in run(a,'tools/jobsnob_home.py',override=q.parent)
    run(a,'tools/jobsnob_home.py',override=ROOT/'bad',ok=False)
    run(a,'tools/jobsnob_home.py',override='relative',ok=False)
    (p/'Packets/one.json').write_text(json.dumps([dict(title='Example',company='A',
        description='Example only',full=True)]))
    run(a,'tools/manage.py','intake','manual','Private/Packets/one.json','--stage','0')
    assert 'Example' in run(a,'tools/jobs.py','read','select title from jobs')
    assert json.loads(run(b,'tools/jobs.py','read','select title from jobs')) == []
    run(b,'tools/manage.py','intake','manual','Private/Packets/one.json',ok=False)
print('PASS separate account settings, documents, trackers and external paths')
