// Drawing kit: theme, text, panels, charts, code window, cartoon characters.
const {createCanvas,GlobalFonts}=require('@napi-rs/canvas');
const F=__dirname+'/node_modules/@fontsource/';
for(const w of [400,700,800])for(const s of ['arabic','latin'])GlobalFonts.registerFromPath(F+`baloo-bhaijaan-2/files/baloo-bhaijaan-2-${s}-${w}-normal.woff2`,s=='arabic'?'BalooA':'BalooL');
for(const w of [400,700])GlobalFonts.registerFromPath(F+`jetbrains-mono/files/jetbrains-mono-latin-${w}-normal.woff2`,'JB');
GlobalFonts.registerFromPath('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','DJ');
const W=1920,H=1080,cv=createCanvas(W,H),c=cv.getContext('2d');
const C={bg:'#0a1020',bg2:'#101b36',panel:'#121c35',line:'#2a3a62',ink:'#eef3ff',mute:'#9fb0d3',blue:'#338ced',orange:'#e76624',teal:'#00a888',yellow:'#d28e05',cyan:'#5cc8ff',gold:'#ffc94d',good:'#2fc26b',bad:'#ff6b6b',violet:'#9887ef'};
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,p)=>a+(b-a)*p;
const io=p=>(p=cl(p),p*p*(3-2*p)),out=p=>1-Math.pow(1-cl(p),3);
const pop=p=>(p=cl(p),p==0?0:1+2.2*Math.pow(p-1,3)+1.2*Math.pow(p-1,2));
const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const font=(s,w=700,m)=>`${w} ${s}px ${m?'JB':'BalooL, BalooA, DJ'}`;
function text(s,x,y,o={}){c.save();c.font=font(o.size||32,o.w||700,o.mono);c.fillStyle=o.color||C.ink;c.textAlign=o.align||'left';c.textBaseline='middle';
  c.direction=/[\u0600-\u06ff]/.test(s)?'rtl':'ltr';if(o.a!=null)c.globalAlpha*=cl(o.a);if(o.glow){c.shadowColor=o.glow;c.shadowBlur=o.gb||24}
  if(o.scale!=null){c.translate(x,y);c.scale(o.scale,o.scale);x=y=0}c.fillText(s,x,y+(o.mono?0:(o.size||32)*.06));const w=c.measureText(s).width;c.restore();return w}
const tw=(s,size,w=700,m)=>{c.font=font(size,w,m);return c.measureText(s).width};
function rr(x,y,w,h,r){c.beginPath();c.roundRect(x,y,w,h,r)}
const fade=(a,f)=>{if(a<=0)return;c.save();c.globalAlpha*=cl(a);f();c.restore()};
// appear: fade + rise
const rise=(p,f,d=26)=>{if(p<=0)return;c.save();c.globalAlpha*=cl(p*1.4);c.translate(0,(1-out(p))*d);f();c.restore()};
function panel(x,y,w,h,o={}){c.save();c.shadowColor=o.glow||'rgba(0,0,0,.45)';c.shadowBlur=o.glow?34:26;c.shadowOffsetY=o.glow?0:8;
  const g=c.createLinearGradient(0,y,0,y+h);g.addColorStop(0,o.f1||'#17233f');g.addColorStop(1,o.f2||'#0f1830');c.fillStyle=g;rr(x,y,w,h,o.r??22);c.fill();c.restore();
  c.strokeStyle=o.stroke||C.line;c.lineWidth=o.lw||1.5;rr(x,y,w,h,o.r??22);c.stroke();
  if(o.title){c.fillStyle=o.tc||C.cyan;rr(x+26,y+24,6,30,3);c.fill();text(o.title,x+44,y+39,{size:o.ts||28,w:700});if(o.sub)text(o.sub,x+w-26,y+39,{size:26,w:400,color:C.mute,align:'right'})}}
