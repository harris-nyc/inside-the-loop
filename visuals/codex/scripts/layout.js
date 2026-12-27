const {D,root,media,work,names,W,H,pi,bg,white,muted,red,blue,ice,mint,rnd,clamp,mix,ease,canvas,rect,line,circle,poly,curve,gradient,halo,measure,txt,center,right,logo,brand,source,grain,save}=require('./ink')
const pale='#b6c8df',color='#78caff',green='#61edb4',light='#eff6ff',low='#1e3044',fine='#344659',coral='#ff675f'
const s=D.stem
function basic(){
 const {c,g}=canvas()
 rect(g,0,0,W,H,gradient(g,0,0,W,H,'#061322','#030b15','#020811'))
 halo(g,922,599,619,'#0b34712b',1)
 return {c,g}
}

function footer(g){
 line(g,64,1223,1016,1223,fine,1.5)
 logo(g,64,1268,29,'#7f9db7');txt(g,'INSIDE THE LOOP',120,1272,26,'m','#9bafc5',{ls:1.2})
 right(g,'Thinking Machines 26B  ·  Frozen weights',1016,1270,30,'r','#a7b9cc',{ls:-.5,max:610})
}
function arrow(g,x,y,w,co,th=6,b=18){
 g.save();g.lineCap='round';g.lineJoin='round';line(g,x,y,x+w,y,co,th);poly(g,[x+w-b,y-b,x+w,y,x+w-b,y+b],co,th,false);g.restore()
}
function micro(g,st,x,y,clr=color){txt(g,st,x,y,32,'m',clr,{ls:1.6})}
function pass(g,x,y,l,count,phase=0){
 // 6 fixed layers on either side of the repeated 12.
 g.save();g.translate(x,y)
 const st=15.4,w=10.8,hh=48
 for(let j=0;j<24;j++){
 let active=j>=6&&j<18,xx=j*st+(j>=6?9:0)+(j>=18?9:0)
 let q=active&&phase>=0?clamp(1-Math.abs(phase*12-(j-6))/2.2):0
 rect(g,xx,-hh*.5,w,hh,active?'#328dfc':'#486381',2)
 if(q>0){g.globalAlpha=q;rect(g,xx,-hh*.5,w,hh,'#defaff',2);g.globalAlpha=1}
 }
 if(l>1){
 g.lineCap='round';g.lineJoin='round'
 curve(g,'M 286 33 V 44 Q 286 56 273 56 H 115 Q 103 56 103 44 V 34',color,4)
 poly(g,[94,42,103,33,112,42],color,4,false)
 if(count){
 let pos=ease(phase),xx=286-183*pos
 halo(g,xx,56,21,'#2cbfffcc');circle(g,xx,56,4.4,white)
 }
 }
 g.restore()
}
function title(g,s1,s2){
 txt(g,s1,62,75,94,'b',white,{ls:-4.3,max:954})
 txt(g,s2,64,188,44,'r',pale,{ls:-1.35,max:954})
}
function dots(g,idx,x,y,changes=false,left=false){
 const arr=D.puzzle.depth5[idx],size=20.2
 for(let i=0;i<300;i++){
 const xx=x+i%20*size,yy=y+Math.floor(i/20)*size
 const active=arr[i],diff=active-D.puzzle.depth5[0][i]
 let col=active?!left?color:light:low
 let delta=active-D.puzzle.depth5[1][i]
 if(changes)col=delta>0?green:delta<0?coral:active?'#7897b0':low
 if(active&&!changes&&!left)halo(g,xx,yy,20,'#1189fa54')
 rect(g,xx-8.05,yy-8.05,16.1,16.1,col,3)
 if(changes&&delta<0){circle(g,xx,yy,22,coral,5);circle(g,xx,yy,14,coral)}
 }
}
function one(g,ix=2,phase=0,film=false,prev=0,changes=false){
 const {puzzle:p}=D
 const arr=[1,3,5],l=arr[ix]
 title(g,'One token per answer.','300 five-step puzzles, clues in order.')
 for(let j of [0,1]){
 let i=j?ix:prev,x=292+496*j,col=j?color:white,n=D.sum(p.depth5[i])
 txt(g,arr[i]+(i?' loops':' loop'),x,311,57,'s',col,{a:'c',ls:-2})
 txt(g,Math.round(n/3)+'%',x,388,156,'b',col,{a:'c',tight:true,ls:-9})
 dots(g,i,x-9.5*20.2,573,changes&&j,!j)
 txt(g,n+' correct',x,911,46,'s',light,{a:'c',ls:-1.4})
 }
 arrow(g,499,448,83,pale,5.5,16)
 line(g,540,563,540,868,fine,1.4)
 line(g,64,1007,1016,1007,fine,1.5)
 if(changes){
 const [fix,loss]=D.flip(1,2)
 center(g,'From 3 to 5 loops',1048,43,'r',pale,{ls:-1})
 circle(g,236,1151,13,green)
 txt(g,fix+' fixed',268,1128,59,'s',green,{ls:-1.4})
 circle(g,612,1151,13,coral)
 txt(g,loss+' lost',646,1128,59,'s',coral,{ls:-1.4})
 }else{
 pass(g,73,1098,l,film,film?phase:-1)
 txt(g,'Each loop runs the same',504,1063,42,'r',white,{ls:-1.45,max:502})
 txt(g,'12 middle layers.',504,1119,42,'r',white,{ls:-1.45})
 }
 footer(g)
}
function output(g){
 title(g,'41% fewer tokens.','51 more correct answers on 400 STEM questions.')
 const n=s.tokens
 for(let j of [0,1]){
 let x=290+j*500,co=j?green:white
 txt(g,j?'3 loops':'1 loop',x,313,52,'s',co,{a:'c',ls:-1.8})
 txt(g,s.correct[j]+' / 400',x,384,88,'b',co,{a:'c',tight:true,ls:-4.7})
 txt(g,'correct',x,476,40,'r',pale,{a:'c',ls:-1.2})
 let X=x-202, Y=563, row=40000,step=9.44,w=404
 // Each full stripe has 40,000 output tokens. The last stripe is fractional.
 for(let z=0;z<Math.ceil(n[0]/row);z++){
 let v=clamp((n[j]-z*row)/row)
 if(v>0){
 rect(g,X,Y+z*step,w*v,5.5,j?'#67eebb':'#b6cfe5')
 }else if(j)rect(g,X,Y+z*step,w,2.2,'#244358')
 }
 let py=Y+Math.ceil(n[j]/row)*step
 if(j){
 line(g,X-5,py,X+w+5,py,green,3)
 rect(g,X,py+8,w,165,'#0e20344a')
 txt(g,'769,553',x,py+43,57,'s',green,{a:'c',ls:-1.6})
 txt(g,'fewer tokens',x,py+111,37,'r',green,{a:'c',ls:-.8})
 }
 txt(g,n[j].toLocaleString('en-US')+' tokens',x,1051,44,'m',co,{a:'c',ls:-1.3,max:437})
 }
 center(g,'One full line = 40,000 output tokens.',1150,36,'r',pale,{ls:-.8})
 footer(g)
}
function cutoff(g,k=4,motion=false,phase=0){
 const a=s.solved[1],b=s.solved[5]
 txt(g,'400 STEM questions with thinking enabled.',64,283,42,'r',pale,{ls:-1.05})
 txt(g,k<4?'Can 5 loops beat':'More right answers',59,71,92,'b',white,{ls:-4.6,max:964})
 txt(g,k<4?'the full run?':'at ¼ the token limit.',59,169,92,'b',color,{ls:-4.6,max:964})
 const limit=16384,step=920/limit
 for(let i of [0,1]){
 let l=i?5:1, j=i?k:6,n=s.solved[l][j],t=s.cutoffs[j],x=80+step*t,yy=590+i*387,co=i?color:white
 txt(g,l+(i?' loops':' loop'),65,yy-175,54,'s',co,{ls:-1})
 right(g,n+' correct',1015,yy-180,69,'b',co,{ls:-2.8,tight:true})
 const w=920/64
 for(let z=0;z<64;z++){
 let on=z<t/256,hh=z%16===0?1.1:1
 rect(g,80+z*w,yy-38*hh,w-4.2,76*hh,on?co:'#243444',2.2)
 }
 if(motion&&i&&phase<.99){
 g.save();g.globalAlpha=1-ease(phase);halo(g,x-4,yy,60,'#46afff9a',1.2);g.restore()
 }
 let str='by token '+t.toLocaleString('en-US')
 if(i){
 line(g,x-4.2,yy+51,x-4.2,yy+98,co,2.4)
 line(g,x-4.2,yy+98,x+27,yy+98,co,2.4)
 txt(g,str,x+44,yy+80,46,'s',co,{ls:-1})
 }else{
 line(g,x-4.2,yy+51,x-4.2,yy+98,pale,2.4)
 line(g,x-4.2,yy+98,x-38,yy+98,pale,2.4)
 right(g,str,x-54,yy+80,46,'s',white,{ls:-1})
 }
 }
 center(g,'Counted after both runs. Same 16,384-token cap.',1156,38,'r',pale,{ls:-.85,max:962})
 footer(g)
}

function bgCanvas(){const {c,g}=basic();grain(g,4);return c}
function main(){
 for(let [i,fn] of [one,output,cutoff].entries()){
 let {c,g}=basic();grain(g,4);fn(g);save(c,names[i+1])
 }
}
if(require.main===module)main()
module.exports={one,output,cutoff,bgCanvas}
