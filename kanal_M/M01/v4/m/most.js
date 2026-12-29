// мост: старый рисовальщик М01 (мягкие тени, те же буквы) внутри нового сборщика; звуки обоих вместе
const L=require('/home/user/library_M/dvizhok/lib');const Mod=require('module'),fs=require('fs');const p='/home/user/library_M/M01/m/eng/lib.js';
const m=new Mod(p,module);m.filename=p;m.paths=[ '/home/user/library_M/dvizhok/node_modules'];m._compile(fs.readFileSync(p,'utf8')+'\nmodule.exports.img0=img;',p);const S=m.exports;
if(!L._most){L._most=1;const ld=L.load,a=L.sfx,b=S.sfx;L.load=async()=>{await ld();await S.load();for(const k in S.img0)if(!L.img[k])L.img[k]=S.img0[k];for(const k in L.img)if(!S.img0[k])S.img0[k]=L.img[k]};
 L.sfx={values:()=>[...a.values(),...b.values()],get size(){return a.size+b.size}}}
module.exports=S;
