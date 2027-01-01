'use strict';
// Лист осмотра слоёв, крупно и на цветном: на белом не видно ни светлой каймы, ни дырки. Кота рисует движок — он здесь такой же, как в ролике:
// с огнём на хвосте, а рядом увеличено то, что владелец видит первым: глаза (как есть, взгляд в обе стороны, закрыты), огонёк и уши.
// Зовёт library/nabor/osmotr.py. На входе JSON {kuda, sloi, L: [[имя, [[x0, y0, x1, y1, 'срез'], …]], …]}, на выходе JSON {listy: […], otp: {имя: отпечаток}}.
// {otp: [имена]} — только отпечатки
const fs=require('fs'),path=require('path'),SL=require('./sloy.js'),M=require('./mir.js'),SJ=require('./strazh.js'),{vzglyad}=require('./scena.js'),{createCanvas,cx,IMG,GLAZ,POZ,load,semya,pic,kot}=M;
const FON='#7ab2d6',SHIR=2400,put=(n,s,x,y)=>({x:(POZ[n].ax-x)*s,y:(POZ[n].ay-y)*s,s,T:1,hvz:0,dyh:0});
SJ.SBOR=[];
const okno=(g,x,y,w,h,f)=>{g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.fillStyle=FON;g.fillRect(x,y,w,h);g.translate(x+w/2,y+h/2);f();g.restore()};
const ramki=(g,Z,s)=>{g.strokeStyle='#e02828';g.lineWidth=3/s;for(const [a,b,c,d] of Z)g.strokeRect(a-8,b-8,c-a+16,d-b+16)};
function predmet(g,n,Z,X,Y,w,h){const im=IMG[n]||IMG[n+'_bz'],s=Math.min((w-10)/im.width,(h-10)/im.height);okno(g,X,Y,w-6,h-6,()=>{g.scale(s,s);g.translate(-im.width/2,-im.height/2);pic(g,IMG[n]?n:n+'_bz',0,0,im.width);ramki(g,Z,s)})}
function kotik(g,n,Z,X,Y,w,h){const P=POZ[n],im=IMG[n],Q=P.telo?POZ[P.telo]:P,hv=Q.hv,G=GLAZ[n],og=hv&&hv.o?{h:Q.ogh||.15,st:'n'}:null,verh=og?Math.max(0,og.h*im.height-hv.o[1]+20):0,W0=w*.44|0,s=Math.min((W0-12)/im.width,(h-12)/(im.height+verh)),cY=(im.height-verh)/2;
 okno(g,X,Y,W0-6,h-6,()=>{kot(g,n,{...put(n,s,im.width/2,cY),og,ml:null});g.scale(s,s);g.translate(-im.width/2,-cY);ramki(g,Z,s)});
 const B=(w-W0)/2,Hg=h/3,gl=(i,f)=>okno(g,X+W0+i%2*B,Y+(i/2|0)*Hg,B-6,Hg-6,f),E=G||P.glaza;
 if(E){const a=Math.min(...E.map(e=>e[0]-e[2])),b=Math.max(...E.map(e=>e[0]+e[2])),c=Math.min(...E.map(e=>e[1]-e[3])),d=Math.max(...E.map(e=>e[1]+e[3])),k=Math.min((B-30)/(b-a),(Hg-26)/(d-c)),o=put(n,k,(a+b)/2,(c+d)/2);
  gl(0,()=>kot(g,n,{...o,ml:null}));for(const [i,dx] of [[1,-9e3],[2,9e3]])if(G&&IMG[n+'_bz'])gl(i,()=>kot(g,n,{...o,ml:null,zr:vzglyad(n,o.x,o.y,k,0,[dx,0])}));if(IMG['zv_'+n])gl(3,()=>kot(g,n,{...o,T:10,ml:[10]}))}
 const V=[...(og?[[hv.o[0],hv.o[1]-og.h*im.height*.3,og.h*im.height*1.35]]:[]),...(P.ushi||[]).map(e=>[e.c[0],e.c[1],Math.min(...e.r)*2])],Bm=(w-W0)/Math.max(1,V.length);
 V.forEach(([a,b,r],i)=>{const k=Math.min(Bm,Hg)/r;okno(g,X+W0+i*Bm,Y+2*Hg,Bm-6,Hg-6,()=>kot(g,n,{...put(n,k,a,b),og,ml:null}))})}
(async()=>{const Q=JSON.parse(fs.readFileSync(0,'utf8')),otp={},listy=[];if(Q.sloi)SL.gde(path.resolve(Q.sloi),true);if(Q.otp)return console.log(JSON.stringify(Object.fromEntries(Q.otp.map(n=>[n,SL.otpechatok(n)]))));
 for(const n of ['ogon_n','ogon_z','ogon_g','ogon_ved'])await load(n);const ost=new Set(Object.keys(IMG)),zhiv=n=>!!POZ[n]&&POZ[n].ax!=null&&SL.est(n);
 const K=Q.L.filter(q=>zhiv(q[0])),D=Q.L.filter(q=>!zhiv(q[0])),list=async(L,k,r,f)=>{const w=SHIR/k,h=620;for(let i=0;i<L.length;i+=k*r){const S=L.slice(i,i+k*r),c=createCanvas(SHIR,Math.ceil(S.length/k)*h),g=cx(c);g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);
   for(const [j,[n,Z]] of S.entries()){const X=j%k*w,Y=(j/k|0)*h;for(const q of semya(n))await load(q);if(!IMG[n]&&!IMG[n+'_bz'])throw Error('нет слоя '+n);if(POZ[n]&&POZ[n].plamya)await load(POZ[n].plamya);otp[n]=SL.otpechatok(n);f(g,n,Z,X+4,Y+44,w-8,h-48);g.fillStyle='#1d1716';g.font='600 26px Ruka600';g.fillText(n+(Z.length?': '+[...new Set(Z.map(z=>z[4]))].join(', '):''),X+10,Y+32);for(const q of Object.keys(IMG))if(!ost.has(q))delete IMG[q]}
   const im=Q.kuda.replace(/(\.\w+)$/,`_${String(listy.length+1).padStart(2,'0')}$1`);fs.writeFileSync(im,c.toBuffer('image/jpeg',90));listy.push(im)}};
 await list(K,2,3,kotik);await list(D,4,3,predmet);console.log(JSON.stringify({listy,otp}))})();
