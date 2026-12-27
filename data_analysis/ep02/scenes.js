// Episode 2: everything drawn over the 3D pictures, the flat scenes, captions and screen effects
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
// four questions
const QN=[['حصل إيه؟','Descriptive','#4db8ff'],['ليه؟','Diagnostic','#ffc94d'],['هيحصل إيه؟','Predictive','#b79dff'],['نعمل إيه؟','Prescriptive','#3fe08c']],ORG='#ff8b5c';
const pt=n=>X3.pts&&X3.pts[n],nf=v=>Math.round(v).toLocaleString('en-US');
// text that follows a 3D point
const tag3=(n,s,o={},dx=0,dy=0)=>{const q=pt(n);if(q)big(s,q[0]+dx,Math.max(o.min||56,q[1]+dy),o)};
function head(i,p=1){fade(p,()=>{const[,e,col]=QN[i],w=tw(e,64,800)+190;c.fillStyle='rgba(6,10,26,.78)';rr(1870-w,48,w,112,56);c.fill();c.fillStyle=col;c.beginPath();c.arc(1814,104,44,0,7);c.fill();text(String(i+1),1814,106,{size:58,w:800,align:'center',color:'#0a1020'});text(e,1750,106,{size:64,w:800,align:'right',color:col})})}
// whoever is talking: Fahim on the left, the others on the right
const MOOD={a2:'wow',a3:'happy',a4:'wow',a5:'sad',a9:'happy',a11:'sad',b4:'wow',c3:'wow',c6:'think',c8:'happy',c12:'happy',c13:'think',c15:'happy',c17:'think',d3:'think',d4:'think',c22:'think',c24:'wow',c10:'think',c4:'think'};
function talkers(y=800,xl=200,xr=1720,keep=3.2){const sc=TL.scenes.find(s=>T<s.e)||TL.scenes[TL.scenes.length-1],ls=TL.lines.filter(l=>l.sp!='-'&&l.s>=sc.s-.1&&l.e<=sc.e+.1&&T>=l.s-.12);for(const left of[true,false]){const m=ls.filter(l=>(l.sp=='S')==left);if(!m.length)continue;const l=m[m.length-1];let f=m.length-1;while(f>0&&m[f-1].sp==l.sp&&m[f].s-m[f-1].e<keep)f--;const p=Math.min(cl((T-m[f].s+.12)/.32),cl((l.e+keep-T)/.25));bub(l.sp,MOOD[l.id]||'happy',left?xl:xr,y,p)}}
const intro=(i,id,a,b)=>{big(QN[i][0],960,150,{size:170,color:QN[i][2],p:P(id,a,.35),slam:1});big(QN[i][1],960,330,{size:140,p:P(id,b,.35),slam:1})};
const S={};
S.open=()=>{img3();
  if(T<A('a4')){big('3,000',960,150,{size:210,color:C.gold,glow:'#ffb02066',p:P('a1',.61,.35),slam:1});big('تكييف لشهر يناير؟!',960,300,{size:84,p:P('a1',.8,.35)})}
  if(T>=A('a4',.38)&&T<A('a6')-.1){big('59 مليون',430,330,{size:190,color:RED,glow:'#ff2f4e88',p:P('a4',.4,.3),slam:1});big('جنيه محبوسين!',430,480,{size:84,p:P('a4',.7,.35)})}
  if(T>=A('a6')-.1){big('4 أسئلة',960,150,{size:200,color:C.gold,p:P('a6',.02,.35),slam:1});big('بالترتيب',960,310,{size:96,p:P('a6',.6,.35)})}
  talkers()};
S.title=()=>{img3();const s=SC.title.s,p=cl((T-s-1.2)/.4);if(p>0)fade(p,()=>{c.fillStyle=C.gold;rr(350,125,230,72,36);c.fill();text('الحلقة 2',465,163,{size:46,w:800,align:'center',color:'#0a1020'})});big('الأربع أسئلة',960,160,{size:135,color:C.gold,glow:'#ffb02077',p:cl((T-s-1.35)/.35),slam:1});QN.forEach(([a,,col],i)=>tag3('d'+i,a,{size:56,color:col,p:P('a7',.62+i*.08,.35)},0,8));talkers()};

