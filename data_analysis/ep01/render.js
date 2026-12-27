// render.js still <out dir> <sec | line@frac>...   |   render.js part <k> <n> <out.mp4>
const {cv,W,H}=require('../../forecasting/kit.js'),draw=require('./scenes.js'),TL=draw.TL,fs=require('fs'),{loadImage}=require('../../forecasting/node_modules/@napi-rs/canvas');
async function paint(i){const j=draw.pic(i),f=`${__dirname}/build/f3/${String(j).padStart(5,'0')}.jpg`;draw.X3.img=j>=0&&fs.existsSync(f)?await loadImage(f):null;if(j>=0&&!draw.X3.img)console.log('no 3D picture',i,j);draw(i/TL.fps)}
const [m,...a]=process.argv.slice(2);
if(m=='still')(async()=>{const [d,...ts]=a;fs.mkdirSync(d,{recursive:true});for(const q of ts){const [id,f]=q.split('@'),l=TL.lines.find(l=>l.id==id);await paint(Math.round((l?l.s+(l.e-l.s)*(f??.95):+id)*TL.fps));fs.writeFileSync(`${d}/${q}.jpg`,cv.toBuffer('image/jpeg',85))}})();
else{const [k,n]=[+a[0],+a[1]],N=TL.frames,s=Math.floor(N*k/n),e=Math.floor(N*(k+1)/n),ff=require('child_process').spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',`${W}x${H}`,'-r',TL.fps,'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-threads','1',a[2]],{stdio:['pipe','inherit','inherit']});
 (async()=>{for(let i=s;i<e;i++){await paint(i);if(!ff.stdin.write(Buffer.from(cv.data())))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();ff.on('close',()=>console.log('done',k))})()}
