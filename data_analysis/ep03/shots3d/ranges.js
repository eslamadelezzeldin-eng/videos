// which parts of the film are 3D pictures: [from, to] in seconds
module.exports=TL=>{const S=Object.fromEntries(TL.scenes.map(s=>[s.id,s]));return[[0,S.title.e+.1],[S.test.s-.1,S.excel.e+.1]]};
