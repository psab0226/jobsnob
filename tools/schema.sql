CREATE TABLE sources(id TEXT PRIMARY KEY,library_id TEXT,version INTEGER,backing_id TEXT,sha256 TEXT,content TEXT NOT NULL);
--> statement-breakpoint
CREATE TABLE preferences(name TEXT PRIMARY KEY,value TEXT NOT NULL);
--> statement-breakpoint
CREATE TABLE profiles(id INTEGER PRIMARY KEY,address TEXT COLLATE NOCASE UNIQUE,usage TEXT NOT NULL);
--> statement-breakpoint
CREATE TABLE companies(id INTEGER PRIMARY KEY,name TEXT NOT NULL UNIQUE COLLATE NOCASE);
--> statement-breakpoint
CREATE TABLE aliases(alias TEXT PRIMARY KEY COLLATE NOCASE,company_id INTEGER NOT NULL REFERENCES companies);
--> statement-breakpoint
CREATE TABLE favorites(company_id INTEGER PRIMARY KEY REFERENCES companies,display_name TEXT,careers TEXT,added TEXT,why TEXT);
--> statement-breakpoint
CREATE TABLE jobs(id INTEGER PRIMARY KEY,company_id INTEGER NOT NULL REFERENCES companies,title TEXT NOT NULL,location TEXT,req_id TEXT COLLATE NOCASE,queue TEXT NOT NULL CHECK(queue IN ('main','US','India','deferred','pending','history')),state TEXT NOT NULL,source TEXT,us_group TEXT CHECK(us_group IN ('Both','Sponsor','Startup','Other')),notes TEXT NOT NULL,source_line INTEGER,UNIQUE(company_id,req_id));
--> statement-breakpoint
CREATE TABLE job_listings(id INTEGER PRIMARY KEY,job_id INTEGER NOT NULL REFERENCES jobs,url TEXT NOT NULL,canonical TEXT NOT NULL UNIQUE,provider TEXT NOT NULL,external_id TEXT,confidence TEXT NOT NULL DEFAULT 'verified',is_primary INTEGER DEFAULT 0,UNIQUE(provider,external_id));
--> statement-breakpoint
CREATE TABLE job_descriptions(id INTEGER PRIMARY KEY,job_id INTEGER NOT NULL REFERENCES jobs,as_of TEXT NOT NULL,url TEXT,kind TEXT CHECK(kind IN ('summary','full')),body TEXT NOT NULL,sha256 TEXT NOT NULL,UNIQUE(job_id,sha256));
--> statement-breakpoint
CREATE TABLE eligibility(id INTEGER PRIMARY KEY,job_id INTEGER NOT NULL REFERENCES jobs,as_of TEXT NOT NULL,finding TEXT NOT NULL,evidence TEXT NOT NULL);
--> statement-breakpoint
CREATE TABLE scores(id INTEGER PRIMARY KEY,job_id INTEGER NOT NULL REFERENCES jobs,as_of TEXT NOT NULL,base TEXT,inputs TEXT NOT NULL CHECK(json_array_length(inputs)=13),rationale TEXT NOT NULL,model TEXT DEFAULT 'v2',
weights TEXT NOT NULL DEFAULT '[30,25,20,15,10,30,25,20,15,10,45,35,10,5,5]' CHECK(json_array_length(weights)=15),review TEXT,
fit REAL GENERATED ALWAYS AS (((weights->>0)*(inputs->>0)+(weights->>1)*(inputs->>1)+(weights->>2)*(inputs->>2)+(weights->>3)*(inputs->>3)+(weights->>4)*(inputs->>4))/100.0),
career REAL GENERATED ALWAYS AS (((weights->>5)*(inputs->>5)+(weights->>6)*(inputs->>6)+(weights->>7)*(inputs->>7)+(weights->>8)*(inputs->>8)+(weights->>9)*(inputs->>9))/100.0),
priority REAL GENERATED ALWAYS AS (round(((weights->>10)*fit+(weights->>11)*career+(weights->>12)*(inputs->>10)+(weights->>13)*(inputs->>11)+(weights->>14)*(inputs->>12))/100.0,8)));
--> statement-breakpoint
CREATE TABLE documents(id INTEGER PRIMARY KEY,kind TEXT NOT NULL,filename TEXT NOT NULL,library_id TEXT NOT NULL,version INTEGER NOT NULL,backing_id TEXT NOT NULL,sha256 TEXT NOT NULL,bytes INTEGER NOT NULL,UNIQUE(library_id,version));
--> statement-breakpoint
CREATE TABLE bases(family TEXT,version TEXT,doc_id INTEGER NOT NULL REFERENCES documents,active INTEGER CHECK(active IN (0,1)),PRIMARY KEY(family,version));
--> statement-breakpoint
CREATE TABLE applications(id TEXT PRIMARY KEY NOT NULL,job_id INTEGER NOT NULL REFERENCES jobs,profile_id INTEGER REFERENCES profiles,applied_date TEXT,channel TEXT,original_link TEXT,base_sent TEXT,prior_fit REAL,prior_career REAL,prior_priority REAL,repeat_reason TEXT);
--> statement-breakpoint
CREATE TABLE application_events(id INTEGER PRIMARY KEY,application_id TEXT NOT NULL REFERENCES applications,event_type TEXT NOT NULL CHECK(event_type IN ('applied','received','interview','rejected','withdrawn','closed','offer','accepted','note','linkedin_applied')),occurred TEXT,recorded TEXT NOT NULL,evidence TEXT NOT NULL,reference TEXT,source_type TEXT NOT NULL);
--> statement-breakpoint
CREATE TABLE application_documents(application_id TEXT REFERENCES applications,doc_id INTEGER REFERENCES documents,usage TEXT CHECK(usage IN ('sent','archive','prepared','draft')),PRIMARY KEY(application_id,doc_id,usage));
--> statement-breakpoint
CREATE TABLE answers(id INTEGER PRIMARY KEY,job_id INTEGER REFERENCES jobs,application_id TEXT REFERENCES applications,question TEXT NOT NULL,answer TEXT NOT NULL,source TEXT NOT NULL,confirmed INTEGER NOT NULL DEFAULT 0);
--> statement-breakpoint
CREATE TABLE approvals(id INTEGER PRIMARY KEY,job_id INTEGER NOT NULL REFERENCES jobs,action TEXT NOT NULL,payload TEXT NOT NULL,payload_sha256 TEXT NOT NULL,shown_at TEXT NOT NULL,approved_at TEXT,user_evidence TEXT,used_at TEXT,CHECK(used_at IS NULL OR (approved_at IS NOT NULL AND user_evidence IS NOT NULL)));
--> statement-breakpoint
CREATE TABLE achievements(id TEXT PRIMARY KEY,topic TEXT,base TEXT,wording TEXT NOT NULL,status TEXT NOT NULL,caveat TEXT);
--> statement-breakpoint
CREATE TABLE resume_reviews(application_id TEXT PRIMARY KEY REFERENCES applications,family TEXT,base_version TEXT,details TEXT,source_index TEXT);
--> statement-breakpoint
CREATE TABLE signals(id TEXT PRIMARY KEY,family TEXT,change TEXT,category TEXT,evidence TEXT,decision TEXT,resolution TEXT);
--> statement-breakpoint
CREATE TABLE resume_changes(signal_id TEXT REFERENCES signals,application_id TEXT REFERENCES applications,PRIMARY KEY(signal_id,application_id));
--> statement-breakpoint
CREATE TABLE review_flags(id INTEGER PRIMARY KEY,company TEXT NOT NULL,reason TEXT NOT NULL,evidence TEXT NOT NULL,resolved TEXT);
--> statement-breakpoint
CREATE TABLE changes(id INTEGER PRIMARY KEY,recorded TEXT NOT NULL,reason TEXT NOT NULL);
--> statement-breakpoint
CREATE TABLE linkedin_history(
 id INTEGER PRIMARY KEY,company TEXT NOT NULL,title TEXT NOT NULL,location TEXT,url TEXT NOT NULL,posting_id TEXT NOT NULL UNIQUE,notes TEXT NOT NULL,observed TEXT NOT NULL,applied_date TEXT,application_id TEXT REFERENCES applications,review TEXT NOT NULL DEFAULT 'unreconciled'
);
--> statement-breakpoint
CREATE TABLE reconciliation(id INTEGER PRIMARY KEY,kind TEXT NOT NULL,details TEXT NOT NULL,recorded_date TEXT NOT NULL);
--> statement-breakpoint
CREATE UNIQUE INDEX one_primary ON job_listings(job_id) WHERE is_primary=1;
--> statement-breakpoint
CREATE UNIQUE INDEX active_base ON bases(family) WHERE active=1;
--> statement-breakpoint
CREATE VIEW pipeline AS SELECT j.id job_id,c.name company,j.title,j.location,j.req_id,j.queue,j.state,j.source,j.us_group,j.notes,j.source_line,l.url,s.fit,s.career,s.priority,s.id score_id,json_extract(s.review,'$.reviewer_fit') reviewer,s.inputs,s.base,s.as_of FROM jobs j JOIN companies c ON c.id=j.company_id LEFT JOIN job_listings l ON l.job_id=j.id AND l.is_primary=1 LEFT JOIN scores s ON s.id=(SELECT MAX(id) FROM scores WHERE job_id=j.id);
--> statement-breakpoint
CREATE VIEW next_jobs AS SELECT row_number() OVER(PARTITION BY queue ORDER BY CASE WHEN queue!='US' THEN 0 ELSE CASE us_group WHEN 'Both' THEN 1 WHEN 'Sponsor' THEN 2 WHEN 'Startup' THEN 3 ELSE 4 END END,priority DESC,fit DESC,career DESC,url) AS rank,* FROM pipeline p WHERE queue IN ('main','India','US') AND state='Active' AND priority IS NOT NULL AND reviewer IS NOT NULL AND (queue!='India' OR priority>9) AND NOT EXISTS (SELECT 1 FROM applications WHERE job_id=p.job_id);
--> statement-breakpoint
CREATE VIEW application_history AS SELECT a.id application_id,a.job_id,p.company,p.title,p.location,p.req_id,a.applied_date,a.channel,pr.address email,pr.usage profile_note,e.event_type status,e.occurred status_date,e.evidence,e.reference,a.original_link,a.base_sent,a.prior_fit,a.prior_career,a.prior_priority FROM applications a JOIN pipeline p ON a.job_id=p.job_id LEFT JOIN profiles pr ON pr.id=a.profile_id JOIN application_events e ON e.id=(SELECT MAX(id) FROM application_events WHERE application_id=a.id AND event_type NOT IN ('note','linkedin_applied'));
--> statement-breakpoint
CREATE VIEW job_search AS SELECT p.*,h.application_id,h.status,h.email,h.applied_date,h.evidence,(SELECT group_concat(url,' ') FROM job_listings WHERE job_id=p.job_id) urls,(SELECT group_concat(alias,' ') FROM aliases WHERE company_id=j.company_id) aliases FROM pipeline p JOIN jobs j ON j.id=p.job_id LEFT JOIN application_history h ON h.job_id=p.job_id;
--> statement-breakpoint
CREATE VIEW search AS SELECT * FROM job_search UNION ALL SELECT NULL,company,title,location,NULL,'linkedin','LinkedIn Applied','LI',NULL,notes,NULL,url,NULL,NULL,NULL,NULL,NULL,NULL,NULL,observed,application_id,'linkedin_applied',NULL,applied_date,notes,url,NULL FROM linkedin_history WHERE application_id IS NULL;
--> statement-breakpoint
CREATE VIEW potential_duplicates AS
 SELECT DISTINCT p.job_id AS candidate,h.application_id AS existing,p.company,p.title,h.title as previous_title,h.status,h.applied_date FROM pipeline p JOIN application_history h ON p.company=h.company COLLATE NOCASE WHERE p.queue!='history' AND
 (lower(trim(p.title))=lower(trim(h.title)) OR lower(h.title)='role unconfirmed');
