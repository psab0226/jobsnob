"""Flexible, ordered résumé. Use measure, generate and verify. See guide/Markets.md."""
import sys,re,os,json,math,hashlib,unicodedata
from pathlib import Path
from io import BytesIO
import fitz
from reportlab.lib.pagesizes import A4,letter
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from policy import ROOT,need,read,digest
os.umask(0o077)
for key,suffix in [('Body','Regular'),('Strong','Bold')]:
    pdfmetrics.registerFont(TTFont(key,str(ROOT/'fonts'/('LiberationSans-'+suffix+'.ttf'))))
def layout(x, endings=None):
    need(x.get('name') and x.get('sections') and x.get('pdf_title'),'Name, sections and document title required')
    opts=x['layout'];kind=opts['template']
    need(kind in ['classic','clear','custom'],'Confirm the layout template')
    style=dict(name_pt=19,heading_pt=12,margin=38,body_pt=10.5,line_spacing=1.32,align='left',accent='#105949',rules=True)
    if kind=='classic':style.update(align='center',accent='#171717',rules=False,margin=44)
    need(set(opts)<=set(style)|{'paper','template','max_pages'},'Unrecognized layout option')
    style.update(opts)
    w,h={'A4':A4,'Letter':letter}[opts['paper']]
    m=style['margin'];pt=style['body_pt'];gap=style['line_spacing']
    need(30<=m<=80 and pt in (9,9.5,10,10.5) and 1.22<=gap<=1.7 and 13<=style['name_pt']<=24 and 11<=style['heading_pt']<=16 and opts['max_pages'] in (1,2,3),'Invalid margin, size, spacing or page limit')
    need(re.fullmatch('#[0-9a-fA-F]{6}',style['accent']) and style['align'] in ('center','left'),'Check style')
    pages=[[]];y=m
    def length(t,f,z):return pdfmetrics.stringWidth(t,f,z)
    def wrap(t,font,size,indent=0):
        need(isinstance(t,str) and t.strip(),'Blank text. Remove unused blocks.')
        t=' '.join(t.split())
        need(all(ord(c) in pdfmetrics.getFont(font).face.charWidths for c in t),'Unsupported character. Choose a compatible font and renderer before proceeding.')
        need(not any(unicodedata.bidirectional(c) in ('R','AL') for c in t),'Use a renderer with right-to-left shaping for this language.')
        result=[];s=''
        for word in t.split():
            need(length(word,font,size)<=w-2*m-indent,'Unbreakable line. Use a short link label.')
            if length((s+' '+word).strip(),font,size)>w-2*m-indent:result.append(s);s=''
            s=(s+' '+word).strip()
        return result+[s]
    def block(t,f='Body',z=pt,space=3,keep=0,link=None,center=False,head=False,bullet=False):
        nonlocal y
        lines=wrap(t,f,z,12 if bullet else 0)
        height=len(lines)*z*gap
        if y+space+height+keep>h-m and pages[-1]:
            pages.append([]);y=m
        need(y+space+height+keep<=h-m,'Block too long. Split the item.')
        y+=space
        if (endings is not None and len(lines)>1 and len(lines[-1].split())==1
                and not head and not link):
            endings.append(dict(page=len(pages), row=len(pages[-1])+len(lines)))
        for k,line in enumerate(lines):
            text=('•  ' if bullet and not k else '')+line
            xpos=(w-length(text,f,z))/2 if center else m+(12 if bullet and k else 0)
            pages[-1].append([xpos,y+z,text,f,z,link,head and k==len(lines)-1])
            y+=z*gap
    center=style['align']=='center'
    block(x['name'],'Strong',style['name_pt'],0,center=center)
    for c in x.get('contact',[]):
        c={'text':c} if type(c)==str else c
        url=c.get('url')
        if url:need(re.fullmatch(r'(https://[^\s]+|mailto:[^\s@]+@[^\s@]+|tel:[+0-9-]+)',url),'Invalid contact link')
        block(c['text'],z=pt,space=1,link=url,center=center)
    for section in x['sections']:
        need(section.get('items'),'Empty section')
        def first(item):
            if item.get('text'):return item['text'],False
            if item.get('bullets'):return item['bullets'][0],True
            raise ValueError('Add text or bullets to each entry')
        def reserve(item):
            a,b=first(item)
            return 3+len(wrap(a,'Body',pt,12 if b else 0))*pt*gap
        top=section['items'][0]
        more=reserve(top)+(7+len(wrap(top['heading'],'Strong',pt))*pt*gap if top.get('heading') else 0)
        block(section['title'],'Strong',style['heading_pt'],11,more,head=True)
        for item in section['items']:
            first(item)
            if item.get('heading'):block(item['heading'],'Strong',pt,7,reserve(item))
            if item.get('text'):block(item['text'])
            for line in item.get('bullets',[]):block(line,bullet=True)
    need(len(pages)<=opts['max_pages'],f"Needs {len(pages)} pages. Revise content or get approval for a new page limit.")
    return (w,h),pages,style
