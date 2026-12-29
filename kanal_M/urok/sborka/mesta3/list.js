// лист кадров мест: node list.js <имя листа> — задания в листах ниже
process.env.MD='/home/user/library_M/M08/m';
const D='/home/user/library_M/dvizhok/';const L=require(D+'lib'),M=require(D+'mesta3'),K=require(D+'kukla'),Z=require(D+'shapka');const fs=require('fs');const {createCanvas,W,H}=L;
const S=require('./zadaniya.js')(M,K,Z,L);
const run=(name)=>{const {t,f,cols=3,tw=640,lab}=S[name];const th=Math.round(tw*9/16),G=createCanvas(cols*tw,Math.ceil(t.length/cols)*th),g=G.getContext('2d');const A=createCanvas(W,H),c=A.getContext('2d');let ms=0;t.forEach((T,i)=>{L.TT.v=Array.isArray(T)?T[0]:T;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.filter='none';c.globalCompositeOperation='source-over';c.fillStyle='#f0f';c.fillRect(0,0,W,H);c.save();const q=Date.now();f(c,L.TT.v,i,T);ms=Date.now()-q;c.restore();g.drawImage(A,(i%cols)*tw,Math.floor(i/cols)*th,tw-4,th-4)});fs.writeFileSync(__dirname+'/listy/'+name+'.jpg',G.toBuffer('image/jpeg',86));console.log(name,ms+' мс последний кадр')};
L.load().then(()=>{for(const n of process.argv.slice(2))run(n)});