// ---- the answer to last week's challenge
const phone=(x,y,s,sad)=>{c.save();c.translate(x,y);c.scale(s,s);c.fillStyle='#0b1226';rr(-80,-150,160,300,28);c.fill();c.fillStyle=sad?'#5a2338':'#1d6fe0';rr(-68,-134,136,268,18);c.fill();c.fillStyle='#fff';for(const q of[-26,26]){c.beginPath();c.arc(q,-24,13,0,7);c.fill()}c.strokeStyle='#fff';c.lineWidth=9;c.lineCap='round';c.beginPath();sad?c.arc(0,60,28,3.6,5.8):c.arc(0,18,28,.4,2.75);c.stroke();c.restore()};
const oven=(x,y,s)=>{c.save();c.translate(x,y);c.scale(s,s);c.fillStyle='#e8eef9';rr(-125,-140,250,290,24);c.fill();c.fillStyle='#22315a';rr(-98,-52,196,150,16);c.fill();c.fillStyle='#ffb347';rr(-82,-36,164,118,12);c.fill();c.fillStyle='#7f93ba';for(const q of[-78,-26,26,78]){c.beginPath();c.arc(q,-98,17,0,7);c.fill()}c.fillStyle='#17203c';for(const q of[-26,26]){c.beginPath();c.arc(q,6,11,0,7);c.fill()}c.strokeStyle='#17203c';c.lineWidth=8;c.lineCap='round';c.beginPath();c.arc(0,30,24,.4,2.75);c.stroke();c.restore()};
S.answer=()=>{backdrop(T,1);big('حل التحدي',960,90,{size:110,color:C.gold,p:P('a8',.02,.35),slam:1});
  const cd=(x,col,p,n,ic,v,on2)=>card(x,190,800,520,col,p,()=>{text(n,x+400,250,{size:72,w:800,align:'center',color:col});ic();text('Profit من الجهاز',x+290,370,{size:44,align:'center',color:C.mute});if(v!=null){text(nf(v),x+290,480,{size:150,w:800,align:'center',color:on2?RED:'#fff'});text('جنيه',x+290,590,{size:52,align:'center',color:C.mute})}});
  const dr=P('a10',.72,.8),v=mix(F.ppu['Mobile Phones'][0],F.ppu['Mobile Phones'][1],io(dr)),kd=P('a12',.3,.8);
  cd(1000,C.cyan,P('a8',.55,.4),'الموبايلات',()=>phone(1640,480,1,dr>.5),T>=A('a10',.13)?v:null,dr>.5);
  cd(120,C.gold,P('a8',.68,.4),'أجهزة المطبخ',()=>oven(770,480,.95),T>=A('a12',.24)?mix(F.ppu['Kitchen Appliances'][0],F.ppu['Kitchen Appliances'][1],io(kd)):null,0);
  if(T>=A('a10',.02)&&T<A('a11',1)+.2)stamp('صح!',1630,690,GRN,P('a10',.02,.35));if(T>=A('a12',.74))stamp('يستحمل',700,700,GRN,P('a12',.76,.35));talkers(860,200,1720,2.4)};

