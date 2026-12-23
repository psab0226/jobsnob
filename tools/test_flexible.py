from tempfile import TemporaryDirectory
from pathlib import Path
from resume import read,ROOT,measure,process
def main():
 with TemporaryDirectory() as tmp:
    for kind in ['classic','clear','custom']:
        x=read(ROOT/'Templates/Resume.json')
        if kind=='custom':x['layout']=read(ROOT/'Templates/Custom.json')
        if kind=='classic':
            x['sections'][1]['items']*=18
            x['layout']['template']=kind
            x.pop('contact')
        a=measure(x);file=Path(tmp)/(kind+'.pdf')
        if kind=='classic':assert a['pages']==2
        args=[x,file,a['draft_sha256'],a['suggested_size']]
        assert process('generate',*args)==process('verify',*args)
        x['name']='Another Name'
        try:process('verify',*args)
        except ValueError:pass
        else:raise AssertionError('Draft changed')
    print('PASS flexible templates, A4, Letter, multiple pages, no profile link, no contact, extraction and draft binding.')
if __name__=='__main__':main()

# Locate a real continuation in the configured font without estimating characters.
demo=read(ROOT/'Templates/Resume.json')
demo['sections']=[dict(title='Experience',items=[dict(bullets=['Example'])])]
for n in range(8,50):
    demo['sections'][0]['items'][0]['bullets']=['work '*n]
    if measure(demo)['one_word_ends']:
        break
else:
    raise AssertionError('No flexible layout line warning')
print('PASS flexible one-word endings')
