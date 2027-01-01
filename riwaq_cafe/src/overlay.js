// node overlay.js OUT worker n | node overlay.js OUT still t t t
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const [,,O,a,...r]=process.argv;const F=process.env.FONTS;
const b=w=>`@font-face{font-family:P;font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(F,`poppins/files/poppins-latin-${w}-normal.woff2`)).toString('base64')})}`;
(async()=>{fs.mkdirSync(O,{recursive:true});const br=await chromium.launch({args:['--run-all-compositor-stages-before-draw','--disable-new-content-rendering-timeout','--disable-checker-imaging','--disable-threaded-animation','--disable-threaded-scrolling','--disable-image-animation-resync','--disable-partial-raster']});const p=await br.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+path.join(__dirname,'overlay.html'));await p.evaluate(c=>{document.getElementById('fonts').textContent=c},[500,600,700].map(b).join(''));await p.evaluate(async()=>{for(const w of[500,600,700])await document.fonts.load(w+' 20px P','Aé·²×–')});
if(process.env.ALT)await p.evaluate(a=>{window.ALT=a},+process.env.ALT);const base=+process.env.T0||0;const full=t=>[[10.3,17.7],[18.3,27.7],[28.3,35.2],[35.8,42.7],[43.3,46.7],[47.3,56.7],[57.3,60.7],[78.3,86.7],[87.3,96.7],[150.3,155.7],[1000.3,1022.7],[1023.3,1047.2]].some(([x,y])=>t>x&&t<y);
const shot=async(f,t)=>{await p.evaluate(t=>new Promise(r=>{seek(t);requestAnimationFrame(()=>requestAnimationFrame(r))}),t);await p.screenshot(full(t)&&a!='still'?{path:`${O}/${f}.png`}:{path:`${O}/${f}.png`,omitBackground:true})};
if(a=='still'){for(const t of r)await shot('s'+String(Math.round(t*100)).padStart(6,'0'),+t)}
else{await p.evaluate(()=>seek(1015));await p.screenshot();await p.waitForTimeout(300);await p.screenshot({omitBackground:true}) /* the first pictures of a fresh page can come out white */
for(let f=+a+(+r[1]||0);f<Math.min(+r[2]||1e9,244*24);f+=+r[0]){const n=String(f).padStart(5,'0');if(fs.existsSync(`${O}/${n}.png`))continue;await shot(n,base+f/24)}}
await br.close()})();