// ---- the doctor
S.doctor=()=>{backdrop(T);if(T<A('b2')-.1){guy('S',960,470,1.5,{mood:'happy',look:1});c.save();c.strokeStyle='#cfe0ff';c.lineWidth=13;c.lineCap='round';c.beginPath();c.arc(960,565,78,.15,3);c.stroke();c.beginPath();c.moveTo(960,642);c.quadraticCurveTo(960,720,1010,735);c.stroke();c.fillStyle='#ffc94d';c.beginPath();c.arc(1022,740,26,0,7);c.fill();c.restore();big('عند الدكتور!',960,120,{size:150,color:C.gold,p:P('b1',.6,.35),slam:1});return}
  big(T<A('b5',.3)?'الدكتور بيسأل':'كل سؤال ليه اسم',960,95,{size:104,color:C.gold,p:T<A('b5',.3)?1:P('b5',.3,.35),slam:1});const pq=[['b2',.02],['b2',.61],['b3',.02],['b3',.55]],pa=[['b2',.23],['b2',.76],['b3',.28],['b3',.76]],an=['حرارتك 39','التهاب','هتتعب أكتر','خد الدوا'];
  QN.forEach(([q,e,col],i)=>{const x=1465-i*450;card(x,200,420,450,col,P(...pq[i],.35),()=>{c.fillStyle=col;c.beginPath();c.arc(x+210,200,44,0,7);c.fill();text(String(i+1),x+210,203,{size:56,w:800,align:'center',color:'#0a1020'});text(q,x+210,320,{size:72,w:800,align:'center',color:col});fade(P(...pa[i],.35),()=>text(an[i],x+210,435,{size:60,w:700,align:'center'}));const n=P('b5',.34+i*.12,.35);if(n>0)big(e,x+210,570,{size:58,p:n})})});talkers()};

// ---- 1 what happened
S.q1=()=>{img3();if(T<L1e('c1')){intro(0,'c1',.36,.63);talkers();return}head(0);
  if(T<A('c4')-.05){tag3('jul','3,359',{size:88,min:138,color:C.gold,p:P('c2',.1,.35),slam:1},0,-42);tag3('dec','562',{size:88,color:'#4de0ff',p:P('c2',.6,.35),slam:1},0,-42);tag3('jul','يوليو',{size:48,p:P('c2',.05,.3)},0,-122);tag3('dec','ديسمبر',{size:48,p:P('c2',.55,.3)},0,-122);if(T>=A('c3'))big('−83%',400,230,{size:200,color:RED,glow:'#ff2f4e88',p:P('c3',.25,.35),slam:1})}
  else card(90,190,620,520,C.cyan,P('c4',.02,.4),()=>{const x=400,y=520,q=io(P('c4',.4,1.2));c.lineCap='butt';c.lineWidth=46;[[C.cyan,.0,.4],[C.gold,.4,.72],[RED,.72,1]].forEach(([k,a,b])=>{c.strokeStyle=k;c.beginPath();c.arc(x,y,190,Math.PI*(1+a),Math.PI*(1+b));c.stroke()});c.save();c.translate(x,y);c.rotate(Math.PI*(-.5+.78*q)+.02*Math.sin(T*30));c.fillStyle='#fff';c.beginPath();c.moveTo(-12,0);c.lineTo(0,-172);c.lineTo(12,0);c.fill();c.restore();c.fillStyle='#fff';c.beginPath();c.arc(x,y,24,0,7);c.fill();text(Math.round(120*q)+' km/h',x,590,{size:64,w:800,align:'center'});text('بيوصف بس',x,250,{size:60,w:800,align:'center',color:C.cyan});if(T>A('c4',.85))big('ليه؟ مش هيقولك',x,664,{size:48,color:C.gold,p:P('c4',.85,.3)})});
  talkers(T<A('c4')-.05?800:890)};
const L1e=id=>LN[id].e+.3;

