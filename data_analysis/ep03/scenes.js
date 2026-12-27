// Episode 3: everything drawn over the 3D pictures, the flat scenes, captions and screen effects
const K=require('../../forecasting/kit.js'),{cv,c,W,H,C,cl,mix,io,out,pop,rnd,text,tw,rr,fade,rise,panel,person,backdrop}=K;
const {createCanvas}=require('../../forecasting/node_modules/@napi-rs/canvas'),fs=require('fs');
const TL=require('./build/timeline.json'),F=require('./facts.json'),R3=require('./shots3d/ranges.js')(TL);
const LN=Object.fromEntries(TL.lines.map(l=>[l.id,l])),SC=Object.fromEntries(TL.scenes.map(s=>[s.id,s]));
// warp.json: where in the recorded line the word of an effect really falls
const WR=require('./warp.json'),WP=(i,f)=>{if(!WR[i]||f<=0||f>=1)return f;const k=[[0,0],...WR[i],[1,1]];let j=0;while(f>k[j+1][0])j++;const a=k[j],b=k[j+1];return a[1]+(b[1]-a[1])*(f-a[0])/(b[0]-a[0])};
let T=0;const A=(id,f=0)=>LN[id].s+(LN[id].e-LN[id].s)*WP(id,f),P=(id,f=0,d=.5)=>cl((T-A(id,f))/d),on=(a,b)=>T>=LN[a].s-.1&&T<LN[b||a].e+.2;
const EV=fs.readFileSync(__dirname+'/events.txt','utf8').split('\n').filter(l=>/^[a-z]+\d*@/.test(l)).map(l=>{const[k,n]=l.split(/\s+/),[i,f]=k.split('@');return[SC[i]?SC[i].s+ +f:A(i,+f),n]});
const RED='#ff5b70',GRN='#43e08a',SPC={S:'#4fd6c4',L:'#ffc15a',H:'#ff8ba0',Z:'#c58bff'},SPN={S:'فهيم',L:'لولو',H:'عمك الحاج',Z:'العرافة'},who={S:'host',L:'lolo',H:'hagg',Z:'zara'},BGC={S:'#174a5c',L:'#5a3a63',H:'#2d4d86',Z:'#43246e'};
const says=s=>TL.lines.some(l=>l.sp==s&&T>=l.s-.1&&T<=l.e+.1),talk=s=>{const l=TL.lines.find(l=>T>=l.s&&T<=l.e);return l&&l.sp==s?TL.amp[Math.min(TL.amp.length-1,Math.floor(T*TL.fps))]:0};
const guy=(s,x,y,z,o={})=>person(who[s],x,y,z,{t:T,talk:talk(s),speaking:says(s),...o});
function bub(s,m,x,y=790,p=1,look){if(p<=0)return;const a=says(s),r=(a?140:118)*pop(p);c.save();c.shadowColor=a?SPC[s]:'rgba(0,0,0,.6)';c.shadowBlur=a?36:20;c.fillStyle=BGC[s];c.beginPath();c.arc(x,y,r,0,7);c.fill();c.shadowBlur=0;c.clip();guy(s,x,y-8,r/132*.8,{mood:m,look:look??(x<960?1:-1)});c.restore();c.strokeStyle=SPC[s];c.lineWidth=a?8:4;c.beginPath();c.arc(x,y,r,0,7);c.stroke()}
// big outlined words that slam in
function big(s,x,y,o={}){const p=o.p??1;if(p<=0)return;const z=o.size||120,k=o.slam?mix(2.4,1,out(p)):pop(p);c.save();c.translate(x,y);c.rotate(o.rot||0);c.scale(k,k);c.globalAlpha*=cl(p*3);c.font=`800 ${z}px BalooL, BalooA, DJ`;c.textAlign=o.align||'center';c.textBaseline='middle';c.direction=/[\u0600-\u06ff]/.test(s)?'rtl':'ltr';c.lineJoin='round';c.lineWidth=z*.17;c.strokeStyle='rgba(6,9,22,.92)';c.shadowColor=o.glow||'rgba(0,0,0,.6)';c.shadowBlur=o.glow?40:18;c.strokeText(s,0,z*.05);c.shadowBlur=0;c.fillStyle=o.color||'#fff';c.fillText(s,0,z*.05);c.restore()}
function stamp(s,x,y,col,p,rot=-.16){if(p<=0)return;const k=mix(3,1,out(cl(p*1.4)));c.save();c.translate(x,y);c.rotate(rot);c.scale(k,k);c.globalAlpha*=cl(p*4);const w=tw(s,110,800)+90;c.fillStyle='rgba(8,10,22,.78)';rr(-w/2,-90,w,180,22);c.fill();c.strokeStyle=col;c.lineWidth=12;c.stroke();c.lineWidth=4;rr(-w/2+18,-72,w-36,144,12);c.stroke();text(s,0,4,{size:110,w:800,color:col,align:'center'});c.restore()}
const card=(x,y,w,h,col,p,f)=>{if(p<=0)return;const k=pop(p);c.save();c.translate(x+w/2,y+h/2);c.scale(k,k);c.translate(-x-w/2,-y-h/2);panel(x,y,w,h,{stroke:col,glow:col+'88'});f();c.restore()};
const X3={img:null},img3=()=>X3.img&&c.drawImage(X3.img,0,0,W,H);
const badge=(a,b,x,y,col,p)=>{if(p>0)fade(p,()=>{const w=Math.max(tw(a,84,800),tw(b,36,700))+80;c.fillStyle='rgba(6,10,26,.8)';c.strokeStyle=col;c.lineWidth=4;rr(x-w/2,y-95,w,190,26);c.fill();c.stroke();text(a,x,y-24,{size:84,w:800,align:'center',color:col});text(b,x,y+54,{size:36,align:'center'})})};
const lens=(x,y,s,col='#5cc8ff')=>{c.save();c.translate(x,y);c.scale(s,s);c.lineCap='round';c.strokeStyle='#ffc94d';c.lineWidth=26;c.beginPath();c.moveTo(48,48);c.lineTo(100,100);c.stroke();c.fillStyle='rgba(92,200,255,.18)';c.strokeStyle=col;c.lineWidth=16;c.beginPath();c.arc(0,0,64,0,7);c.fill();c.stroke();c.strokeStyle='rgba(255,255,255,.7)';c.lineWidth=8;c.beginPath();c.arc(0,0,44,3.5,4.6);c.stroke();c.restore()};
const fridge=(x,y,s,sad)=>{c.save();c.translate(x,y);c.scale(s,s);c.fillStyle='#0d1530';c.fillRect(-82,172,34,18);c.fillRect(48,172,34,18);const g=c.createLinearGradient(-110,0,110,0);g.addColorStop(0,'#f4f8ff');g.addColorStop(1,'#a9bbdc');c.fillStyle=g;rr(-110,-190,220,366,24);c.fill();c.fillStyle='#7f93ba';c.fillRect(-110,-66,220,6);rr(74,-150,14,62,7);c.fill();rr(74,-36,14,90,7);c.fill();c.fillStyle='#17203c';for(const q of[-34,30]){c.beginPath();c.arc(q-6,-6,12,0,7);c.fill()}c.strokeStyle='#17203c';c.lineWidth=8;c.lineCap='round';c.beginPath();sad?c.arc(-8,56,22,3.5,5.9):c.arc(-8,28,22,.4,2.75);c.stroke();c.restore()};
const coin=(x,y,r)=>{c.save();c.fillStyle='#c98a10';c.beginPath();c.arc(x,y+r*.12,r,0,7);c.fill();c.fillStyle='#ffc94d';c.beginPath();c.arc(x,y,r,0,7);c.fill();c.strokeStyle='#e5a21c';c.lineWidth=r*.14;c.beginPath();c.arc(x,y,r*.74,0,7);c.stroke();c.restore()};
function clock(t0,n,x,y,r){const u=T-t0;if(u<0||u>=n)return;const k=n-Math.floor(u),f=u%1,col=k<=2?RED:C.gold,q=r*(1+.08*(1-f));c.save();c.fillStyle='rgba(6,10,26,.9)';c.beginPath();c.arc(x,y,q,0,7);c.fill();c.strokeStyle='#2a3a62';c.lineWidth=r*.14;c.stroke();c.strokeStyle=c.shadowColor=col;c.shadowBlur=24;c.lineCap='round';c.beginPath();c.arc(x,y,q,-Math.PI/2,-Math.PI/2+6.283*(1-u/n));c.stroke();c.restore();big(String(k),x,y,{size:r*1.15*(1+.35*(1-f)**3),color:k<=2?RED:'#fff'})}
const cp=createCanvas(W,H),cg=cp.getContext('2d'),snap=()=>{cg.setTransform(1,0,0,1,0,0);cg.globalCompositeOperation='copy';cg.drawImage(cv,0,0);return cp};
function arrow(x,y,x2,p,col='#fff'){if(p<=0)return;const e=mix(x,x2,out(p));c.save();c.strokeStyle=c.fillStyle=col;c.lineWidth=16;c.lineCap='round';c.shadowColor='#000';c.shadowBlur=14;c.beginPath();c.moveTo(x,y);c.lineTo(e+20,y);c.stroke();c.beginPath();c.moveTo(e-26,y);c.lineTo(e+26,y-34);c.lineTo(e+26,y+34);c.fill();c.restore()}
const src=(s,p=1)=>text('المصدر: '+s,1880,36,{size:26,w:400,align:'right',color:'#b9c6e6',a:p});
const pill=(x,y,w,h,q,f)=>{c.save();c.translate(x,y);c.scale(q,q);c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=26;c.fillStyle=f;rr(-w/2,-h/2,w,h,h/2);c.fill();c.shadowBlur=0};
const thumb=(x,y,z,col)=>{c.save();c.translate(x,y);c.scale(z,z);c.fillStyle=col;rr(-46,-8,22,54,6);c.fill();c.beginPath();c.moveTo(-16,-6);c.lineTo(4,-46);c.quadraticCurveTo(22,-48,18,-26);c.lineTo(14,-10);c.lineTo(38,-10);c.quadraticCurveTo(52,-8,48,8);c.lineTo(38,38);c.quadraticCurveTo(34,46,24,46);c.lineTo(-16,46);c.closePath();c.fill();c.restore()};
const bell=(x,y,z,a,col)=>{c.save();c.translate(x,y-40*z);c.rotate(a);c.scale(z,z);c.translate(0,40);c.fillStyle=col;c.beginPath();c.moveTo(-44,30);c.quadraticCurveTo(-30,14,-30,-8);c.bezierCurveTo(-30,-54,30,-54,30,-8);c.quadraticCurveTo(30,14,44,30);c.closePath();c.fill();c.beginPath();c.arc(0,-44,7,0,7);c.arc(0,40,11,0,7);c.fill();c.restore()};
const hand=(x,y,k)=>{c.save();c.translate(x,y);c.scale(k,k);c.fillStyle='#fff';c.strokeStyle='#0a1020';c.lineWidth=6;c.lineJoin='round';c.beginPath();c.moveTo(0,0);c.lineTo(0,86);c.lineTo(22,66);c.lineTo(38,102);c.lineTo(56,94);c.lineTo(40,59);c.lineTo(68,58);c.closePath();c.stroke();c.fill();c.restore()};
// the four types: numeric in two blues, categorical in gold and pink
const TY=[['Discrete','بتتعد',"#4db8ff"],['Continuous','بتتقاس','#2fe0c0'],['Nominal','أسماء من غير ترتيب','#ffc94d'],['Ordinal','أسماء ليها ترتيب','#ff7aa8']],NUM='#4db8ff',CAT='#ffc94d';
const pt=n=>X3.pts&&X3.pts[n],tag3=(n,s,o={},dx=0,dy=0)=>{const q=pt(n);if(q)big(s,q[0]+dx,Math.max(o.min||56,q[1]+dy),o)};
// the name of the type we are in, top right
function head(i,p=1){fade(p,()=>{const[e,a,col]=TY[i],w=Math.max(tw(e,64,800),tw(a,38,700))+90;c.fillStyle='rgba(6,10,26,.8)';rr(1870-w,40,w,150,40);c.fill();c.fillStyle=col;rr(1846,64,10,102,5);c.fill();text(e,1822,94,{size:64,w:800,align:'right',color:col});text(a,1822,154,{size:38,align:'right'})})}
const MOOD={a2:'wow',a3:'wow',a4:'wow',a5:'think',a6:'wow',a9:'happy',a11:'think',b2:'happy',b3:'wow',b4:'think',c3:'happy',c4:'think',c6:'happy',c7:'happy',d3:'happy',d4:'happy',d7:'happy',d8:'think',d9:'sad',d10:'think',e1:'think',e2:'wow',e4:'wow',e5:'think',f2:'wow',f3:'think',f4:'happy',f6:'sad',f9:'wow'};
function talkers(y=800,xl=200,xr=1720,keep=3.2){const sc=TL.scenes.find(s=>T<s.e)||TL.scenes[TL.scenes.length-1],ls=TL.lines.filter(l=>l.sp!='-'&&l.s>=sc.s-.1&&l.e<=sc.e+.1&&T>=l.s-.12);for(const left of[true,false]){const m=ls.filter(l=>(l.sp=='S')==left);if(!m.length)continue;const l=m[m.length-1];let f=m.length-1;while(f>0&&m[f-1].sp==l.sp&&m[f].s-m[f-1].e<keep)f--;const p=Math.min(cl((T-m[f].s+.12)/.32),cl((l.e+keep-T)/.25));bub(l.sp,MOOD[l.id]||'happy',left?xl:xr,y,p)}}
const G=C.gold,S={},cross=(x0,y0,x1,y1,p,col=RED,w=22)=>{if(p<=0)return;c.save();c.strokeStyle=col;c.lineWidth=w;c.lineCap='round';c.beginPath();c.moveTo(x0,y0);c.lineTo(mix(x0,x1,p),mix(y0,y1,p));c.stroke();c.restore()};

