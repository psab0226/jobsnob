"""Repeatable local bootstrap. No account calls or network access."""
import os,sys,sqlite3,subprocess,shutil
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
os.umask(0o077)
def run(*a):subprocess.run([sys.executable,'-B',*a],check=True)
if sys.version_info<(3,10) or sqlite3.sqlite_version_info<(3,38,0) or not __debug__:
    sys.exit('Use Python 3.10+ and SQLite 3.38+ without optimization.')
from tools.jobsnob_home import private_dir
private=private_dir()
if private.exists() and any(private.iterdir()) and not (private/'Jobs.sqlite').is_file():
    sys.exit('Existing personal files without a tracker. Reconcile your history before setup. No files changed.')
if private.is_symlink() or any(x.is_symlink() for x in private.rglob('*')):sys.exit('Choose a dedicated local folder.')
import argparse,platforms
parser=argparse.ArgumentParser()
parser.add_argument('--host',choices=['both','claude','codex'],default='both')
platforms.install(parser.parse_args().host)
run('tools/test_install.py')
run('tools/test_notices.py')
run('tools/test_portable.py')
run('tools/test_shortlist.py')
run('tools/test_evidence.py')
run('tools/test_profiles.py')
run('tools/test_stories.py')
run('tools/test_context.py')
run('tools/test_linkedin_sync.py')
run('tools/jobs.py','init')
(private/'Packets/Leads').mkdir(exist_ok=True)
for n,body in [('Profile','Role preferences, goals, location, constraints and prior applications'),('Inventory','Confirmed evidence, source, dates, personal contribution, result and limits'),('Resume_Evolution_Log','Approved original files, versions, digests and separate change histories')]:
    path=private/'Career'/(n+'.md')
    if not path.exists():path.write_text('# '+n.replace('_',' ')+'\n\n'+body+'\n\nAwaiting applicant confirmation.\n',encoding='utf-8')
print('Dashboard:', private/'Dashboard.html', 'Check agent availability in your current session.')
import importlib.util
missing=[n for n in ('reportlab','fitz','numpy') if not importlib.util.find_spec(n)]
if missing:sys.exit('PDF setup pending. Install requirements.txt in the project environment and rerun with that Python.')
run('tools/test_pdf.py')
run('tools/test_fit_evidence.py')
run('tools/test_flexible.py')
run('tools/manage.py','health')
print('Local checks complete. Verify the profile, agents, connections and schedules separately.')
