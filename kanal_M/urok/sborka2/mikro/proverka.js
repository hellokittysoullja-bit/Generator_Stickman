// node proverka.js — исключения и NaN на всех кадрах, порядок кадров не важен, скачки, выход за коробку, звуки, пустышка, имена, время кадра
process.env.MD=process.env.MD||'/home/user/library_M/M10/m';const D='/home/user/library_M/dvizhok/',L=require(D+'lib'),M=require(D+'mikro'),fs=require('fs'),OP=require('./op.js');
const dop=new Set('pop tick puff bad good hit board whoosh type marker chop stamp dzyn paper roar off crunch notify'.split(' '));
const N=Object.keys(M.BOX);console.log('эффектов',N.length,'ярких',N.filter(n=>M.BOX[n].yark).length);
const W0=300,H0=240;const kad=(n,T,d,fon='#7E8570')=>{const a=L.createCanvas(W0,H0),c=a.getContext('2d'),o=OP[n]||{},b=o._b||M.BOX[n].box(o),k=Math.min(W0/1.5/(b[2]-b[0]),H0/1.5/(b[3]-b[1]));c.fillStyle=fon;c.fillRect(0,0,W0,H0);c.translate(W0/2-(b[0]+b[2])/2*k,H0/2-(b[1]+b[3])/2*k);L.TT.v=3;M[n](c,0,0,k,T,10,10+d,o);const im=c.getImageData?null:0;c.setTransform(1,0,0,1,0,0);return{d:c.getImageData(0,0,W0,H0).data,k,b}};
const F=[0x7E,0x85,0x70];const cc=d=>{let n=0,x=0,y=0,vne=0;for(let i=0;i<d.length;i+=4)if(Math.abs(d[i]-F[0])+Math.abs(d[i+1]-F[1])+Math.abs(d[i+2]-F[2])>30){n++;const X=i/4%W0,Y=(i/4/W0)|0;x+=X;y+=Y}return[n,x/(n||1),y/(n||1)]};
let vsego=0,kd=0;for(const n of N){const o=OP[n]||{},d=o._d||M.BOX[n].dl;let pr=null,max=[0,0,0],bad=[];let vn=0;try{const Z=[];const t00=process.hrtime.bigint();for(let f=0;f<=Math.ceil(d*30);f++){const r=kad(n,10+f/30,d);kd++;Z.push(r.d);const[a,x,y]=cc(r.d);
 // за коробкой
 const b=r.b,k=r.k,x0=W0/2-(b[2]-b[0])/2*k-6,x1=W0-x0,y0=H0/2-(b[3]-b[1])/2*k-6,y1=H0-y0;let v=0;for(let i=0;i<r.d.length;i+=4){const X=i/4%W0,Y=(i/4/W0)|0;if((X<x0||X>x1||Y<y0||Y>y1)&&Math.abs(r.d[i]-F[0])+Math.abs(r.d[i+1]-F[1])+Math.abs(r.d[i+2]-F[2])>30)v++}vn=Math.max(vn,v/(a||1));
 if(pr&&a>60&&pr[0]>60){const s=Math.hypot(x-pr[1],y-pr[2]);if(s>max[0])max=[s,f,a]}pr=[a,x,y]}vsego+=Number(process.hrtime.bigint()-t00)/1e6;
 // обратный порядок
 for(const f of[7,3,Math.ceil(d*20)]){const r=kad(n,10+f/30,d);if(Z[f]&&Buffer.compare(Buffer.from(r.d.buffer),Buffer.from(Z[f].buffer)))bad.push('порядок f'+f)}
 }catch(e){bad.push('ОШИБКА '+e.message)}
 if(max[0]>38)bad.push(`скачок ${max[0].toFixed(0)}px кадр ${max[1]}/${Math.ceil(d*30)}`);if(vn>.04)bad.push(`за коробкой ${(vn*100).toFixed(0)}%`);if(bad.length)console.log(n,'—',bad.join('; '))}
console.log('кадров',kd,'мс на кадр',(vsego/kd).toFixed(2),'(вместе с getImageData)');
const zv=[...L.sfx.values()];console.log('чужие звуки:',[...new Set(zv.map(z=>z.k||z[0]))].filter(k=>!dop.has(k)));
// NaN: ловим в аргументах холста
const nan=new Set(),pr=new Proxy({},{get:(t,k)=>k in t?t[k]:(...a)=>{if(a.some(v=>typeof v=='number'&&!isFinite(v)))nan.add(tek);return{addColorStop(){},width:10}},set:(t,k,v)=>{if(typeof v=='number'&&!isFinite(v))nan.add(tek);t[k]=v;return true}});let tek;
for(const n of N){tek=n;const o=OP[n]||{},d=o._d||M.BOX[n].dl;for(const dd of[d,.5,d*2.5])for(let f=0;f<dd*30;f++){try{M[n](pr,0,0,1,10+f/30,10,10+dd,o)}catch(e){nan.add(n+' '+e.message)}}}console.log('NaN/ошибки на пустышке (длины обычная, 0,5 с, ×2,5):',[...nan]);
// имена
const fs1=fs.readdirSync(D).filter(f=>/^(lib|ris|kukla|rot|shapka|krup|pom|mesta\d|veshi\d|aktery|perehody|igra2|kv\d?)\.js$/.test(f));for(const f of fs1){try{const E=require(D+f);const x=Object.keys(E).filter(k=>k in M&&k!='KAT'&&k!='BOX');if(x.length)console.log('совпало имя с',f,x)}catch(e){console.log(f,'не читается:',e.message.slice(0,80))}}
