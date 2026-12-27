// 3D helpers shared by the episodes: renderer, stage, lights, camera keys, the Discount tag character
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
export {THREE,RoundedBoxGeometry};
export const W=1920,H=1080,out=document.getElementById('out'),g=out.getContext('2d');
export const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.toneMapping=THREE.ACESFilmicToneMapping;
// lines, scenes and A(line, fraction) = film time of a word (warp.json moves the fraction to where the word was really said)
export function times(TL,WR){const WP=(i,f)=>{if(!WR[i]||f<=0||f>=1)return f;const k=[[0,0],...WR[i],[1,1]];let j=0;while(f>k[j+1][0])j++;const a=k[j],b=k[j+1];return a[1]+(b[1]-a[1])*(f-a[0])/(b[0]-a[0])};const L=Object.fromEntries(TL.lines.map(l=>[l.id,l])),SC=Object.fromEntries(TL.scenes.map(s=>[s.id,s]));return{L,SC,A:(i,f=0)=>L[i].s+(L[i].e-L[i].s)*WP(i,f)}}
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),io=x=>{x=cl(x);return x*x*(3-2*x)},mix=(a,b,p)=>a+(b-a)*p,pr=(t,a,d)=>io((t-a)/d),V=(x,y,z)=>new THREE.Vector3(x,y,z),back=x=>{x=cl(x);if(!x)return 0;x-=1;return 1+2.7*x*x*x+1.7*x*x};
export const rnd=i=>{const s=Math.sin(i*127.1+11.7)*43758.5453;return s-Math.floor(s)},hex=c=>new THREE.Color(c);
export const std=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.5,metalness:.05,...o});
export const mesh=(q,m,x=0,y=0,z=0)=>{const a=new THREE.Mesh(q,m);a.castShadow=a.receiveShadow=true;a.position.set(x,y,z);return a};
export const rbox=(w,h,d,m,r=.1,...p)=>mesh(new RoundedBoxGeometry(w,h,d,4,r),m,...p);
export function key(t,ks){let i=0;while(i<ks.length-2&&t>=ks[i+1][0])i++;const a=ks[i],b=ks[i+1],p=io((t-a[0])/(b[0]-a[0]));return a[1].map((v,k)=>mix(v,b[1][k],p))}
export function cam(C,v,sh=0,t=0){C.position.set(v[0]+sh*Math.sin(t*71),v[1]+sh*Math.cos(t*83),v[2]);C.lookAt(v[3]+sh*Math.cos(t*67),v[4]+sh*Math.sin(t*91),v[5]);C.fov=v[6];C.updateProjectionMatrix()}
export function tex(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'));const x=new THREE.CanvasTexture(c);x.colorSpace=THREE.SRGBColorSpace;x.anisotropy=8;return x}
export function vig(a){const v=g.createRadialGradient(W/2,H/2,H*.45,W/2,H/2,H*1.12);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,`rgba(4,6,18,${a})`);g.fillStyle=v;g.fillRect(0,0,W,H)}
export const show=(S,C,v=.6)=>{R.render(S,C);g.drawImage(R.domElement,0,0);vig(v)};
export function stage(bg,fl,fog=[16,46]){const S=new THREE.Scene();S.background=hex(bg);S.fog=new THREE.Fog(bg,...fog);const f=new THREE.Mesh(new THREE.PlaneGeometry(120,90),std(fl,{roughness:.55,metalness:.25}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;S.add(f);return S}
export function spot(S,c,i,p,to,ang=.35,sh=true){const s=new THREE.SpotLight(c,i,0,ang,.55,1.2);s.position.set(...p);s.target.position.set(...to);if(sh){s.castShadow=true;s.shadow.mapSize.set(1024,1024);s.shadow.bias=-.0006;s.shadow.radius=4}S.add(s,s.target);return s}
export const cone=(S,c,p,to,r)=>{const d=V(...p).distanceTo(V(...to)),q=new THREE.Mesh(new THREE.ConeGeometry(r,d,40,1,true),new THREE.MeshBasicMaterial({color:c,transparent:true,opacity:.09,side:THREE.DoubleSide,depthWrite:false,blending:THREE.AdditiveBlending,fog:false}));q.position.copy(V(...p).add(V(...to)).multiplyScalar(.5));q.quaternion.setFromUnitVectors(V(0,1,0),V(...p).sub(V(...to)).normalize());S.add(q);return q};

export const legs=(G,c)=>{for(const s of[-1,1]){G.add(rbox(.24,.75,.26,std(c),.1,s*.42,.42,0));G.add(rbox(.42,.24,.62,std('#20263c'),.1,s*.42,.12,.14))}};
export function eyes(G,y,z,d=.36,r=.26){G.eyes=[];for(const s of[-1,1]){const w=mesh(new THREE.SphereGeometry(r,24,18),std('#fff',{roughness:.2}),s*d,y,z);const p=mesh(new THREE.SphereGeometry(r*.5,18,14),std('#141a30',{roughness:.1}),s*d,y,z+r*.66);G.add(w,p);G.eyes.push([p,s*d,y,z+r*.66,r]);const b=rbox(r*1.7,.09,.1,std('#1b2036'),.04,s*d,y+r*1.35,z+.12);G.add(b);b.sg=s;(G.br||=[]).push(b)}}
export function mouth3(G,y,z){const m=mesh(new THREE.TorusGeometry(.2,.045,10,24,Math.PI),std('#3a1626'),0,y,z);G.add(m);G.mo=m}
export function arms(G,c,y,x){G.ar=[-1,1].map(s=>{const a=new THREE.Group();a.add(rbox(.2,1,.22,std(c),.1,0,-.45,0));a.add(mesh(new THREE.SphereGeometry(.18,16,12),std('#ffd2b0'),0,-1,0));a.position.set(s*x,y,.1);a.s=s;G.add(a);return a})}

export function tagGuy(){const g3=new THREE.Group();{legs(g3,'#a01830');const s=new THREE.Shape();s.moveTo(-1.1,0);s.lineTo(1.1,0);s.lineTo(1.1,2.4);s.lineTo(0,3.4);s.lineTo(-1.1,2.4);s.closePath();const ho=new THREE.Path();ho.absarc(0,2.85,.17,0,6.3,true);s.holes.push(ho);const e=mesh(new THREE.ExtrudeGeometry(s,{depth:.6,bevelEnabled:true,bevelSize:.09,bevelThickness:.09,bevelSegments:4}),std('#ff3b58',{roughness:.35}),0,.85,-.3);g3.add(e);eyes(g3,2.75,.5,.38,.28);mouth3(g3,2.15,.42);arms(g3,'#ff3b58',2.2,1.22);const pc=new THREE.Mesh(new THREE.PlaneGeometry(1.7,.95),new THREE.MeshBasicMaterial({transparent:true,map:tex(360,200,x=>{x.font='800 190px Baloo';x.textAlign='center';x.textBaseline='middle';x.fillStyle='#fff';x.fillText('%',180,112)})}));pc.position.set(0,1.42,.42);g3.add(pc)}return g3}
// mark(camera, name, x, y, z): screen place of a 3D point, saved beside the picture for the titles
export const pins={};window.pins=pins;export const mark=(C,n,x,y,z)=>{C.updateMatrixWorld();const v=V(x,y,z).project(C);pins[n]=v.z<1?[Math.round((v.x+1)*W/2),Math.round((1-v.y)*H/2)]:null};
