// render.js still <out dir> <t|line id[@frac]>...   |   render.js part <k> <n> <out.mp4>
const {cv,c,W,H}=require('./kit.js'),draw=require('./scenes.js'),TL=draw.TL,fs=require('fs');
const [m,...a]=process.argv.slice(2);
if(m=='still'){const [d,...ts]=a;fs.mkdirSync(d,{recursive:true});for(const q of ts){const [id,f]=q.split('@'),l=TL.lines.find(l=>l.id==id),t=l?l.s+(l.e-l.s)*(f??.95):+id;draw(t);fs.writeFileSync(`${d}/${q}.jpg`,cv.toBuffer('image/jpeg',85))}}
else{const [k,n,o]=[+a[0],+a[1],a[2]],F=TL.frames,s=Math.floor(F*k/n),e=Math.floor(F*(k+1)/n);
 const ff=require('child_process').spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',`${W}x${H}`,'-r',TL.fps,'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-threads','1',o],{stdio:['pipe','inherit','inherit']});
 (async()=>{for(let i=s;i<e;i++){draw(i/TL.fps);if(!ff.stdin.write(Buffer.from(cv.data())))await new Promise(r=>ff.stdin.once('drain',r));if((i-s)%500==0)console.log(k,i-s,'/',e-s)}ff.stdin.end();ff.on('close',()=>console.log('done',k))})()}