function chip(s,x,y,o={}){const sz=o.size||28,w=tw(s,sz,700)+sz*1.4,h=sz*1.75;c.save();c.fillStyle=o.fill||'rgba(92,200,255,.14)';c.strokeStyle=o.stroke||C.cyan;c.lineWidth=2;rr(x-w/2,y-h/2,w,h,h/2);c.fill();c.stroke();c.restore();text(s,x,y,{size:sz,align:'center',color:o.color||C.ink})}
function chart(x,y,w,h,v0,v1,n,o={}){const X=i=>x+(o.pad??30)+(w-2*(o.pad??30))*i/(n-1),Y=v=>y+h-(v-v0)/(v1-v0)*h;return{x,y,w,h,X,Y,
  axes(p=1,ticks=[],labs){fade(p,()=>{c.lineWidth=1;for(const t of ticks){c.strokeStyle='rgba(159,176,211,.16)';c.beginPath();c.moveTo(x,Y(t));c.lineTo(x+w*io(p),Y(t));c.stroke();text(String(t),x-14,Y(t),{size:22,w:400,color:C.mute,align:'right'})}
    c.strokeStyle='#52658f';c.lineWidth=2;c.beginPath();c.moveTo(x,y+h);c.lineTo(x+w*io(p),y+h);c.stroke();
    (labs||[]).forEach((l,i)=>l!=null&&text(String(l),X(i),y+h+28,{size:o.ls||22,w:400,color:C.mute,align:'center'}))})},
  // polyline through [i,v] pairs revealed to progress p
  line(pts,p,col,q={}){if(p<=0||pts.length<2)return;const P=pts.map(([i,v])=>[X(i),Y(v)]),N=(P.length-1)*cl(p),k=Math.floor(N),L=P.slice(0,k+1);if(k<P.length-1)L.push([mix(P[k][0],P[k+1][0],N-k),mix(P[k][1],P[k+1][1],N-k)]);
    c.save();if(q.area){const g=c.createLinearGradient(0,y,0,y+h);g.addColorStop(0,col+'55');g.addColorStop(1,col+'00');c.fillStyle=g;c.beginPath();c.moveTo(L[0][0],y+h);L.forEach(a=>c.lineTo(...a));c.lineTo(L.at(-1)[0],y+h);c.fill()}
    c.strokeStyle=col;c.lineWidth=q.lw||4;c.lineJoin=c.lineCap='round';if(q.dash)c.setLineDash(q.dash);if(!q.flat){c.shadowColor=col;c.shadowBlur=14}c.beginPath();L.forEach((a,i)=>i?c.lineTo(...a):c.moveTo(...a));c.stroke();c.restore();
    if(q.dots)P.forEach((a,i)=>{const d=cl(N-i+1);if(d>0&&N>=i-.01)dot(a[0],a[1],q.dots,col)})},
  band(pts,p,col,a=.25){if(p<=0)return;c.save();c.beginPath();c.rect(x,y-80,X(pts[0][0])-x+(X(pts.at(-1)[0])-X(pts[0][0]))*cl(p),h+160);c.clip();c.globalAlpha*=a;c.fillStyle=col;c.beginPath();pts.forEach((q,i)=>c[i?'lineTo':'moveTo'](X(q[0]),Y(q[2])));[...pts].reverse().forEach(q=>c.lineTo(X(q[0]),Y(q[1])));c.fill();c.restore();
    c.save();c.globalAlpha*=.8*cl(p*2);c.beginPath();c.rect(x,y-80,X(pts[0][0])-x+(X(pts.at(-1)[0])-X(pts[0][0]))*cl(p),h+160);c.clip();c.strokeStyle=col;c.lineWidth=2;c.setLineDash([8,8]);for(const k of [1,2]){c.beginPath();pts.forEach((q,i)=>c[i?'lineTo':'moveTo'](X(q[0]),Y(q[k])));c.stroke()}c.restore()}}}