S.open=()=>{img3();
  if(T<A('a2')-.05){big('5,000 رسالة',480,170,{size:150,color:G,p:P('a1',.48,.35),slam:1});stamp('ما وصلتش!',480,360,RED,P('a1',.76,.35))}
  else if(T<A('a4')){big('ناقص رقم!',560,150,{size:150,color:RED,glow:'#ff2f4e88',p:P('a3',.3,.35),slam:1});tag3('miss','0؟',{size:150,color:G,p:P('a3',.55,.3),slam:1},0,-70)}
  else if(T<A('a5',.5)){big('5,000 صفر اتسرقوا!',960,170,{size:170,color:RED,glow:'#ff2f4e99',p:P('a4',.35,.35),slam:1})}
  else{big('الحرامي؟',1400,150,{size:170,color:G,p:P('a5',.75,.35),slam:1})}
  talkers()};
S.title=()=>{img3();const s=SC.title.s,p=cl((T-s-1.2)/.4);if(p>0)fade(p,()=>{c.fillStyle=G;rr(250,100,250,76,38);c.fill();text('الحلقة 3',375,140,{size:48,w:800,align:'center',color:'#0a1020'})});big('أنواع الـ Data',1010,145,{size:165,color:G,glow:'#ffb02077',p:cl((T-s-1.35)/.35),slam:1});TY.forEach(([e,,col],i)=>tag3('b'+i,e,{size:52,color:col,p:P('a7',.5+i*.04,.35)},0,26));talkers()};