--> statement-breakpoint
CREATE TRIGGER repeat_check BEFORE INSERT ON applications WHEN EXISTS(SELECT 1 FROM applications WHERE job_id=new.job_id) AND nullif(trim(new.repeat_reason),'') IS NULL BEGIN SELECT raise(ABORT,'Explicit repeat reason needed'); END;
--> statement-breakpoint
CREATE TRIGGER suppress AFTER INSERT ON applications BEGIN UPDATE jobs SET queue='history',state='Applied' WHERE id=new.job_id; END;
--> statement-breakpoint
CREATE TRIGGER no_UPDATE_application_events BEFORE UPDATE ON application_events BEGIN SELECT raise(ABORT,'Append-only'); END;
--> statement-breakpoint
CREATE TRIGGER no_DELETE_application_events BEFORE DELETE ON application_events BEGIN SELECT raise(ABORT,'Append-only'); END;
--> statement-breakpoint
CREATE TRIGGER no_UPDATE_scores BEFORE UPDATE ON scores BEGIN SELECT raise(ABORT,'Append-only'); END;
--> statement-breakpoint
CREATE TRIGGER no_DELETE_scores BEFORE DELETE ON scores BEGIN SELECT raise(ABORT,'Append-only'); END;
--> statement-breakpoint
CREATE TRIGGER no_UPDATE_job_descriptions BEFORE UPDATE ON job_descriptions BEGIN SELECT raise(ABORT,'Append-only'); END;
--> statement-breakpoint
CREATE TRIGGER no_DELETE_job_descriptions BEFORE DELETE ON job_descriptions BEGIN SELECT raise(ABORT,'Append-only'); END;
--> statement-breakpoint
CREATE TRIGGER no_UPDATE_changes BEFORE UPDATE ON changes BEGIN SELECT raise(ABORT,'Append-only'); END;
--> statement-breakpoint
CREATE TRIGGER no_DELETE_changes BEFORE DELETE ON changes BEGIN SELECT raise(ABORT,'Append-only'); END;
--> statement-breakpoint
CREATE TRIGGER no_UPDATE_sources BEFORE UPDATE ON sources BEGIN SELECT raise(ABORT,'Append-only'); END;
--> statement-breakpoint
CREATE TRIGGER no_DELETE_sources BEFORE DELETE ON sources BEGIN SELECT raise(ABORT,'Append-only'); END;
--> statement-breakpoint
CREATE TRIGGER suppress_linkedin AFTER INSERT ON linkedin_history BEGIN UPDATE jobs SET queue='deferred',state='Held',notes='LinkedIn Applied history. Verify submission before reconsidering. · '||notes WHERE id IN (SELECT job_id FROM job_listings WHERE external_id=new.posting_id AND provider='linkedin.com') AND queue IN ('main','US','India','pending'); END;
--> statement-breakpoint
CREATE TRIGGER suppress_listing AFTER INSERT ON job_listings WHEN new.provider='linkedin.com' AND EXISTS (SELECT 1 FROM linkedin_history WHERE posting_id=new.external_id) BEGIN UPDATE jobs SET queue='deferred',state='Held',notes='LinkedIn Applied history. Verify submission before reconsidering. · '||notes WHERE id=new.job_id AND queue IN ('main','US','India','pending'); END;
--> statement-breakpoint
CREATE TRIGGER hold_repeat AFTER INSERT ON jobs WHEN new.queue IN ('main','US','India','pending') AND EXISTS(SELECT 1 FROM potential_duplicates WHERE candidate=new.id AND lower(previous_title)!='role unconfirmed') BEGIN
 UPDATE jobs SET queue='deferred',state='Held',notes='Check potential repeat application before activating. · '||notes WHERE id=new.id;
