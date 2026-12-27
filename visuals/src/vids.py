import json,random,sys,subprocess,base64,math
from load import *
from theme import *
from playwright.sync_api import sync_playwright
F=str(FONTS)+'/@fontsource-variable/instrument-sans/files/instrument-sans-latin-standard-normal.woff2'
BASE='''<!doctype html><meta charset=utf-8><style>@font-face{font-family:S;src:url(%s);font-weight:400 700;font-stretch:75%% 100%%}body{margin:0;background:#070B16}</style><canvas width=1080 height=1350></canvas><div style="position:absolute;top:-99px;font:700 9px S">a<span style="font-stretch:80%%">1</span></div><script>
const cv=document.querySelector('canvas'),c=cv.getContext('2d',{alpha:false});const BG='#070B16',INK='#fff',MUT='#8D9BB4',OFF='#19233D',STEEL='#7F93B4',SUN='#FFC931',HOT='#FFC930',RED='#FF5D55';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ease=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},out=x=>1-Math.pow(1-cl(x),3);
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),mix=(a,b,t)=>{a=hex(a);b=hex(b);return `rgb(${a.map((v,i)=>Math.round(v+(b[i]-v)*t)).join()})`};
function T(s,x,y,z,o={}){c.save();c.globalAlpha=o.a??1;c.fontKerning='normal';c.font=`${o.w||700} ${z}px S`;c.fontStretch=o.st||'condensed';c.letterSpacing=(o.ls??-.03)*z+'px';c.fillStyle=o.f||INK;c.textAlign=o.al||'left';c.fillText(s,x,y);c.restore()}
function clr(){c.shadowBlur=0;c.globalAlpha=1;c.fillStyle=BG;c.fillRect(0,0,1080,1350)}
const src=s=>T(s,60,1304,25,{w:400,f:MUT,ls:0,st:'normal'});
'''%F
V={}
random.seed(5)
# ---------- 1 orbit
o5=cell('heist','ordered',5)[:];random.shuffle(o5)
rings=[235+37*i for i in range(7)];tot=sum(rings);cnt=[round(300*r/tot) for r in rings];cnt[-1]+=300-sum(cnt)
pos=[(r,2*math.pi*(j+.5*(q%2))/m) for q,(r,m) in enumerate(zip(rings,cnt)) for j in range(m)]
st=[[0]*300]+[[ok(M,i,p) for i in o5] for p in(1,2,3,4,5)]
V['1-one-more-loop']=(BASE+f'''const P={json.dumps([(round(r,1),round(a,4)) for r,a in pos])},S={json.dumps(st)};
const I=.7,SW=1.25,HO=.65,END=2.9;window.DUR=I+5*SW+4*HO+END;const CX=540,CY=742,R=503;
window.draw=t=>{{clr();let p=0,u=1;for(let k=1;k<=5;k++){{const s=I+(k-1)*(SW+HO);if(t>=s){{p=k;u=cl((t-s)/SW)}}}}
 const e=p?u:0,ang=e*2*Math.PI;c.lineWidth=5;c.strokeStyle='#19233D';c.beginPath();c.arc(CX,CY,R,0,7);c.stroke();
 let lit=0;P.forEach(([r,a],i)=>{{const d=(ang-a)/(2*Math.PI)*SW,on=p&&ang>=a||(p&&u>=1);const now=on?S[p][i]:S[Math.max(0,p-1)][i],was=S[Math.max(0,p-1)][i];lit+=now;
  const age=on&&p?(t-(I+(p-1)*(SW+HO))-a/(2*Math.PI)*SW):9;let col=now?SUN:OFF,rad=14;
  if(on&&now&&!was)rad=14+9*Math.exp(-age*7)*cl(age*20);if(on&&!now&&was)col=mix(SUN,OFF,cl(age*4));if(on&&now&&!was)col=mix('#FFFFFF',SUN,cl(age*3.5));
  c.shadowColor='rgba(255,201,49,.55)';c.shadowBlur=now?16:0;c.fillStyle=col;c.beginPath();c.arc(CX+r*Math.sin(a),CY-r*Math.cos(a),rad,0,7);c.fill()}});c.shadowBlur=0;
 if(p&&u<1){{const n=46,len=Math.min(1.5,ang);for(let j=0;j<n;j++){{const a0=ang-len*(1-j/n),a1=ang-len*(1-(j+1)/n);c.strokeStyle=`rgba(255,220,120,${{(j/n)**2}})`;c.lineWidth=3+9*j/n;c.beginPath();c.arc(CX,CY,R,a0-Math.PI/2,a1-Math.PI/2+.004);c.stroke()}}
  c.shadowColor='#FFC930';c.shadowBlur=40;c.fillStyle='#fff';c.beginPath();c.arc(CX+R*Math.sin(ang),CY-R*Math.cos(ang),14,0,7);c.fill();c.shadowBlur=0}}
 const fin=t>I+5*SW+4*HO+.15;T(fin?'Same AI. It just looped more.':'One AI. 300 puzzles.',60,132,86);
 if(p){{T(Math.round(lit/3)+'%',CX+4,CY+38,176,{{al:'center',ls:-.05,f:INK}});T(p+(p>1?' loops':' loop'),CX,CY+104,54,{{al:'center',w:600,f:HOT,ls:-.01}})}}
 src('Five-step puzzles, clues in order, one-token answers. A separate run per loop count.')}};</script>''',)
