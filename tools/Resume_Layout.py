"""Render approved resume content with ReportLab, then test the finished PDF.
Requires Python 3.10+, reportlab, pymupdf, numpy and Liberation Sans.
Run python Resume_Layout.py --test or python Resume_Layout.py resume.pdf
Run python Resume_Layout.py --regression Resume_Font_and_Title_QA.pdf to replay
the original 14 samples. Do not use this mode to approve final applications.
Before review run python Resume_Layout.py --measure content.json
Read attempts in descending size order. Height includes estimated outer ink.
Adjustment and approximate lines indicate how much to cut for overflow or
restore for sparse content at the spacing limits. Blocked rows need editing.
Only after explicit approval of the reviewed content and size run
python Resume_Layout.py --generate content.json output.pdf DRAFT_SHA256 SIZE --gate PRIVATE_RUN.json --feedback PRIVATE_FEEDBACK.json
Reopen a copy with --verify instead of --generate and the same arguments.
The digest detects changes. It cannot establish consent or factual accuracy.
Input keys: name, contact ("location | email | phone | LinkedIn"), linkedin (URL),
summary, skills (list of "Label: items" including certifications), roles (ordered
list of objects with company, title, location, date and groups). Each group
has a heading (blank is allowed) and a list of bullets. Education is a list
of [school, description, date] triples. Use empty strings for missing fields.
Provide pdf_title for the PDF metadata. Only approved text is rendered.
"""
from pathlib import Path
from io import BytesIO
import os, re, sys, json, hashlib, math
from functools import lru_cache
import fitz
import numpy as np
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

DIR = next((d for d in [Path(os.getenv("LIBERATION_SANS_DIR", "fonts")), Path(__file__).resolve().parent.parent/"fonts",Path("/usr/share/fonts/truetype/liberation"),Path("/usr/share/fonts/truetype/liberation2")] if (d/"LiberationSans-Regular.ttf").exists()), Path("fonts"))
for key, style in zip("rbi", ("Regular", "Bold", "Italic")):
    pdfmetrics.registerFont(TTFont(key, str(DIR / f"LiberationSans-{style}.ttf")))
@lru_cache(maxsize=32768)
def width(text, size, face='r'):
    return pdfmetrics.stringWidth(text, face, size)

def clean(s):
    return ' '.join(s.split())

def wrap(text, limit, pt):
    lines = []
    for word in text.split():
        if width(word, pt) > limit:
            raise ValueError(f"Unbreakable word exceeds {limit} pt")
        if lines and width(lines[-1]+' '+word, pt) <= limit:
            lines[-1] += ' '+word
        else:
            lines.append(word)
    if not lines:
        raise ValueError("Empty paragraph")
    return lines

def margin(p, sample=False):
    # Measure visible ink in a 288 dpi proof. Ignore the review folio on old test pages.
    pix = p.get_pixmap(matrix=fitz.Matrix(4,4), colorspace=fitz.csGRAY, alpha=False, annots=False)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width)
    if sample:
        y = np.nonzero((a[:,4*32:4*580] < 224).any(axis=1))[0]
        y = y[(y>=4*20)&(y<4*(p.rect.height-18 if p.rect.height>792 else 792))]
    else:
        y = np.nonzero((a<224).any(axis=1))[0]
    return float(y.min()/4), float(792-(y.max()+1)/4)

def rows(p, sample=False):
    out = {}
    for block in p.get_text('dict')['blocks']:
        for line in block.get('lines',[]):
            for s in line['spans']:
                x,y = s['origin']
                if sample and (y<20 or y>p.rect.height-10):
                    continue
                if s['text'].strip():
                    out.setdefault(round(y,2),[]).append(s)
    return [sorted(out[y],key=lambda s:s['origin'][0]) for y in sorted(out)]