// ---- the answer to last week's challenge
const QN=[['حصل إيه؟','#4db8ff'],['ليه؟','#ffc94d'],['هيحصل إيه؟','#b79dff'],['نعمل إيه؟','#3fe08c']],QE=['Descriptive','Diagnostic','Predictive','Prescriptive'];
const pizza=(x,y,r,k=0)=>{c.save();c.translate(x,y);c.rotate(k);c.fillStyle='#d98a3a';c.beginPath();c.arc(0,0,r,0,7);c.fill();c.fillStyle='#ffd469';c.beginPath();c.arc(0,0,r*.84,0,7);c.fill();c.fillStyle='#d8402f';for(let i=0;i<7;i++){const a=i*.9,q=i?r*.55:0;c.beginPath();c.arc(Math.cos(a)*q,Math.sin(a)*q,r*.15,0,7);c.fill()}c.strokeStyle='#c98a30';c.lineWidth=r*.04;for(let i=0;i<4;i++){c.beginPath();c.moveTo(-r*Math.cos(i*.785),-r*Math.sin(i*.785));c.lineTo(r*Math.cos(i*.785),r*Math.sin(i*.785));c.stroke()}c.restore()};
S.answer=()=>{backdrop(T,1);big('حل التحدي',960,95,{size:110,color:G,p:P('a8',.02,.35),slam:1});pizza(620,95,62,T*.6);pizza(1300,95,62,-T*.6);
  QN.forEach(([q,col],i)=>{const x=1465-i*450,skip=i==1||i==2,sp=i==1?P('a9',.1,.35):P('a9',.6,.35);fade(skip&&sp>=1?.94:1,()=>card(x,210,420,330,skip&&sp>0?RED:col,P('a8',.42+i*.07,.35),()=>{text(q,x+210,310,{size:74,w:800,align:'center',color:col});const n=skip?P('a10',i==1?.13:.3,.35):1;if(n>0)big(QE[i],x+210,400,{size:56,p:n})}));if(skip)stamp('نطّه!',x+210,580,RED,sp,-.1)});
  if(T>=A('a11'))big('يمكن المحل بيقفل بدري؟',1000,790,{size:80,p:T<A('a12',.3)?P('a11',.1,.35):1-P('a12',.3,.2)});if(T>=A('a12',.35))stamp('العرض مش هينفع!',1000,790,RED,P('a12',.35,.35),-.04);talkers(830,200,1720,2.4)};

