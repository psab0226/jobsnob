"""Synthetic layout and evidence regressions. No profile access."""
from copy import deepcopy
from fit_evidence import fit


def fixture(count):
    group = dict(heading='', bullets=[f'Delivered the example pilot {i}.' for i in range(count)])
    role = dict(company='Firm', title='Manager', location='City', date='2021', groups=[group])
    return dict(name='Sample Candidate', contact='City | sample@example.org | 000 | LinkedIn',
                linkedin='https://www.linkedin.com/in/example/', summary='Product manager.',
                skills=['Tools: SQL'], education=[['College', 'MS', '2020']],
                pdf_title='Layout fixture', roles=[role])


options = [dict(id='B', need='Planning', role=0, group=0, text='Planned launch dates.'),
           dict(id='C', need='Training', role=0, group=0, text='Trained clinic staff.')]
ids = {'A', 'B', 'C'}
checks = [dict(id='A', keep=[['example pilot 0']])]
training = [dict(id='C', keep=[['Trained', 'Coached'], ['clinic staff']])]
core = fixture(34)
original = deepcopy(core)
assert fit(core, options, checks, ids)['added'] == ['B']
assert fit(core, options, training, ids)['added'] == ['C']
assert fit(fixture(33), options, training, ids)['added'] == ['B', 'C']
assert fit(fixture(36), options, checks, ids)['added'] == []
assert fit(fixture(36), options, training, ids)['added'] == ['C']
assert fit(core, options, [dict(checks[0], avoid=['Planned'])], ids)['added'] == ['C']
for count in (10, 80):
    assert fit(fixture(count), options, checks, ids)['status'] == 'revise'
for bad in [dict(options[0], id='D'), dict(options[0], group=-1),
            dict(options[0], text='Delivered the example pilot 0.')]:
    try:
        fit(core, [bad], checks, ids)
    except ValueError:
        continue
    raise AssertionError('Accepted invalid evidence')
assert core == original
print('PASS sparse, overflow, protected evidence, ranking and unchanged source')

# A useful missing connection takes precedence over an unrelated first option.
choice = fit(fixture(36), options, checks, ids, preferred=training)
assert choice['added'] == ['C'] and not choice['preferred_findings'][0]['review']
unknown = [dict(id='A', keep=[['pending outcome']])]
choice = fit(fixture(36), options, checks, ids, preferred=unknown)
assert not choice['added'] and choice['preferred_findings'][0]['review']
for invalid in [training * 4, [dict(training[0], id='unknown')], [dict(training[0], avoid=['pilot'])]]:
    try:
        fit(core, options, checks, ids, preferred=invalid)
    except ValueError:
        continue
    raise AssertionError('Invalid optional wording rule')
print('PASS preferred connections, unresolved gaps and mandatory exclusions')

retry = fit(fixture(33), options[:1], checks, ids, reserve=options[1:], needs=['Training'])
assert retry['retrieved']==['C'] and retry['added']==['B','C']
assert fit(fixture(33), options[:1], checks, ids, reserve=options[1:], needs=['Other'])['status']=='revise'
from evidence_check import check
from Resume_Layout import line_report
trial = fixture(3)
trial['roles'].extend(fixture(1)['roles'])
assert check(trial,[dict(id='A',role=1,keep=[['pilot 2']])])[0]['review']
for n in range(10,60):
    trial['roles'][0]['groups'][0]['bullets'][0]='work '*n
    if 'role 1 bullet 1' in line_report(trial,10.5)['one_word_ends']:
        break
else:
    raise AssertionError('Missed one-word line')
print('PASS reserve retrieval, role scope and line warnings')
