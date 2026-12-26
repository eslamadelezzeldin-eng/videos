// render.js still <out dir> <t|line id[@frac]>...   |   render.js part <k> <n> <out.mp4> [first scene] [last scene]
const {cv,c,W,H}=require('../forecasting/kit.js'),draw=require('./scenes.js'),TL=draw.TL,fs=require('fs');
const {Image}=require('../forecasting/node_modules/@napi-rs/canvas'),D3=__dirname+'/build/f3/';
async function paint(t){const i=Math.round(t*TL.fps),f=D3+String(i).padStart(5,'0')+'.jpg';draw.X3.img=null;if(draw.is3(t)&&fs.existsSync(f)){const {loadImage}=require('../forecasting/node_modules/@napi-rs/canvas');draw.X3.img=await loadImage(f)}draw(t)}
const [m,...a]=process.argv.slice(2);
if(m=='still')(async()=>{const [d,...ts]=a;fs.mkdirSync(d,{recursive:true});for(const q of ts){const [id,f]=q.split('@'),l=TL.lines.find(l=>l.id==id),t=l?l.s+(l.e-l.s)*(f??.95):+id;await paint(Math.round(t*TL.fps)/TL.fps);fs.writeFileSync(`${d}/${q}.jpg`,cv.toBuffer('image/jpeg',85))}})();
else{const [k,n,o]=[+a[0],+a[1],a[2]],F=TL.frames,A=a[3]?Math.floor(TL.scenes.find(q=>q.id==a[3]).s*TL.fps):0,Z=a[4]?Math.floor(TL.scenes.find(q=>q.id==a[4]).e*TL.fps):F,s=A+Math.floor((Z-A)*k/n),e=A+Math.floor((Z-A)*(k+1)/n);
 const ff=require('child_process').spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',`${W}x${H}`,'-r',TL.fps,'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-threads','1',o],{stdio:['pipe','inherit','inherit']});
 (async()=>{for(let i=s;i<e;i++){await paint(i/TL.fps);if(!ff.stdin.write(Buffer.from(cv.data())))await new Promise(r=>ff.stdin.once('drain',r));if((i-s)%500==0)console.log(k,i-s,'/',e-s)}ff.stdin.end();ff.on('close',()=>console.log('done',k))})()}
