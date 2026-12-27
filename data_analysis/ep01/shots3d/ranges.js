// which parts of the film are 3D pictures: [from, to] in seconds
module.exports=TL=>{const L=Object.fromEntries(TL.lines.map(l=>[l.id,l])),S=Object.fromEntries(TL.scenes.map(s=>[s.id,s]));return[[0,S.open.e+.1],[S.title.s-.1,L.a11.s-.1],[S.snow.s-.1,L.b6.s-.05],[S.suspects.s-.1,S.suspects.e+.1]]};
