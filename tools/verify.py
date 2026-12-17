from pathlib import Path
from collections import Counter
import re,sys,fitz
r=Path(__file__).resolve().parents[1]
books=Path(sys.argv[1]) if len(sys.argv)>1 else r/'books'
for key in ['calculus','linear','geometry','statistics']:
    raw=(r/'data'/f'{key}.txt').read_text().splitlines()
    problems=[s for s in raw if not s.startswith('#')]
    md=(books/f'{key}.md').read_text()
    d=fitz.open(books/f'{key}.pdf')
    n=80 if key=='calculus' else 56
    assert len(problems)==n
    assert len([s for s in raw if s.startswith('#期末')])==2
    assert set(s[0] for s in problems)==set('12345')
    assert len(d)==(42 if n==80 else 30)
    assert 'Looogan' not in d[0].get_text(clip=fitz.Rect(300,720,590,840))
    assert '版权说明' in d[1].get_text() and '目录' in d[2].get_text()
    ids=re.findall(r'^\*\*([A-Z0-9]+\.\d\d)　(★+)\*\*',md,re.M)
    assert len(ids)==2*n and ids[:n]==ids[n:] and len(set(a for a,b in ids))==n
    assert all(sum(a.startswith(s+'.') for a,b in ids)==20 for s in ['A','B'])
    assert [len(t) for _,t in ids[:n]]==[int(s[0]) for s in problems]
    for s in problems:
        q,a=re.split(r'(?<=[？。])\|',s[2:],maxsplit=1)
        assert q in md and a in md
    offset=(len(d)-4)//2
    links=0
    for j in range(4,len(d)):
        dest=j+offset if j<4+offset else j-offset
        targets=d[j].get_links()
        assert len(targets) in (4,5) and all(x['page']==dest for x in targets)
        assert 'Looogan' in d[j].get_text()
        links+=len(targets)
    assert links==2*n
    toc=[x['page']+1 for x in d[2].get_links()]
    assert sorted(toc)==sorted(x[2] for x in d.get_toc() if x[0]==2)
    print(f'{key}: {n} questions, {len(d)} pages, {links} bidirectional destinations, {len(toc)} contents links')
