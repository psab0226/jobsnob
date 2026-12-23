from evidence_check import check

rules = [dict(id='Example', keep=[['co-designed','jointly designed'],['12 clinics']],
              avoid=['solely designed'])]
def flagged(*lines):
    group = dict(bullets=list(lines))
    for draft in [dict(roles=[dict(groups=[group])]), dict(sections=[dict(items=[group])])]:
        draft['summary'] = 'Co-designed a workflow for 12 clinics.'
        yield check(draft, rules)[0]['review']

assert not any(flagged('Jointly designed an intake process for 12 clinics.'))
assert all(flagged('Co-designed an intake process.', 'Supported 12 clinics.'))
assert all(flagged('Co-designed a tool for 112 clinics.'))
assert all(flagged('Co-designed a tool for 12 clinics.', 'Solely designed the process.'))
assert all(flagged('Managed clinics.'))
print('Evidence checks passed for both resume layouts')