// ---- does the average mean anything?
S.test=()=>{img3();
  if(T<A('b4')-.15){big('12 فرع',960,150,{size:150,color:G,p:Math.min(P('b1',.5,.35),1-P('b2',.1,.25)),slam:1});if(T>A('b2',.1))big('المتوسط = 6.5',360,130,{size:100,color:RED,p:P('b2',.72,.35),slam:1});if(T>A('b3'))big('فين ده؟!',1500,140,{size:130,p:P('b3',.45,.35)})}
  else if(T<A('b5')-.05)big('مش كل حاجة مكتوبة أرقام تبقى رقم!',960,150,{size:104,color:G,p:P('b4',.42,.4),slam:1});
  else if(T<A('b6')-.15){big('المتوسط ليه معنى؟',960,110,{size:130,color:'#fff',p:P('b5',.15,.35),slam:1});tag3('g0','Numeric',{size:84,color:NUM,p:P('b5',.58,.35),slam:1},0,-20);tag3('g1','Categorical',{size:84,color:CAT,p:P('b5',.86,.3),slam:1},0,-20);tag3('g0','أيوه',{size:80,color:GRN,p:P('b5',.47,.3)},0,170);tag3('g1','لأ',{size:80,color:RED,p:P('b5',.74,.3)},0,170)}
  else{big('10 مش ضعف 5!',960,130,{size:140,color:G,p:P('b6',.45,.35),slam:1});if(T>A('b6',.7))big('اسم، مش كمية',960,265,{size:92,p:P('b6',.7,.35),slam:1})}
  talkers()};

// ---- numeric
S.numeric=()=>{img3();
  if(T<A('c2')-.1){big('Numeric',960,170,{size:200,color:NUM,glow:'#2f9bff88',p:P('c1',.35,.35),slam:1});big('نوعين',960,330,{size:90,p:P('c1',.65,.35)})}
  else if(T<A('c5')-.1){head(0,P('c2',.25,.35));if(T<A('c3')-.05){const n=Math.round(562*io(P('c2',.6,1.4)));if(T>A('c2',.6))big(n+' تكييف',620,190,{size:160,color:G});}if(T>=A('c3'))tag3('half','نص؟!',{size:130,color:G,p:Math.min(P('c3',.4,.35),1-P('c4',.05,.2)),slam:1},0,-60);if(T>=A('c4')){stamp('مفيش نص!',480,280,RED,P('c4',.05,.35));big('1',900,170,{size:170,color:NUM,p:P('c4',.55,.3),slam:1});big('2',1080,170,{size:170,color:NUM,p:P('c4',.8,.3),slam:1})}}
  else if(T<A('c6')-.1){head(1,P('c5',.2,.35));const q=pt('top');if(q&&T<A('c5',.72))big('33.1°',480,400,{size:190,color:'#ff8b5c',p:P('c5',.5,.35),slam:1});if(T>A('c5',.72))big('33.1 · 33.15 · 33.152 ...',760,150,{size:96,color:G,p:P('c5',.76,.4)})}
  else{const m=T>=A('c7',.2);if(!m){big('عددهم: Discrete',560,130,{size:92,color:NUM,p:P('c6',.3,.35)});big('طولهم: Continuous',1400,130,{size:92,color:TY[1][2],p:P('c6',.62,.35)})}else{big('بتعد؟',1400,130,{size:140,color:NUM,p:P('c7',.25,.3),slam:1});big('ولا بتقيس؟',620,130,{size:140,color:TY[1][2],p:P('c7',.5,.3),slam:1})}}
  talkers()};

