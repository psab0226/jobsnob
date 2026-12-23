"""Select verified optional bullets for a one-page draft. Never generate or approve a PDF."""
import argparse
from copy import deepcopy
import json
from pathlib import Path

import Resume_Layout as layout
from evidence_check import bullets, check, normalized


def fit(draft, options, checks, inventory_ids, preferred=None, reserve=None, needs=None):
    # The writer verifies the larger pool against the inventory before measurement.
    result = choose(draft, options, checks, inventory_ids, preferred)
    result['retrieved'] = []
    if (result['status'] != 'revise' or not reserve or
            result['initial']['attempts'][0]['status'] != 'sparse'):
        return result
    if not isinstance(needs, list) or not needs or not all(isinstance(n,str) and n.strip() for n in needs):
        raise ValueError('Rank the posting needs before retrieving evidence')
    pool = [r for r in reserve if r['need'] in needs]
    pool.sort(key=lambda r: needs.index(r['need']))
    # Keep the search bounded. Prioritize the most relevant unused evidence.
    extra = pool[:8-len(options)]
    if extra:
        result = choose(draft, options + extra, checks, inventory_ids, preferred)
        result['retrieved'] = [r['id'] for r in extra]
    return result


def choose(draft, options, checks, inventory_ids, preferred=None):
    """Protect core bullets. Options are in descending order of relevance to the job."""
    if not isinstance(options, list) or len(options) > 8:
        raise ValueError('Use up to eight ranked additions')
    if not checks or any(rule['id'] not in inventory_ids for rule in checks):
        raise ValueError('Supply evidence checks with confirmed source IDs')
    if preferred is None:
        preferred = []
    if not isinstance(preferred, list) or len(preferred) > 3 or any(rule['id'] not in inventory_ids for rule in preferred):
        raise ValueError('Unknown preferred evidence')
    if any(rule.get('avoid') for rule in preferred):
        raise ValueError('Put forbidden wording in mandatory checks')
    seen = {normalized(b) for b in bullets(draft)}
    used = set()
    for item in options:
        role, group = item['role'], item['group']
        if (type(role) is not int or type(group) is not int or
                not 0 <= role < len(draft['roles']) or
                not 0 <= group < len(draft['roles'][role]['groups'])):
            raise ValueError('Invalid evidence position')
        text = normalized(item['text'])
        if item['id'] not in inventory_ids or item['id'] in used or text in seen:
            raise ValueError('Unknown or duplicate evidence')
        normalized(item['need'])
        seen.add(text)
        used.add(item['id'])
    initial = layout.measure(draft)
    best = None
    # Prefer complete evidence at comfortable sizes. Never shrink below 10
    # for optional coverage if a comfortable version already works.
    for mask in range(1 << len(options)):
        picks = [i for i in range(len(options)) if mask & (1 << i)]
        trial = deepcopy(draft)
        for i in picks:
            item = options[i]
            groups = trial['roles'][item['role']]['groups']
            groups[item['group']]['bullets'].append(item['text'])
        if any(f['review'] for f in check(trial, checks)):
            continue
        measure = layout.measure(trial) if picks else initial
        size = measure['suggested_size']
        if size is None:
            continue
        links = check(trial, preferred) if preferred else []
        missing = sum(f['review'] for f in links)
        ends = next(a['one_word_ends'] for a in measure['attempts'] if a['size']==size)
        rank = (-min(size, 10), missing, -size, len(ends), len(picks), picks)
        if best is None or rank < best[0]:
            best = rank, trial, measure, [options[i]['id'] for i in picks]
        if not picks and not missing and size == layout.SIZES[0]:
            break
    if not best:
        return dict(status='revise', initial=initial, findings=check(draft, checks))
    _, selected, measure, added = best
    ends = next(a['one_word_ends'] for a in measure['attempts'] if a['size']==measure['suggested_size'])
    return dict(status='review', draft=selected, added=added, measurement=measure,
                one_word_ends=ends,
                initial=initial, findings=check(selected, checks),
                preferred_findings=check(selected, preferred) if preferred else [])


if __name__ == '__main__':
    from jobsnob_home import cli_paths, private_dir
    cli_paths()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packet', type=Path)
    path = parser.parse_args().packet.resolve()
    home = private_dir()
    if not path.is_relative_to(home):
        parser.error('Keep the packet in your private folder')
    packet = json.loads(path.read_text(encoding='utf8'))
    profile = json.loads((home/'Career/Shortlist.json').read_text(encoding='utf8'))
    result = fit(packet['draft'], packet['options'], packet['checks'], set(profile['evidence'].values()),
                 preferred=packet.get('preferred'))
    dest = path.with_suffix('.fit.json')
    with dest.open('x', encoding='utf8') as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
    print(result['status'], dest)
    raise SystemExit(2 if result['status'] == 'revise' else 0)