def measure(data):
    ends=[]
    size,pages,style=layout(data,ends)
    return dict(one_word_ends=ends, draft_sha256=digest(data),suggested_size=style['body_pt'],pages=len(pages),rows=[len(rows) for rows in pages],template=style['template'],paper=style['paper'],remaining_points=[round(size[1]-style['margin']-rows[-1][1],1) for rows in pages])
def process(action,data,dest,h,pt):
    need(action in ('generate','verify'),'Choose generate or verify')
    result=measure(data)
    need(result['draft_sha256']==h and result['suggested_size']==float(pt),'Content, links or layout changed. Recheck review and approval.')
    paper,pages,sty=layout(data);w,height=paper
    if action=='generate':
        buf=BytesIO();can=Canvas(buf,pagesize=paper,invariant=1)
        can.setAuthor(data.get('author',data['name']));can.setTitle(data['pdf_title'])
        for rows in pages:
            for x,y,t,f,z,url,head in rows:
                can.setFillColor(sty['accent'] if url or head else '#171f25')
                can.setFont(f,z);can.drawString(x,height-y,t)
                if head and sty['rules']:
                    can.setStrokeColor(sty['accent']);can.setLineWidth(.5);can.line(sty['margin'],height-y-3,w-sty['margin'],height-y-3)
                if url:can.linkURL(url,(x,height-y-2,x+pdfmetrics.stringWidth(t,f,z),height-y+z),relative=0)
            can.showPage()
        can.save()
        with open(dest,'xb') as out:out.write(buf.getvalue())
    with fitz.open(dest) as doc:
        need(len(doc)==len(pages) and doc.metadata['title']==data['pdf_title'] and doc.metadata['author']==data.get('author',data['name']),'Page count or metadata mismatch')
        for page,rows in zip(doc,pages):
            need(abs(page.rect.width-w)<.1 and abs(page.rect.height-height)<.1,'Wrong paper')
            need(''.join(page.get_text().split())==''.join(''.join(r[2].split()) for r in rows),'Copied text differs')
            need(sorted(l.get('uri','') for l in page.get_links())==sorted(r[5] for r in rows if r[5]),'Link check failed')
            need(all(min(x0,y0,w-x1,height-y1)>=sty['margin']-5 for x0,y0,x1,y1,*_ in page.get_text('words')),'Text outside margins')
    result['file_sha256']=hashlib.sha256(Path(dest).read_bytes()).hexdigest()
    return result
if __name__=='__main__':
    from jobsnob_home import cli_paths
    cli_paths()
    op,file,*args=sys.argv[1:];data=read(file)
    if op=='measure':
        print(json.dumps(measure(data)))
    else:
        from application_gates import render_guard
        dest,h,pt,*gate_args=args
        render_guard(gate_args,h,pt)
        print(json.dumps(process(op,data,dest,h,pt)))