function dot(x,y,r,col,o={}){c.save();c.beginPath();c.arc(x,y,r+3,0,7);c.fillStyle=C.panel;c.fill();c.beginPath();c.arc(x,y,r,0,7);if(o.hollow){c.strokeStyle=col;c.lineWidth=4;c.stroke()}else{c.fillStyle=col;c.shadowColor=col;c.shadowBlur=o.glow||8;c.fill()}c.restore()}
function ring(x,y,r,col,t){c.save();c.strokeStyle=col;c.lineWidth=5;c.shadowColor=col;c.shadowBlur=20;c.beginPath();c.arc(x,y,r+Math.sin(t*5)*3,0,7);c.stroke();c.restore()}
function table(x,y,cols,rows,o={}){const rh=o.rh||52,cw=o.cw||180,p=o.p||(()=>1);const ws=Array.isArray(cw)?cw:cols.map(()=>cw),tot=ws.reduce((a,b)=>a+b);fade(o.ha??1,()=>{c.fillStyle='#21407a';rr(x,y,tot,rh,[12,12,0,0]);c.fill();let xx=x;cols.forEach((k,i)=>{text(k,xx+ws[i]/2,y+rh/2,{size:o.hs||26,align:'center'});xx+=ws[i]})});
  rows.forEach((r,j)=>rise(p(j),()=>{const yy=y+rh*(j+1);c.fillStyle=(o.hl&&o.hl(j))||(j%2?'#15213f':'#1a294b');c.fillRect(x,yy,tot,rh-2);let xx=x;r.forEach((v,i)=>{const q=typeof v=='object'?v:{s:v};text(String(q.s),xx+ws[i]/2,yy+rh/2,{size:o.size||28,align:'center',color:q.c||C.ink,a:q.a??1});xx+=ws[i]})},14))}
// SAS editor: lines appear by typing; hl = line index to highlight
const KW=/^(data|run|proc|input|format|datalines|series|id|forecast|sgplot|esm|print|var|where)\b/i;
function code(x,y,w,h,lines,typed,o={}){panel(x,y,w,h,{f1:'#0c1428',f2:'#0a1122'});c.fillStyle='#1a2645';rr(x,y,w,54,[22,22,0,0]);c.fill();['#ff6b6b','#ffc94d','#2fc26b'].forEach((q,i)=>{c.fillStyle=q;c.beginPath();c.arc(x+30+i*26,y+27,8,0,7);c.fill()});text(o.name||'program.sas',x+125,y+28,{size:24,mono:1,w:400,color:C.mute});
  const sz=o.size||27,lh=o.lh||sz*1.62;let left=typed*lines.join('').length;const hi=[].concat(o.hl??[]);
  lines.forEach((L,i)=>{if(left<=0)return;const s=L.slice(0,Math.ceil(left));left-=L.length;const yy=y+90+i*lh,on=hi.includes(i);
    if(on){c.fillStyle='rgba(255,201,77,.17)';rr(x+10,yy-lh/2,w-20,lh,8);c.fill();c.fillStyle=C.gold;c.fillRect(x+10,yy-lh/2,5,lh)}
    c.save();if(hi.length&&!on)c.globalAlpha*=.5;text(String(i+1),x+48,yy,{size:sz*.8,mono:1,w:400,color:'#53648c',align:'right'});
    let xx=x+66;for(const tk of s.match(/'[^']*'d?|\s+|[\w.]+|[^\s\w]/g)||[]){const col=/^'/.test(tk)?'#d59bff':/^\d/.test(tk)?'#7fe0b0':KW.test(tk)?'#6cb8ff':/^(model|lead|outfor|outstat|plot|interval|markers|x|y)$/.test(tk)?'#ffc94d':C.ink;c.font=font(sz,KW.test(tk)?700:400,1);text(tk,xx,yy,{size:sz,mono:1,w:KW.test(tk)?700:400,color:col});xx+=tw(tk,sz,400,1)}
    c.restore();if(left<=0&&typed<1&&left+L.length>0){c.fillStyle=C.cyan;c.fillRect(xx+2,yy-sz*.6,3,sz*1.2)}})}