// ---- categorical
S.categorical=()=>{img3();
  if(T<A('d2')-.1){big('Categorical',960,170,{size:190,color:CAT,glow:'#ffb02088',p:P('d1',.3,.35),slam:1});big('برضه نوعين',960,330,{size:90,p:P('d1',.65,.35)})}
  else if(T<A('d5')-.1){head(2,P('d2',.33,.35));['القاهرة','الجيزة','أسوان'].forEach((n,i)=>tag3('p'+i,n,{size:72,p:P('d2',[.49,.7,.88][i],.35)},0,-20));if(T>=A('d3'))big('بلدنا الأول!',1240,110,{size:96,color:G,p:Math.min(P('d3',.58,.35),1-P('d4',.6,.2)),slam:1});if(T>=A('d4'))stamp('مفيش ترتيب',960,190,RED,P('d4',.62,.35),-.05)}
  else if(T<A('d6')-.1){head(2);big('مش بنجمعهم، بس بنعدّهم',700,130,{size:86,color:G,p:Math.min(P('d5',.05,.4),1-P('d5',.34,.2))});tag3('store','70%',{size:150,color:'#ff9b3d',p:P('d5',.38,.35),slam:1},0,-80);tag3('store','الفروع',{size:60,p:P('d5',.5,.3)},0,20);tag3('mob','30%',{size:150,color:NUM,p:P('d5',.77,.35),slam:1},0,-80);tag3('mob','Online',{size:60,p:P('d5',.85,.3)},0,20)}
  else{head(3,P('d6',.37,.35));['Small','Medium','Large'].forEach((n,i)=>{if(T<A('d7'))tag3('t'+i,n,{size:76,color:TY[3][2],p:P('d6',[.68,.8,.91][i],.3)},0,-26)});if(T>=A('d7',.1))big('والنجوم كمان!',620,110,{size:100,color:G,p:P('d7',.3,.35),slam:1})}
  talkers()};

// ---- the trap in the stars
S.stars=()=>{img3();
  if(T<A('d11',.45)){if(T<A('d8',.55))big('فخ النجوم!',960,150,{size:180,color:RED,glow:'#ff2f4e88',p:P('d8',.22,.35),slam:1});if(T<A('d9',.05)||T>A('d10',.6))tag3('five','50 عميل',{size:80,color:GRN,p:P('d8',.52,.35)},0,-26);if(T<A('d9',.05)||T>A('d10',.6))tag3('one','50 عميل',{size:80,color:RED,p:P('d8',.76,.35)},0,-26);
    if(T>=A('d9')&&T<A('d10',.3))big('المتوسط = 3',960,140,{size:150,color:G,p:P('d9',.12,.35),slam:1});if(T>=A('d10',.33)&&T<A('d11'))big('ولا واحد قال 3!',960,140,{size:150,color:RED,p:P('d10',.33,.35),slam:1});if(T>=A('d11'))big('المتوسط لوحده مش كفاية',960,140,{size:110,color:G,p:P('d11',.1,.4)})}
  else{big('شوف كل نجمة لوحدها',960,78,{size:88,color:G,p:P('d11',.56,.35),slam:1});['50','0','0','0','50'].forEach((v,i)=>tag3('h'+i,v,{size:90,color:i==0?RED:i==4?GRN:'#9fb0d8',p:P('d11',.62+i*.05,.3)},0,6))}
  talkers()};

// ---- the genes
S.genes=()=>{img3();
  if(T<A('e2')-.1){big('الحرامي له سوابق!',1480,170,{size:100,color:RED,p:P('e1',.44,.35),slam:1});big('جينات الإنسان',1480,310,{size:96,color:C.cyan,p:P('e1',.72,.35)})}
  else if(T<A('e3')-.1)big('إزاي؟!',1300,300,{size:200,color:G,p:P('e2',.62,.3),slam:1});
  else if(T<A('e4')-.1){big(T<A('e3',.68)?'اسم الجين':'بقى تاريخ!',1290,130,{size:130,color:T<A('e3',.68)?C.cyan:RED,p:T<A('e3',.68)?P('e3',.22,.35):P('e3',.68,.3),slam:1})}
  else if(T<A('e5',1)+.2){src('دراسة منشورة على PMC، سنة 2021',P('e4',.1,.4));if(T<A('e5')-.05){big('≈ 30%',1560,300,{size:210,color:RED,glow:'#ff2f4e88',p:P('e4',.6,.35),slam:1});big('من الأبحاث اللي راجعوها',1560,460,{size:60,p:P('e4',.78,.35)})}else big('بلّغوا البوليس؟',1560,300,{size:92,color:G,p:P('e5',.61,.3),slam:1})}
  else{src('The Register، أغسطس 2020',P('e6',.05,.4));if(T<A('e6',.47))big('اسم جديد للجين!',1250,150,{size:120,color:GRN,p:P('e6',.15,.35),slam:1});else big('27 جين غيّروا اسمهم!',1130,120,{size:120,color:G,p:P('e6',.5,.35),slam:1})}
  talkers()};

