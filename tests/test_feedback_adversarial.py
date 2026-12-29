"""Independent, fictional adversarial tests of applicant-approved Pass feedback."""
import copy
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import preference_feedback as f
import application_gates as g
import policy
from test_application_gates import fixture

DATE = '2025-01-15'
RUN = 'fictional-feedback-run'


def event(i, kind, **payload):
    return dict(id=i, kind=kind, date=DATE, payload=payload)


def passed(i, **changes):
    p = dict(opening_id=str(i), company='Fictional employer', role='Fictional role '+str(i),
             requisition='FICT-'+str(i), url='https://example.org/jobs/'+str(i),
             reason='Excessive travel requirement', user_ref='Applicant confirmation '+str(i), origin='candidate')
    return event('pass-'+str(i), 'pass', **{**p, **changes})


def proposed(state, i='rule-1', **changes):
    p = dict(condition='Requires frequent travel', effect='exclude', scope='Fictional product roles',
             supporting_passes=['pass-1', 'pass-2'], counterexamples='Occasional planned travel is acceptable',
             impact='Matching or unresolved travel requirement blocks review', supersedes=None,
             base_rules_sha256=f.packet_sha(f.replay(state)['rules']))
    return event(i, 'propose', **{**p, **changes})


def approved(proposal, i='approval-1', **changes):
    p = dict(proposal_id=proposal['id'], proposal_sha256=f.digest(proposal), user_ref='Exact rule approved')
    return event(i, 'approve', **{**p, **changes})


def seeded():
    return f.advance(f.advance(f.EMPTY, passed(1)), passed(2))


def learned(effect='exclude'):
    state = seeded()
    proposal = proposed(state, effect=effect)
    return f.advance(f.advance(state, proposal), approved(proposal))


def findings(rules, status='no_match'):
    return [dict(rule_id=r['id'], status=status, evidence='Fictional source confirming '+status)
            for r in rules]