# ---------- 2 climb
ids=cell('org','both',2);random.shuffle(ids)
lv=[[(lambda w,pa:pa.index(w) if w in pa else 0)(M[i][p]['predicted'],Q[i]['meta']['path'][:3]) for i in ids] for p in(1,2,3)]
if __name__=='__main__': print('climb',[[l.count(x) for x in(0,1,2)] for l in lv])
V['2-boss-of-the-boss']=(BASE+f'''const S={json.dumps(lv)},N=[1,2,3],cap=['Mostly lost.','Gets one step. Stops at the boss.','Takes the second step.'];const Y=[1225,890,555];
const HOLD=[1.9,2.1,3.0],TR=1.5;let st=[0];for(let k=0;k<2;k++)st.push(st[k]+HOLD[k]+TR);window.DUR=st[2]+HOLD[2];
const rnd=i=>{{const x=Math.sin(i*91.7)*43758.5;return x-Math.floor(x)}};
const slot=S.map(s=>{{const n=[0,0,0];return s.map(l=>{{const j=n[l]++;return [76+(j%28)*33.2,Y[l]-18-Math.floor(j/28)*33.2,l]}})}});
const COL=[STEEL,'#FFFFFF',SUN];
window.draw=t=>{{clr();let k=0;for(let j=1;j<3;j++)if(t>=st[j]-TR)k=j;const tt=k?t-(st[k]-TR):9,sw=k&&tt<.25?k-1:k;
 T('“Who is Ben’s boss’s boss?”',60,130,84);
 T(N[sw]+(N[sw]>1?' loops':' loop'),60,236,72,{{f:HOT}});T(cap[sw],290,236,44,{{w:500,f:MUT,ls:-.01,st:'normal',a:k?cl(tt<.25?1-tt*4:(tt-.25)*4):1}});
 const cnt=[0,0,0];const D=[];for(let i=0;i<200;i++){{const b=slot[k][i],a=k?slot[k-1][i]:b;const de=b[2]!=a[2]?.1+rnd(i)*.75:.55,u=cl((tt-de)/.62),e=ease(u);const up=a[2]!=b[2]?Math.sin(Math.PI*e)*(60+50*rnd(i+7)):0;
  cnt[u>=.8?b[2]:a[2]]++;D.push([a[0]+(b[0]-a[0])*e,a[1]+(b[1]-a[1])*e-up,mix(COL[a[2]],COL[b[2]],e),a[2]!=b[2]&&u>0&&u<1,b[2]==2&&u>.6||a[2]==2&&u<.4])}}
 ['Someone else','Ben’s boss','His boss’s boss'].forEach((s,l)=>{{c.fillStyle=l==2?'#6B5A22':'#2A3654';c.fillRect(60,Y[l],960,3);T(s,60,Y[l]-222,42,{{w:600,f:l==2?SUN:INK,ls:-.01,st:'normal'}});T(''+cnt[l],1020,Y[l]-212,76,{{al:'right',f:l==2?SUN:INK}})}});
 D.sort((a,b)=>a[3]-b[3]).forEach(d=>{{c.shadowColor='rgba(255,201,49,.6)';c.shadowBlur=d[4]?14:0;c.fillStyle=d[2];c.beginPath();c.arc(d[0],d[1],13.2,0,7);c.fill()}});c.shadowBlur=0;
 src('200 questions like this, one-token answers. A separate run per loop count.')}};</script>''',)
