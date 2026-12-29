// node list.js out.jpg kolonki W T [часть имени,…|все] — лист: каждая вещь во всех состояниях KAT[имя].sost; каждая с новой клетки
process.env.MD=process.env.MD||'/home/user/library_M/M08/m';const Z=require('/home/user/library_M/dvizhok/shapka.js'),V=require(process.env.VF||'/home/user/library_M/dvizhok/veshi3.js');const fs=require('fs');
const[,,out,K,CW,T0,names,odno]=process.argv;const k=+K,cw=+CW;const col=['#7E8570','#C4A674','#6C8696','#9A8698','#A0787C','#71857E'];
let N=Object.keys(V.KAT);if(names&&names!='все'){const m=names.match(/^(\d+)-(\d+)$/);N=m?N.slice(+m[1],+m[2]):names.split(',')}
const A=[];N.forEach((n,j)=>{const s=V.KAT[n].sost;(odno?s.slice(+odno-1,+odno):s).forEach(o=>A.push([n,o,j]))});
const r=Math.ceil(A.length/k),cv=Z.createCanvas(k*cw,r*cw),c=cv.getContext('2d');
A.forEach(([n,o,j],i)=>{const T=o.T??+T0;Z.L.TT.v=T;const x=(i%k)*cw,y=Math.floor(i/k)*cw;c.save();c.beginPath();c.rect(x,y,cw,cw);c.clip();c.fillStyle=col[j%6];c.fillRect(x,y,cw,cw);const R=V.KAT[n].r,s=Math.min((cw*.78)/R[0],(cw*.72)/R[1]);V[n](c,x+cw/2,y+cw*.9,s,T,o);c.fillStyle='#fff';c.font='15px IntL';c.fillText(n+' '+Object.entries(o).map(([a,b])=>a+':'+b).join(' ').slice(0,36),x+4,y+15);c.restore()});
fs.writeFileSync(out,cv.toBuffer('image/jpeg',88));console.log(N.length,'вещей',A.length,'клеток')
