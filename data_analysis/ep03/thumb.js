// YouTube cover: build/thumb.jpg (1920x1080)
const K=require('../../forecasting/kit.js'),{cv,c,W,H,text,person,rr}=K,fs=require('fs'),TL=require('./build/timeline.json'),{loadImage}=require('../../forecasting/node_modules/@napi-rs/canvas');
const big=(s,x,y,z,col,rot=0)=>{c.save();c.translate(x,y);c.rotate(rot);c.font=`800 ${z}px BalooL, BalooA, DJ`;c.textAlign='center';c.textBaseline='middle';c.direction='rtl';c.lineJoin='round';c.lineWidth=z*.2;c.strokeStyle='#060916';c.strokeText(s,0,0);c.fillStyle=col;c.fillText(s,0,0);c.restore()};
(async()=>{const l=TL.lines.find(l=>l.id=='f2'),f=Math.round((l.s+(l.e-l.s)*.98)*25);const im=await loadImage(`${__dirname}/build/f3/${String(f).padStart(5,'0')}.jpg`),z=1.75;c.drawImage(im,-760,-300,W*z,H*z);
const g=c.createLinearGradient(900,0,1250,0);g.addColorStop(0,'rgba(7,11,24,0)');g.addColorStop(1,'rgba(7,11,24,.88)');c.fillStyle=g;c.fillRect(0,0,W,H);
big('مين سرق',1450,170,200,'#ffffff',-.03);big('الصفر؟!',1440,400,250,'#ffc94d',-.03);person('hagg',1680,740,1.35,{t:1,mood:'wow',look:-1});
c.fillStyle='#ffc94d';rr(900,840,540,150,30);c.fill();text('Data Analysis',1170,915,{size:76,w:800,align:'center',color:'#0a1020'});big('الحلقة 3',1180,730,110,'#fff');
fs.writeFileSync(__dirname+'/build/thumb.jpg',cv.toBuffer('image/jpeg',92))})();
