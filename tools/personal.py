"""Private, provisional assessments. Never read ratings from a posting."""
from decimal import Decimal, ROUND_HALF_UP
import jobs
import policy
from policy import need

FIT = ('responsibilities', 'expertise', 'outcomes', 'ownership', 'qualifications')
GOALS = ('preferred work', 'scope', 'learning', 'industry and growth', 'lifestyle')
OTHER = ('feasibility', 'pay', 'urgency')
FACTORS = FIT + GOALS + OTHER


def prepare(records, profile, cfg):
    inventory = jobs.P / 'Career/Inventory.md'
    need(inventory.is_file() and not inventory.is_symlink(), 'Provide a confirmed inventory')
    criteria = profile.get('criteria')
    need(isinstance(criteria, dict) and set(criteria) == set(GOALS)
         and all(isinstance(v, str) and v.strip() for v in criteria.values()),
         'Define the five personal criteria in your private profile')
    return dict(context=policy.digest([profile, policy.scope(cfg), jobs.sha(inventory.read_bytes())]),
                criteria=criteria, rows=[
                    dict(row=i, source=policy.digest(raw), eligibility='pending', reason='',
                         evidence_ids=[], ratings=dict.fromkeys(FACTORS), support=dict.fromkeys(FACTORS))
                    for i, raw in enumerate(records, 1)])


def validate(sheet, expected):
    need(isinstance(sheet, dict) and sheet.get('context') == expected['context']
         and sheet.get('criteria') == expected['criteria'], 'Profile or inventory changed. Prepare again.')
    rows = sheet.get('rows')
    need(isinstance(rows, list) and len(rows)==len(expected['rows']), 'Check assessment count')
    for row, original in zip(rows, expected['rows']):
        need(isinstance(row, dict) and row.get('row') == original['row']
             and row.get('source') == original['source'], 'Posting or order changed. Prepare again.')
    return rows


def display(value):
    return str(Decimal(str(value)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def assess(row, profile, cfg):
    status = row.get('eligibility')
    reason = row.get('reason')
    if status == 'pending':
        return 'Check details', 'Awaiting personal assessment', {}
    need(status in ('eligible', 'unclear', 'unmet') and isinstance(reason, str) and reason.strip(),
         f"Check eligibility and explanation at row {row['row']}")
    if status != 'eligible':
        return ('Outside limits' if status == 'unmet' else 'Check details'), reason, {}
    ids = row.get('evidence_ids')
    need(isinstance(ids, list) and ids and all(i in profile['evidence'].values() for i in ids),
         'Reference confirmed inventory IDs from the private profile')
    ratings, support = row.get('ratings'), row.get('support')
    need(all(isinstance(x, dict) and set(x)==set(FACTORS) for x in (ratings, support)),
         'Use the supplied assessment fields')
    values, unknown = [], []
    for key in FACTORS:
        value = ratings[key]
        if key in OTHER and value is None:
            unknown.append(key)
            value = 5
        elif value is None or not isinstance(support[key], str) or not support[key].strip():
            return 'Check details', 'Missing rating or evidence for '+key, {}
        values.append(value)
    scores = policy.mark(values, policy.weights(cfg))
    explanation = (f"Fit {display(scores['fit'])}/10 · Career {display(scores['career'])}/10 · "
                   + reason + ' · Evidence '+', '.join(ids))
    if unknown:
        explanation += ' · Unknown (neutral 5) '+', '.join(unknown)
    return 'Consider later', explanation, dict(points=scores['priority'], scores=scores,
        confidence='limited' if unknown else 'provisional', evidence=ids,
        ratings=ratings, support=support)
