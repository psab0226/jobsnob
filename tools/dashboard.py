from html import escape
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
import os,tempfile,notices,policy
def refresh(d,p):
    revision,stamp=d.execute("select rev,updated from live_state").fetchone()
    def txt(v):
        if v is None:return '—'
        if isinstance(v,float):return str(Decimal(str(v)).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
        return escape(str(v))
    parts=['''<!doctype html><html lang="en"><meta charset="utf-8"><title>My job search</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<style>body{margin:0;background:#f2f6f6;color:#183944;font:16px/1.45 system-ui}header{background:#133641;color:white;padding:32px 5%}h1{margin:8px 0}main{margin:20px auto;width:90%;max-width:1180px}details{background:white;border:1px solid #cfe0de;border-radius:10px;padding:16px;margin:10px 0}summary{font-size:18px;color:#036359;font-weight:bold;cursor:pointer}div{overflow:auto}table{width:100%;border-collapse:collapse;font-size:14px}td,th{text-align:left;padding:10px;border-bottom:1px solid #eee;vertical-align:top;min-width:55px;max-width:315px;overflow-wrap:anywhere}th{color:#376479}small{color:#caefd9}</style><header>JOBSNOB<h1>My job search</h1>''',f'<small>Revision {revision} &nbsp; · &nbsp; {txt(stamp)}</small></header><main><p>Reopen or refresh after a change. Ask the assistant to update the tracker or explain a score.</p>']
    parts.append(notices.render(d))
    cfg=policy.settings(d)
    parts.append('<p><b>Priority weights</b> · '+txt(' / '.join(str(k)+'%' for k in cfg['ranking']['priority']))+' · Fit / goals / feasibility / pay / urgency. Reviewer fit is diagnostic only.</p>')
    parts.append('<p><b>Enabled sources</b> · '+txt(', '.join(k for k,v in cfg['sources'].items() if v['enabled']))+'</p>')
    def table(title,query,cols,opened=False):
        data=list(d.execute(query))
        parts.append('<details'+(' open' if opened else '')+'><summary>'+title+' &nbsp; '+str(len(data))+'</summary>')
        if data:
            parts.append('<div><table><thead><tr>'+''.join('<th>'+c+'</th>' for c in cols.split('|'))+'</tr></thead><tbody>')
            for r in data:parts.append('<tr>'+''.join('<td>'+txt(v)+'</td>' for v in r)+'</tr>')
            parts.append('</tbody></table></div>')
        else:parts.append('<p>No records yet.</p>')
        parts.append('</details>')
    for title,q in [('Next jobs','main'),('United States','US'),('India','India')]:
        if q!='main' and q not in policy.settings(d)['ranking']['regions'] and not d.execute('select 1 from next_jobs where queue=?',(q,)).fetchone():continue
        table(title,"select n.rank,n.job_id,n.company,n.title,n.location,n.fit,n.reviewer,n.career,n.priority,json_extract(s.review,'$.reason'),json_extract(s.review,'$.gap'),n.notes from next_jobs n join scores s on s.id=n.score_id where n.queue='"+q+"' order by rank","Rank|ID|Company|Role|Location|Fit|Reviewer|Goals|Priority|Why|Check first|Notes",q=='main')
    table('On hold','select distinct p.company,p.title,h.scope,h.reason,h.review_date,h.review_trigger from job_holds h join pipeline p using(job_id)','Company|Role|Scope|Reason|Review|Trigger')
    table('Pending and deferred',"select job_id,company,title,location,state,notes from pipeline where (queue in ('deferred','pending') or state='Pending') and state!='Held'",'ID|Company|Role|Location|Status|Notes')
    table('Applications','select application_id,company,title,applied_date,status,status_date from application_history order by applied_date desc','ID|Company|Role|Applied|Outcome|Updated',True)
    table('Favorite employers','select c.name,f.why from favorites f join companies c on f.company_id=c.id','Company|Interest')
    table('Résumé checks','select job_id,family,step,agent,result,tags from resume_agent_calls order by called_at desc','Job|Base|Step|Role|Result|Findings')
    table('Recurring edits','select s.family,s.change,count(distinct a.job_id),s.decision from signals s left join resume_changes r on r.signal_id=s.id left join applications a on a.id=r.application_id group by s.id','Family|Change|Openings|Decision')
    parts.append('</main></html>')
    body=''.join(parts)
    dest=p/'Dashboard.html'
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=p,delete=False) as f:f.write(body)
    os.replace(f.name,dest)
    if dest.read_text(encoding='utf-8')!=body:raise RuntimeError('Dashboard refresh failed')
