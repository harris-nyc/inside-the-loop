import json,random,sys
from load import *
from theme import *
from playwright.sync_api import sync_playwright
F=str(FONTS)+'/@fontsource-variable/instrument-sans/files/instrument-sans-latin-standard-normal.woff2'
BG='#070B16';INK='#FFFFFF';MUT='#8D9BB4';OFF='#172036';STEEL='#7F93B4';SUN='#FFC931';RED='#FF5D55'
CSS=f'''@font-face{{font-family:S;src:url({F});font-weight:400 700;font-stretch:75% 100%}}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1350px;background:{BG};color:{INK};font-family:S;position:relative;overflow:hidden}}
body>*{{position:absolute}}h1{{left:60px;right:60px;top:56px;font-weight:700;font-stretch:88%;font-size:88px;line-height:1;letter-spacing:-.03em}}
.num{{font-weight:700;font-stretch:80%;letter-spacing:-.045em;line-height:.8;font-variant-numeric:tabular-nums}}.l{{font-size:38px;font-weight:500;color:{MUT};white-space:nowrap}}
.src{{left:60px;right:60px;bottom:40px;font-size:25px;color:{MUT};white-space:nowrap}}canvas{{left:0;top:0}}'''
cards={}
def card(k,body,js,src): cards[k]=f'<!doctype html><meta charset=utf-8><style>{CSS}</style><canvas width=1080 height=1350></canvas>{body}<div class=src>{src}</div><script>const c=document.querySelector("canvas").getContext("2d");{js}</script>'
facts={}
RR='function rr(x,y,w,h,r,f,g){c.fillStyle=f;c.shadowColor=g||"transparent";c.shadowBlur=g?14:0;c.beginPath();c.roundRect(x,y,w,h,r);c.fill()}'
# A confident + right
cf=lambda i,p:float(B[i][p]['p_predicted'])/max(float(B[i][p]['p_all_valid']),1e-9)
ids=mp[:];random.seed(11);random.shuffle(ids)
st=[[int(ok(B,i,p) and cf(i,p)>=.9) for i in ids] for p in(1,3)]
a,b=map(sum,st);facts['sure and right']=(a,b,len(ids))
card('A-lights-on',f'''<h1>Right, and sure of it.</h1>
<div class=num style="left:56px;top:226px;font-size:190px;color:{INK}">{a}</div><div class=num style="left:552px;top:226px;font-size:190px;color:{HOT}">{b}</div>
<div class=l style="left:60px;top:398px">1 loop</div><div class=l style="left:556px;top:398px">3 loops</div>''',
RR+f'''const S={json.dumps(st)};for(let k=0;k<2;k++)for(const on of [0,1])S[k].forEach((v,i)=>{{if(v!=on)return;const x=60+k*496+(i%40)*11.6,y=470+Math.floor(i/40)*11.4;rr(x,y,8.6,8.6,1.8,v?"{SUN}":"{OFF}",v?"rgba(255,201,49,.55)":0)}})''',
f'Same {len(ids):,} MMLU-Pro questions, same model. Lit = right and 90%+ sure.')
# B subjects
S=C.defaultdict(lambda:[0,0])
for i in mp:
    s=QB[i]['task'][8:].replace('_',' ').capitalize();S[s][0]+=ok(B,i,1);S[s][1]+=ok(B,i,3)
R=sorted(S.items(),key=lambda r:r[1][0]-r[1][1]);facts['subjects']=R
rows='';js=RR
for j,(s,(x,y)) in enumerate(R):
    yy=300+j*68;rows+=f'<div class=l style="left:60px;top:{yy-3}px;color:{INK};font-size:33px;font-stretch:80%">{s}</div>'