// ---- 2 why
S.q2=()=>{img3();if(T<L1e('c5')){intro(1,'c5',.14,.32);talkers();return}head(1);
  if(T<A('c8')){big('المتهم: الـ Discount',620,140,{size:100,p:P('c6',.02,.35)});if(T>=A('c7')){stamp('براءة',520,340,GRN,P('c7',.02,.35));badge('≈ 5%','الـ Discount في الشهرين',500,570,C.gold,P('c7',.6,.35))}}
  else if(T<A('c10')-.05){const o=1-P('c9',.3,.4);if(o>0)fade(o,()=>{big('الجو!',480,170,{size:170,color:C.cyan,p:P('c8',.03,.35),slam:1});if(T>A('c9'))badge('33°','يوليو',330,420,ORG,P('c9',.11,.35));if(T>A('c9'))badge('16°','ديسمبر',640,420,C.cyan,P('c9',.25,.35))});if(T>A('c9',.3)){['2024','2025','2026'].forEach((y,i)=>tag3('y'+i,y,{size:64,p:P('c9',.38+i*.06,.35)},0,40));tag3('heat','درجة الحرارة',{size:64,color:ORG,p:P('c9',.42,.4)},0,-150);big('الاتنين ماشيين مع بعض',780,150,{size:88,color:C.gold,p:P('c9',.75,.4)})}}
  else{big('ماشيين مع بعض ≠ واحد سبب التاني',960,230,{size:88,color:RED,p:P('c10',.1,.4),slam:1});big('Correlation · الحلقة 14',960,345,{size:62,color:C.gold,p:P('c10',.78,.35)})}
  talkers()};

// ---- 3 what will happen
S.q3=()=>{img3();if(T<L1e('c11')){intro(2,'c11',.36,.65);talkers();return}head(2);
  if(T<A('c14')-.1){big('3,000؟',430,250,{size:170,color:'#d9b8ff',glow:'#b06cff99',p:P('c12',.45,.35),slam:1});if(T>=A('c13'))stamp('تخمين',430,480,RED,P('c13',.1,.35))}
  else if(T<A('c17')-.1){F.jan.forEach((v,i)=>{const p=P('c14',[.05,.42,.74][i],.35);tag3('j'+i,String(v),{size:88,p,slam:1},0,-22);tag3('j'+i,'يناير '+(2024+i),{size:42,color:'#bcd4ff',p},0,-96)});if(T>=A('c15',.3)){tag3('r0','300',{size:84,color:C.gold,p:P('c15',.4,.3),align:'left'},22,0);tag3('r1','400',{size:84,color:GRN,p:P('c15',.6,.3),align:'left'},22,0)}if(T>=A('c16',.2))big('من كام لكام، مش رقم واحد',620,130,{size:80,color:C.gold,p:P('c16',.2,.4)})}
  else if(T<A('c18')-.05)big('طب والجو؟',430,250,{size:120,color:'#d9b8ff',p:P('c17',.02,.35),slam:1});
  else{src('NOAA',P('c18',.05,.4));if(T<A('c19',.3)){big('NOAA',420,190,{size:170,color:C.cyan,p:P('c18',.02,.35),slam:1});big('توقع الجو لـ 10 أيام أو أكتر',560,350,{size:70,p:P('c18',.35,.4)});const q=P('c18',.75,.5);if(q>0){big('≈ نص المرات',470,520,{size:130,color:RED,p:q,slam:1})}}else big('أبعد = أضعف',560,250,{size:170,color:RED,p:P('c19',.4,.35),slam:1})}
  talkers()};

// ---- Walmart
S.walmart=()=>{img3();src('New York Times، نوفمبر 2004',P('d1',.23,.4));
  if(T<A('d2')){big('Walmart',480,170,{size:180,color:C.cyan,p:P('d1',.23,.35),slam:1});big('أمريكا 2004',480,320,{size:84,p:P('d1',.44,.35)});big('إعصار جاي!',1330,170,{size:110,color:RED,p:P('d1',.75,.35),slam:1})}
  else if(T<A('d5')){big('إيه أكتر حاجة هتزيد؟',960,130,{size:110,color:C.gold,p:P('d2',.5,.4),slam:1});clock(LN.d2.e+.18,3,1590,420,110);[['d3','كشافات؟'],['d4','مية؟']].forEach(([i,s],k)=>{if(T>=A(i)){big(s,1590,330+k*190,{size:110,p:P(i,.02,.3)});const x=P(i,1,.2);if(x>0){c.save();c.globalAlpha=x;c.strokeStyle=RED;c.lineWidth=18;c.lineCap='round';const w=tw(s,110,800)/2+20;c.beginPath();c.moveTo(1590-w,330+k*190);c.lineTo(1590-w+2*w*x,330+k*190);c.stroke();c.restore()}}})}
  else if(T<A('d6')){big('Pop-Tarts',480,150,{size:170,color:'#ff8fb0',p:P('d5',.05,.35),slam:1});big('بالفراولة',480,290,{size:84,p:P('d5',.25,.35)});tag3('one','عادي',{size:64,p:P('d5',.3,.3)},0,-20);tag3('seven','×7',{size:220,color:C.gold,glow:'#ffb02088',p:P('d5',.7,.35),slam:1,align:'left'},40,0)}
  else{big('توقع',1230,150,{size:150,color:QN[2][2],p:P('d6',.67,.3)});arrow(1060,150,840,P('d6',.76,.3));big('قرار',670,150,{size:150,color:QN[3][2],p:P('d6',.84,.3),slam:1})}
  talkers(800,200,1720,1.6)};

