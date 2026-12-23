"""Flag lost evidence and unsupported wording in a tailored resume. Read only."""
import json
import re
import sys
import unicodedata
from pathlib import Path


def normalized(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Expected nonempty wording')
    return ' '.join(unicodedata.normalize('NFKC', value).casefold().split())


def includes(text, phrase):
    return bool(re.search(r'(?<!\w)' + re.escape(normalized(phrase)) + r'(?!\w)', text))


def bullets(draft):
    # Keep claims together. Summary or skill mentions cannot rescue a lost bullet.
    for role in draft.get('roles', []):
        for group in role['groups']:
            yield from group['bullets']
    for section in draft.get('sections', []):
        for item in section['items']:
            yield from item.get('bullets', [])


def check(draft, rules):
    lines = [normalized(line) for line in bullets(draft)]
    if not lines or not isinstance(rules, list) or not rules:
        raise ValueError('Supply resume bullets and at least one evidence check')
    findings = []
    for rule in rules:
        ref = rule['id']
        normalized(ref)
        groups = rule['keep']
        avoid = rule.get('avoid', [])
        if not isinstance(groups, list) or not groups or not isinstance(avoid, list):
            raise ValueError('Supply keep groups and optional avoid phrases')
        for group in groups:
            if not isinstance(group, list) or not group:
                raise ValueError('Each detail needs one or more approved wordings')
            for phrase in group:
                normalized(phrase)
        scope = range(1, len(lines)+1)
        if 'role' in rule:
            index = rule['role']
            if type(index) is not int or not 0 <= index < len(draft.get('roles', [])):
                raise ValueError('Invalid evidence role')
            counts = [sum(len(g['bullets']) for g in r['groups']) for r in draft['roles']]
            first = 1 + sum(counts[:index])
            scope = range(first, first + counts[index])
        matches = [n for n, line in enumerate(lines, 1) if n in scope
                   if all(any(includes(line, phrase) for phrase in g) for g in groups)]
        forbidden = [phrase for phrase in avoid if any(includes(line, phrase) for line in lines)]
        findings.append(dict(id=ref, bullets=matches, flagged=forbidden,
                             review=not matches or bool(forbidden)))
    return findings


if __name__ == '__main__':
    from jobsnob_home import cli_paths
    cli_paths()
    try:
        if len(sys.argv) != 3:
            raise ValueError('Usage: evidence_check.py DRAFT.json CHECKS.json')
        result = check(*(json.loads(Path(p).read_text(encoding='utf8')) for p in sys.argv[1:]))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(2 if any(r['review'] for r in result) else 0)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        sys.exit(str(error))