# ---------- 3 race
ids=list(T);random.shuffle(ids)
d=[[list(T[i][p][:3]) for i in ids] for p in(1,3)]
V['3-same-exam']=(BASE+f'''const S={json.dumps(d)};const A=.5,RUN=8.2,END=3.2;window.DUR=A+RUN+END;const X=[60,556],P=29.1;
window.draw=t=>{{clr();const u=cl((t-A)/RUN),tok=16384*Math.pow(u,2.3),end=t>A+RUN;const e=cl((t-A-RUN)*2);
 T(end?'3 loops: 51 more right,':'Same AI. Same 400',60,128,84);T(end?'41% fewer tokens.':'exam questions.',60,212,84);
 S.forEach((s,k)=>{{let r=0,st=0;s.forEach(([ok,n,cap],i)=>{{const x=X[k]+(i%16)*P,y=478+Math.floor(i/16)*P;const done=!cap&&tok>=n;let f,g=0,z=24;
   if(done){{const lt=A+RUN*Math.pow(n/16384,1/2.3),age=t-lt;if(ok){{r++;f=mix('#FFFFFF',SUN,cl(age*3));g=1;z=24+8*Math.exp(-age*8)}}else f='#0E1527'}}else{{st++;const pu=.5+.5*Math.sin(t*5+i*2.4);f=end?mix('#33456F',RED,e):mix('#22305299'.slice(0,7),'#3D5284',pu)}}
   c.shadowColor='rgba(255,201,49,.5)';c.shadowBlur=g?12:0;c.fillStyle=f;c.beginPath();c.roundRect(x+(24-z)/2,y+(24-z)/2,z,z,5);c.fill()}});c.shadowBlur=0;
  T(''+r,X[k]-4,422,170,{{ls:-.05,f:k?SUN:INK}});T(k?'3 loops':'1 loop',X[k]+258,366,46,{{w:600,f:k?SUN:INK,ls:-.01}});T('right',X[k]+258,418,40,{{w:500,f:MUT,ls:0,st:'normal'}});}});
 if(!end){{T('Tokens written per question',60,1252,34,{{w:500,f:MUT,ls:0,st:'normal'}});T(Math.round(tok).toLocaleString('en-US'),1020,1254,58,{{al:'right'}})}}
 else{{c.globalAlpha=e;c.fillStyle=RED;c.beginPath();c.roundRect(60,1226,28,28,5);c.fill();c.globalAlpha=1;T('Never finished: 81 vs 27',102,1253,40,{{w:600,f:RED,ls:-.01,st:'normal',a:e}})}}
 src('MMLU-Pro STEM, thinking on. Each token takes about 2x longer at 3 loops.')}};</script>''',)
if __name__=='__main__':
    still='still' in sys.argv;only=[a for a in sys.argv[1:] if a!='still']
    with sync_playwright() as pw:
        br=pw.chromium.launch();pg=br.new_page(viewport={'width':1080,'height':1350})
        for k,(h,) in V.items():
            if only and k[0] not in only: continue
            p=OUT/(k+'.html');p.write_text(paint(h));pg.goto(p.as_uri());pg.evaluate('document.fonts.ready');pg.evaluate("Promise.all(['400','500','600','700'].map(w=>document.fonts.load(w+' 40px S')))")
            D=pg.evaluate('DUR');print(k,round(D,2))
            grab=lambda t:base64.b64decode(pg.evaluate("t=>{draw(t);return cv.toDataURL('image/jpeg',.93)}",t).split(',')[1])
            if still:
                for q,t in enumerate([.0,D*.2,D*.42,D*.62,D-.1]): open(f's{k[0]}{q}.jpg','wb').write(grab(t))
                continue
            ff=subprocess.Popen(f'ffmpeg -y -loglevel error -f image2pipe -framerate 30 -c:v mjpeg -i - -vf scale=out_range=tv,format=yuv420p -c:v libx264 -crf 17 -preset fast -movflags +faststart'.split()+[str(OUT/(k+'.tmp.mp4'))],stdin=subprocess.PIPE)
            for f in range(round(D*30)): ff.stdin.write(grab(f/30))
            ff.stdin.close();assert ff.wait()==0;(OUT/(k+'.tmp.mp4')).rename(OUT/(k+'.mp4'));p.unlink()
        br.close()
