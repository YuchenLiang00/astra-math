"""从同一份题库生成 Markdown 和带页码及跳转链接的 PDF。"""
import argparse,base64,html,os,re,tempfile
from pathlib import Path
from collections import Counter
import fitz
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser()
ap.add_argument('--logo',type=Path)
ap.add_argument('--out',type=Path,default=root/'books')
args=ap.parse_args()
out=args.out.resolve()
out.mkdir(parents=True,exist_ok=True)
if args.logo and out==(root/'books').resolve():
    ap.error('请指定独立的 --out 目录保存带标志的版本')
subjects={
'calculus':('高等数学','Calculus','高等数学按同济大学数学科学学院《高等数学》第八版上、下册的章节顺序编排，第四章另设两组加练。题目独立编写，未收录教材原题。'),
'linear':('线性代数','Linear Algebra','向量默认按列理解。矩阵、向量空间均取实数域，除非另有说明。记号 r 表示矩阵的秩。'),
'geometry':('解析几何','Analytic Geometry','默认采用直角坐标系，长度取欧氏距离。未指定范围的直线参数遍历全体实数，角度默认用弧度表示。'),
'statistics':('概率论与数理统计','Probability and Mathematical Statistics','默认随机样本为独立同分布。D 表示方差，正态分布的第二个参数是方差，Φ 表示标准正态分布函数，样本方差采用 n−1 作分母。')}
stars=['直接使用定义、公式或一次基本运算。','先识别教材常用题型，再完成一到两步变换。','需要自己选择方法，或把两项知识结合起来。','需要讨论参数、补全边界或构造中间量。','需要独立构造论证，并说明必要性、最优性或取等条件。']
def parse(name):
    units=[]
    for line in (root/'data'/f'{name}.txt').read_text().splitlines():
        if line.startswith('#'):
            units.append((line[1:],[]))
        elif line:
            k,rest=line.split(' ',1)
            q,a=re.split(r'(?<=[？。])\|',rest,maxsplit=1)
            assert 1<=int(k)<=5 and all(s.count('$')%2==0 for s in (q,a))
            units[-1][1].append((int(k),q,a))
    assert all(len(u)==(10 if t.startswith('期末') else 4) for t,u in units)
    return units
def math(s):
    return re.sub(r'\$([^$]+)\$([。，、？！])?',lambda m:'<span class="formula"><i>'+html.escape(m[1])+'</i>'+(m[2] or '')+'</span>',s)