END;
--> statement-breakpoint
CREATE TRIGGER valid_inputs BEFORE INSERT ON scores WHEN EXISTS(SELECT 1 FROM json_each(new.inputs) WHERE type NOT IN ('integer','real') OR value NOT BETWEEN 0 AND 10) BEGIN SELECT raise(ABORT,'Invalid factor ratings'); END;
--> statement-breakpoint
CREATE TABLE live_state (id INTEGER PRIMARY KEY CHECK (id=1),rev INTEGER NOT NULL,mode TEXT NOT NULL CHECK(mode IN ('stage','live','frozen')),updated TEXT NOT NULL,source_version INTEGER NOT NULL);
--> statement-breakpoint
CREATE TABLE commits (rev INTEGER PRIMARY KEY, request_id TEXT NOT NULL UNIQUE, changed TEXT NOT NULL, client TEXT NOT NULL, reason TEXT NOT NULL, details TEXT NOT NULL);
--> statement-breakpoint
CREATE TABLE guard (ok INTEGER NOT NULL CHECK(ok=1));
--> statement-breakpoint
CREATE TABLE daily_history (day TEXT PRIMARY KEY,data TEXT NOT NULL);
--> statement-breakpoint
CREATE INDEX events_for_application ON application_events(application_id,id DESC);
--> statement-breakpoint
CREATE INDEX scores_for_job ON scores(job_id,id DESC);
--> statement-breakpoint
CREATE INDEX applied_job ON applications(job_id);
--> statement-breakpoint
CREATE TRIGGER keep_history BEFORE UPDATE OF queue ON jobs WHEN new.queue!='history' AND EXISTS(SELECT 1 FROM applications WHERE job_id=old.id) BEGIN SELECT raise(ABORT,'Application already recorded'); END;

