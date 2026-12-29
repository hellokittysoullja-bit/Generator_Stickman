// node l.js имя [кадр] — лист проб
process.env.MD='/home/user/library_M/M08/m';const M=require('/home/user/library_M/dvizhok/mesta1.js'),Z=require('/home/user/library_M/dvizhok/shapka.js'),K=require('/home/user/library_M/dvizhok/kukla.js');const fs=require('fs');
const S=require('./s.js')(M,Z,K);const n=process.argv[2],A=S[n],cols=+process.argv[3]||2,tw=+process.argv[4]||960,pick=process.argv[5];const D=pick?pick.split(',').map(i=>A[i]):A;const th=tw*9/16,rows=Math.ceil(D.length/cols);
const o=Z.createCanvas(cols*tw,rows*th),q=o.getContext('2d'),f=Z.createCanvas(1920,1080),c=f.getContext('2d');q.imageSmoothingEnabled=true;q.imageSmoothingQuality='high';
D.forEach(([T,F],i)=>{Z.TT.v=T;const t=Date.now();c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.fillStyle='#f0f';c.fillRect(0,0,1920,1080);c.save();F(c,T);c.restore();c.getImageData(0,0,1,1);console.log(n,i,T,Date.now()-t+'мс');q.drawImage(f,(i%cols)*tw,Math.floor(i/cols)*th,tw,th)});
fs.writeFileSync(__dirname+'/'+n+(pick?'_k':'')+'.jpg',o.toBuffer('image/jpeg',88));
