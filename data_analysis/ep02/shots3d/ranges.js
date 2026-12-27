// which parts of the film are 3D pictures: [from, to] in seconds
module.exports=TL=>{const S=Object.fromEntries(TL.scenes.map(s=>[s.id,s])),f=(a,b)=>[S[a].s-.1,S[b].e+.1];return[[0,S.title.e+.1],f('q1','q4'),f('maps','maps')]};