CREATE VIRTUAL TABLE jd_search USING fts5(body,content='job_descriptions',content_rowid='id');
CREATE TRIGGER jd_added AFTER INSERT ON job_descriptions BEGIN INSERT INTO jd_search(rowid,body) VALUES(new.id,new.body); END;
CREATE TABLE resume_agent_calls (
  run_id TEXT NOT NULL CHECK(length(run_id) BETWEEN 8 AND 96),
  step INTEGER NOT NULL CHECK(typeof(step)='integer' AND step>0),
  call_id TEXT NOT NULL UNIQUE CHECK(length(call_id) BETWEEN 8 AND 96),
  job_id INTEGER NOT NULL REFERENCES jobs(id),
  family TEXT NOT NULL CHECK(length(trim(family))>0),
  base_version TEXT NOT NULL CHECK(length(base_version) BETWEEN 1 AND 32),
  called_at TEXT NOT NULL CHECK(datetime(called_at) IS NOT NULL),
  agent TEXT NOT NULL CHECK(agent IN ('writer','reviewer')),
  result TEXT NOT NULL,
  draft_sha256 TEXT,
  size_pt REAL,
  tags TEXT NOT NULL DEFAULT '' CHECK(length(tags)<=180),
  summary TEXT NOT NULL CHECK(length(trim(summary)) BETWEEN 1 AND 320),
  PRIMARY KEY(run_id,step),
  CHECK((agent='writer' AND result IN ('DRAFT','FIX','BLOCKED')) OR
        (agent='reviewer' AND result IN ('PASS','REVISE','REJECT')) OR result='INTERRUPTED'),
  CHECK(result NOT IN ('REVISE','REJECT') OR length(trim(tags))>0),
  CHECK((draft_sha256 IS NOT NULL AND length(draft_sha256)=64 AND draft_sha256 NOT GLOB '*[^0-9a-f]*'
        AND size_pt IS NOT NULL AND size_pt IN (9,9.5,10,10.5))
        OR (result IN ('INTERRUPTED','BLOCKED') AND draft_sha256 IS NULL AND size_pt IS NULL))
);
--> statement-breakpoint
CREATE INDEX resume_agent_job ON resume_agent_calls(job_id,run_id,step);
--> statement-breakpoint
CREATE TRIGGER resume_agent_sequence BEFORE INSERT ON resume_agent_calls
WHEN NEW.step <> (SELECT coalesce(max(step),0)+1 FROM resume_agent_calls WHERE run_id=NEW.run_id)
  OR EXISTS(SELECT 1 FROM resume_agent_calls WHERE run_id=NEW.run_id AND step=1 AND
    (job_id<>NEW.job_id OR family<>NEW.family OR base_version<>NEW.base_version))