class FeedbackJournal(unittest.TestCase):
    def test_only_confirmed_candidate_pass_can_learn(self):
        for origin in ('employer', 'rejected', 'withdrawn', 'automatic', ''):
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                f.advance(f.EMPTY, passed(1, origin=origin))
        for field in ('reason', 'user_ref', 'opening_id'):
            with self.subTest(field=field), self.assertRaises(ValueError):
                f.advance(f.EMPTY, passed(1, **{field:' '}))
        with self.assertRaises(ValueError):
            f.advance(f.EMPTY, event('outcome', 'rejected', job='1'))
        self.assertEqual(f.replay(seeded())['rules'], [])

    def test_repeated_distinct_evidence_not_duplicate_or_empty(self):
        state = f.advance(f.EMPTY, passed(1))
        for changes in ({'opening_id':'1'}, {'requisition':'fict-1'}, {'url':'https://example.org/jobs/1'}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                f.advance(state, passed(2, **changes))
        for refs in (['pass-1'], ['pass-1','pass-1'], ['pass-1','unrecorded'], []):
            with self.subTest(refs=refs), self.assertRaises(ValueError):
                f.advance(state, proposed(state, supporting_passes=refs))
        state = f.advance(state, passed(2))
        withdrawn = f.advance(state, event('reconsider-1','reconsider',pass_id='pass-1',reason='Preference reconsidered',user_ref='Applicant confirmed'))
        with self.assertRaises(ValueError):
            f.advance(withdrawn, proposed(withdrawn))

    def test_exact_approval_explicit_and_stale_fail_closed(self):
        state = seeded()
        p = proposed(state)
        staged = f.advance(state,p)
        self.assertEqual(f.replay(staged)['rules'], [])
        for changes in ({'proposal_sha256':f.digest({**p,'date':'2025-01-16'})},
                        {'proposal_id':'none'}, {'user_ref':' '}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                f.advance(staged, approved(p, **changes))
        second = proposed(staged, 'rule-2', effect='flag')
        both = f.advance(staged,second)
        current = f.advance(both,approved(p))
        self.assertEqual([r['id'] for r in f.replay(current)['rules']], ['rule-1'])
        for approval in (approved(second,'approval-2'), approved(p,'approval-replay')):
            with self.assertRaises(ValueError):
                f.advance(current,approval)
        withdrawn = f.advance(staged,event('reconsider-1','reconsider',pass_id='pass-1',reason='Reconsidered',user_ref='Confirmed'))
        with self.assertRaises(ValueError):
            f.advance(withdrawn,approved(p))

    def test_replace_and_retire_are_exact_approved_operations(self):
        state = learned()
        old = f.replay(state)['rules'][0]
        replacement = proposed(state,'rule-2',effect='flag',supersedes=old['id'])
        staged = f.advance(state,replacement)
        self.assertEqual(f.replay(staged)['rules'],[old])
        current = f.advance(staged,approved(replacement,'approval-2'))
        rules = f.replay(current)['rules']
        self.assertEqual([(r['id'],r['effect']) for r in rules],[('rule-2','flag')])
        retire = event('retire-2','retire',rule_id='rule-2',rule_sha256=f.digest(rules[0]),reason='Changed preference',user_ref='Applicant confirmed')
        with self.assertRaises(ValueError):
            f.advance(current,{**retire,'payload':{**retire['payload'],'rule_sha256':f.digest(old)}})
        self.assertEqual(f.replay(f.advance(current,retire))['rules'],[])

    def test_every_rule_must_be_accounted_for_and_exclusions_block(self):
        rules = f.replay(learned())['rules']
        h = f.packet_sha(rules)
        for status in ('match','unknown'):
            self.assertEqual(f.check_review(rules,h,findings(rules,status)),['rule-1'])
        for status in ('no_match','not_applicable'):
            self.assertEqual(f.check_review(rules,h,findings(rules,status)),[])
        good = findings(rules)
        for invalid in ([],good+good,[{**good[0],'rule_id':'invented'}],[{**good[0],'evidence':' '}],[{**good[0],'status':'PASS'}]):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                f.check_review(rules,h,invalid)
        for bad_rule in ({**rules[0],'effect':'nothing'},{**rules[0],'proposal_sha256':'invalid'}):
            with self.assertRaises(ValueError):
                f.check_review([bad_rule],f.packet_sha([bad_rule]),good)
        with self.assertRaises(ValueError):
            f.check_review(rules,f.packet_sha([]),good)
        flag = f.replay(learned('flag'))['rules']
        for status in ('match','unknown'):
            self.assertEqual(f.check_review(flag,f.packet_sha(flag),findings(flag,status)),[])

    def test_gate_independent_pass_cannot_skip_or_overrule_exclusion(self):
        payload = fixture()
        rules = f.replay(learned())['rules']
        payload['screening']['preference_rules'] = rules
        payload['jd_review'].update(rules_sha256=f.packet_sha(rules),rule_findings=findings(rules))
        state = g.new('fictional-job','fictional-run')
        for stage in ('screening','eligibility_review'):
            state = g.advance(state,stage,payload[stage])
        self.assertIn('jd_review',g.validate(g.advance(state,'jd_review',payload['jd_review'])))
        for changes in ({'rules_sha256':f.packet_sha([])},{'rule_findings':[]},
                        {'rule_findings':findings(rules,'match')},{'rule_findings':findings(rules,'unknown')},
                        {'rule_findings':findings(rules)*2}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                g.advance(state,'jd_review',{**payload['jd_review'],**changes})

    def test_portable_gate_reads_current_feedback_not_stale_snapshot(self):
        from test_application_gates import progress
        state = progress(before='submission_started')
        with tempfile.TemporaryDirectory() as tmp:
            journal = Path(tmp)/'feedback.json'
            journal.write_text(json.dumps(f.EMPTY))
            g.check_feedback(state,journal)
            journal.write_text(json.dumps(learned()))
            with self.assertRaises(ValueError):
                g.check_feedback(state,journal)
            with self.assertRaises((ValueError,FileNotFoundError)):
                g.check_feedback(state,Path(tmp)/'missing.json')


class LocalFeedback(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.env = patch.dict(os.environ, {'JOBSNOB_HOME': str(Path(self.tmp.name)/'profile')})
        self.env.start()
        self.addCleanup(self.env.stop)
        import jobs
        self.j = jobs
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.execute('pragma foreign_keys=on')
        self.db.executescript((ROOT/'tools/schema.sql').read_text())
        self.db.execute("insert into companies values(1,'Fictional employer')")
        self.payload = fixture(job='3',run=RUN,eligibility_ref='3')
        self.jd,self.base = (self.payload['screening'][k] for k in ('jd_sha256','base_sha256'))
        self.db.execute("insert into documents values(1,'base','fictional.md','Career/fictional.md',1,'fixture',?,5)",(self.base,))
        self.db.execute("insert into bases values('A','v1',1,1)")
        for i in (1,2,3,4):
            self.db.execute("insert into jobs(id,company_id,title,req_id,notes,queue,state) values(?,1,?,?, 'fixture','pending','Pending')",(i,'Fictional role '+str(i),'FICT-'+str(i)))
            link='https://example.org/jobs/'+str(i)
            self.db.execute("insert into job_listings(job_id,url,canonical,provider,is_primary) values(?,?,?,'example.org',1)",(i,link,link))
        self.db.execute("insert into job_descriptions(job_id,as_of,kind,body,sha256) values(3,?,'full','Fictional posting',?)",(DATE,self.jd))
        self.db.execute("insert into eligibility values(3,3,?,'eligible',?)",(DATE,json.dumps(dict(research_sha256=g.digest(self.payload['eligibility_review'])))))
        self.db.commit()

    def op(self,e):
        with self.db:
            self.j.feedback_operation(self.db,dict(event=e))

    def state(self):
        return f.state(self.db)

    def learn(self):
        self.op(passed(1))
        self.op(passed(2))
        p = proposed(self.state())
        self.op(p)
        self.op(approved(p))
        return f.active(self.db)

    def gate(self,stage):
        with self.db:
            self.j.gate_operation(self.db,dict(job_id=3,run_id=RUN,stage=stage,
                **({} if stage=='start' else {'evidence':self.payload[stage]})))

    def score(self, **changes):
        p = self.payload['jd_review']
        audit = dict(jd_sha256=self.jd,eligibility_id=3,decision='eligible',match='Direct',
            initial=[8]*5,independent=[8]*5,mandatory=[dict(clause='none',evidence='fixture',initial='none',independent='none',final='none')],
            jd_review_sha256=g.digest(p),rules_sha256=p['rules_sha256'],rule_findings=p['rule_findings'],
            reason='fixture',reconciliation='same',problem='fixture',gap='fixture',inventory='fixture',evidence='fixture',reviewer_findings='fixture')
        with self.db:
            self.j.apply(self.db,dict(op='insert',table='scores',values=dict(job_id=3,as_of=DATE,base='A v1',inputs=[8]*13,review={**audit,**changes})))
            self.db.execute("update jobs set state='Active',queue='main' where id=3")

    def test_local_pass_identity_and_employer_outcome_are_disjoint(self):
        for changed in ({'opening_id':'01'},{'opening_id':'4'},{'company':'Other employer'},{'url':'https://example.org/jobs/2'},{'requisition':'incorrect'}):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                self.op(passed(1,**changed))
        self.db.execute("insert into applications(id,job_id) values('A',1)")
        self.db.execute("insert into application_events(application_id,event_type,recorded,evidence,source_type) values('A','rejected',?,'Fictional result','employer')",(DATE,))
        self.db.commit()
        self.assertEqual(f.current_passes(self.db),set())
        with self.assertRaises(ValueError):
            self.op(passed(1))
        self.op(passed(2))
        self.assertEqual(f.current_passes(self.db),{'2'})
        self.assertEqual(self.db.execute("select state,queue from jobs where id=2").fetchone()[:],('Rejected','deferred'))
        self.op(event('reconsider-2','reconsider',pass_id='pass-2',reason='Different priorities',user_ref='Confirmed'))
        self.assertEqual(f.current_passes(self.db),set())
        self.assertEqual(self.db.execute("select state,queue from jobs where id=2").fetchone()[:],('Pending','pending'))

    def test_local_reserved_preference_cannot_be_forged(self):
        with self.assertRaises(ValueError):
            self.j.apply(self.db,dict(op='insert',table='preferences',values=dict(name=f.KEY,value=learned())))
        self.op(passed(1))
        with self.assertRaises(ValueError):
            self.j.apply(self.db,dict(op='update',table='preferences',key={'name':f.KEY},values={'value':f.EMPTY}))
        self.assertEqual(f.current_passes(self.db),{'1'})

    def test_approval_invalidates_existing_score_and_gate(self):
        self.score()
        for stage in ('start','screening','eligibility_review','jd_review'):
            self.gate(stage)
        self.assertIn('jd_review',self.j.gate_require(self.db,3,'jd_review',RUN))
        self.learn()
        with self.assertRaisesRegex(ValueError,'rules changed'):
            self.j.gate_require(self.db,3,'jd_review',RUN)
        policy.reroute(self.db)
        self.assertEqual(self.db.execute('select state from jobs where id=3').fetchone()[0],'Pending')
        self.assertFalse(self.db.execute('select 1 from next_jobs where job_id=3').fetchone())

    def test_latest_score_and_gate_must_agree_on_exact_current_findings(self):
        rules=self.learn()
        self.payload['screening']['preference_rules']=rules
        self.payload['jd_review'].update(rules_sha256=f.packet_sha(rules),rule_findings=findings(rules))
        for changes in (dict(rules_sha256=f.packet_sha([])),dict(rule_findings=[]),dict(rule_findings=findings(rules)*2)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.score(**changes)
        self.score(rule_findings=findings(rules,'match'))
        policy.reroute(self.db)
        self.assertEqual(self.db.execute('select state from jobs where id=3').fetchone()[0],'Pending')
        self.score(rule_findings=findings(rules,'unknown'))
        policy.reroute(self.db)
        self.assertEqual(self.db.execute('select state from jobs where id=3').fetchone()[0],'Pending')
        self.score()
        for stage in ('start','screening','eligibility_review','jd_review'):
            self.gate(stage)
        self.assertIn('jd_review',self.j.gate_require(self.db,3,'jd_review',RUN))
        changed=findings(rules)
        changed[0]['evidence']='Different fictional evidence'
        self.score(rule_findings=changed)
        with self.assertRaisesRegex(ValueError,'Score does not bind approved rule findings'):
            self.j.gate_require(self.db,3,'jd_review',RUN)
        self.score()
        self.op(event('retire-1','retire',rule_id=rules[0]['id'],rule_sha256=f.digest(rules[0]),reason='Changed priority',user_ref='Confirmed'))
        with self.assertRaisesRegex(ValueError,'rules changed'):
            self.j.gate_require(self.db,3,'jd_review',RUN)
        policy.reroute(self.db)
        self.assertEqual(self.db.execute('select state from jobs where id=3').fetchone()[0],'Pending')


if __name__ == '__main__':
    unittest.main()
