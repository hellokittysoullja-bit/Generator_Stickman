'use strict';
// Слои по имени: сначала папки ролика (gde), потом общий набор library/nabor. Позы, зрачки и лапы — рядом со слоями.
// Допуск: в ролик идёт только слой, который посмотрели крупно. Посмотрел — library/nabor/osmotr.py записал отпечаток в dopusk.json рядом со слоями;
// поменялся рисунок, точки глаз или место огня — отпечаток другой, и слой смотрят заново. Так владелец не увидит рваный край первым.
const fs=require('fs'),path=require('path'),{createHash}=require('crypto'),{createCanvas,loadImage}=require('./holst.js'),NB=__dirname+'/../library/nabor/',ch=p=>fs.existsSync(p)?JSON.parse(fs.readFileSync(p)):{};
const NABOR=ch(NB+'nabor.json'),IMG={},POZ=ch(NB+'pozy.json'),GLAZ=ch(NB+'zrachki.json'),LAPY=ch(NB+'lapy.json'),SVOI=[];
// папка ролика со своими слоями: name.png или name.webp, рядом pozy.json и zrachki.json, если есть новые коты
// proba — слои ещё только примеряют (SLOI=папка у rend.js): допуска у них нет и не спрашивается
const TCH={poz:ch(NB+'pozy.json'),glaz:ch(NB+'zrachki.json')},PROBA=new Set();
const gde=(d,proba)=>{SVOI.unshift(d);if(proba)PROBA.add(d);const P=ch(d+'/pozy.json'),G=ch(d+'/zrachki.json');Object.assign(POZ,P);Object.assign(GLAZ,G);Object.assign(LAPY,ch(d+'/lapy.json'));Object.assign(TCH.poz,JSON.parse(JSON.stringify(P)));Object.assign(TCH.glaz,JSON.parse(JSON.stringify(G)))};
const svoy=n=>{for(const d of SVOI)for(const x of ['.webp','.png'])if(fs.existsSync(d+'/'+n+x))return d+'/'+n+x},est=n=>!!(IMG[n]||svoy(n)||NABOR[n]);
// все слои кота: рисунок, глаз без зрачков, зрачки, закрытые глаза; у ведущего ещё тело и своё пламя
const semya=n=>[n,n+'_bz','zr_'+n,'zv_'+n,...(POZ[n]&&POZ[n].telo?[POZ[n].telo,POZ[POZ[n].telo].plamya]:[])].filter(x=>x&&est(x));
// семья — рисунок и его глаза: без зрачков, зрачки, закрытые. Смотрят и принимают её целиком
const semeyka=b=>[b,b+'_bz','zr_'+b,'zv_'+b],osn=n=>{const b=n.replace(/^z[rv]_/,'').replace(/_bz$/,'');return est(b)||est(b+'_bz')?b:n},
 dom=b=>{for(const n of semeyka(b)){const f=svoy(n);if(f)return path.dirname(f)}return path.resolve(NB)};
function otpechatok(b){const h=createHash('sha1'),B=new Set(),add=n=>{const s=svoy(n),e=!s&&NABOR[n];if(B.has(n)||!s&&!e)return;B.add(n);h.update(n);h.update(fs.readFileSync(s||NB+e.p+'/'+n+'.webp'));if(e){h.update(JSON.stringify([e.w,e.h,e.ot||0,e.r||0]));if(e.ot)add(e.ot)}};semeyka(b).forEach(add);h.update(JSON.stringify([TCH.poz[b]||0,TCH.glaz[b]||0]));return h.digest('hex').slice(0,12)}
const PRIN=new Set(),DOP={};
function dopusk(n){const b=osn(n);if(PRIN.has(b))return;const d=dom(b);if(!PROBA.has(d)){const D=DOP[d]=DOP[d]||ch(d+'/dopusk.json');if(D[b]!==otpechatok(b))require('./strazh.js').stoy(`слой «${b}» ${D[b]?'изменился, и новым его никто не смотрел':'никто не смотрел крупно'}: python3 library/nabor/osmotr.py ${b} --list ЛИСТ.jpg → посмотреть → --prinyat ЛИСТ.json`)}PRIN.add(b)}
// короткая лапа приходит вместе с длинной: до края кадра её может не хватить (komnata.js, lapa)
const PARA={lapa_kota:'lapa_dl'};
async function load(n){if(PARA[n])await load(PARA[n]);if(IMG[n])return;if(est(n))dopusk(n);const f=svoy(n);if(f){IMG[n]=await loadImage(f);return}
 const e=NABOR[n];if(!e)throw Error('нет слоя '+n);const im=await loadImage(NB+e.p+'/'+n+'.webp');if(!e.ot){IMG[n]=im;return}
 // заплатка: основной слой, а поверх — места, где этот отличается (закрытые глаза, без зрачков)
 await load(e.ot);const c=createCanvas(e.w,e.h),g=c.getContext('2d');g.imageSmoothingEnabled=false;g.drawImage(IMG[e.ot],0,0);let y=0;for(const [X,Y,w,h] of e.r){g.clearRect(X,Y,w,h);g.drawImage(im,0,y,w,h,X,Y,w,h);y+=h}IMG[n]=c}
// проверка идёт по всему ролику в одном процессе: слои прошлых сцен и их уменьшенные копии отпускаем, иначе кончается память
const KESH=[],kesh=m=>{KESH.push(m);return m},ves=()=>Object.values(IMG).reduce((s,i)=>s+i.width*i.height*4,0)/1e6;
function zabyt(nuzhny,mb=600){if(ves()<=mb)return;const N=new Set(nuzhny.flatMap(n=>PARA[n]?[n,PARA[n]]:[n]));for(const n of Object.keys(IMG))if(!N.has(n)){delete IMG[n];for(const m of KESH)for(const k of Object.keys(m))if(k.startsWith(n+'@'))delete m[k]}}
module.exports={IMG,POZ,GLAZ,LAPY,NABOR,load,gde,est,semya,zabyt,kesh,osn,dom,otpechatok};