BEGIN SELECT raise(ABORT,'Review sequence or resume identity conflict'); END;
--> statement-breakpoint
CREATE TRIGGER resume_agent_no_edit BEFORE UPDATE ON resume_agent_calls
BEGIN SELECT raise(ABORT,'Agent calls are append-only'); END;
--> statement-breakpoint
CREATE TRIGGER resume_agent_no_delete BEFORE DELETE ON resume_agent_calls
BEGIN SELECT raise(ABORT,'Agent calls are append-only'); END;
--> statement-breakpoint
CREATE VIEW resume_agent_rounds AS
WITH reviews AS (
 SELECT *,row_number() OVER (PARTITION BY run_id ORDER BY step) AS round_no,
   lead(step) OVER (PARTITION BY run_id ORDER BY step) AS next_review
 FROM resume_agent_calls WHERE result IN ('PASS','REVISE','REJECT')
)
SELECT r.run_id,r.job_id,r.family,r.base_version,r.round_no,r.called_at,r.step,r.draft_sha256,r.size_pt,
 r.result AS verdict,r.tags,r.summary AS finding,
 (SELECT group_concat(summary,' / ') FROM (
   SELECT w.summary FROM resume_agent_calls w WHERE w.run_id=r.run_id AND w.step>r.step
    AND (r.next_review IS NULL OR w.step<r.next_review) AND w.result='FIX' AND r.result<>'PASS'
   ORDER BY w.step
 )) AS fixes
