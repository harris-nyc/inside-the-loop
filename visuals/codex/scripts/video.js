const {spawn}=require('child_process'),{once}=require('events'),path=require('path')
const {media,work,names,W,H,canvas,save}=require('./ink')
const fps=30
async function movie(mod){
 const {render,seconds,hero,idx}=require('./'+mod)
 const file=path.join(media,names[idx]+'.mp4')
 const enc=spawn('ffmpeg',['-y','-loglevel','error','-f','rawvideo','-vcodec','rawvideo','-s',W+'x'+H,'-pix_fmt','rgba','-framerate',String(fps),'-i','pipe:0','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-threads','5','-preset','fast','-profile:v','high','-crf','16','-g','60','-movflags','+faststart',file],{stdio:['pipe','ignore','inherit']})
 const done=once(enc,'close')
 let {c,g}=canvas()
 for(let n=0;n<fps*seconds;n++){
    g.save();render(g,n/fps);g.restore()
    if(n===Math.round(hero*fps))save(c,names[idx],work)
    const b=Buffer.from(c.data())
    if(!enc.stdin.write(b))await once(enc.stdin,'drain')
    if(!(n%fps)) console.log(names[idx],n/fps,Math.round(process.memoryUsage().rss/1048576))
 }
 enc.stdin.end();if((await done)[0]!=0)throw new Error('Encoding failed')
}
movie(process.argv[2]).catch(e=>{console.error(e);process.exit(1)})
