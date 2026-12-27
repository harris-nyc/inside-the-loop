const {cutoff,bgCanvas}=require('./layout')
const {canvas,work,save,gradient,rect,clamp,ease}=require('./ink')
const base=bgCanvas()
function render(g,t){
 let steps=[0,2.25,4.2,6.2],mode=steps.findLastIndex(v=>t>=v)
 const dt=t-steps[mode],q=dt/1.6%1
 g.drawImage(base,0,0)
 cutoff(g,[4,2,3,4][mode],true,q)
 // A brief highlight marks a new length cutoff. No animated counters.
 if(dt<.58){
  g.save();g.globalAlpha=.12*(1-ease(dt/.58))
  rect(g,56,765,968,346,gradient(g,56,776,997,776,'#51c8fd22','#51c8fd','#51c8fd44'),18)
  g.restore()
 }
}
module.exports={render,seconds:10,hero:0,idx:3}
if(require.main===module)for(let t of [0,3.2,5.2,9]){let{c,g}=canvas();render(g,t);save(c,'q'+t,work)}
