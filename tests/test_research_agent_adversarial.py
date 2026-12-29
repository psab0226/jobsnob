"""Independent adversarial tests of mandatory research handoffs, using fictional evidence only."""
import copy
import json
import os
import sqlite3
import tempfile
from unittest.mock import patch
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import application_gates as g

JOB, RUN = 'research-fixture-opening', 'research-fixture-run'
POSTING, POLICY = 'https://example.org/posting', 'https://example.org/policy'
COMPANY, PAY = 'https://example.org/company', 'https://example.org/market'
AREAS = ('founders', 'product_philosophy', 'customer_impact', 'working_culture', 'future_direction')
PAY_AREAS = ('market_range', 'likely_offer', 'suggested_answer', 'negotiation_target', 'walkaway_floor')


def evidence_fixture(*, salary=True, motivation=True, job=JOB, run=RUN):
    jd, base = g.digest('fictional full posting'), g.digest('fictional approved base')
    common = dict(agent='research-eligibility', job=job, run=run, jd_sha256=jd, base_sha256=base)
    form = dict(destination=POSTING, fields=['name'] + (['salary'] if salary else []) + (['interest'] if motivation else []),
                motivation_required=motivation, salary_required=salary, resume_required=True,
                motivation_field='interest' if motivation else '', salary_field='salary' if salary else '')
    clarification = dict(questions=['name'], answers=['Fictional Person'], unresolved=[], user_ref='confirmed answer 1')
    findings = {key: dict(status='supported', text='Fictional evidence for ' + key, sources=[COMPANY], as_of='2025-01-15') for key in AREAS}
    pay = {key: dict(status='supported', text='Fictional USD annual gross base estimate: ' + key, sources=[PAY], as_of='2025-01-15') for key in PAY_AREAS} if salary else {}
    research = dict(**common, dispatch_ref='company-call-2', form_sha256=g.digest(form), clarifications_sha256=g.digest(clarification),
                    sources=[COMPANY, PAY] if salary else [COMPANY], findings=findings, pay=pay)
    return {
        'screening': dict(jd_sha256=jd, base_sha256=base, source=POSTING, duplicate_check='clear', hold_check='clear', preference_rules=[]),
        'eligibility_review': dict(**common, dispatch_ref='eligibility-call-1', eligibility_ref='1', verdict='eligible',
                                   mandatory=[dict(requirement='Verified fictional qualification', status='verified', evidence=[POSTING, 'inventory:fixture-1'])],
                                   work_authorization=dict(status='verified', finding='Confirmed fictional work authorization', evidence=[POLICY, 'owner:fixture-confirmation']),
                                   sources=[POSTING, POLICY], unresolved=[]),
        'jd_review': dict(reviewer='jd-reviewer', dispatch_ref='jd-review-call-3', jd_sha256=jd, base_sha256=base, verdict='PASS', findings='Fictional independent review',rules_sha256=g.feedback.packet_sha([]),rule_findings=[]),
        'selection': dict(user_ref='fictional selection'),
        'form': form,
        'clarifications': clarification,
        'company_research': research,
        'research_presented': dict(research_sha256=g.digest(research), sources=copy.deepcopy(research['sources']), findings=copy.deepcopy(findings), connections=['Fictional relevance'], presentation_ref='presentation-1'),
        'motivation': dict(user_ref='motivation approved', answer='Fictional confirmed motive' if motivation else 'not_applicable'),
        'compensation': dict(research_sha256=g.digest(research), sources=[PAY] if salary else [], pay=copy.deepcopy(pay), presentation_ref='pay presentation 1', user_ref='confirmed external answer', answer='Fictional compensation' if salary else 'not_applicable'),
        'draft': dict(writer='job-writer', dispatch_ref='writer-call-4', draft_sha256=g.digest('fictional draft'), size_pt=10),
        'review': dict(reviewer='job-reviewer', dispatch_ref='reviewer-call-5', draft_sha256=g.digest('fictional draft'), size_pt=10, verdict='PASS', findings='Fictional findings'),
    }