def inspect_page(p, sample=False):
    lines=rows(p,sample)
    paras=[]
    summary=False
    for row in lines:
        s=row[0]
        if s['text']=='SUMMARY':
            summary=True
            paras.append(('summary',544,[]))
        elif s['text']=='SKILLS':
            summary=False
        elif summary:
            paras[-1][2].append(s)
        elif s['text'].strip()=='•':
            paras.append(('bullet',527,[row[1]]))
        elif s['text'].startswith('•'):
            paras.append(('bullet',527,[dict(s,text=s['text'][1:].strip())]))
        elif abs(s['origin'][0]-51)<.1:
            paras[-1][2].append(s)
    errors=[]
    for k,limit,spans in paras:
        for a,b in zip(spans,spans[1:]):
            prev=clean(a['text'])
            nxt=b['text'].split()[0]
            extra=limit-width(prev+' '+nxt,a['size'])
            if extra >= -1e-5:
                errors.append((k,prev[-25:],nxt,round(extra,2)))
    top,bottom=margin(p,sample)
    if not paras or not paras[0][2] or len(paras)==1:
        raise ValueError("Expected summary and work experience bullets")
    if sum(r[0]['text'].startswith('•') for r in lines)!=len(paras)-1:
        raise ValueError("Unrecognized bullet formatting")
    return dict(top=top,bottom=bottom,rows=len(lines),paragraph_lines=sum(len(a) for _,_,a in paras),
                early=errors)

def check(doc, expected=None):
    if len(doc)!=1 or any(box!=fitz.Rect(0,0,612,792) for box in [doc[0].rect,doc[0].mediabox,doc[0].cropbox]):
        raise ValueError("Expected exactly one US Letter page")
    p=doc[0]
    stats=inspect_page(p)
    if stats['early']:
        raise ValueError(f"Premature line breaks: {stats['early']}")
    if stats['top']!=36 or stats['bottom']!=36:
        raise ValueError(f"Visible margins: {stats['top']}, {stats['bottom']}")
    lines=rows(p)
    sizes=set()
    for previous,current in zip(lines,lines[1:]):
        a,b=previous[0],current[0]
        if b['origin'][1]-a['origin'][1] < min(a['size'],b['size']):
            raise ValueError("Overlapping rows")
    for row in lines:
        for s in row:
            if s['bbox'][0]<33.9 or s['bbox'][2]>578.1:
                raise ValueError("Outside side margins")
            if abs(s['origin'][0]-51)<.1 or s['text'].startswith('•'):
                sizes.add(s['size'])
        if row[0]['text'].strip()=='•' and abs(row[1]['origin'][0]-51)>.1:
            raise ValueError("Bullet alignment")
    if len(sizes)!=1 or not sizes.issubset({10.5,10,9.5,9}):
        raise ValueError("Inconsistent body text")
    if expected is not None and clean(p.get_text())!=clean(expected):
        raise ValueError("Reading order or text mismatch")
    if {a.get('uri','').split(':')[0] for a in p.get_links()}!={'https','mailto'}:
        raise ValueError("Missing contact links")
    stats['size']=sizes.pop()
    return stats

def regression(path):
    old=fitz.open(path)
    assert len(old)==16
    counts=[]
    for number in range(2,16):
        p=old[number-1]
        stats=inspect_page(p,True)
        errors=stats['early']
        counts.append(len(errors))
        if number in (6,9):
            assert any(x[0]=='summary' for x in errors)
        if number==8:
            assert any(x[1].endswith('Windows') and x[2]=='Server' for x in errors)
        if number==11:
            assert p.rect.height>792 and stats['bottom']<0
        if number in (4,7,10):
            assert stats['bottom']<15
        # Replay each original paragraph with identical font size and column width.
        groups=[]
        insummary=False
        for line in rows(p,True):
            s=line[0]
            if s['text']=='SUMMARY':
                insummary=True
            elif s['text']=='SKILLS':
                insummary=False
            elif insummary:
                if not groups:
                    groups.append((544,s['size'],[]))
                groups[0][2].append(s['text'])
            elif s['text'].startswith('•'):
                groups.append((527,s['size'],[line[-1]['text'].lstrip('• ')]))
            elif abs(s['origin'][0]-51)<.1:
                groups[-1][2].append(s['text'])
        for limit,pt,original in groups:
            joined=clean(' '.join(original))
            revised=wrap(joined,limit,pt)
            assert ' '.join(revised)==joined
            assert all(width(a,pt)<=limit for a in revised)
            assert all(width(a+' '+b.split()[0],pt)>limit for a,b in zip(revised,revised[1:]))
            if number==8 and 'Windows' in joined:
                assert 'Windows Server 2022' in revised[0]
    assert counts==[1,0,3,5,5,0,8,4,4,4,1,2,2,6], counts
    print("14 samples. Original premature breaks:",sum(counts), "After reflow: 0.")

