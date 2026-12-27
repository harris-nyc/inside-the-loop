import vids as V,json,random,sys,subprocess,base64
from load import *
from theme import *
from playwright.sync_api import sync_playwright
cf=lambda i,p:float(B[i][p]['p_predicted'])/max(float(B[i][p]['p_all_valid']),1e-9)
ids=mp[:];random.seed(11);random.shuffle(ids);P=(1,2,3,5,10)
S=[[int(ok(B,i,p) and cf(i,p)>=.9) for i in ids] for p in P];v=[sum(s) for s in S];assert v==[505,790,902,958,955]
print(v,'share of 1->5 gain by loop 2 / 3:',round((v[1]-v[0])/(v[3]-v[0]),3),round((v[2]-v[0])/(v[3]-v[0]),3))
H=V.BASE+f'''const S={json.dumps(S[:4])},N={json.dumps(v)},L=[1,2,3,5,10],ST=[0,1.1,2.9,4.6],W=[1,1.05,.95,.95],E0=6.4;window.DUR=11.6;
const PX=960/56,PY=15.3,Y0=474;
function sq(x,y,w,h,f,g,r){{c.shadowColor='rgba(255,201,49,.5)';c.shadowBlur=g?11:0;c.fillStyle=f;c.beginPath();c.roundRect(x,y,w,h,r??2.4);c.fill()}}
window.draw=t=>{{clr();const f=1-cl((t-E0)/.45);
 if(f>0){{let k=0;for(let j=1;j<4;j++)if(t>=ST[j])k=j;const u=k?cl((t-ST[k])/W[k]):1,front=-40+u*1100;let cnt=0;
  for(const pass of [0,1])S[0].forEach((_,i)=>{{const x=60+(i%56)*PX,y=Y0+Math.floor(i/56)*PY,done=!k||x<front||u>=1,now=S[done?k:k-1][i],was=k?S[k-1][i]:now;if(!pass)cnt+=now;if(pass!=now)return;
   const age=k&&done?t-ST[k]-(x+40)/1100*W[k]:9;let col=now?SUN:OFF,z=0;if(now&&!was&&done){{col=mix('#FFFFFF',SUN,cl((age-.45)*2.4));z=5*Math.exp(-age*6)}}
   c.globalAlpha=f;sq(x-z/2,y-z/2,12.6+z,11+z,col,now)}});c.shadowBlur=0;
  if(k&&u<1){{const g=c.createLinearGradient(front-130,0,front+4,0);g.addColorStop(0,'rgba(255,230,150,0)');g.addColorStop(1,'rgba(255,240,200,.55)');c.globalAlpha=f;c.fillStyle=g;c.fillRect(front-130,Y0-8,134,PY*50+12)}}
  c.globalAlpha=1;T('Same AI.',60,128,86,{{a:f}});T('Same 2,800 questions.',60,214,86,{{a:f}});T(''+cnt,54,430,190,{{ls:-.05,f:k?SUN:INK,a:f}});T(L[k]+(k?' loops':' loop'),1020,430,92,{{al:'right',w:600,ls:-.02,a:f}})}}
 if(t>E0+.3){{const e=t-E0-.3,a=cl(e*3);T('More loops, smarter AI.',60,128,86,{{a}});T('Up to a limit.',60,214,86,{{a,f:HOT}});
  N.forEach((n,k)=>{{const x0=60+k*197.5,show=Math.floor(n*out((e-.15-k*.2)/1)),col=k?SUN:STEEL;c.fillStyle=col;for(let i=0;i<show;i++)c.fillRect(x0+(i%16)*10.6,1160-Math.floor(i/16)*10.6,8.4,8.4);
   const top=1160-Math.floor(Math.max(0,show-1)/16)*10.6;if(show)T(''+show,x0-2,top-18,84,{{f:INK,ls:-.045}});T(L[k]+(k?' loops':' loop'),x0,1234,42,{{w:600,ls:-.01,f:INK,a}})}})}}
 src(t>E0+.35?'Answers right and 90%+ sure, of 2,800 MMLU-Pro questions. Open 26B model.':'MMLU-Pro, one-token answers. Lit = right and 90%+ sure. Separate runs.')}};</script>'''
with sync_playwright() as pw:
    br=pw.chromium.launch();pg=br.new_page(viewport={'width':1080,'height':1350});page=OUT/'0.html';page.write_text(paint(H));pg.goto(page.as_uri());pg.evaluate("Promise.all(['400','500','600','700'].map(w=>document.fonts.load(w+' 40px S')))");D=pg.evaluate('DUR')
    grab=lambda t:base64.b64decode(pg.evaluate("t=>{draw(t);return cv.toDataURL('image/jpeg',.93)}",t).split(',')[1])
    if 'still' not in sys.argv:
        ff=subprocess.Popen('ffmpeg -y -loglevel error -f image2pipe -framerate 30 -c:v mjpeg -i - -vf scale=out_range=tv,format=yuv420p -c:v libx264 -crf 14 -preset veryfast -movflags +faststart'.split()+[str(OUT/'0.tmp.mp4')],stdin=subprocess.PIPE)
        for f in range(round(D*30)): ff.stdin.write(grab(f/30))
        ff.stdin.close();assert ff.wait()==0;(OUT/'0.tmp.mp4').rename(OUT/'0-scales-with-loops.mp4')
        pg.evaluate('draw(11.5)');open(OUT/'G-scales-with-loops.png','wb').write(base64.b64decode(pg.evaluate("cv.toDataURL('image/png')").split(',')[1]))
    page.unlink();br.close()
