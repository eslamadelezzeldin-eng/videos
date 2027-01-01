// node riskshow.js OUT k n total | node risks3d.js OUT still t t
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const[,,O,a,...r]=process.argv,FD=process.env.FONTS;
(async()=>{fs.mkdirSync(O,{recursive:true});const b=await chromium.launch({args:['--disable-partial-raster','--disable-checker-imaging']}),p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+path.join(__dirname,'riskshow.html'));
await p.evaluate(c=>{document.getElementById('fonts').textContent=c},[500,600,700,800].map(w=>`@font-face{font-family:P;font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(FD,`poppins/files/poppins-latin-${w}-normal.woff2`)).toString('base64')})}`).join(''));await p.evaluate(async()=>{for(const w of[500,600,700,800])await document.fonts.load(w+' 20px P')});
const go=async(t,f)=>{await p.evaluate(t=>new Promise(q=>{seek(t);requestAnimationFrame(()=>requestAnimationFrame(q))}),t);await p.screenshot({path:f,omitBackground:true})};
await go(10,O+'/_w'+a+'.png');await go(20,O+'/_w'+a+'.png');fs.unlinkSync(O+'/_w'+a+'.png');
if(a=='still')for(const t of r)await go(+t,`${O}/${String(Math.round(t*24)).padStart(5,'0')}.png`);else for(let f=+a;f<+r[1];f+=+r[0])await go(f/24,`${O}/${String(f).padStart(5,'0')}.png`);await b.close()})();