// ---- 4 what do we do
const juice=(x,y,s)=>{c.save();c.translate(x,y);c.scale(s,s);c.rotate(.05*Math.sin(T*5));c.strokeStyle='#ff5b70';c.lineWidth=16;c.lineCap='round';c.beginPath();c.moveTo(24,-10);c.lineTo(62,-190);c.stroke();c.fillStyle='rgba(220,238,255,.35)';c.beginPath();c.moveTo(-90,-130);c.lineTo(90,-130);c.lineTo(68,130);c.lineTo(-68,130);c.fill();c.fillStyle='#ffa726';c.beginPath();c.moveTo(-84,-80);c.lineTo(84,-80);c.lineTo(65,122);c.lineTo(-65,122);c.fill();c.strokeStyle='#fff';c.lineWidth=8;c.beginPath();c.moveTo(-90,-130);c.lineTo(-68,130);c.lineTo(68,130);c.lineTo(90,-130);c.stroke();c.restore()};
S.q4=()=>{img3();if(T<L1e('c20')){intro(3,'c20',.36,.62);talkers();return}head(3);
  if(T<A('c22')){big('400',620,190,{size:260,color:GRN,glow:'#2fe08a88',p:P('c21',.2,.35),slam:1});big('بالكتير',620,350,{size:80,p:P('c21',.42,.3)})}
  else if(T<A('c23')-.05)big('2,600؟',620,200,{size:220,color:C.gold,p:P('c22',.05,.35),slam:1});
  else if(T<A('c24')-.05){big('2,600 × 22,700',640,150,{size:120,p:P('c23',.05,.4)});big('= 59 مليون جنيه',640,310,{size:150,color:GRN,glow:'#2fe08a88',p:P('c23',.58,.35),slam:1});big('التكلفة لكل تكييف',300,235,{size:38,color:'#bcd4ff',p:0})}
  else{big('59 مليون!',620,190,{size:200,color:C.gold,p:P('c24',.02,.35),slam:1});if(T>A('c24',.6))juice(1370,560,1.25*pop(P('c24',.7,.4)))}
  talkers()};

// ---- the four questions in your pocket
S.maps=()=>{img3();if(T<A('b9')-.2){big('Google Maps',480,120,{size:120,color:'#fff',p:P('b6',.45,.4),slam:1});const r=[['b7',.02,'الطريق زحمة',.3],['b7',.55,'فيه حادثة',.79],['b8',.02,'هتوصل بعد 40 دقيقة',.42],['b8',.59,'خد الشارع ده',.83]];r.forEach(([i,a,s,b],k)=>{const p=P(i,a,.35),y=80+k*165;if(p<=0)return;const n=P(i,b,.35),col=QN[k][2];card(1230,y,640,145,col,p,()=>{text(s,1840,y+46,{size:52,w:800,align:'right'});c.fillStyle=col;c.beginPath();c.arc(1268+28,y+72,34,0,7);c.fill();text(String(k+1),1296,y+75,{size:44,w:800,align:'center',color:'#0a1020'});fade(n,()=>text(QN[k][1],1840,y+104,{size:50,w:800,align:'right',color:col}))})})}
  else{QN.forEach(([,e,col],i)=>tag3('d'+i,e,{size:52,color:col,p:P('b9',.08+i*.07,.35)},0,-30));big('أصعب',330,560,{size:110,color:RED,p:P('b9',.45,.35)});big('فايدة أكبر',330,690,{size:100,color:GRN,p:P('b9',.72,.35),slam:1})}
  if(T<A('b9')-.2)talkers();else talkers(850,1700)};

