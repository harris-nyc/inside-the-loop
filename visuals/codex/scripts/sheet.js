const {root,media,names,canvas,white,muted,ice,rect,txt,right,save,loadImage}=require('./ink')
const path=require('path')
async function show(){
let {c,g}=canvas(1720,807)
rect(g,0,0,1720,807,'#142135')
for(let i=1;i<=3;i++){
 let x=27+(i-1)*563
 txt(g,'#'+(9+i),x,37,45,'b',ice,{ls:-2})
 right(g,i===2?'STILL':('STILL  +  '+(i===1?11:10)+'s REPLAY'),x+540,45,29,'m',white)
 const a=await loadImage(path.join(media,names[i]+'.png'))
 if(a.width!==1080||a.height!==1350)throw Error(names[i])
 g.drawImage(a,x,101,540,675)
}
save(c,'Inside-the-Loop-footer',root)
}
show().catch(e=>{console.error(e);process.exit(1)})
