const D=require('./records.json'),{strict:a}=require('assert');
const {stem:s,puzzle:p,one:o,trivia:t}=D;
const sum=arr=>arr.reduce((a,b)=>a+b,0);
a.deepEqual(s.solved['1'],[54,110,170,226,262,282,294]);a.deepEqual(s.solved['5'],[60,130,213,278,321,339,351])
a.deepEqual(s.cutoffs,[256,512,1024,2048,4096,8192,16384])
a.deepEqual(s.loops.map(l=>s.solved[l].at(-1)),s.correct)
a.deepEqual(s.hits,[81,27,21]); a.equal(s.hits[0]/s.hits[1],3)
a.equal(s.limit,16384);a.equal(s.limit/4,4096);a.equal(s.n,400)
a.equal(s.correct[1]-s.correct[0],51);a.equal(s.tokens[0]-s.tokens[1],769553)
a.equal(Math.round(100*(1-s.tokens[1]/s.tokens[0])),41)
a.equal(s.n-s.correct[0],106)
for(let k in s.paired5){let q=s.paired5[k];a.equal(q.n,400);a.equal(q.before,294);a.equal(q.after,q.before+q.fixed-q.broke)}
const Q=s.paired5[4096]
a.deepEqual([Q.after,Q.fixed,Q.broke],[321,46,19])
a.equal(s.paired5[16384].fixed,65)
a.equal(s.paired5[1024].fixed,14)
a.deepEqual(p.depth5.map(sum),[37,184,269])
for(let q of p.depth5){a.equal(q.length,300);a(q.every(b=>b===0||b===1))}
const diff=(x,y)=>p.depth5[y].map((v,i)=>v-p.depth5[x][i])
const flip=(x,y)=>[1,-1,0].map(t=>diff(x,y).filter(v=>v===t).length)
a.deepEqual(flip(0,2),[234,2,64]); a.deepEqual(flip(1,2),[86,1,213])
a.deepEqual(p.depth5.map(r=>Math.round(sum(r)/3)),[12,61,90])
a.equal(sum(p.depth5[2])-sum(p.depth5[0]),232)
a.deepEqual(p.depth4.slice(0,4),[48,140,292,299]);a.deepEqual(o.ranks,[8,6,2,1]);a.deepEqual(o.answers,['EGG','EGG','EGG','CORN'])
a.equal(o.lastToFirst,32);a.equal(o.last,32)
const e=p.depth8;a.deepEqual([e.before,e.after,e.fixed,e.broke,e.n],[59,122,75,12,300]);a.equal(e.before+e.fixed-e.broke,e.after)
a.equal(t.total,2345);a.equal(t.changed,124);a.equal(t.changed-t.broke-t.fixed,43);a.equal(t.fixed-t.broke,-1)
module.exports={...D,diff,flip,sum}
if(require.main===module) console.log('Checked STEM totals, recorded cutoffs, paired counts, per-puzzle changes and trivia arithmetic.')
