"""Build a private, inspectable handoff. No network or model calls."""
import argparse
import json
import os
from pathlib import Path
from datetime import date
from jobsnob_home import ROOT, private_dir, cli_paths
from stories import snapshot, require, text, digest


def local(home, path):
    path = Path(path)
    require(path.resolve().is_relative_to(home) and
            not any(p.is_symlink() for p in (path, *path.parents)), 'Unsafe private path')
    return path


def answers(home, update=None):
    folder = local(home, home/'Career'/'Answers')
    files = sorted(folder.glob('*.json'))
    current = {}
    for i, path in enumerate(files, 1):
        require(path.name == f'{i:08d}.json', 'Missing answer revision')
        row = json.loads(local(home, path).read_text(encoding='utf8'))
        current[row['topic'], row['scope']] = row
    if update is not None:
        require(update['parent'] == len(files), 'Refresh answer history')
        require(all(text(update[k]) for k in ('topic','scope','answer','source')), 'Incomplete answer')
        require(update['state'] in ('confirmed','skip','retired'), 'Check answer state')
        date.fromisoformat(update['as_of'])
        if update.get('until'):
            require(date.fromisoformat(update['until']) >= date.fromisoformat(update['as_of']),
                    'Expiry precedes answer')
        folder.mkdir(mode=0o700, exist_ok=True)
        with (folder/f'{len(files)+1:08d}.json').open('x',encoding='utf8') as out:
            json.dump(update, out, ensure_ascii=False)
        return answers(home)
    active = []
    for row in current.values():
        if row['state']=='retired':
            continue
        if row.get('until') and date.fromisoformat(row['until']) < date.today():
            row['state']='recheck'
        active.append(row)
    return dict(revision=len(files), entries=active)


def build(home, posting, sources):
    career = home/'Career'
    stories = snapshot(home)
    names = ['Inventory.md'] + [n for n in ('Profile.md','Judgment.md','Shortlist.json')
                                 if (career/n).exists()]
    files = {}
    for name in names + list(sources):
        path = local(career, career/name)
        require(path.suffix in ('.md','.txt','.json'), 'Use text sources')
        files[name] = path.read_text(encoding='utf8')
    require(stories['inventory_sha256']==digest(files['Inventory.md']), 'Inventory changed')
    require(text(posting) and sources, 'Supply posting and current résumé source')
    rules = {n:(ROOT/'guide'/f'{n}.md').read_text(encoding='utf8')
             for n in ('Handoff','Editorial','Evidence','Screening')}
    data = dict(posting=posting, sources=files, answers=answers(home), stories=stories)
    packet = dict(version=1, rules=rules, applicant_data=data)
    packet['sha256'] = digest(json.dumps(packet,sort_keys=True,ensure_ascii=False))
    return packet


if __name__=='__main__':
    os.umask(0o077)
    cli_paths()
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--remember',type=Path)
    action.add_argument('--posting',type=Path)
    action.add_argument('--answers',action='store_true')
    parser.add_argument('--source',action='append',default=[])
    args = parser.parse_args()
    home = private_dir()
    if args.posting:
        raw = local(home,args.posting).read_text(encoding='utf8')
        packet = build(home,raw,args.source)
        folder = local(home,home/'Packets')
        folder.mkdir(mode=0o700,exist_ok=True)
        target = folder/('context-'+packet['sha256']+'.json')
        with target.open('x',encoding='utf8') as f:
            json.dump(packet,f,ensure_ascii=False,indent=2)
        print(target)
    else:
        update = json.loads(local(home,args.remember).read_text(encoding='utf8')) if args.remember else None
        print(json.dumps(answers(home,update),ensure_ascii=False))
