// The bridge from an episode to the channel's outro: Faheem's teal circle grows until it is the outro's own background,
// his glasses jump up out of the frame, and the outro's glasses come down in their place.
// node trans.js <film.mp4> <second> <bubble x> <bubble y> <out.mp4>
const K=require('../../forecasting/kit.js'),{cv,c,W,H,cl,mix,io,out,person,rnd}=K,fs=require('fs'),{spawn,execFileSync}=require('child_process'),{loadImage,createCanvas,ImageData}=require('../../forecasting/node_modules/@napi-rs/canvas');
const [film,t0,bx,by,dst]=[process.argv[2],+process.argv[3],+process.argv[4],+process.argv[5],process.argv[6]],FPS=25,D=1.88,N=Math.round(D*FPS);
// Faheem without his glasses: skip just that stroke
let bare=false;const st=c.stroke.bind(c);c.stroke=(...a)=>{if(!(bare&&c.strokeStyle=='#5cc8ff'))st(...a)};
const seg=(t,a,b)=>cl((t-a)/(b-a)),hex=(a,b,k)=>'#'+[1,3,5].map(i=>Math.round(mix(parseInt(a.slice(i,i+2),16),parseInt(b.slice(i,i+2),16),k)).toString(16).padStart(2,'0')).join('');
// k: 0 his thin blue glasses, 1 the logo's round black ones
function glasses(x,y,s,rot,k){c.save();c.translate(x,y);c.rotate(rot);c.scale(s,s);c.lineCap='round';const w=mix(52,60,k),h=mix(48,60,k),r=mix(16,30,k),col=hex('#5cc8ff','#17191c',k);
  if(k>0){c.fillStyle=`rgba(190,225,230,${.28*k})`;for(const q of[-1,1]){c.beginPath();c.roundRect(q*mix(30,34,k)-w/2,-h/2,w,h,r);c.fill()}}
  c.strokeStyle=col;c.lineWidth=mix(5,10,k);for(const q of[-1,1]){c.beginPath();c.roundRect(q*mix(30,34,k)-w/2,-h/2,w,h,r);c.stroke()}c.beginPath();c.moveTo(-4,-2);c.lineTo(4,-2);c.stroke();
  if(k>0){c.globalAlpha=k;for(const q of[-1,1]){c.beginPath();c.moveTo(q*66,-6);c.quadraticCurveTo(q*82,-14,q*96,-8);c.stroke()}}c.restore()}
function frame(t,img,teal){
  const a=seg(t,0,.32),g=seg(t,.3,1.02),ge=g*g*(3-2*g),m=io(seg(t,.34,1)),X=mix(bx,960,m),Y=mix(by,560,m),z=1+.1*ge;
  c.save();c.translate(bx,by);c.scale(z,z);c.translate(-bx,-by);c.drawImage(img,0,0,W,H);c.restore();
  const hop=Math.sin(Math.PI*a)*34,r0=mix(122,152,out(a)),R=r0+2250*Math.pow(ge,1.9),cy=Y-hop*(1-g);
  // the film's gold leads, then the outro's orange and cream, then its teal
  const ring=[['#ffc94d',1.9],['#f3923d',1.25],['#f7e6c4',.6]];for(const[col,q]of ring){const w=q*(10+150*Math.sin(Math.PI*Math.min(1,g*1.05)));c.fillStyle=col;c.globalAlpha=cl(a*4);c.beginPath();c.arc(X,cy,R+w,0,7);c.fill()}c.globalAlpha=1;
  c.save();c.beginPath();c.arc(X,cy,R,0,7);c.clip();c.drawImage(teal,0,0,W,H);
  // Faheem
  const off=seg(t,.98,1.42),fall=seg(t,1.3,1.62),s=mix(.92,2.5,m),px=X,py=cy-8+fall*fall*1150,jump=Math.sin(Math.PI*seg(t,1.0,1.2))*-26,gone=t>=1.0;
  bare=true;person('host',px,py+jump,s,{t:t0+t,mood:t>.95?'wow':'happy',look:mix(Math.sign(960-bx),0,m)});bare=false;c.restore();
  // the same head turn as person() gives, so the glasses sit still on his face until they leave
  const T=t0+t,br=Math.sin(T*2.1+1)*3,tilt=Math.sin(T*1.3+1)*.035;
  if(!gone||off<1){const u=off<.28?-(off/.28)*0:0,dip=Math.sin(Math.PI*seg(t,.86,1.0))*14,up=off*off*(1.6-.6*off)*1150,fx=px+Math.sin(tilt)*76*s,fy=cy-8+(br-6)*s+dip+u;glasses(gone?mix(fx,960,off):fx,gone?mix(fy,fy,off)-up:fy,s*mix(1,1.55,out(off)),tilt+Math.sin(off*6)*.16,seg(t,.8,1.12))}
  // sparks as the circle opens
  const p=seg(t,.28,.8);if(p>0&&p<1)for(let i=0;i<22;i++){const q=i/22*6.283+rnd(i),d=R+70+rnd(i+9)*260*out(p);c.globalAlpha=1-p;c.fillStyle=['#ffc94d','#f3923d','#f7e6c4'][i%3];c.beginPath();c.arc(X+Math.cos(q)*d,cy+Math.sin(q)*d,7+8*rnd(i+3),0,7);c.fill()}c.globalAlpha=1}
(async()=>{const teal=await loadImage(execFileSync('ffmpeg',['-v','error','-i',__dirname+'/outro.mp4','-frames:v','1','-f','image2pipe','-c:v','png','-'],{maxBuffer:1e8}));
  const raw=execFileSync('ffmpeg',['-v','error','-ss',t0,'-i',film,'-frames:v',N,'-f','image2pipe','-c:v','mjpeg','-q:v','1','-'],{maxBuffer:1e9}),im=[];let i=0;while((i=raw.indexOf(Buffer.from([0xff,0xd8,0xff]),i))>=0){im.push(i);i+=3}
  const ff=spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',`${W}x${H}`,'-r',FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','6','-pix_fmt','yuv420p',dst],{stdio:['pipe','inherit','inherit']});
  for(let n=0;n<N;n++){const k=Math.min(n,im.length-1);frame(n/FPS,await loadImage(raw.subarray(im[k],im[k+1]||raw.length)),teal);if(!ff.stdin.write(Buffer.from(cv.data())))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();ff.on('close',()=>console.log('bridge',N,'frames'))})();