js+=f'''const R={json.dumps([v for _,v in R])};R.forEach(([a,b],j)=>{{const y=300+j*68;for(let i=0;i<200;i++){{const col=Math.floor(i/4),row=i%4;const x=342+col*13.6,yy=y+row*10.6;rr(x,yy,10,8,1.6,i<a?"{STEEL}":i<b?"{HOT}":"{OFF}",i>=a&&i<b?"rgba(255,201,48,.6)":0)}}}})'''
card('B-every-subject',f'<h1>Smarter in every subject.<br>Nothing was retrained.</h1>{rows}',js,f'<span style="color:{STEEL}">■</span> Right at 1 loop&nbsp;&nbsp; <span style="color:{HOT}">■</span> Added by 3 loops&nbsp;&nbsp;&nbsp; MMLU-Pro, 200 questions each')
# C depth: every speck is a real answer
LL=[1,2,3,5,10]
D8=[[[ok(M,i,p) for i in cell('heist','ordered',k)] for p in LL] for k in range(1,9)]
facts['depth']=[[sum(x) for x in r] for r in D8]
js=f'''const D={json.dumps(D8)};D.forEach((r,k)=>r.forEach((v,q)=>{{v.forEach((o,i)=>{{const x=132+q*180+(i%30)*5.6,y=250+k*112+Math.floor(i/30)*9.8;c.fillStyle=o?"{SUN}":"#141C30";c.fillRect(x,y,4.5,8.2)}})}}))'''
lab=''.join(f'<div class=l style="left:{132+q*180}px;width:167px;text-align:center;top:1156px;font-size:40px;color:{INK};font-weight:600">{p}</div>' for q,p in enumerate(LL))
lab+=''.join(f'<div class=l style="left:60px;top:{250+k*112+26}px;font-size:36px">{k+1}</div>' for k in range(8))
card('C-deeper',f'<h1>More loops. More depth.</h1><div class=l style="left:60px;top:176px;font-size:34px">Steps in the puzzle ↓</div>{lab}<div class=l style="left:132px;width:888px;text-align:center;top:1212px;font-size:34px">Loops</div>',js,'12,000 real one-token answers. Lit = right. Clues in order. Trained on 1–5 loops.')
# D skyline
def sky(p): return sorted(((v[p][1],v[p][2]) for v in T.values()),reverse=True)
js=RR;P3={p:sky(p) for p in(1,3)};facts['tokens']={p:(sum(t for t,_ in P3[p]),sum(k for _,k in P3[p]),sum(v[p][0] for v in T.values())) for p in(1,3)}
js+=f'''const K={json.dumps([P3[1],P3[3]])};K.forEach((s,k)=>{{const base=k?1230:745,H=370;s.forEach(([t,cap],i)=>{{const h=t/16384*H;c.fillStyle=cap?"{RED}":k?"{SUN}":"{STEEL}";c.fillRect(60+i*2.4,base-h,1.8,h)}});c.fillStyle="#2A3654";c.fillRect(60,base,960,2)}})'''
t1,t3=facts['tokens'][1],facts['tokens'][3]
card('D-rambled-less',f'''<h1>It rambled less.<br>And got more right.</h1>
<div class=num style="right:56px;top:440px;font-size:150px">{t1[2]}</div><div class=l style="right:60px;top:574px">right at 1 loop</div>
<div class=num style="right:56px;top:925px;font-size:150px;color:{SUN}">{t3[2]}</div><div class=l style="right:60px;top:1059px">right at 3 loops</div>''',js,f'Bars = tokens written on 400 STEM questions. <span style="color:{RED}">Red = hit the limit ({t1[1]} vs {t3[1]}).</span>')
if __name__=='__main__':
    print({k:v for k,v in facts.items() if k!='subjects'})
    with sync_playwright() as pw:
        br=pw.chromium.launch();pg=br.new_page(viewport={'width':1080,'height':1350})
        for k,h in cards.items():
            if sys.argv[1:] and k[0] not in sys.argv[1:]: continue
            p=OUT/(k+'.html');p.write_text(paint(h));pg.goto(p.as_uri());pg.evaluate('document.fonts.ready');pg.wait_for_timeout(150);pg.screenshot(path=str(OUT/(k+'.png')));p.unlink()
        br.close()