def build(name,meta,browser):
    course,en,note=meta
    cn=course+'习题 GPT精选'
    eng='GPT-Selected Problems in '+en
    author='Looogan × GPT 6.3 Astra'
    units=parse(name)
    count=Counter(k for t,u in units for k,q,a in u)
    logo=''
    if args.logo:
        url='data:image/svg+xml;base64,'+base64.b64encode(args.logo.read_bytes()).decode()
        logo=f'<img width="210" alt="OpenAI" src="{url}">'
    else:
        logo='<div class="series">ASTRA</div>'
    md=[logo if args.logo else 'Astra 精选习题集','# '+cn,eng,author,'## 版权说明']
    pages=[];toc=[]
    def page(tag,body,book,level=1):
        n=len(pages)+1
        if book:toc.append([level,book,n])
        side='left' if n%2==0 else 'right'
        head='' if n==1 else f'<header class="{side}">{cn if n%2 else "GPT 6.3 Astra"}</header><footer>{n}</footer><small class="{side}">Looogan</small>'
        pages.append(f'<main class="{tag}" id="p{n}">{head}<section>{body}</section></main>')
    page('cover',f'{logo}<h1>{cn}</h1><div class="en">{eng}</div><div class="by">{author}</div>','封面')
    legal=['Astra 精选习题集　第一版　2026 年 12 月','© 2026 Looogan　保留依法享有的权利。','本册由 Looogan 策划，使用生成式人工智能辅助编写与排版。封面署名说明创作工具，项目独立制作，未经 OpenAI、教材编者或出版社官方背书。',note,'允许为个人非商业学习下载、打印、批注和保留副本。欢迎分享项目原始链接。讨论具体题目时可少量节选，请注明 Looogan、册名和题号。','除法律另有规定、平台条款另有约定或另获授权外，不许可整册转载、去署名再发布、批量搬运、售卖、付费资料包收录或对外发行改编本。','本声明仅及依法受保护的表达、选择与编排，不主张独占数学事实、公式和方法。第三方名称及标志的权利归原权利人所有。完整许可见项目 LICENSE。','如发现错题，请在项目 Issues 中注明册名、题号及推导依据。']
    page('rights','<h2>版权说明</h2>'+''.join('<p>'+s+'</p>' for s in legal),'版权说明')
    md+=legal+['## 目录','| 专题 | 题目页 | 解答页 |\n|---|---:|---:|']
    blocks=[]
    for idx,(t,qs) in enumerate(units):
        exam=t.startswith('期末')
        for j in range(0,len(qs),5):
            tag=('AB'[idx-len(units)+2] if exam else f'{idx+1:02d}')
            if t.startswith('四科联读'):
                tag='X'
            elif name=='calculus' and not exam and idx>=4:
                tag={4:'04A',5:'04B'}.get(idx,f'{idx-1:02d}')
            blocks.append((idx,t,qs[j:j+5],j,tag))
    start=5;off=len(blocks)
    rows=[];mdrows=[]
    for b,(ix,t,qs,j,tag) in enumerate(blocks):
        if j:continue
        p=start+b
        rows.append(f'<div class="row"><span>{tag}</span><span>{t}</span><a href="#p{p}">{p}</a><a href="#p{p+off}">{p+off}</a></div>')
        mdrows.append(f'| {tag}　{t} | [{p}](#q{tag}) | [{p+off}](#a{tag}) |')
    page('index','<h2>目录</h2><div class="row"><b></b><b>专题</b><b>题目</b><b>解答</b></div>'+''.join(rows)+'<p>第 4 页　难度与自测方法</p>','目录')
    md+=['\n'.join(mdrows),'## 难度与自测方法']
    guide=['每题的星数反映预计思考难度，与分值无关。星级为编写时的判断，未按真实考试得分率校准。','先独立完成一、二星题，隔一天不看答案再做错题。两次都能写清关键步骤后，再进入三星综合题。四、五星留作拓展。','A 卷限时 90 分钟，B 卷限时 120 分钟。每卷 10 题，每题 10 分。建议按方法与条件 3 分、推导 5 分、结论 2 分自评，等价解法同样计分。','PDF 中点击题号可往返题解。四册的 X.01 至 X.04 使用同一组背景，可按相同编号对读。']
    lines=['★'*(j+1)+'　'+v for j,v in enumerate(stars)]
    page('guide','<h2>难度与自测方法</h2><p>'+guide[0]+'</p>'+''.join(f'<div class="level"><b>{"★"*k}</b><span>{stars[k-1]}</span></div>' for k in range(1,6))+'<p>本册共 '+str(sum(count.values()))+' 题。按一星至五星统计，分别为 '+'、'.join(str(count[j]) for j in range(1,6))+' 题。</p>'+''.join(f'<p>{s}</p>' for s in guide[1:]),'难度与自测方法')
    md+=lines+guide
    for mode,part,delta in [('q','题目',off),('a','解答',-off)]:
        toc.append([1,part,len(pages)+1])
        md+=['# '+part]
        for b,(ix,t,qs,j,tag) in enumerate(blocks):
            exam=t.startswith('期末')
            head=t if exam else tag+'　'+t
            info=(('90' if tag=='A' else '120')+' 分钟　满分 100 分　每题 10 分　'+('下半卷' if j else '上半卷')) if exam else ''
            if not j:md+=[f'<a id="{mode}{tag}"></a>',f'## {part}　{head}']+([info.split('　上半卷')[0]] if exam else [])
            body=f'<h2>{head}</h2><div class="sub">{part}　{info}</div><div class="set">'
            for k,(lev,q,a) in enumerate(qs,j+1):
                ident=f'{tag}.{k:02d}'
                text=q if mode=='q' else a
                rate='★'*lev
                body+=f'<article><div><a href="#p{len(pages)+1+delta}">{ident}</a><span class="rate">{rate}</span></div><p>{math(text)}</p></article>'
                md+=[f'**{ident}　{rate}**　{text}']
            page(mode,body+'</div>',None if j else head,2)
    (out/f'{name}.md').write_text('\n\n'.join(md)+'\n')
    path=(root/'node_modules/katex/dist').as_uri()
    markup=f'<!doctype html><meta charset=utf-8><link rel="stylesheet" href="{path}/katex.min.css"><script src="{path}/katex.min.js"></script><style>{(root/"tools/style.css").read_text()}</style>'+''.join(pages)
    with tempfile.TemporaryDirectory() as td:
        fn=Path(td)/'book.html';fn.write_text(markup)
        p=browser.new_page()
        p.goto(fn.as_uri());p.emulate_media(media='print')
        checks=p.evaluate('''async()=>{
        for(const i of document.querySelectorAll('i'))katex.render(i.textContent,i,{output:'html',strict:false})
        await document.fonts.ready
        let en=document.querySelector('.en'),cn=document.querySelector('h1')
        en.style.transform='scaleX('+cn.offsetWidth/en.offsetWidth+')'
        let err=[]
        for(const m of document.querySelectorAll('main')){
         let set=m.querySelector('.set')
         if(set){let font=17;while(set.scrollHeight>set.clientHeight+1&&font>13){font-=.5;set.style.fontSize=font+'px'}}
         for(let el of m.querySelectorAll('section,.set,article,p')){
           if(el.scrollWidth>el.clientWidth+3||el.tagName!='P'&&el.scrollHeight>el.clientHeight+4)err.push([m.id,el.tagName,el.scrollWidth-el.clientWidth,el.scrollHeight-el.clientHeight])
         }
        }
        return [err,cn.getBoundingClientRect().width,en.getBoundingClientRect().width,!!window.katex]
        }''')
        print(name,len(pages),count,checks,flush=True)
        assert not checks[0] and abs(checks[1]-checks[2])<1.5
        pdf=Path(td)/'draft.pdf'
        p.pdf(path=str(pdf),prefer_css_page_size=True,print_background=True)
        p.close()
        d=fitz.open(pdf)
        assert len(d)==len(pages)
        d.set_toc(toc)
        d.set_metadata({'author':author,'title':cn,'subject':'Astra 精选习题集'})
        d.save(out/f'{name}.pdf',garbage=4,deflate=True)
        d.close()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--no-sandbox'])
    for name,meta in subjects.items():build(name,meta,browser)
    browser.close()