def compose(data, pt):
    """Return ordered rows. The caller owns all content choices, including groups."""
    result=[]
    leading=12.75*pt/10.5
    def add(gap, parts, date='', x=34, rule=False):
        runs=[]
        for t,face,sz,url in parts:
            runs.append((x,t,face,sz,url))
            x+=width(t,sz,face)
        if date:
            right=578-width(date,pt,'i')
            if x+6>right:
                raise ValueError("Date collision on "+parts[0][0])
            runs.append((right,date,'i',pt,None))
        if x>578.01:
            raise ValueError("Row too wide: "+parts[0][0])
        result.append((gap,runs,rule))
    def span(t,face='r',size=pt,url=None):
        return (t,face,size,url)
    def section(label):
        add(20,[span(label,'b',11.25)],rule=True)
    def center(gap,parts):
        add(gap,parts,x=306-sum(width(t,s,f) for t,f,s,u in parts)/2)
    center(0,[span(data['name'],'b',14)])
    loc,email,phone,link=data['contact'].split(' | ')
    sep='   |   '
    center(16.5,[span(loc+sep,'r',10.5),span(email,'r',10.5,'mailto:'+email),
                 span(sep+phone+sep,'r',10.5),span(link,'r',10.5,data['linkedin'])])
    section("SUMMARY")
    for i,t in enumerate(wrap(data['summary'],544,pt)):
        add(leading if i else 16.6,[span(t)])
    section("SKILLS")
    for i,skill in enumerate(data['skills']):
        key,value=clean(skill).split(': ',1)
        add(leading+.6 if i else 16.6,[span(key+':','b'),span(' '+value)])
    section("WORK EXPERIENCE")
    for i,job in enumerate(data['roles']):
        add(leading+6 if i else 16.6,[span(job['company'],'b'),span(', '),
            span(job['title'],'i'),span(', '+job['location'])],job['date'])
        if not job['groups']:
            raise ValueError("Empty role")
        for j,group in enumerate(job['groups']):
            if not group['bullets']:
                raise ValueError("Empty subsection")
            if group.get('heading'):
                add(leading+(3.8 if j else 2.5),[span(group['heading'],'b')],x=39)
            for bullet in group['bullets']:
                for n,t in enumerate(wrap(bullet,527,pt)):
                    add(leading if n else leading+1.85,[span(t)],x=51)
                    if not n:
                        result[-1][1].insert(0,(39,'•','r',pt,None))
    section("EDUCATION")
    for i,(school,desc,date) in enumerate(data['education']):
        parts=[span(school,'b'),span(', '+desc)] if school else [span(desc)]
        add(leading+.6 if i else 16.6,parts,date)
    return result

SIZES = (10.5, 10, 9.5, 9)
MIN_SCALE, MAX_SCALE = .965, 1.065