// ---- the arrest
S.excel=()=>{img3();
  if(T<A('f2')-.05){if(T<A('f1',.6))big('الحرامي هو...',960,140,{size:130,p:P('f1',.03,.3)});else big('Excel!',520,150,{size:240,color:'#37d67a',glow:'#1fae5a99',p:P('f1',.68,.3),slam:1})}
  else if(T<A('f3')-.05)big('Excel؟!',520,190,{size:180,color:'#37d67a',p:P('f2',.02,.3)});
  else if(T<A('f4')-.05){if(T<A('f3',.6)){big('افتكره Numeric!',960,110,{size:120,color:NUM,p:P('f3',.4,.35),slam:1})}else{big('010',1200,110,{size:130,p:P('f3',.62,.3)});arrow(1040,110,870,P('f3',.75,.3));big('10',720,110,{size:130,color:RED,p:P('f3',.8,.3),slam:1})}}
  else if(T<A('f5')-.05){big('التليفون اسم، مش كمية',760,130,{size:100,p:P('f4',.05,.35)});head(2,P('f4',.75,.3))}
  else if(T<A('f6')-.05){big('الحل',330,150,{size:130,color:GRN,p:P('f5',.16,.35),slam:1});[['1','علّم على العمود',.5],['2','اختار Text',.82],['3','اكتب الأرقام',.93]].forEach(([n,s,a],i)=>{const p=P('f5',a,.3);if(p>0)card(1330,170+i*150,540,120,GRN,p,()=>{c.fillStyle=GRN;c.beginPath();c.arc(1812,230+i*150,36,0,7);c.fill();text(n,1812,232+i*150,{size:48,w:800,align:'center',color:'#0a1020'});text(s,1750,232+i*150,{size:54,w:800,align:'right'})})})}
  else if(T<A('f7')-.05)big('5,000 صفر',960,150,{size:170,color:G,p:P('f6',.2,.35),slam:1});
  else if(T<A('f8')-.12){if(T<A('f7',.7)){big('دالة TEXT',960,95,{size:120,color:GRN,p:P('f7',.02,.35),slam:1});if(T>A('f7',.38))big('11 خانة',250,330,{size:100,color:G,p:P('f7',.5,.35)})}else tag3('miss','رجع!',{size:130,color:GRN,p:P('f7',.92,.3),slam:1},60,-90)}
  else if(T<A('f9')-.12){big('في SAS',960,120,{size:120,color:C.cyan,p:Math.min(P('f8',.05,.35),1-P('f8',.45,.2)),slam:1});if(T>A('f8',.48)){big('Category',1330,170,{size:150,color:GRN,p:P('f8',.55,.3),slam:1});big('Measure',560,170,{size:150,color:'#9fb0d8',p:P('f8',.66,.3)});cross(300,190,820,150,P('f8',.72,.25))}if(T>A('f8',.83))big('عشان ما يجمعوش!',960,330,{size:84,color:G,p:P('f8',.84,.3)})}
  else big('5,000 رسالة وصلت!',960,150,{size:150,color:GRN,glow:'#2fe08a88',p:P('f9',.1,.35),slam:1});
  talkers()};

// ---- the challenge
const ico=[(x,y)=>{c.fillStyle='#dfe9ff';rr(x-120,y-75,240,150,18);c.fill();c.fillStyle='#7f93ba';c.beginPath();c.arc(x-65,y-20,28,0,7);c.fill();rr(x-105,y+16,80,40,18);c.fill();for(const q of[-40,-8,24])rr(x-8,y+q,110,14,7),c.fill()},
 (x,y)=>{c.fillStyle='#d59a58';rr(x-90,y-70,180,125,10);c.fill();c.fillStyle='#f3dcb0';c.fillRect(x-16,y-70,32,125);c.fillStyle='#17203c';rr(x-110,y+55,220,42,10);c.fill();text('2.75 kg',x,y+77,{size:34,w:800,align:'center',color:'#43e08a'})},
 (x,y)=>{for(let i=0;i<3;i++){c.fillStyle=['#8f6bff','#ff7aa8','#4db8ff'][i];rr(x-110+i*76,y-20,68,68,8);c.fill()}c.strokeStyle='#fff';c.lineWidth=13;c.lineCap='round';c.beginPath();c.arc(x,y-24,62,3.5,6.2);c.stroke();c.fillStyle='#fff';c.beginPath();c.moveTo(x-82,y-50);c.lineTo(x-34,y-46);c.lineTo(x-66,y-8);c.fill()},
 (x,y)=>[['L',1.25,-85],['M',1,15],['S',.75,92]].forEach(([s,k,d],i)=>{c.save();c.translate(x+d,y+(1.25-k)*50);c.scale(k,k);c.fillStyle=['#ff7aa8','#2fbf8a','#4db8ff'][i];c.beginPath();c.moveTo(-30,60);c.lineTo(30,60);c.lineTo(30,-10);c.lineTo(48,4);c.lineTo(62,-22);c.lineTo(26,-52);c.quadraticCurveTo(0,-34,-26,-52);c.lineTo(-62,-22);c.lineTo(-48,4);c.lineTo(-30,-10);c.fill();text(s,0,16,{size:44,w:800,align:'center'});c.restore()})];
