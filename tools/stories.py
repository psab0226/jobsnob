"""Private, versioned links from inventory facts to stories and approved wording."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

from jobsnob_home import cli_paths, private_dir


def digest(text):
    return hashlib.sha256(text.encode("utf8")).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def references(values, keys):
    return (isinstance(values, list) and all(text(v) and v in keys for v in values)
            and len(values) == len(set(values)))


def compile_stories(packet, inventory):
    """Validate links and return distinct evidence and style fields for the writer."""
    facts, stories, examples = (packet[k] for k in ('facts', 'stories', 'examples'))
    require(all(isinstance(x, dict) for x in (facts, stories, examples)), 'Use keyed objects')
    require(packet['inventory_sha256'] == digest(inventory), 'Inventory changed. Reconcile sources.')
    lines = inventory.splitlines()
    for key, fact in facts.items():
        require(text(key) and text(fact['project']) and text(fact['quote']), 'Incomplete fact')
        require(fact['status'] in ('confirmed', 'pending', 'excluded'), 'Unknown fact status')
        pattern = r'(?<![\w-])' + re.escape(key) + r'(?![\w-])'
        require(any(re.search(pattern, line) and fact['quote'] in line for line in lines),
                'Check fact ID and exact excerpt in inventory')
    output = {}
    for key, story in stories.items():
        require(text(key) and text(story['project']) and text(story['need']), 'Incomplete story')
        parts = {k: story[k] for k in ('problem', 'action', 'result')}
        require(all(references(v, facts) for v in parts.values()) and parts['action'],
                'Link known facts with at least one action')
        ids = set(sum(parts.values(), []))
        require(all(facts[i]['status'] == 'confirmed' and facts[i]['project'] == story['project']
                    for i in ids), 'Unconfirmed evidence or mixed projects')
        require(text(story['limit']), 'Record scope limits')
        output[key] = dict(project=story['project'], need=story['need'], limit=story['limit'],
                           evidence={part: {i: facts[i]['quote'] for i in refs}
                                     for part, refs in parts.items()}, style=[])
    for key, example in examples.items():
        ref = example['story']
        require(text(key) and ref in output and text(example['family']) and text(example['wording']),
                'Check example story, family and wording')
        require(example['status'] in ('draft', 'approved', 'retired'), 'Unknown example status')
        if example['status'] == 'approved':
            require(text(example.get('approval')), 'Supply approval reference')
            output[ref]['style'].append(dict(id=key, family=example['family'], wording=example['wording']))
    return output


def snapshot(home, proposal=None, *, status=False):
    career = home/'Career'
    inventory = career/'Inventory.md'
    folder = career/'Stories'
    require(not any(p.is_symlink() for p in (career, inventory, folder)), 'Unsafe profile path')
    source = inventory.read_text(encoding='utf8')
    versions = sorted(folder.glob('*.json'))
    require(all(not p.is_symlink() and p.name == f'{i:08d}.json'
                for i, p in enumerate(versions, 1)), 'Check story history')
    revision = len(versions)
    if status:
        return dict(revision=revision, inventory_sha256=digest(source))
    if proposal is None and not revision:
        return dict(revision=0, inventory_sha256=digest(source), stories={})
    packet = proposal if proposal is not None else json.loads(versions[-1].read_text(encoding='utf8'))
    require(packet['parent'] == revision - int(proposal is None), 'Stale story revision')
    compiled = compile_stories(packet, source)
    if proposal is not None:
        folder.mkdir(mode=0o700, exist_ok=True)
        # Publish a complete immutable version, never replace another writer's file.
        with tempfile.NamedTemporaryFile(dir=folder, mode='w', encoding='utf8', delete=False) as f:
            temp = Path(f.name)
            json.dump(packet, f, ensure_ascii=False, indent=2)
        try:
            require(inventory.read_text(encoding='utf8') == source, 'Inventory changed during save')
            os.link(temp, folder/f'{revision+1:08d}.json')
        finally:
            temp.unlink(missing_ok=True)
        revision += 1
    return dict(revision=revision, inventory_sha256=digest(source), stories=compiled)


if __name__ == '__main__':
    os.umask(0o077)
    cli_paths()
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--status', action='store_true', help='Read revision and digest without loading stale stories')
    action.add_argument('--save', type=Path, help='Full reconciled packet in Private/Packets')
    args = parser.parse_args()
    try:
        home = private_dir()
        packet = None
        if args.save:
            require(args.save.resolve().is_relative_to(home/'Packets'), 'Use a private packet')
            packet = json.loads(args.save.read_text(encoding='utf8'))
            require(isinstance(packet, dict), 'Invalid packet')
        print(json.dumps(snapshot(home, packet, status=args.status), ensure_ascii=False, indent=2))
    except (KeyError, ValueError, TypeError, OSError) as error:
        parser.error(str(error))