// ── characters (waist-up). o:{talk 0..1, t, mood:'happy'|'sad'|'wow'|'think', look -1..1, arm 0..1}
function face(o,sk,b){const t=o.t,bl=((t+b*1.7)%3.7)<.13,lk=(o.look||0)*5,up=o.mood=='wow'?-8:o.mood=='sad'?3:0;
  for(const s of [-1,1]){c.fillStyle='#fff';c.beginPath();c.ellipse(s*30,-6,16,bl?2:o.mood=='wow'?21:18,0,0,7);c.fill();if(!bl){c.fillStyle='#1d2238';c.beginPath();c.arc(s*30+lk,-4,9,0,7);c.fill();c.fillStyle='#fff';c.beginPath();c.arc(s*30+lk+3,-8,3,0,7);c.fill()}
    c.strokeStyle=o.brow||'#2b1d18';c.lineWidth=6;c.lineCap='round';c.beginPath();const tl=o.mood=='sad'?-8:o.mood=='think'?(s>0?-6:4):2;{const q=o.mood=='sad'?8:o.mood=='think'?(s>0?-6:3):2;const z=o.mood=='think'&&s>0?-10:0;c.moveTo(s*16,-34+up+z-(o.mood=='sad'?q:-0));c.lineTo(s*44,-34+up+z+(o.mood=='sad'?q:q))};c.stroke()}
  c.fillStyle='rgba(255,110,110,.28)';for(const s of [-1,1]){c.beginPath();c.ellipse(s*50,24,13,9,0,0,7);c.fill()}
  c.fillStyle=sk[1];c.beginPath();c.ellipse(0,16,8,6,0,0,7);c.fill()}
function mouth(o,y=44){const k=o.talk||0;c.save();if(k>.08){c.fillStyle='#6b1f2a';c.beginPath();c.ellipse(0,y,15+5*Math.sin(o.t*9),3+17*k,0,0,7);c.fill();c.save();c.clip();c.fillStyle='#ff8c8c';c.beginPath();c.ellipse(0,y+4+15*k,12,8,0,0,7);c.fill();c.fillStyle='#fff';c.fillRect(-14,y-4-17*k,28,7);c.restore()}else{c.strokeStyle='#6b1f2a';c.lineWidth=5;c.lineCap='round';c.beginPath();if(o.mood=='sad')c.arc(0,y+16,16,1.2*Math.PI,1.8*Math.PI);else c.arc(0,y-14,20,.2*Math.PI,.8*Math.PI);c.stroke()}c.restore()}
function arm(s,col,sk,a,w=1){// s side, a raise 0..1
  c.strokeStyle=col;c.lineWidth=40;c.lineCap=c.lineJoin='round';const ex=s*(128+8*a),ey=mix(235,205,a),hx=s*mix(108,150,a),hy=mix(330,120,a);c.beginPath();c.moveTo(s*78,140);c.quadraticCurveTo(ex,ey-20,ex,ey);c.lineTo(hx,hy);c.stroke();c.fillStyle=sk;c.beginPath();c.arc(hx+s*2,hy-(a>.3?16:-12),23,0,7);c.fill()}
