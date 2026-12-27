const {one,bgCanvas}=require('./layout')
const {canvas,work,save,gradient,rect,clamp,ease}=require('./ink')
const base=bgCanvas()
function render(g,t){
 const ticks=[0,2.5,5.2,7.6],mode=ticks.findLastIndex(v=>t>=v)
 const dt=t-ticks[mode],q=dt/.82%1
 g.drawImage(base,0,0);one(g,mode===1?1:2,q,true,mode>=2?1:0,mode===3)
 if(mode&&dt<.57){
  // Highlight the changed setting as a whole. There are no in-between score states.
  g.save();g.globalAlpha=.13*(1-ease(dt/.57))
  const x=mode===2?65:552
  rect(g,x,284,461,691,gradient(g,x,284,x,975,'#88ccff11','#51c8fd','#51c8fd44'),28)
  g.restore()
 }
}
module.exports={render,seconds:11,hero:0,idx:1}
if(require.main===module)for(let t of [0,3.2,6,9.2]){let{c,g}=canvas();render(g,t);save(c,'p'+t,work)}