FROM reviews r;
--> statement-breakpoint
CREATE VIEW resume_agent_summary AS
SELECT run_id,job_id,family,base_version,min(called_at) AS started_at,
 sum(agent='writer') AS writer_calls,sum(agent='reviewer') AS reviewer_calls,
 sum(result='INTERRUPTED') AS interrupted,
 sum(result IN ('PASS','REVISE','REJECT')) AS rounds,
 (SELECT result FROM resume_agent_calls b WHERE b.run_id=a.run_id AND b.result IN ('PASS','REVISE','REJECT')
  ORDER BY step LIMIT 1) AS first_verdict,
 (SELECT result FROM resume_agent_calls b WHERE b.run_id=a.run_id ORDER BY step DESC LIMIT 1) AS latest_result
FROM resume_agent_calls a GROUP BY run_id,job_id,family,base_version;

CREATE TABLE application_snapshots (
 application_id TEXT PRIMARY KEY NOT NULL REFERENCES applications(id),
 job_id INTEGER NOT NULL REFERENCES jobs(id),
 captured_at TEXT NOT NULL CHECK(datetime(captured_at) IS NOT NULL),
 captured_rev INTEGER NOT NULL CHECK(captured_rev>0),
 origin TEXT NOT NULL CHECK(origin IN ('submission','historical','reported')),
 jd_id INTEGER REFERENCES job_descriptions(id),
 score_id INTEGER REFERENCES scores(id),
 eligibility_id INTEGER REFERENCES eligibility(id),
 approval_id INTEGER UNIQUE REFERENCES approvals(id),
 review_call_id TEXT REFERENCES resume_agent_calls(call_id),
 run_id TEXT,
 evidence TEXT NOT NULL CHECK(json_valid(evidence) AND json_type(evidence)='object'),
 CHECK(json_extract(evidence,'$.application.id') IS application_id),
 CHECK(json_extract(evidence,'$.application.job_id') IS job_id),
 CHECK(json_extract(evidence,'$.jd.id') IS jd_id),
 CHECK(json_extract(evidence,'$.score.id') IS score_id),
 CHECK(json_extract(evidence,'$.eligibility.id') IS eligibility_id),
 CHECK(json_extract(evidence,'$.approval.id') IS approval_id),
 CHECK(json_extract(evidence,'$.review.call_id') IS review_call_id),
 CHECK(json_extract(evidence,'$.review.run_id') IS run_id),
 CHECK((review_call_id IS NULL)=(run_id IS NULL)),
 CHECK(coalesce(json_array_length(evidence,'$.event_ids'),0)>0),
 CHECK(origin<>'submission' OR approval_id IS NOT NULL)
);
--> statement-breakpoint
CREATE TRIGGER snapshots_no_edit BEFORE UPDATE ON application_snapshots
BEGIN SELECT raise(ABORT,'Submission evidence is immutable'); END;
--> statement-breakpoint
CREATE TRIGGER snapshots_no_delete BEFORE DELETE ON application_snapshots
BEGIN SELECT raise(ABORT,'Submission evidence is immutable'); END;
--> statement-breakpoint
CREATE VIEW submission_evidence AS
 SELECT application_id,job_id,origin,captured_at,captured_rev,
 json_extract(evidence,'$.application.applied_date') AS applied_date,
 json_extract(evidence,'$.application.channel') AS channel,
 jd_id,score_id,eligibility_id,approval_id,run_id,review_call_id,
 coalesce(json_extract(evidence,'$.application.prior_fit'),json_extract(evidence,'$.score.fit')) AS fit,
 (SELECT count(*) FROM json_each(evidence,'$.documents') WHERE value->>'kind'='resume') AS sent_resumes,
 json_array_length(evidence,'$.answers') AS confirmed_answers,
 json_extract(evidence,'$.note') AS note
 FROM application_snapshots;