function person(kind,x,y,s,o={}){const t=o.t,b={host:1,lolo:2,hassan:3,zara:4,hagg:5}[kind],k=o.talk||0,br=Math.sin(t*2.1+b)*3;c.save();c.translate(x,y+br-k*4);c.scale(s,s);
  const sk={host:['#d9a07a','#c08560'],lolo:['#efbd96','#d79c74'],hassan:['#c98d63','#ad7450'],zara:['#e0ab84','#c48d66'],hagg:['#c98d63','#ad7450']}[kind],body={host:'#199e8f',lolo:'#f0a92b',hassan:'#f4f6fb',zara:'#6b3fb3',hagg:'#e6eef8'}[kind];
  const wave=(o.arm??(k>.05||o.speaking?.55+.3*Math.sin(t*2.7+b):0));
  // body
  if(kind=='lolo'){c.fillStyle='#3a2026';c.beginPath();c.ellipse(0,10,98,108,0,0,7);c.fill();c.beginPath();c.arc(-62,-92,40,0,7);c.arc(62,-92,40,0,7);c.fill();c.fillStyle='#ff5d8f';for(const q of [-1,1]){c.beginPath();c.arc(q*50,-72,11,0,7);c.fill()}}
  if(kind=='zara'){c.fillStyle='#8f56dd';c.beginPath();c.ellipse(0,14,104,120,0,0,7);c.fill();c.beginPath();c.moveTo(-90,60);c.lineTo(-130,200);c.lineTo(130,200);c.lineTo(90,60);c.fill()}
  c.fillStyle=body;c.beginPath();c.moveTo(-98,360);c.lineTo(-100,170);c.quadraticCurveTo(-96,112,-36,104);c.lineTo(36,104);c.quadraticCurveTo(96,112,100,170);c.lineTo(98,360);c.fill();
  if(kind=='hassan'){c.fillStyle='#e8486a';for(let i=-2;i<3;i++)c.fillRect(i*36-9,150,18,210);c.fillStyle='#fff';c.fillRect(-94,136,188,20);c.fillStyle='#e8486a';c.beginPath();c.moveTo(-26,104);c.lineTo(0,122);c.lineTo(-26,140);c.moveTo(26,104);c.lineTo(0,122);c.lineTo(26,140);c.fill()}
  if(kind=='host'){c.strokeStyle='#fff';c.lineWidth=5;c.lineCap='round';c.lineJoin='round';c.beginPath();c.moveTo(-34,225);c.lineTo(-12,200);c.lineTo(8,212);c.lineTo(36,176);c.stroke();c.strokeStyle='#0f7468';c.beginPath();c.moveTo(-20,112);c.lineTo(-24,150);c.moveTo(20,112);c.lineTo(24,150);c.stroke()}
  if(kind=='lolo'){text('?!',0,205,{size:70,w:800,color:'#fff',align:'center'})}
  if(kind=='zara'){c.fillStyle='#ffc94d';for(let i=0;i<5;i++){c.beginPath();c.arc(-48+i*24,150+Math.sin(i/4*3.14)*22,8,0,7);c.fill()}}
  if(kind=='hagg'){c.fillStyle='#fff';c.beginPath();c.moveTo(-30,104);c.lineTo(0,196);c.lineTo(30,104);c.fill();c.strokeStyle='#9fb2cf';c.lineWidth=4;c.beginPath();c.moveTo(-34,104);c.lineTo(0,200);c.lineTo(34,104);c.moveTo(0,200);c.lineTo(0,360);c.stroke();c.fillStyle='#6b4a2f';for(const q of[-1,1]){c.beginPath();c.moveTo(q*40,108);c.quadraticCurveTo(q*94,114,q*100,170);c.lineTo(q*98,360);c.lineTo(q*52,360);c.closePath();c.fill()}}
  arm(-1,kind=='hassan'?'#e3e8f4':body,sk[0],kind=='zara'?.35+.2*Math.sin(t*3):wave*.35);arm(1,kind=='hassan'?'#e3e8f4':body,sk[0],kind=='zara'?.35+.2*Math.cos(t*3):wave);
  c.fillStyle=sk[1];c.fillRect(-22,70,44,44);
  c.save();c.translate(0,70);c.rotate(Math.sin(t*1.3+b)*.035+(o.tilt||0));c.translate(0,-70);
  if(kind!='zara'){c.fillStyle=sk[1];for(const q of [-1,1]){c.beginPath();c.arc(q*82,8,16,0,7);c.fill()}}
  c.fillStyle=sk[0];c.beginPath();c.ellipse(0,0,82,90,0,0,7);c.fill();
  if(kind=='host'){c.fillStyle='#2b1d18';c.beginPath();c.moveTo(-84,4);c.quadraticCurveTo(-78,82,0,94);c.quadraticCurveTo(78,82,84,4);c.quadraticCurveTo(66,30,40,26);c.quadraticCurveTo(0,16,-40,26);c.quadraticCurveTo(-66,30,-84,4);c.fill();c.fillStyle=sk[0];c.beginPath();c.ellipse(0,44,27,18,0,0,7);c.fill();c.fillStyle='#2b1d18';c.beginPath();c.moveTo(-88,-8);c.quadraticCurveTo(-100,-100,-20,-104);c.quadraticCurveTo(70,-122,90,-40);c.lineTo(86,-8);c.quadraticCurveTo(70,-54,20,-52);c.quadraticCurveTo(-50,-50,-88,-8);c.fill()}
  if(kind=='lolo'){c.fillStyle='#3a2026';c.beginPath();c.moveTo(-86,0);c.quadraticCurveTo(-90,-98,0,-98);c.quadraticCurveTo(90,-98,86,0);c.quadraticCurveTo(66,-50,10,-58);c.quadraticCurveTo(-60,-54,-86,0);c.fill()}
  if(kind=='zara'){c.fillStyle='#7a45c8';c.beginPath();c.moveTo(-90,-4);c.quadraticCurveTo(-88,-106,0,-106);c.quadraticCurveTo(88,-106,90,-4);c.quadraticCurveTo(40,-62,-90,-4);c.fill();c.fillStyle='#ffc94d';c.beginPath();c.arc(0,-62,10,0,7);c.fill();c.strokeStyle='#ffc94d';c.lineWidth=5;for(const q of [-1,1]){c.beginPath();c.arc(q*84,44,15,0,7);c.stroke()}}
  if(kind=='hassan'){c.fillStyle='#fff';c.beginPath();c.roundRect(-84,-92,168,50,14);c.fill();c.beginPath();c.ellipse(0,-92,74,30,0,0,7);c.fill();c.fillStyle='#e8486a';c.fillRect(-84,-62,168,14)}
  if(kind=='hagg'){c.fillStyle='#f2f5fb';c.beginPath();c.moveTo(-78,20);c.quadraticCurveTo(-70,100,0,104);c.quadraticCurveTo(70,100,78,20);c.quadraticCurveTo(56,42,36,34);c.quadraticCurveTo(0,22,-36,34);c.quadraticCurveTo(-56,42,-78,20);c.fill();c.fillStyle=sk[0];c.beginPath();c.ellipse(0,52,28,17,0,0,7);c.fill();c.fillStyle='#fff';c.beginPath();c.moveTo(-80,-44);c.quadraticCurveTo(-78,-112,0,-114);c.quadraticCurveTo(78,-112,80,-44);c.quadraticCurveTo(0,-66,-80,-44);c.fill();c.strokeStyle='#c3cfe4';c.lineWidth=3;for(let i=-2;i<3;i++){c.beginPath();c.moveTo(i*28,-54);c.lineTo(i*20,-104);c.stroke()}}
  face({...o,brow:kind=='hagg'?'#dfe5f0':kind=='hassan'?'#8b8f9c':null},sk,b);
  if(kind=='host'){c.strokeStyle='#5cc8ff';c.lineWidth=5;for(const q of [-1,1]){c.beginPath();c.roundRect(q*30-26,-30,52,48,16);c.stroke()}c.beginPath();c.moveTo(-4,-8);c.lineTo(4,-8);c.stroke()}
  mouth(o,kind=='hassan'?52:kind=='hagg'?54:46);
  if(kind=='hassan'){c.fillStyle='#8b8f9c';c.beginPath();c.moveTo(0,24);c.quadraticCurveTo(44,18,56,44);c.quadraticCurveTo(26,46,0,36);c.quadraticCurveTo(-26,46,-56,44);c.quadraticCurveTo(-44,18,0,24);c.fill()}
  c.restore();c.restore()}
