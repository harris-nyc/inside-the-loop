import vids as V,json,random,sys,subprocess,base64
from load import *
from theme import *
from playwright.sync_api import sync_playwright
cf=lambda i,p:float(M[i][p]['p_predicted'])/max(float(M[i][p]['p_all_valid']),1e-9)
def stop(i,th): return next((p for p in (1,2,3,4,5) if p==5 or cf(i,p)>=th))
rows=[]
random.seed(4)
for k in range(1,9):
    ids=cell('heist','ordered',k)[:];assert len(ids)==300;random.shuffle(ids);rows.append(ids)
D=[[stop(i,.9) for i in r] for r in rows];avg=[sum(d)/300 for d in D]
print('avg@.9',[round(a,2) for a in avg]);print('avg@.8',[round(sum(stop(i,.8) for i in r)/300,2) for r in rows],'avg@.95',[round(sum(stop(i,.95) for i in r)/300,2) for r in rows])
tot=[i for r in rows for i in r];sc=sum(ok(M,i,stop(i,.9)) for i in tot);print('dynamic right',sc,'of',len(tot),round(100*sc/len(tot),1),'avg loops',round(sum(avg)/8,2),'fixed',{p:round(100*n(M,tot,p)/len(tot),1) for p in(1,2,3,4,5)})
H=V.BASE+f'''const D={json.dumps(D)},A={json.dumps([f"{a:.1f}" for a in avg])};const X0=196,CW=138,Y0=322,RH=112,HO=.95,CY=1.12,E0=HO+4*CY+.35;window.DUR=E0+4.6;
window.draw=t=>{{clr();const fin=t>E0;const a0=1-cl((t-E0)/.3),a1=cl((t-E0-.2)/.4);
 if(a0>0){{T('Loop until you’re 90% sure.',60,128,86,{{a:a0}});T('Then stop.',60,214,86,{{a:a0}})}}
 if(a1>0){{T('Harder puzzle, more loops.',60,128,86,{{a:a1}});T('Nobody told it which were hard.',60,214,74,{{a:a1,f:HOT}})}}
 const step=cl((t-HO)/CY+1,1,6);
 for(let k=0;k<5;k++)T(k<4?''+(k+1):'5+',X0+k*CW+62,292,44,{{al:'center',w:600,f:MUT,ls:0}});
 D.forEach((r,q)=>{{const y=Y0+q*RH;T((q+1)+(q?' steps':' step'),60,y+58,36,{{w:500,f:q==0||q==7?INK:MUT,ls:-.01,st:'normal'}});
  for(let k=0;k<5;k++){{c.fillStyle='#0D1424';c.beginPath();c.roundRect(X0+k*CW-5,y-5,CW-8,RH-10,6);c.fill()}}
  r.forEach((d,i)=>{{let x=0,sure=0;if(t<HO)x=0;else{{const z=(t-HO)/CY,k=Math.floor(z),fr=z-k;const mv=ease((fr-.25)/.62);const at=Math.min(k+mv,d-1);x=at;sure=z>=d-1+.02||(d==1)}}
   if(t>=HO&&!sure&&(t-HO)/CY>=d-1)sure=1;const jit=((i*37)%17)/17*.12;
   c.fillStyle=sure?SUN:'#B9C6DC';c.fillRect(X0+x*CW+(i%25)*4.95,y+Math.floor(i/25)*7.6,3.9,6)}});
  if(fin){{const a=cl((t-E0-.3-q*.09)*4);T(A[q],1020,y+70,82,{{al:'right',a,f:HOT,ls:-.04}})}}}});
 T('Loops',60,290,36,{{w:500,f:MUT,ls:-.01,st:'normal'}});if(fin)T('Avg',1020,290,36,{{w:500,al:'right',f:MUT,ls:-.01,st:'normal',a:a1}});
 src('2,400 one-token puzzles, clues in order. Replay of separate runs, max 5 loops.')}};</script>'''
with sync_playwright() as pw:
    br=pw.chromium.launch();pg=br.new_page(viewport={'width':1080,'height':1350});page=OUT/'0d.html';page.write_text(paint(H));pg.goto(page.as_uri());pg.evaluate("Promise.all(['400','500','600','700'].map(w=>document.fonts.load(w+' 40px S')))");dur=pg.evaluate('DUR');print('dur',dur)
    grab=lambda t:base64.b64decode(pg.evaluate("t=>{draw(t);return cv.toDataURL('image/jpeg',.93)}",t).split(',')[1])
    if 'still' not in sys.argv:
        ff=subprocess.Popen('ffmpeg -y -loglevel error -f image2pipe -framerate 30 -c:v mjpeg -i - -vf scale=out_range=tv,format=yuv420p -c:v libx264 -crf 14 -preset veryfast -movflags +faststart'.split()+[str(OUT/'0d.tmp.mp4')],stdin=subprocess.PIPE)
        for f in range(round(dur*30)): ff.stdin.write(grab(f/30))
        ff.stdin.close();assert ff.wait()==0;(OUT/'0d.tmp.mp4').rename(OUT/'00-dynamic-looping.mp4')
        pg.evaluate('draw(DUR-.1)');open(OUT/'H-dynamic-looping.png','wb').write(base64.b64decode(pg.evaluate("cv.toDataURL('image/png')").split(',')[1]))
    page.unlink();br.close()