def progress(payloads=None, *, before='content_presented', job=JOB, run=RUN):
    if payloads is None:
        payloads = evidence_fixture(job=job, run=run)
    state = g.new(job, run)
    for stage in g.STAGES:
        if stage == before:
            break
        state = g.advance(state, stage, copy.deepcopy(payloads[stage]))
    return state


class ResearchAgentAdversarial(unittest.TestCase):
    def reject(self, stage, value=None, *, payloads=None, **changes):
        if payloads is None:
            payloads = evidence_fixture()
        state = progress(payloads, before=stage)
        changed = copy.deepcopy(payloads[stage]) if value is None else value
        changed.update(changes)
        with self.assertRaises(ValueError):
            g.advance(state, stage, changed)
        self.assertNotIn(stage, g.validate(state))

    def test_independent_success_with_and_without_salary_and_motivation(self):
        for salary in (True, False):
            for motivation in (True, False):
                with self.subTest(salary=salary, motivation=motivation):
                    payloads = evidence_fixture(salary=salary, motivation=motivation)
                    state = progress(payloads)
                    self.assertIn('review', g.require(state, 'review', job=JOB, run=RUN))

    def test_missing_research_cannot_reach_review_or_motivation(self):
        payloads = evidence_fixture()
        for required, later in [('eligibility_review', 'jd_review'), ('company_research', 'research_presented'), ('research_presented', 'motivation'), ('compensation', 'draft')]:
            with self.subTest(required=required):
                state = progress(payloads, before=required)
                with self.assertRaises(ValueError):
                    g.advance(state, later, payloads[later])
                with self.assertRaises(ValueError):
                    g.require(state, later)

    def test_replay_between_openings_or_runs(self):
        old = evidence_fixture()
        for job, run in [(JOB, 'other-run'), ('other-position', RUN)]:
            new = evidence_fixture(job=job, run=run)
            for stage in ('eligibility_review', 'company_research'):
                with self.subTest(job=job, run=run, stage=stage):
                    state = progress(new, before=stage, job=job, run=run)
                    with self.assertRaises(ValueError):
                        g.advance(state, stage, old[stage])

    def test_wrong_role_cannot_pass_research_or_replace_distinct_reviewers(self):
        for stage in ('eligibility_review', 'company_research'):
            for agent in ('coordinator', 'job-writer', 'jd-reviewer', 'job-reviewer', ' Research-Eligibility '):
                with self.subTest(stage=stage, agent=agent):
                    self.reject(stage, agent=agent)
        for stage, field in [('jd_review', 'reviewer'), ('draft', 'writer'), ('review', 'reviewer')]:
            with self.subTest(stage=stage):
                self.reject(stage, **{field: ' Research-Eligibility '})

    def test_distinct_dispatch_even_when_reference_padded(self):
        fixture = evidence_fixture()
        for stage, reused_stages in [('jd_review', ('eligibility_review',)), ('company_research', ('eligibility_review', 'jd_review')),
                                      ('draft', ('eligibility_review', 'jd_review', 'company_research')),
                                      ('review', ('eligibility_review', 'jd_review', 'company_research', 'draft'))]:
            for earlier in reused_stages:
                with self.subTest(stage=stage, earlier=earlier):
                    self.reject(stage, dispatch_ref=' ' + fixture[earlier]['dispatch_ref'] + ' ')

    def test_stale_research_input_digests(self):
        for stage in ('eligibility_review', 'jd_review', 'company_research'):
            for field in ('jd_sha256', 'base_sha256'):
                with self.subTest(stage=stage, field=field):
                    self.reject(stage, **{field: g.digest('stale ' + field)})
        for field in ('form_sha256', 'clarifications_sha256'):
            with self.subTest(field=field):
                self.reject('company_research', **{field: g.digest('outdated ' + field)})
        for stage, field, value in [('form', 'destination', 'https://example.org/changed'), ('clarifications', 'answers', ['New applicant answer'])]:
            payloads = evidence_fixture()
            payloads[stage][field] = value
            with self.subTest(upstream=stage):
                self.reject('company_research', payloads=payloads)

    def test_unclear_unmet_or_absent_mandatory_eligibility(self):
        for verdict in ('unclear', 'unmet', 'pending', 'PASS'):
            with self.subTest(verdict=verdict):
                self.reject('eligibility_review', verdict=verdict)
        self.reject('eligibility_review', unresolved=['work authorization not resolved'])
        self.reject('eligibility_review', mandatory=[])
        self.reject('eligibility_review', mandatory=[dict(requirement='Qualification', status='verified', evidence=[])])
        self.reject('eligibility_review', mandatory=[dict(requirement='Qualification', status='verified', evidence=['untracked source'])])
        self.reject('eligibility_review', work_authorization=dict(status='verified', finding='Confirmed', evidence=['https://example.org/unchecked']))
        for status in ('unclear', 'unmet', 'verified', 'not_applicable'):
            with self.subTest(status=status):
                if status in ('verified', 'not_applicable'):
                    self.reject('eligibility_review', work_authorization=dict(status=status, finding=' ', evidence=['fixture source']))
                else:
                    self.reject('eligibility_review', mandatory=[dict(requirement='Qualification', status=status, evidence=['fixture source'])])
                    self.reject('eligibility_review', work_authorization=dict(status=status, finding='Unknown', evidence=[POLICY]))

    def test_source_links_must_be_public_and_well_formed(self):
        for stage in ('eligibility_review', 'company_research'):
            for sources in ([], ['source text'], ['file:///private/fixture'], ['ftp://example.org/fixture'], ['https://user:password@example.org/fixture'], ['https://'], ['http://127.0.0.1/policy'], ['http://localhost/policy'], ['https://10.1.2.3/policy'], ['https://example.local/policy'], ['https://bad host.org/policy'], [POSTING, POSTING]):
                with self.subTest(stage=stage, sources=sources):
                    self.reject(stage, sources=sources)

    def test_all_company_areas_need_supported_or_explicitly_unknown_evidence(self):
        for area in AREAS:
            for mutation in ('missing', 'unsupported', 'blank', 'wrong_source', 'empty_source', 'blank_date', 'invalid_date', 'future_date'):
                findings = copy.deepcopy(evidence_fixture()['company_research']['findings'])
                if mutation == 'missing':
                    del findings[area]
                elif mutation == 'unsupported':
                    findings[area]['status'] = 'certain'
                elif mutation == 'blank':
                    findings[area]['text'] = ''
                elif mutation == 'wrong_source':
                    findings[area]['sources'] = ['https://example.org/not-checked']
                elif mutation == 'empty_source':
                    findings[area]['sources'] = []
                elif mutation == 'blank_date':
                    findings[area]['as_of'] = ' '
                elif mutation == 'invalid_date':
                    findings[area]['as_of'] = 'yesterday'
                else:
                    findings[area]['as_of'] = '2999-01-01'
                with self.subTest(area=area, mutation=mutation):
                    self.reject('company_research', findings=findings)
        findings = {key: dict(status='unknown', text='No coverage found', sources=[], as_of='2025-01-15') for key in AREAS}
        self.reject('company_research', findings=findings)
        # Explicitly unknown culture must not require inventing a firsthand account.
        fixture = evidence_fixture()
        fixture['company_research']['findings']['working_culture'] = findings['working_culture']
        state = progress(fixture, before='research_presented')
        self.assertIn('company_research', g.require(state, 'company_research'))

    def test_conditional_compensation_research_is_exact_and_complete(self):
        pay = evidence_fixture()['company_research']['pay']
        for area in PAY_AREAS:
            changed = copy.deepcopy(pay)
            del changed[area]
            with self.subTest(area=area):
                self.reject('company_research', pay=changed)
        self.reject('company_research', pay={})
        unknown = {key: dict(status='unknown', text='No data found', sources=[], as_of='2025-01-15') for key in PAY_AREAS}
        self.reject('company_research', pay=unknown)
        # Unknown estimates are valid if the researcher records a checked market source.
        unknown['market_range']['sources'] = [PAY]
        fixture = evidence_fixture()
        fixture['company_research']['pay'] = unknown
        self.assertIn('company_research', g.require(progress(fixture, before='research_presented'), 'company_research'))
        self.reject('company_research', payloads=evidence_fixture(salary=False), pay=pay)
        self.reject('compensation', sources=[])
        self.reject('compensation', research_sha256=g.digest('another result'))
        self.reject('compensation', pay={})
        changed = copy.deepcopy(pay)
        changed['walkaway_floor']['text'] = 'Changed unconfirmed minimum'
        self.reject('compensation', pay=changed)
        self.reject('compensation', answer='not_applicable')

    def test_changed_presentation_cannot_unlock_motivation(self):
        payloads = evidence_fixture()
        self.reject('research_presented', research_sha256=g.digest('different result'))
        self.reject('research_presented', sources=[COMPANY])
        changed = copy.deepcopy(payloads['research_presented']['findings'])
        changed['founders']['text'] = 'Changed after researcher returned'
        self.reject('research_presented', findings=changed)
        self.reject('research_presented', presentation_ref=' ')
        state = progress(payloads, before='compensation')
        state['events'][g.STAGES.index('research_presented')]['evidence']['findings']['founders']['text'] = 'Tampered on resume'
        with self.assertRaises(ValueError):
            g.require(state, 'motivation')

    def test_sqlite_pending_before_score_latest_eligibility_record_binds_result(self):
        # In-memory synthetic SQLite: no applicant records or external data access.
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {'JOBSNOB_HOME': str(Path(tmp) / 'profile')}):
            import jobs as j
            with sqlite3.connect(':memory:') as db:
                db.row_factory = sqlite3.Row
                db.execute('pragma foreign_keys=on')
                db.executescript((ROOT / 'tools/schema.sql').read_text(encoding='utf-8'))
                payloads = evidence_fixture(job='1')
                jd, base = (payloads['screening'][key] for key in ('jd_sha256', 'base_sha256'))
                db.execute("insert into companies values(1,'Fictional employer')")
                db.execute("insert into jobs(id,company_id,title,notes,queue,state) values(1,1,'Fictional opening','fixture','pending','Pending')")
                db.execute("insert into job_descriptions(id,job_id,as_of,kind,body,sha256) values(1,1,'2025-01-15','full','Fictional posting',?)", (jd,))
                db.execute("insert into documents values(1,'base','fictional.md','Career/fictional.md',1,'fixture',?,5)", (base,))
                db.execute("insert into bases values('A','v1',1,1)")
                db.commit()
                def advance(stage):
                    op = dict(job_id=1, run_id=RUN, stage=stage)
                    if stage != 'start':
                        op['evidence'] = payloads[stage]
                    with db:
                        j.gate_operation(db, op)
                advance('start')
                advance('screening')
                # No prior score or independent JD review is needed for eligibility.
                self.assertIn('screening', j.gate_require(db, 1, 'screening', RUN))
                with self.assertRaises(ValueError):
                    advance('eligibility_review')
                with self.assertRaises(ValueError):
                    j.gate_require(db, 1, 'eligibility_review', RUN)
                # A current row that is not bound to this exact report must not count.
                with db:
                    db.execute("insert into eligibility values(1,1,'2025-01-15','eligible','unchecked fixture')")
                with self.assertRaises(ValueError):
                    advance('eligibility_review')
                # Append a new row instead of editing historical eligibility findings.
                payloads['eligibility_review']['eligibility_ref'] = '2'
                report = json.dumps({'research_sha256': g.digest(payloads['eligibility_review'])})
                with db:
                    db.execute("insert into eligibility values(2,1,'2025-01-15','eligible',?)", (report,))
                advance('eligibility_review')
                self.assertIn('eligibility_review', j.gate_require(db, 1, 'eligibility_review', RUN))
                with self.assertRaises(ValueError):
                    advance('jd_review')  # still pending with no independent score
                # The local score must bind this exact independent JD result AND
                # the screened base, not simply be an eligible score for the opening.
                import policy
                with db:
                    db.execute("update jobs set state='Active',queue='main' where id=1")
                    db.execute("insert into documents values(2,'base','other.md','Career/other.md',1,'fixture2',?,5)", (g.digest('other base'),))
                    db.execute("insert into bases values('B','v1',2,1)")
                audit = dict(jd_sha256=jd, eligibility_id=2, decision='eligible', policy=policy.scope(policy.settings(db)), bases=policy.base_set(db))
                def score(review, selected_base='A v1'):
                    with db:
                        db.execute("insert into scores(job_id,as_of,base,inputs,rationale,review) values(1,'2025-01-15',?,'[8,8,8,8,8,8,8,8,8,8,8,8,8]','fixture',?)", (selected_base, json.dumps(review)))
                for invalid_audit, selected_base in ((audit, 'A v1'), ({**audit, 'jd_review_sha256': g.digest('old JD-review')}, 'A v1'), ({**audit, 'jd_review_sha256': g.digest(payloads['jd_review'])}, 'B v1')):
                    score(invalid_audit, selected_base)
                    with self.assertRaisesRegex(ValueError, 'Score does not bind'):
                        advance('jd_review')
                score({**audit, 'jd_review_sha256': g.digest(payloads['jd_review'])})
                advance('jd_review')
                self.assertIn('jd_review', j.gate_require(db, 1, 'jd_review', RUN))
                with db:
                    db.execute("insert into eligibility values(3,1,'2025-01-15','unclear','new fixture fact')")
                with self.assertRaises(ValueError):
                    j.gate_require(db, 1, 'eligibility_review', RUN)
                # Restart a non-transmitted opening: the prior dispatch remains used
                # even if a stale result is relabeled with the new run/record identity.
                restarted = evidence_fixture(job='1', run='new-run')
                restarted['eligibility_review']['eligibility_ref'] = '4'
                with db:
                    j.gate_operation(db, dict(job_id=1, run_id='new-run', stage='start', reason='fictional changed eligibility'))
                    j.gate_operation(db, dict(job_id=1, run_id='new-run', stage='screening', evidence=restarted['screening']))
                    db.execute("insert into eligibility values(4,1,'2025-01-15','eligible',?)", (json.dumps({'research_sha256': g.digest(restarted['eligibility_review'])}),))
                self.assertIsNotNone(j.one(db, 'select value from preferences where name=?', (j.GATE_PREFIX + '1.archive.' + RUN,)))
                with self.assertRaisesRegex(ValueError, 'Dispatch reference already recorded'), db:
                    j.gate_operation(db, dict(job_id=1, run_id='new-run', stage='eligibility_review', evidence=restarted['eligibility_review']))
                self.assertNotIn('eligibility_review', g.validate(j.gate_state(db, 1)))
                restarted['eligibility_review'].update(eligibility_ref='5', dispatch_ref='fresh-eligibility-call')
                with db:
                    db.execute("insert into eligibility values(5,1,'2025-01-15','eligible',?)", (json.dumps({'research_sha256': g.digest(restarted['eligibility_review'])}),))
                    j.gate_operation(db, dict(job_id=1, run_id='new-run', stage='eligibility_review', evidence=restarted['eligibility_review']))
                # The same reference cannot be relabeled for a different opening either.
                other = evidence_fixture(job='2', run='other-run')
                other['eligibility_review'].update(eligibility_ref='6', dispatch_ref='fresh-eligibility-call')
                with db:
                    db.execute("insert into jobs(id,company_id,title,notes,queue,state) values(2,1,'Different opening','fixture','pending','Pending')")
                    db.execute("insert into job_descriptions(id,job_id,as_of,kind,body,sha256) values(2,2,'2025-01-15','full','Fictional posting',?)", (jd,))
                    j.gate_operation(db, dict(job_id=2, run_id='other-run', stage='start'))
                    j.gate_operation(db, dict(job_id=2, run_id='other-run', stage='screening', evidence=other['screening']))
                    db.execute("insert into eligibility values(6,2,'2025-01-15','eligible',?)", (json.dumps({'research_sha256': g.digest(other['eligibility_review'])}),))
                with self.assertRaisesRegex(ValueError, 'Dispatch reference already recorded'), db:
                    j.gate_operation(db, dict(job_id=2, run_id='other-run', stage='eligibility_review', evidence=other['eligibility_review']))

    def test_legacy_approved_and_started_runs_cannot_restart_after_stage_insertion(self):
        # A previous-format journal had two fewer stages. Comparing record count to
        # the new index can accidentally reopen a transmission already approved/started.
        from test_application_gates import fixture as previous_fixture_source
        legacy_order = ('screening', 'jd_review', 'selection', 'form', 'clarifications', 'research_presented',
                        'motivation', 'compensation', 'draft', 'review', 'content_presented', 'content_approved',
                        'pdf_verified', 'submission_presented', 'submission_approved', 'submission_started')
        payloads = previous_fixture_source(job='1', run=RUN)
        payloads['screening']['eligibility'] = 'eligible'
        del payloads['jd_review']['base_sha256']
        del payloads['research_presented']['research_sha256']
        del payloads['compensation']['research_sha256']
        del payloads['compensation']['pay']
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {'JOBSNOB_HOME': str(Path(tmp) / 'profile')}):
            import jobs as j
            for last_stage in ('submission_approved', 'submission_started'):
                with self.subTest(last_stage=last_stage), sqlite3.connect(':memory:') as db:
                    db.row_factory = sqlite3.Row
                    db.executescript((ROOT / 'tools/schema.sql').read_text(encoding='utf-8'))
                    db.execute("insert into companies values(1,'Fictional employer')")
                    db.execute("insert into jobs(id,company_id,title,notes,queue,state) values(1,1,'Fictional opening','fixture','main','Active')")
                    legacy = dict(format=1, job='1', run=RUN, events=[])
                    previous = g.digest(['1', RUN])
                    for stage in legacy_order:
                        evidence = payloads[stage]
                        hash_value = g.digest([previous, stage, evidence])
                        legacy['events'].append(dict(stage=stage, evidence=evidence, previous=previous, sha256=hash_value))
                        previous = hash_value
                        if stage == last_stage:
                            break
                    db.execute('insert into preferences values(?,?)', (j.GATE_PREFIX + '1', json.dumps(legacy)))
                    db.commit()
                    with self.assertRaises(ValueError), db:
                        j.gate_operation(db, dict(job_id=1, run_id='new-run', stage='start', reason='fictional retry'))
                    self.assertEqual(j.gate_state(db, 1)['run'], RUN)

    def test_research_agent_manifests_exist_and_name_is_consistent(self):
        sys.path.insert(0, str(ROOT))
        import platforms
        self.assertTrue(platforms.report()['codex']['.codex/agents/research-eligibility.toml'])
        self.assertTrue(platforms.report()['claude']['.claude/agents/research-eligibility.md'])
        for path in [ROOT / 'guide/Definitions/agents/research-eligibility.md', ROOT / '.claude/agents/research-eligibility.md', ROOT / '.codex/agents/research-eligibility.toml']:
            with self.subTest(manifest=path.relative_to(ROOT)):
                text = path.read_text(encoding='utf-8').lower()
                self.assertIn('research-eligibility', text)
                self.assertIn('eligibility', text)
                self.assertIn('research', text)
                self.assertIn('read-only', text)
                self.assertIn('public', text)

if __name__ == '__main__':
    unittest.main()