CREATE VIEW hold_rules AS
 SELECT name AS rule_id,json_extract(value,'$.scope') scope,
 json_extract(value,'$.target_id') target_id,json_extract(value,'$.reason') reason,
 json_extract(value,'$.review_date') review_date,json_extract(value,'$.review_trigger') review_trigger,
 json_extract(value,'$.active') active
 FROM preferences WHERE name GLOB 'hold_v1.*';
CREATE VIEW job_holds AS
 SELECT j.id job_id,j.company_id,h.scope,h.reason,h.review_date,h.review_trigger,h.rule_id
 FROM jobs j JOIN hold_rules h ON h.active=1 AND
 ((h.scope='company' AND j.company_id=h.target_id) OR (h.scope='role' AND j.id=h.target_id))
 WHERE j.queue!='history' AND j.state NOT IN ('Closed','Excluded','Applied')
 AND NOT EXISTS(SELECT 1 FROM applications a WHERE a.job_id=j.id)
 UNION ALL
 SELECT j.id,j.company_id,'role','duplicate_review',NULL,'Verify prior application and listing IDs',NULL
 FROM jobs j WHERE j.state IN ('Hold','Held') AND j.queue!='history'
 AND NOT EXISTS(SELECT 1 FROM hold_rules h WHERE h.active=1 AND
 ((h.scope='company' AND j.company_id=h.target_id) OR (h.scope='role' AND j.id=h.target_id)))
 AND NOT EXISTS(SELECT 1 FROM applications a WHERE a.job_id=j.id);

CREATE TABLE receipts(request_id TEXT PRIMARY KEY, digest TEXT NOT NULL, receipt TEXT NOT NULL);
CREATE UNIQUE INDEX one_active_base ON bases(family) WHERE active=1;
CREATE TRIGGER freeze_approval BEFORE UPDATE ON approvals WHEN NEW.payload<>OLD.payload OR NEW.job_id<>OLD.job_id OR NEW.action<>OLD.action OR NEW.shown_at<>OLD.shown_at OR OLD.used_at IS NOT NULL OR (OLD.approved_at IS NOT NULL AND (NEW.approved_at IS NOT OLD.approved_at OR NEW.user_evidence IS NOT OLD.user_evidence)) BEGIN SELECT raise(ABORT,'Create a new preview'); END;
PRAGMA user_version=2;