def fingerprint(data):
    """Identify ordered content, contact destinations and title across handoffs."""
    payload = json.dumps(data, sort_keys=True, ensure_ascii=False,
                         separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()

def line_report(data, pt):
    def paragraph(s, limit):
        lines = wrap(s, limit, pt)
        return dict(lines=len(lines), one_word_end=len(lines)>1 and len(lines[-1].split())==1, last_line_percent=round(100*width(lines[-1],pt)/limit,1))
    roles = []
    for i,job in enumerate(data['roles'],1):
        bullets = [paragraph(b,527) for g in job['groups'] for b in g['bullets']]
        headings = sum(bool(g.get('heading')) for g in job['groups'])
        roles.append(dict(position=i, company=job['company'], headings=headings,
                          rows=1+headings+sum(b['lines'] for b in bullets), bullets=bullets))
    summary = paragraph(data['summary'],544)
    alerts = ['summary'] if summary['one_word_end'] else []
    for role in roles:
        for n, bullet in enumerate(role['bullets'], 1):
            if bullet['one_word_end']:
                alerts.append(f"role {role['position']} bullet {n}")
    return dict(summary=summary, roles=roles, one_word_ends=alerts)

def measure(data):
    """Use the renderer's actual rows without creating a PDF. Ink margins need final proof."""
    if not all(data.get(k) for k in ('name','summary','contact','linkedin','skills','roles','education','pdf_title')):
        raise ValueError("Missing or empty resume section")
    attempts = []
    chosen = None
    for pt in SIZES:
        item = dict(size=pt)
        attempts.append(item)
        try:
            layout = compose(data,pt)
            total = sum(gap for gap,*_ in layout)
            available = 756-pt*.21-46.325
            scale = available/total
            delta = total-available
            limits = total-available/MIN_SCALE if scale<MIN_SCALE else (
                     total-available/MAX_SCALE if scale>MAX_SCALE else 0)
            status = 'overflow' if limits>0 else 'sparse' if limits<0 else 'fits'
            item.update(status=status, rows=len(layout), spacing_scale=round(scale,5),
                        estimated_height_pt=round(720+delta,2), adjustment_pt=round(abs(limits),2),
                        approximate_lines=math.ceil(abs(limits)/(12.75*pt/10.5)),
                        **line_report(data,pt))
            if status=='fits' and chosen is None:
                chosen=pt
        except ValueError as exc:
            item.update(status='blocked', reason=str(exc))
    return dict(draft_sha256=fingerprint(data), suggested_size=chosen, attempts=attempts)

def expected_text(layout):
    parts = []
    for _,runs,_ in layout:
        line = ''
        for j,(x,t,*_) in enumerate(runs):
            if j:
                prev,word,face,size,_ = runs[j-1]
                if x > prev+width(word,size,face)+1:
                    line += ' '
            line += t
        parts.append(line)
    return ' '.join(parts)

def verify_saved(data, path, pt):
    """Check the actual delivery file against its reviewed source, including exact link targets."""
    layout=compose(data,pt)
    with fitz.open(path) as doc:
        stats=check(doc,expected_text(layout))
        p=doc[0]
        expected_links=sorted(url for _,runs,_ in layout for *_,url in runs if url)
        if sorted(a.get('uri','') for a in p.get_links())!=expected_links:
            raise ValueError("Contact link mismatch")
        if stats['size']!=pt or p.get_text().count('•')!=sum(len(g['bullets']) for j in data['roles'] for g in j['groups']):
            raise ValueError("Body size or bullet count mismatch")
        if doc.metadata.get('title')!=data['pdf_title'] or doc.metadata.get('author')!=data.get('author',data['name']):
            raise ValueError("PDF metadata mismatch")
        actual=rows(p)
        if len(layout)!=len(actual):
            raise ValueError("Unexpected row count")
        for (_,runs,rule),row in zip(layout,actual):
            if abs(row[0]['origin'][0]-runs[0][0])>.1:
                raise ValueError("Unexpected row indentation")
            if runs[-1][2]=='i':
                if len(row)<2 or abs(row[-1]['bbox'][2]-578)>.1 or row[-1]['bbox'][0]-row[-2]['bbox'][2]<5.95:
                    raise ValueError("Date alignment or clearance")
        stats.update(draft_sha256=fingerprint(data),file_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest())
        return stats

def handoff(action, source, dest, digest, pt):
    data=json.loads(Path(source).read_text())
    if fingerprint(data)!=digest:
        raise ValueError("Draft changed. Measure, review and confirm this version.")
    if pt not in SIZES or not any(a['size']==pt and a['status']=='fits' for a in measure(data)['attempts']):
        raise ValueError("Selected size did not pass measurement")
    if action=='--generate':
        doc,_=render(data,(pt,))
        with doc, open(dest,'xb') as f:
            f.write(doc.tobytes())
    return verify_saved(data,dest,pt)

def draw(layout, title, first, last, author='Applicant'):
    total=sum(gap for gap,_,_ in layout)
    scale=(last-first)/total
    if not MIN_SCALE<=scale<=MAX_SCALE:
        raise ValueError(f"Natural baseline span {total:.1f} pt, available {last-first:.1f} pt. Review content.")
    stream=BytesIO()
    c=Canvas(stream,pagesize=(612,792))
    c.setTitle(title)
    c.setAuthor(author)
    y=792-first
    for gap, runs, rule in layout:
        y-=gap*scale
        if rule:
            c.setLineWidth(.6)
            c.line(34,y-3.6,578,y-3.6)
        for x,t,f,sz,url in runs:
            c.setFont(f,sz)
            c.drawString(x,y,t)
            if url:
                end=x+width(t,sz,f)
                c.linkURL(url,(x,y-2.3,end,y+9),thickness=0)
                if url.startswith('https:'):
                    c.setLineWidth(.48)
                    c.line(x,y-1.4,end,y-1.4)
    c.showPage()
    c.save()
    return fitz.open(stream=stream.getvalue(),filetype='pdf')

def render(data, sizes=SIZES):
    failures=[]
    for pt in sizes:
        try:
            layout=compose(data,pt)
            first,last=46.325,756-pt*.21
            for _ in range(4):
                doc=draw(layout,data['pdf_title'],first,last,data.get('author',data['name']))
                top,bottom=margin(doc[0])
                if top==bottom==36:
                    break
                first+=36-top
                last+=bottom-36
            stats=check(doc,expected_text(layout))
            stats['spacing_scale']=round((last-first)/sum(g for g,*_ in layout),4)
            return doc,stats
        except ValueError as exc:
            failures.append(f"{pt} pt: {exc}")
    raise ValueError("No accepted layout. "+' | '.join(failures))

def test():
    for pt in [9,9.5,10,10.5]:
        for limit in [527,544]:
            for text in ['Long    phrase\nwith an unexpected break '+('more text '*32),
                         'Tested an example application on Windows Server 2022 with a fictional dataset to check whether the next complete word would fit.']:
                ls=wrap(text,limit,pt)
                assert ' '.join(ls)==clean(text)
                assert all(width(x,pt)<=limit for x in ls)
                assert all(width(a+' '+b.split()[0],pt)>limit for a,b in zip(ls,ls[1:]))
    assert "Windows Server 2022" in wrap(text,527,9)[0]
    for v in ([(800,[],False)],[(200,[],False)]):
        try:
            draw(v,'Test',46,754)
        except ValueError:
            continue
        raise AssertionError("Out-of-range spacing accepted")
    print("Wrap and spacing tests passed.")

    # Synthetic measurements exercise the same geometry as live drafts.
    fixture=dict(name='Sample Candidate',contact='City | sample@example.org | 000 | LinkedIn',
                 linkedin='https://www.linkedin.com/in/example/',summary='Product manager.',
                 skills=['Tools: SQL'],education=[['College','MS','2020']],
                 pdf_title='Layout fixture',roles=[dict(company='Firm',title='Manager',
                 location='City',date='2021',groups=[dict(heading='',bullets=['Built a tool.'])])])
    bullets=fixture['roles'][0]['groups'][0]['bullets']
    assert all(x['status']=='sparse' for x in measure(fixture)['attempts'])
    bullets.extend(['Delivered the pilot.']*35)
    info=measure(fixture)
    assert info['suggested_size'] and fingerprint(fixture)==info['draft_sha256']
    assert info['attempts'][0]['roles'][0]['rows']==37
    bullets.reverse()
    assert fingerprint(fixture)!=info['draft_sha256']
    bullets.extend(['Deployed another release.']*40)
    assert all(x['status']=='overflow' and x['approximate_lines']>0 for x in measure(fixture)['attempts'])
    fixture['roles'][0]['title']='Long title '*30
    assert all(x['status']=='blocked' for x in measure(fixture)['attempts'])
    print("Measurement, content identity and fit tests passed.")

if __name__=='__main__':
    from jobsnob_home import cli_paths
    cli_paths()
    if sys.argv[1:]==['--test']:
        test()
    elif len(sys.argv)==3 and sys.argv[1]=='--regression':
        regression(sys.argv[2])
    elif len(sys.argv)==3 and sys.argv[1]=='--measure':
        report=measure(json.loads(Path(sys.argv[2]).read_text()))
        print(json.dumps(report,ensure_ascii=False))
        if report['suggested_size'] is None:
            sys.exit(2)
    elif len(sys.argv)>=6 and sys.argv[1] in ('--generate','--verify'):
        from application_gates import render_guard
        render_guard(sys.argv[6:],sys.argv[4],sys.argv[5])
        print(json.dumps(handoff(*sys.argv[1:5],float(sys.argv[5]))))
    elif len(sys.argv)==2 and not sys.argv[1].startswith('--'):
        print(check(fitz.open(sys.argv[1])))
    else:
        sys.exit(__doc__)
