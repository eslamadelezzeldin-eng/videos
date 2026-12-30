// node netdoc.js OUT.png - network diagram in the project file's own style, same links as the film
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const F=process.env.FONTS;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1720,height:900},deviceScaleFactor:2});await p.goto('file://'+path.join(__dirname,'netdoc.html'));
await p.evaluate(c=>{document.getElementById('fonts').textContent=c},[500,600,700].map(w=>`@font-face{font-family:P;font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(F,`poppins/files/poppins-latin-${w}-normal.woff2`)).toString('base64')})}`).join(''));
await p.evaluate(()=>Promise.all([500,600,700].map(w=>document.fonts.load(w+' 20px P'))));await p.screenshot({path:process.argv[2]});await b.close()})();
