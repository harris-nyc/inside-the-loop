const fs=require('fs'),path=require('path'), {createCanvas,GlobalFonts,ImageData,loadImage,Path2D}=require('@napi-rs/canvas')
const D=require('./check')
const f={'b':'Inter_700Bold','r':'Inter_400Regular','m':'DMMono_400Regular','s':'SpaceGrotesk_700Bold','c':'BarlowCondensed_700Bold','i':'BarlowCondensed_700Bold_Italic','t':'BebasNeue_400Regular','e':'BodoniModa_700Bold_Italic'}
for(let [k,v] of Object.entries(f))GlobalFonts.registerFromPath(path.join(__dirname,'fonts',v+'.ttf'),'Cut'+k)
const W=1080,H=1350,pi=Math.PI, bg='#030811',white='#f6f9ff',muted='#bbccdd',red='#ff3749',blue='#1461fc',ice='#70d8ff',mint='#62f9b3';
const root=path.resolve(__dirname,'..'),media=path.join(root,'media'),work=path.join(root,'_work')
for(let d of [media,work])fs.mkdirSync(d,{recursive:true})
const rnd=seed=>()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return (seed>>>0)/4294967296}
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(v,a)),mix=(a,b,t)=>a+(b-a)*t, ease=v=>clamp(v)**2*(3-2*clamp(v))
function canvas(w=W,h=H){let c=createCanvas(w,h),g=c.getContext('2d');g.imageSmoothingQuality='high';return {c,g}}
function rect(g,x,y,w,h,col,r=0){g.fillStyle=col;if(r){g.beginPath();g.roundRect(x,y,w,h,r);g.fill()}else g.fillRect(x,y,w,h)}
function line(g,x,y,u,v,col,w=1){g.strokeStyle=col;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke()}
function circle(g,x,y,r,col,sw=0){g.beginPath();g.arc(x,y,r,0,2*pi);if(!sw){g.fillStyle=col;g.fill()}else{g.lineWidth=sw;g.strokeStyle=col;g.stroke()}}
function poly(g,p,col,sw=0,closed=true){g.beginPath();for(let i=0;i<p.length;i+=2)g[i?'lineTo':'moveTo'](p[i],p[i+1]);if(closed)g.closePath();if(sw){g.lineWidth=sw;g.strokeStyle=col;g.stroke()}else{g.fillStyle=col;g.fill()}}
function curve(g,p,col,sw=0){let q=new Path2D(p);if(sw){g.lineWidth=sw;g.strokeStyle=col;g.stroke(q)}else {g.fillStyle=col;g.fill(q)}}
function gradient(g,x,y,u,v,...stops){let a=g.createLinearGradient(x,y,u,v);stops.forEach((s,i)=>Array.isArray(s)?a.addColorStop(...s):a.addColorStop(i/(stops.length-1),s));return a}
function halo(g,x,y,rad,col,scale=1){g.save();g.translate(x,y);g.scale(1,scale);let a=g.createRadialGradient(0,0,0,0,0,rad);a.addColorStop(0,col);a.addColorStop(1,col.slice(0,7)+'00');rect(g,-rad,-rad,rad*2,rad*2,a);g.restore()}
function measure(g,str,size,font='b',ls=0){g.font=size+'px "Cut'+font+'"';g.letterSpacing=ls+'px';return g.measureText(str)}
// align by optical bounds. y is the top of the capital H unless tight is set.
function txt(g,str,x,y,size,font='b',col=white,o={}){str=String(str);g.save();g.textBaseline='alphabetic';g.textAlign='left'
 let m=measure(g,str,size,font,o.ls||0),left=-m.actualBoundingBoxLeft,right=m.actualBoundingBoxRight,width=right-left;
 let scale=o.width?o.width/width:Math.min(1,(o.max||9999)/width)
 let top=o.tight?m.actualBoundingBoxAscent:g.measureText('H').actualBoundingBoxAscent;
 let fx=x-((o.a==='c'?0.5:o.a==='r'?1:0)*width+left)*scale
 g.translate(fx,y);g.scale(scale,1)
 if(o.glow){g.shadowColor=o.glow;g.shadowBlur=o.blur||24}
 if(o.stroke){g.lineWidth=o.stroke;g.strokeStyle=col;g.strokeText(str,0,top)}else{g.fillStyle=col;g.fillText(str,0,top)}
 g.restore();return width*scale
}
function center(g,str,y,size,font='b',col=white,o={}){return txt(g,str,540,y,size,font,col,{...o,a:'c'})}
function right(g,str,x,y,size,font='b',col=white,o={}){return txt(g,str,x,y,size,font,col,{...o,a:'r'})}
function logo(g,x,y,h,col=white){g.save();g.translate(x,y);g.scale(h/36,h/36);g.lineWidth=4;g.strokeStyle=col;for(let i=0;i<3;i++){g.beginPath();g.ellipse(16+12*i,18,11,16,.58,0,2*pi);g.stroke()}g.restore()}
function brand(g,col=white,x=60,y=61){logo(g,x,y-5,35,col);txt(g,'INSIDE THE LOOP',x+66,y,30,'m',col,{ls:1.5})}
function source(g,t='Thinking Machines 26B',color=muted,y=1264){center(g,t,y,29,'m',color,{max:978})}
function grain(g,intensity=5,seed=412){let r=rnd(seed);let p=g.getImageData(0,0,g.canvas.width,g.canvas.height),d=p.data
for(let i=0;i<d.length;i+=4){let z=(r()+r()-1)*intensity;d[i]+=z;d[i+1]+=z;d[i+2]+=z}g.putImageData(p,0,0)}
function save(c,name,dir=media){fs.writeFileSync(path.join(dir,name+'.png'),c.toBuffer('image/png'))}
const names=['','10-one-token-footer','11-less-writing-footer','12-token-cutoff-footer']
module.exports={D,root,media,work,names,W,H,pi,bg,white,muted,red,blue,ice,mint,rnd,clamp,mix,ease,canvas,rect,line,circle,poly,curve,gradient,halo,measure,txt,center,right,logo,brand,source,grain,save,createCanvas,Path2D,loadImage,ImageData}
