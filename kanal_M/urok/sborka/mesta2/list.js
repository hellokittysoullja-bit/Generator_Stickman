// node list.js out.jpg cols tw  'expr1' 'expr2' … ; в expr: c,T(время задать t=…;), m — mesta2, K — кукла
process.env.MD='/home/user/library_M/M08/m';const fs=require('fs');const Z=require('/home/user/library_M/dvizhok/shapka.js'),K=require('/home/user/library_M/dvizhok/kukla.js'),m=require('/home/user/library_M/dvizhok/mesta2.js'),L=Z.L;
const [,,out,cols,tw,...E]=process.argv;const W=1920,H=1080,th=Math.round(tw*H/W),n=+cols;
const S=L.createCanvas(n*(+tw+6),Math.ceil(E.length/n)*(th+6)),s=S.getContext('2d');
// kam(cx,cy,z,f) — камера
const C=L.createCanvas(W,H),c=C.getContext('2d');const kam=(cx,cy,z,f)=>{c.save();c.translate(W/2,H/2);c.scale(z,z);c.translate(-cx,-cy);f();c.restore()};
(async()=>{for(let i=0;i<E.length;i++){c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.fillStyle='#f0f';c.fillRect(0,0,W,H);c.save();const fn=new Function('c','m','K','Z','L','kam','T0',`let T=T0;const {kuk,igra,shag,poza,LICO}=K;${E[i]}`);L.TT.v=1;const t=Date.now();const tt=/^t=([\d.]+);/.exec(E[i]);const T=tt?+tt[1]:1;L.TT.v=T;try{fn.call(null,c,m,K,Z,L,kam,T)}catch(e){console.log('ОШИБКА',i,e.stack.slice(0,400))}c.restore();C.data&&c.getImageData(0,0,1,1);console.log(i,Date.now()-t,'мс');s.drawImage(C,(i%n)*(+tw+6),Math.floor(i/n)*(th+6),+tw,th)}
fs.writeFileSync(out,S.toBuffer('image/jpeg',90))})();
