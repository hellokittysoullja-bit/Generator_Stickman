// node list.js para файл.jpg [имя@сек …]   — «как есть | с жизнью», по 2 картинки в ряд
// node list.js polosa файл.jpg имя …       — 8 кадров каждой
process.env.MD=process.env.MD||__dirname+'/../../../M07/m';
const fs=require('fs'),L=require('../../../dvizhok/lib.js'),{createCanvas}=L,O=require('../../../dvizhok/ozhiv.js'),P=require('./primery.js');
const [,,vid,out,...A]=process.argv,K=createCanvas(1920,1080),k=K.getContext('2d');let ms=[];
const kadr=(n,T)=>{L.TT.v=T;const t=process.hrtime.bigint();k.setTransform(1,0,0,1,0,0);k.globalAlpha=1;k.fillStyle='#f0f';k.fillRect(0,0,1920,1080);if(T===null)k.drawImage((()=>{const i=new L.Image2();i.src=fs.readFileSync(`${__dirname}/../../../originals/${n}.png`);return i})(),0,0,1920,1080);else{try{P[n](k,T)}catch(e){console.log('ОШИБКА',n,T,e.stack.split('\n').slice(0,4).join('\n'));k.setTransform(1,0,0,1,0,0)}ms.push(Number(process.hrtime.bigint()-t)/1e6)}return K};
const N=A.length?A:Object.keys(P);let C,c;
const pod=(s,x,y)=>{c.fillStyle='#fff';c.font=`22px ${L.fam('Com')}`;c.fillText(s,x,y)};
if(vid=='para'){const w=576,h=324,R=Math.ceil(N.length/2);C=createCanvas(w*4+30,R*(h+34));c=C.getContext('2d');c.fillStyle='#222';c.fillRect(0,0,C.width,C.height);N.forEach((q,i)=>{const[n,t]=q.split('@'),x=(i%2)*(w*2+30),y=(i/2|0)*(h+34);c.drawImage(kadr(n,null),x,y,w,h);c.drawImage(kadr(n,+(t||4)),x+w+4,y,w,h);pod(`${n}: как есть — с жизнью`,x+6,y+h+24)})}
else{const w=480,h=270;C=createCanvas(w*4,N.length*(h*2+34));c=C.getContext('2d');c.fillStyle='#222';c.fillRect(0,0,C.width,C.height);N.forEach((n,i)=>{for(let j=0;j<8;j++)c.drawImage(kadr(n,.25+j*.78),(j%4)*w,i*(h*2+34)+(j>>2)*h,w,h);pod(n+' — 0,25 … 5,7 с',6,i*(h*2+34)+h*2+24)})}
fs.writeFileSync(out,C.toBuffer('image/jpeg',84));ms.sort((a,b)=>a-b);console.log(out,'мс/кадр медиана',ms[ms.length>>1]?.toFixed(0),'макс',ms.at(-1)?.toFixed(0));