function icecream(x,y,s,a=0){c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);c.fillStyle='#e0a050';c.beginPath();c.moveTo(-34,0);c.lineTo(34,0);c.lineTo(0,96);c.fill();c.strokeStyle='#b87a30';c.lineWidth=3;c.beginPath();c.moveTo(-18,0);c.lineTo(10,66);c.moveTo(18,0);c.lineTo(-10,66);c.stroke();for(const [q,w,e] of [['#ff8fb1',-20,-14],['#fff3d6',20,-14],['#8fe0c8',0,-44]]){c.fillStyle=q;c.beginPath();c.arc(w,e,27,0,7);c.fill()}c.restore()}
function cart(x,y,s,t){c.save();c.translate(x,y);c.scale(s,s);c.fillStyle='#8a5a2b';c.fillRect(-150,-180,10,180);c.fillRect(140,-180,10,180);for(let i=0;i<8;i++){c.fillStyle=i%2?'#fff':'#e8486a';c.beginPath();c.moveTo(-180+i*45,-240);c.lineTo(-135+i*45,-240);c.lineTo(-135+i*45,-178);c.arc(-157.5+i*45,-178,22.5,0,Math.PI);c.fill()}
  const g=c.createLinearGradient(0,-60,0,80);g.addColorStop(0,'#5cc8ff');g.addColorStop(1,'#2b6fd0');c.fillStyle=g;c.beginPath();c.roundRect(-170,-60,340,140,18);c.fill();text('ICE CREAM',0,12,{size:46,w:800,align:'center',color:'#fff'});for(const q of [-95,95]){c.save();c.translate(q,95);c.rotate(t*.4);c.fillStyle='#1b2442';c.beginPath();c.arc(0,0,40,0,7);c.fill();c.strokeStyle='#ffc94d';c.lineWidth=6;c.stroke();for(let i=0;i<4;i++){c.rotate(Math.PI/4);c.beginPath();c.moveTo(-36,0);c.lineTo(36,0);c.lineWidth=3;c.stroke()}c.restore()}c.restore()}
