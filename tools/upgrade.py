"""Import an older public release into a separate empty folder. Never modify the original."""
from pathlib import Path
import os,json,sys,shutil,sqlite3,uuid,hashlib
import jobs as j,policy as p
def fingerprint(folder):
    return {str(f.relative_to(folder)):hashlib.sha256(f.read_bytes()).hexdigest() for f in folder.rglob('*') if f.is_file() and f.name not in ('Jobs.sqlite','Dashboard.html','Jobs.sqlite-shm','Jobs.sqlite-wal')}
def migrate(d):
    v=d.execute('pragma user_version').fetchone()[0]
    if v==2:return
    p.need(v==1,'Unrecognized version. Keep the earlier installation.')
    schema=(j.T/'schema.sql').read_text()
    sql=[]
    for line in schema.splitlines():
        if line.startswith(('CREATE TABLE scores(','CREATE VIEW pipeline ','CREATE VIEW next_jobs ','CREATE VIEW search ','CREATE INDEX scores_for_job ','CREATE TRIGGER no_UPDATE_scores ','CREATE TRIGGER no_DELETE_scores ','CREATE TRIGGER valid_inputs ')):
            sql.append(schema[schema.index(line):].split('--> statement-breakpoint')[0].strip())
    p.need(len(sql)==8,'Unexpected migration definition')
    old=d.execute('select count(*) from scores').fetchone()[0]
    d.execute('pragma foreign_keys=off')
    d.execute('begin immediate')
    try:
        d.execute('create temp table prior as select id,job_id,as_of,base,inputs,rationale,model,fit,career,priority from scores')
        for v in ('search','next_jobs','pipeline'):d.execute('drop view '+v)
        d.execute('drop table scores')
        for command in sql:d.execute(command)
        cols='id,job_id,as_of,base,inputs,rationale,model'
        d.execute(f'insert into scores ({cols}) select {cols} from prior')
        p.need(d.execute('select count(*) from scores').fetchone()[0]==old and not d.execute(f'select * from prior except select {cols},fit,career,priority from scores').fetchone(),'Score migration mismatch')
        d.execute("update jobs set state='Pending',notes=notes||' · Upgrade check pending. Confirm settings and independent review.' where state='Active'")
        d.execute('pragma user_version=2')
        d.execute('update live_state set source_version=2')
        j.check(d);d.commit()
    except Exception:d.rollback();raise
    finally:d.execute('pragma foreign_keys=on')
def upgrade(old):
    src=Path(old).resolve()/'Private'
    p.need(not j.P.exists() and not src.is_symlink() and (src/'Jobs.sqlite').is_file() and not j.P.resolve().is_relative_to(src),'Use a new uninitialized release and an existing public tracker')
    p.need(not any(f.is_symlink() or (not f.is_file() and not f.is_dir()) for f in src.rglob('*')),'Inspect private links and special files first')
    p.need(not any((src/('Jobs.sqlite'+s)).exists() for s in ('-wal','-shm','-journal')),'Close the source application and resolve open transactions first')
    oldhash=hashlib.sha256((src/'Jobs.sqlite').read_bytes()).digest();files=fingerprint(src)
    j.P.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    tmp=j.P.parent/('.import-'+uuid.uuid4().hex)
    original=j.P,j.DB
    try:
        shutil.copytree(src,tmp)
        p.need(fingerprint(tmp)==files and hashlib.sha256((tmp/'Jobs.sqlite').read_bytes()).digest()==oldhash,'Incomplete copy')
        j.P=tmp;j.DB=tmp/'Jobs.sqlite'
        d=j.open_db()
        try:
            j.check(d)
            if d.execute('pragma user_version').fetchone()[0]==1:
                # A checkpoint at the same revision still has the previous schema.
                previous=tmp/'Backups'/('r%08d.sqlite'%j.rev(d))
                if previous.exists():
                    archive=previous.with_name('schema1-'+previous.name)
                    p.need(not archive.exists(),'Review prior upgrade backup')
                    previous.rename(archive)
            migrate(d);j.validate(d)
            j.commit(d,dict(rev=j.rev(d),request_id=str(uuid.uuid4()),reason='Upgrade private copy and verify history',ops=[dict(op='reconcile_notices')]))
            j.dash(d)
        finally:d.close()
        p.need(hashlib.sha256((src/'Jobs.sqlite').read_bytes()).digest()==oldhash and fingerprint(src)==files,'Original changed during upgrade')
        p.need(not original[0].exists(),'New folder no longer empty')
        tmp.rename(original[0])
    finally:
        j.P,j.DB=original
        if tmp.exists():shutil.rmtree(tmp)
if __name__=='__main__':
    from jobsnob_home import cli_paths
    cli_paths()
    p.need(len(sys.argv)==3 and sys.argv[2]=='--confirmed','Supply prior project folder and --confirmed')
    upgrade(sys.argv[1]);print('Verified copy created. Keep the previous release for rollback. Run setup.py and confirm pending assessments.')
