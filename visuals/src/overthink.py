import vids as V,json,random,sys,subprocess,base64,math
from load import *
from theme import *
from playwright.sync_api import sync_playwright
ids=cell('heist','both',4)[:];assert len(ids)==300;random.seed(9);random.shuffle(ids)
LP=[1,2,3,5,10,16];S=[[0]*300]+[[ok(M,i,p) for i in ids] for p in LP]
print({p:sum(s) for p,s in zip(LP,S[1:])},'lost after 5:',[sum(a and not b for a,b in zip(S[4],S[k])) for k in(5,6)],'gained:',[sum(b and not a for a,b in zip(S[4],S[k])) for k in(5,6)])
rings=[235+37*i for i in range(7)];tot=sum(rings);cnt=[round(300*r/tot) for r in rings];cnt[-1]+=300-sum(cnt)
pos=[(r,2*math.pi*(j+.5*(q%2))/m) for q,(r,m) in enumerate(zip(rings,cnt)) for j in range(m)]
W=[1.0,1.0,1.0,1.0,1.7,1.7];HO=[.4,.4,.4,1.2,.8,3.6];st=[.45]
for k in range(5): st.append(st[k]+W[k]+HO[k])
H=V.BASE+f'''const P={json.dumps([(round(r,1),round(a,4)) for r,a in pos])},S={json.dumps(S)},LP={LP},W={W},ST={json.dumps([round(x,3) for x in st])};window.DUR={st[5]+W[5]+HO[5]};const CX=540,CY=742,R=503;
window.draw=t=>{{clr();let p=0;for(let k=1;k<=6;k++)if(t>=ST[k-1])p=k;const u=p?cl((t-ST[p-1])/W[p-1]):0,ang=u*2*Math.PI,late=p>=5;
 c.lineWidth=5;c.strokeStyle='#19233D';c.beginPath();c.arc(CX,CY,R,0,7);c.stroke();let lit=0;
 P.forEach(([r,a],i)=>{{const on=p&&(ang>=a||u>=1),k=on?p:Math.max(0,p-1),now=S[k][i],was=S[Math.max(0,p-1)][i];lit+=now;const lost=k>=5&&S[4][i]&&!now;
  const age=on?t-ST[p-1]-a/(2*Math.PI)*W[p-1]:9;let col=now?SUN:lost?RED:OFF,rad=14;
  if(on&&now&&!was){{rad=14+9*Math.exp(-age*7);col=mix('#FFFFFF',SUN,cl(age*3.5))}}if(on&&lost&&was){{rad=14+13*Math.exp(-age*4);col=mix('#FFFFFF',RED,cl(age*3))}}
  c.shadowColor=lost?'rgba(255,43,61,.7)':'rgba(255,201,49,.55)';c.shadowBlur=now||lost?16:0;c.fillStyle=col;c.beginPath();c.arc(CX+r*Math.sin(a),CY-r*Math.cos(a),rad,0,7);c.fill()}});c.shadowBlur=0;
 if(p&&u<1){{const n=46,len=Math.min(1.5,ang);for(let j=0;j<n;j++){{const a0=ang-len*(1-j/n),a1=ang-len*(1-(j+1)/n);c.strokeStyle=late?`rgba(255,43,61,${{(j/n)**2}})`:`rgba(255,201,49,${{(j/n)**2}})`;c.lineWidth=3+9*j/n;c.beginPath();c.arc(CX,CY,R,a0-Math.PI/2,a1-Math.PI/2+.004);c.stroke()}}
  c.shadowColor=late?RED:SUN;c.shadowBlur=40;c.fillStyle='#fff';c.beginPath();c.arc(CX+R*Math.sin(ang),CY-R*Math.cos(ang),14,0,7);c.fill();c.shadowBlur=0}}
 const fin=t>ST[5]+W[5]+.2;T(fin?'Too much thinking made it worse.':late?'Now let it think too long.':'Let the AI think longer.',60,132,fin?80:86);
 if(p){{T(Math.round(lit/3)+'%',CX+4,CY+38,176,{{al:'center',ls:-.05,f:late?RED:INK}});T(LP[p-1]+(p>1?' loops':' loop'),CX,CY+104,54,{{al:'center',w:600,ls:-.01}})}}
 if(late){{c.fillStyle=RED;c.beginPath();c.arc(74,1295,11,0,7);c.fill();T('Solved at 5 loops, then lost.   300 puzzles, clues shuffled. Trained on 1–5 loops.',96,1304,25,{{w:400,f:MUT,ls:0,st:'normal'}})}}else src('300 four-step puzzles, clues shuffled, one-token answers. Separate runs.')}};</script>'''
with sync_playwright() as pw:
    br=pw.chromium.launch();pg=br.new_page(viewport={'width':1080,'height':1350});page=OUT/'over.html';page.write_text(paint(H));pg.goto(page.as_uri());pg.evaluate("Promise.all(['400','500','600','700'].map(w=>document.fonts.load(w+' 40px S')))");dur=pg.evaluate('DUR');print('dur',round(dur,2))
    grab=lambda t:base64.b64decode(pg.evaluate("t=>{draw(t);return cv.toDataURL('image/jpeg',.93)}",t).split(',')[1])
    if 'still' in sys.argv:
        for q,t in enumerate((1.3,st[3]+1.6,st[4]+1.0,st[5]+1.2,dur-.1)): open(f'/tmp/o{q}.jpg','wb').write(grab(t))
    else:
        ff=subprocess.Popen('ffmpeg -y -loglevel error -f image2pipe -framerate 30 -c:v mjpeg -i - -vf scale=out_range=tv,format=yuv420p -c:v libx264 -crf 14 -preset veryfast -movflags +faststart'.split()+[str(OUT/'o.tmp.mp4')],stdin=subprocess.PIPE)
        for f in range(round(dur*30)): ff.stdin.write(grab(f/30))
        ff.stdin.close();assert ff.wait()==0;(OUT/'o.tmp.mp4').rename(OUT/'4-overthinking.mp4')
        pg.evaluate('draw(DUR-.1)');open(OUT/'I-overthinking.png','wb').write(base64.b64decode(pg.evaluate("cv.toDataURL('image/png')").split(',')[1]))
    page.unlink();br.close()
