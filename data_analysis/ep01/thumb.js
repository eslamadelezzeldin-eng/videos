// YouTube cover: build/thumb.jpg (1920x1080)
const K=require('../../forecasting/kit.js'),{cv,c,W,H,text,person,rr}=K,fs=require('fs'),TL=require('./build/timeline.json'),{loadImage}=require('../../forecasting/node_modules/@napi-rs/canvas');
const big=(s,x,y,z,col,rot=0)=>{c.save();c.translate(x,y);c.rotate(rot);c.font=`800 ${z}px BalooL, BalooA, DJ`;c.textAlign='center';c.textBaseline='middle';c.direction='rtl';c.lineJoin='round';c.lineWidth=z*.2;c.strokeStyle='#060916';c.strokeText(s,0,0);c.fillStyle=col;c.fillText(s,0,0);c.restore()};
(async()=>{const l=TL.lines.find(l=>l.id=='b11'),f=Math.round((l.s+(l.e-l.s)*.97)*25);const im=await loadImage(`${__dirname}/build/f3/${String(f).padStart(5,'0')}.jpg`),z=1.3;c.fillStyle='#070b18';c.fillRect(0,0,W,H);c.drawImage(im,-820,-190,W*z,H*z);
const g=c.createLinearGradient(700,0,1250,0);g.addColorStop(0,'rgba(7,11,24,0)');g.addColorStop(1,'rgba(7,11,24,.86)');c.fillStyle=g;c.fillRect(0,0,W,H);
big('بعنا أكتر',1330,150,205,'#43e08a',-.03);big('وكسبنا أقل؟!',1370,390,190,'#ff5b70',-.03);person('hagg',1640,720,1.4,{t:1,mood:'sad',look:-1});
c.fillStyle='#ffc94d';rr(850,840,560,150,30);c.fill();text('Data Analysis',1130,915,{size:78,w:800,align:'center',color:'#0a1020'});big('الحلقة 1',1130,745,110,'#fff');
fs.writeFileSync(__dirname+'/build/thumb.jpg',cv.toBuffer('image/jpeg',92))})();