// ---- the challenge
const pizza=(x,y,r,k=0)=>{c.save();c.translate(x,y);c.rotate(k);c.fillStyle='#d98a3a';c.beginPath();c.arc(0,0,r,0,7);c.fill();c.fillStyle='#ffd469';c.beginPath();c.arc(0,0,r*.84,0,7);c.fill();c.fillStyle='#d8402f';for(let i=0;i<7;i++){const a=i*.9,q=i?r*.55:0;c.beginPath();c.arc(Math.cos(a)*q,Math.sin(a)*q,r*.15,0,7);c.fill()}c.strokeStyle='#c98a30';c.lineWidth=r*.04;for(let i=0;i<4;i++){c.beginPath();c.moveTo(-r*Math.cos(i*.785),-r*Math.sin(i*.785));c.lineTo(r*Math.cos(i*.785),r*Math.sin(i*.785));c.stroke()}c.restore()};
S.quiz=()=>{backdrop(T,1);if(T<A('a15')-.1){big('دورك يا محقق!',960,95,{size:120,color:C.gold,p:P('a13',.02,.35),slam:1});
   [['الجمعة',100,.26,.42,1000,C.cyan],['الحد',40,.88,.74,120,RED]].forEach(([d,n,,f,x,col],i)=>card(x,190,800,490,col,P('a13',i?.74:.3,.4),()=>{text(d,x+400,265,{size:72,w:800,align:'center',color:col});const m=n/10,q=P('a13',i?.78:.42,.9);for(let k=0;k<m;k++)if(q*m>k)pizza(x+110+(k%5)*145,370+Math.floor(k/5)*140,58,k);big(String(Math.round(n*q)),x+400,625,{size:100,p:i?P('a13',.78,.3):P('a13',.5,.3)})}));
   if(T>=A('a14')-.05){big('قرار على طول:',1590,790,{size:58,p:P('a14',.3,.35)});stamp('عرض كل يوم حد!',900,800,RED,P('a14',.58,.35),-.05)}talkers(870,200)}
  else if(T<A('a16')-.1){big('نطّ أنهي سؤالين؟',960,105,{size:140,color:C.gold,p:P('a15',.02,.35),slam:1});QN.forEach(([q,e,col],i)=>{const x=1465-i*450;card(x,230,420,300,col,P('a15',.1+i*.1,.35),()=>{text(q,x+210,335,{size:74,w:800,align:'center',color:col});text(e,x+210,450,{size:54,w:800,align:'center'})})});clock(LN.a15.e+.07,5,960,740,130);if(T<LN.a15.e+.2)talkers(840)}
  else if(T<A('a17')-.1){guy('S',480,430,1.5,{mood:'happy',look:1});card(860,200,900,500,C.gold,P('a16',.02,.4),()=>{text('إجابتك في التعليقات',1310,300,{size:76,w:800,align:'center',color:C.gold});c.fillStyle='#fff';rr(940,390,740,130,30);c.fill();const s='نطّ سؤال ... و ...';text(s.slice(0,Math.ceil(s.length*P('a16',.1,1.2))),1640,456,{size:60,align:'right',color:'#17203c'});fade(P('a16',.45,.35),()=>text('الحل في أول الحلقة 3',1310,610,{size:56,align:'center'}))})}
  else{guy('H',700,430,1.6,{mood:'sad',look:1});juice(1330,520,1.5*pop(P('a17',.02,.4)));if(T>A('a17',.35)){c.save();c.strokeStyle=RED;c.lineWidth=34;c.lineCap='round';const p=P('a17',.35,.3);c.beginPath();c.moveTo(1150,300);c.lineTo(1150+360*p,300+440*p);c.stroke();c.restore()}big('عاوز تكييف!',1330,150,{size:130,color:C.cyan,p:P('a17',.55,.35),slam:1})}};

