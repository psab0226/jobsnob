"""Local host adapters. No accounts, model calls or tracker writes."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
def outputs(host):
    from importlib import import_module
    if host not in ('claude','codex'): raise ValueError('Unknown host')
    adapter=import_module('platforms.'+host)
    for file in sorted((root/'guide/Definitions/agents').glob('*.md')):
        _,meta,body=file.read_text(encoding='utf-8').split('---\n',2)
        name,desc=meta.strip().splitlines()
        yield adapter.agent(name.removeprefix('name: '),desc.removeprefix('description: '),body)
    for name in ('resume-pdf','setup','shortlist','tailor','track','insights'):
        yield adapter.skills+'/'+name+'/SKILL.md',(root/'guide/Definitions/skills'/name/'SKILL.md').read_bytes()
def report():
    return {h:{file:(root/file).is_file() and (root/file).read_bytes()==expected for file,expected in outputs(h)} for h in ('claude','codex')}
def install(host):
    todo=[]
    for h in (('claude','codex') if host=='both' else (host,)):
        for rel,data in outputs(h):
            path=root/rel
            if any(p.is_symlink() for p in [path,*path.parents] if p.is_relative_to(root)) or not path.resolve().is_relative_to(root):
                raise SystemExit('Unsafe path '+rel)
            if path.exists():
                if path.read_bytes()!=data: raise SystemExit('Review changed local definition before setup: '+rel)
            else:todo.append((path,data))
    for path,data in todo:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f:f.write(data)
