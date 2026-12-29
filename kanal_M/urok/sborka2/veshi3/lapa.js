// вещи в лапе и на голове куклы: node lapa.js out.jpg
process.env.MD=process.env.MD||'/home/user/library_M/M08/m';const Z=require('/home/user/library_M/dvizhok/shapka.js'),V=require('/home/user/library_M/dvizhok/veshi3.js'),K=require('/home/user/library_M/dvizhok/kukla.js');const fs=require('fs');
const P1={ot:'chitaet',rR:[330,-780],lR:1,kR:'kul'},P2={rR:[380,-900],lR:1,kR:'kul',lico:'radost'};
const A=[];for(const n of Object.keys(V.KAT)){const k=V.KAT[n];const so=k.sost||[{}];if(k.lapa)A.push([n,A.length%3==1?P1:P2,so[so.length-1],A.length%7==6]);if(k.hat)A.push([n,0,so[0]])}
console.log(A.length);const k=10,cw=240,ch=330,r=Math.ceil(A.length/k),cv=Z.createCanvas(k*cw,r*ch),c=cv.getContext('2d');const s=.38,T=1.3;Z.L.TT.v=T;
A.forEach(([n,p,o,fl],i)=>{c.save();c.translate((i%k)*cw,Math.floor(i/k)*ch);c.beginPath();c.rect(0,0,cw,ch);c.clip();c.fillStyle=['#7E9278','#C4A674','#8FA6B0'][(i+Math.floor(i/k))%3];c.fillRect(0,0,cw,ch);c.translate(cw/2+(fl?18:-18),ch-14);c.scale(s,s);
if(p===0)K.kuk(c,0,0,760,T,'stoit',{hat:V.nagolovu3(n,o)});else K.kuk(c,0,0,760,T,p,{vR:V.vlapu3(n,o),flip:fl?1:0});c.restore();c.fillStyle='#000';c.font='16px IntL';c.fillText(n+(p===0?' (голова)':fl?' (flip)':''),(i%k)*cw+4,Math.floor(i/k)*ch+16)});
fs.writeFileSync(process.argv[2],cv.toBuffer('image/jpeg',88));