// ---- the end: Like, Subscribe, next episode (the box on the left is free for YouTube's end screen video)
S.end=()=>{backdrop(T,1);const u=T-SC.end.s,q=(a,d=.4)=>cl((u-a)/d),L1=A('a18',.47)-SC.end.s,L2=A('a18',.62)-SC.end.s,L3=A('a18',.925)-SC.end.s,press=a=>1-.12*Math.sin(Math.PI*cl((u-a+.08)/.3)),burst=(x,y,a,col)=>{const p=cl((u-a)/.7);if(p>0&&p<1)for(let i=0;i<14;i++){const g=i/14*6.283,r=120+190*out(p);c.save();c.globalAlpha=1-p;c.fillStyle=i%2?col:C.gold;c.beginPath();c.arc(x+Math.cos(g)*r*1.5,y+Math.sin(g)*r*.75,11*(1-p*.5),0,7);c.fill();c.restore()}};
  big('عجبتك الحلقة؟',1400,120,{size:116,color:C.gold,p:q(.5),slam:1});
  card(90,150,800,450,C.cyan,q(5.3),()=>{text('الحلقة 3 · قريبًا',490,280,{size:56,align:'center',color:C.mute});text('أنواع الـ Data',490,400,{size:112,w:800,align:'center',color:C.gold});text('والحل بتاع التحدي',490,515,{size:50,align:'center'})});
  if(u<5.4)fade(1-q(5,.35),()=>guy('S',490,400,1.55,{mood:'happy',look:1}));
  big('شوف الحلقة الجاية',490,680,{size:66,p:q(5.7)});
  const a=q(.9),b=q(1.15),li=u>L1,su=u>L2;
  if(a>0){pill(1400,330,470,150,pop(a)*press(L1),li?'#2f7bff':'#26345c');thumb(-120,-2,1.15+.35*Math.sin(Math.PI*cl((u-L1)/.5)),'#fff');text('Like',55,4,{size:88,w:800,align:'center',color:'#fff'});c.restore();burst(1400,330,L1,'#5cc8ff')}
  if(b>0){pill(1330,540,620,150,pop(b)*press(L2),su?'#e9edf7':'#ff0033');text(su?'Subscribed':'Subscribe',0,4,{size:88,w:800,align:'center',color:su?'#17203c':'#fff'});c.restore();burst(1330,540,L2,'#ff5b70');const r=u-L3,w=r>0?Math.sin(r*22)*.45*Math.exp(-r*1.1):0;pill(1750,540,150,150,pop(b)*press(L3),r>0?C.gold:'#26345c');bell(0,4,1.05,w,r>0?'#17203c':'#fff');c.restore();burst(1750,540,L3,'#ffc94d')}
  [['S',1040],['L',1280],['H',1520],['Z',1760]].forEach(([k,x],i)=>bub(k,'happy',x,810-Math.abs(Math.sin(T*4+i*.9))*16*(u>L2?1:.3),i?q(1.6+i*.15):q(5.4)));
  const e=io(cl((u-L1+1)/.8)),f=io(cl((u-L1-.12)/(L2-L1-.2))),g=io(cl((u-L2-.35)/.7));if(e>0&&u<L3+1.6)hand(mix(mix(mix(1980,1500,e),1480,f),1765,g),mix(mix(mix(1000,345,e),560,f),560,g),1.15*press(L1)*press(L2)*press(L3));
  text('المصادر: HBS Online · NOAA · New York Times',490,790,{size:36,w:400,align:'center',color:'#c9d4ee',a:q(6.2)});text('شركة NilaHome متخيلة، والـ Data معمولة للتعليم',490,845,{size:36,w:400,align:'center',color:'#c9d4ee',a:q(6.2)})};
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