S.quiz=()=>{backdrop(T,1);if(T<A('g3')-.1){big(T<A('g2')-.05?'دورك يا محقق!':'مين فيهم إيه؟',960,95,{size:120,color:G,p:T<A('g2')-.05?P('g1',.02,.35):P('g2',.02,.35),slam:1});
   ['رقم البطاقة','وزن الطرد','عدد المرتجعات','مقاس التيشيرت'].forEach((n,i)=>{const x=1465-i*450;card(x,190,420,350,C.cyan,P('g1',[.34,.49,.65,.84][i],.35),()=>{ico[i](x+210,320);text(n,x+210,480,{size:58,w:800,align:'center'})})});
   if(T>=A('g2')-.05){const sh=[1,3,2,0];sh.forEach((k,i)=>{const p=P('g2',.2+i*.05,.35),x=1690-i*420-(i>1?0:0);if(p>0){pill(x-60,630,370,96,pop(p),'#1a2750');c.strokeStyle=TY[k][2];c.lineWidth=5;c.stroke();text(TY[k][0],0,4,{size:54,w:800,align:'center',color:TY[k][2]});c.restore()}});clock(LN.g2.e+.07,5,960,820,110)}
   if(T<LN.g2.e+.1)talkers(840,200)}
  else if(T<A('g4')-.1){guy('S',480,430,1.5,{mood:'happy',look:1});card(860,200,900,500,G,P('g3',.02,.4),()=>{text('إجابتك في التعليقات',1310,300,{size:76,w:800,align:'center',color:G});c.fillStyle='#fff';rr(940,390,740,130,30);c.fill();const s='رقم البطاقة = ...';text(s.slice(0,Math.ceil(s.length*P('g3',.1,1.2))),1640,456,{size:60,align:'right',color:'#17203c'});fade(P('g3',.38,.35),()=>text('الحل في أول الحلقة 4',1310,610,{size:56,align:'center'}))})}
  else{guy('H',640,430,1.6,{mood:'sad',look:1});card(960,190,760,470,RED,P('g4',.3,.35),()=>{text('الفاتورة',1340,270,{size:76,w:800,align:'center',color:RED});text('5,000 رسالة',1340,400,{size:110,w:800,align:'center'});c.strokeStyle='#5a6a94';c.lineWidth=5;c.setLineDash([18,14]);c.beginPath();c.moveTo(1020,490);c.lineTo(1660,490);c.stroke();c.setLineDash([]);text('على مين؟!',1340,575,{size:84,w:800,align:'center',color:G,a:P('g4',.6,.3)})})}};

// ---- the end: Like, Subscribe, next episode (the box on the left is free for YouTube's end screen video)
S.end=()=>{backdrop(T,1);const u=T-SC.end.s,q=(a,d=.4)=>cl((u-a)/d),L1=A('g5',.47)-SC.end.s,L2=A('g5',.62)-SC.end.s,L3=A('g5',.925)-SC.end.s,press=a=>1-.12*Math.sin(Math.PI*cl((u-a+.08)/.3)),burst=(x,y,a,col)=>{const p=cl((u-a)/.7);if(p>0&&p<1)for(let i=0;i<14;i++){const g=i/14*6.283,r=120+190*out(p);c.save();c.globalAlpha=1-p;c.fillStyle=i%2?col:C.gold;c.beginPath();c.arc(x+Math.cos(g)*r*1.5,y+Math.sin(g)*r*.75,11*(1-p*.5),0,7);c.fill();c.restore()}};
  big('عجبتك الحلقة؟',1400,120,{size:116,color:C.gold,p:q(.5),slam:1});
  card(90,150,800,450,C.cyan,q(5.3),()=>{text('الحلقة 4 · قريبًا',490,280,{size:56,align:'center',color:C.mute});text('السؤال الصح',490,400,{size:112,w:800,align:'center',color:C.gold});text('والحل بتاع التحدي',490,515,{size:50,align:'center'})});
  if(u<5.4)fade(1-q(5,.35),()=>guy('S',490,400,1.55,{mood:'happy',look:1}));
  big('شوف الحلقة الجاية',490,680,{size:66,p:q(5.7)});
  const a=q(.9),b=q(1.15),li=u>L1,su=u>L2;
  if(a>0){pill(1400,330,470,150,pop(a)*press(L1),li?'#2f7bff':'#26345c');thumb(-120,-2,1.15+.35*Math.sin(Math.PI*cl((u-L1)/.5)),'#fff');text('Like',55,4,{size:88,w:800,align:'center',color:'#fff'});c.restore();burst(1400,330,L1,'#5cc8ff')}
  if(b>0){pill(1330,540,620,150,pop(b)*press(L2),su?'#e9edf7':'#ff0033');text(su?'Subscribed':'Subscribe',0,4,{size:88,w:800,align:'center',color:su?'#17203c':'#fff'});c.restore();burst(1330,540,L2,'#ff5b70');const r=u-L3,w=r>0?Math.sin(r*22)*.45*Math.exp(-r*1.1):0;pill(1750,540,150,150,pop(b)*press(L3),r>0?C.gold:'#26345c');bell(0,4,1.05,w,r>0?'#17203c':'#fff');c.restore();burst(1750,540,L3,'#ffc94d')}
  [['S',1160],['L',1400],['H',1640]].forEach(([k,x],i)=>bub(k,'happy',x,810-Math.abs(Math.sin(T*4+i*.9))*16*(u>L2?1:.3),i?q(1.6+i*.15):q(5.4)));
  const e=io(cl((u-L1+1)/.8)),f=io(cl((u-L1-.12)/(L2-L1-.2))),g=io(cl((u-L2-.35)/.7));if(e>0&&u<L3+1.6)hand(mix(mix(mix(1980,1500,e),1480,f),1765,g),mix(mix(mix(1000,345,e),560,f),560,g),1.15*press(L1)*press(L2)*press(L3));
  text('المصادر: Microsoft · The Register · PMC · Statistics Canada',490,790,{size:36,w:400,align:'center',color:'#c9d4ee',a:q(6.2)});text('شركة NilaHome متخيلة، والـ Data معمولة للتعليم',490,845,{size:36,w:400,align:'center',color:'#c9d4ee',a:q(6.2)})};