function backdrop(t,warm=0){const g=c.createLinearGradient(0,0,W,H);g.addColorStop(0,warm?'#1b1038':'#0a1020');g.addColorStop(1,warm?'#3a1450':'#13234a');c.fillStyle=g;c.fillRect(0,0,W,H);
  c.strokeStyle='rgba(120,160,240,.07)';c.lineWidth=1;const o=(t*8)%60;c.beginPath();for(let x=-o;x<W;x+=60){c.moveTo(x,0);c.lineTo(x,H)}for(let y=0;y<H;y+=60){c.moveTo(0,y);c.lineTo(W,y)}c.stroke();
  for(const [x,y,r,q] of [[260+80*Math.sin(t*.13),200,620,warm?'rgba(190,90,255,.20)':'rgba(57,135,229,.20)'],[1650,900+60*Math.cos(t*.17),700,warm?'rgba(255,120,90,.16)':'rgba(25,158,112,.15)']]){const h=c.createRadialGradient(x,y,0,x,y,r);h.addColorStop(0,q);h.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=h;c.fillRect(0,0,W,H)}
  for(let i=0;i<46;i++){const z=.3+rnd(i),x=((rnd(i+50)*W+t*14*z)%(W+40))-20,y=(rnd(i+99)*H+Math.sin(t*.5+i)*12);c.globalAlpha=.10+.22*rnd(i+7);c.fillStyle=i%3?C.cyan:C.gold;c.beginPath();c.arc(x,y,1.5+2.6*z,0,7);c.fill()}
  // faint far line charts
  c.globalAlpha=.09;c.strokeStyle=C.cyan;c.lineWidth=3;for(let k=0;k<2;k++){c.beginPath();for(let x=0;x<=W;x+=60){const v=620+k*220-60*Math.sin(x/210+k*2+t*.12)-x*.12;x?c.lineTo(x,v):c.moveTo(x,v)}c.stroke()}c.globalAlpha=1}
module.exports={cv,c,W,H,C,cl,mix,io,out,pop,rnd,text,tw,rr,fade,rise,panel,chip,chart,dot,ring,table,code,person,icecream,cart,backdrop};