function caption(){const l=TL.lines.find(l=>l.sp!='-'&&T>=l.s-.05&&T<=l.e+.22);if(!l)return;const sz=44;let rows=[l.cap];if(tw(l.cap,sz)>1300){const w=l.cap.split(' ');let b=1,bd=1e9;for(let i=1;i<w.length;i++){const d=Math.abs(tw(w.slice(0,i).join(' '),sz)-tw(w.slice(i).join(' '),sz));if(d<bd)bd=d,b=i}rows=[w.slice(0,b).join(' '),w.slice(b).join(' ')]}
  const wd=Math.max(...rows.map(r=>tw(r,sz)))+90,h=rows.length*56+24,y=1062-h;c.save();c.fillStyle='rgba(5,9,20,.88)';c.strokeStyle=SPC[l.sp];c.lineWidth=3;rr(960-wd/2,y,wd,h,20);c.fill();c.stroke();c.restore();rows.forEach((r,i)=>text(r,960,y+40+i*56,{size:sz,align:'center'}));const n=SPN[l.sp],nw=tw(n,28)+36;c.fillStyle=SPC[l.sp];rr(960+wd/2-nw-24,y-26,nw,42,21);c.fill();text(n,960+wd/2-24-nw/2,y-5,{size:28,w:800,align:'center',color:'#0a1020'})}
const FL={shock:[1,'255,255,255'],guilty:[.8,'255,60,80'],boom:[.5,'255,220,150'],title:[.45,'120,200,255'],shockm:[.55,'255,255,255'],stamp:[.25,'255,255,255']},SH={slam:12,shockm:26,slice:18,alarm:12};
module.exports=function(t){T=t;let i=TL.scenes.findIndex(s=>t<s.e);if(i<0)i=TL.scenes.length-1;let sx=0,sy=0;for(const[u,n]of EV)if(SH[n]&&t>=u&&t<u+.4){const k=SH[n]*(1-(t-u)/.4);sx+=k*Math.sin(t*90);sy+=k*Math.cos(t*77)}
  c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.fillStyle='#070b18';c.fillRect(0,0,W,H);const z=sx||sy?1.03:1;c.save();c.translate(W/2+sx,H/2+sy);c.scale(z,z);c.translate(-W/2,-H/2);S[TL.scenes[i].id]();c.restore();
  for(const[u,n]of EV)if((n=='shock'||n=='guilty'||n=='shockm')&&t>=u&&t<u+.32){const k=1-(t-u)/.32,q=snap();c.save();c.globalCompositeOperation='screen';c.globalAlpha=.55*k;c.drawImage(q,26*k,0);c.drawImage(q,-26*k,0);c.restore();for(let j=0;j<8;j++){const y=rnd(j+(t*25|0))*H;c.drawImage(q,0,y,W,26,(rnd(j*5+(t*25|0))-.5)*170*k,y,W,26)}}
  for(const[u,n]of EV)if(FL[n]&&t>=u&&t<u+.4){c.fillStyle=`rgba(${FL[n][1]},${FL[n][0]*(1-(t-u)/.4)**2})`;c.fillRect(0,0,W,H)}
  // slanted wipe between scenes, right to left
  for(let j=2;j<TL.scenes.length;j++){const u=(t-TL.scenes[j].s)/.34;if(Math.abs(u)<1){const x=-u*2300;[['#ffc94d',1150],['#5cc8ff',1070],['#0d1730',990]].forEach(([q,h])=>{c.fillStyle=q;c.beginPath();const a=W/2+x-h,b=W/2+x+h;c.moveTo(a+150,0);c.lineTo(b+150,0);c.lineTo(b-150,H);c.lineTo(a-150,H);c.fill()})}}
  const v=c.createRadialGradient(W/2,H/2,700,W/2,H/2,1250);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.4)');c.fillStyle=v;c.fillRect(0,0,W,H);c.fillStyle='rgba(255,255,255,.14)';c.fillRect(0,0,W,7);c.fillStyle=C.gold;c.fillRect(W-W*t/TL.total,0,W*t/TL.total,7);caption();const e=cl((TL.total-t)/.4);if(e<1){c.fillStyle=`rgba(0,0,0,${1-e})`;c.fillRect(0,0,W,H)}};
// film frame -> which 3D picture (the rewind plays the opening backwards)
module.exports.pic=i=>{const t=i/TL.fps;return R3.some(([a,b])=>t>=a&&t<=b)?i:-1};
Object.assign(module.exports,{TL,X3,EV});
