'use strict';
// Слои по имени: сначала папки ролика (gde), потом общий набор library/nabor. Позы, зрачки и лапы — рядом со слоями.
const fs=require('fs'),{createCanvas,loadImage}=require('./holst.js'),NB=__dirname+'/../library/nabor/',ch=p=>fs.existsSync(p)?JSON.parse(fs.readFileSync(p)):{};
const NABOR=ch(NB+'nabor.json'),IMG={},POZ=ch(NB+'pozy.json'),GLAZ=ch(NB+'zrachki.json'),LAPY=ch(NB+'lapy.json'),SVOI=[];
// папка ролика со своими слоями: name.png или name.webp, рядом pozy.json и zrachki.json, если есть новые коты
const gde=d=>{SVOI.unshift(d);Object.assign(POZ,ch(d+'/pozy.json'));Object.assign(GLAZ,ch(d+'/zrachki.json'));Object.assign(LAPY,ch(d+'/lapy.json'))};
const svoy=n=>{for(const d of SVOI)for(const x of ['.webp','.png'])if(fs.existsSync(d+'/'+n+x))return d+'/'+n+x},est=n=>!!(IMG[n]||svoy(n)||NABOR[n]);
// все слои кота: рисунок, глаз без зрачков, зрачки, закрытые глаза; у ведущего ещё тело и своё пламя
const semya=n=>[n,n+'_bz','zr_'+n,'zv_'+n,...(POZ[n]&&POZ[n].telo?[POZ[n].telo,POZ[POZ[n].telo].plamya]:[])].filter(x=>x&&est(x));
async function load(n){if(IMG[n])return;const f=svoy(n);if(f){IMG[n]=await loadImage(f);return}
 const e=NABOR[n];if(!e)throw Error('нет слоя '+n);const im=await loadImage(NB+e.p+'/'+n+'.webp');if(!e.ot){IMG[n]=im;return}
 // заплатка: основной слой, а поверх — места, где этот отличается (закрытые глаза, без зрачков)
 await load(e.ot);const c=createCanvas(e.w,e.h),g=c.getContext('2d');g.imageSmoothingEnabled=false;g.drawImage(IMG[e.ot],0,0);let y=0;for(const [X,Y,w,h] of e.r){g.clearRect(X,Y,w,h);g.drawImage(im,0,y,w,h,X,Y,w,h);y+=h}IMG[n]=c}
// проверка идёт по всему ролику в одном процессе: слои прошлых сцен и их уменьшенные копии отпускаем, иначе кончается память
const KESH=[],kesh=m=>{KESH.push(m);return m},ves=()=>Object.values(IMG).reduce((s,i)=>s+i.width*i.height*4,0)/1e6;
function zabyt(nuzhny,mb=600){if(ves()<=mb)return;const N=new Set(nuzhny);for(const n of Object.keys(IMG))if(!N.has(n)){delete IMG[n];for(const m of KESH)for(const k of Object.keys(m))if(k.startsWith(n+'@'))delete m[k]}}
module.exports={IMG,POZ,GLAZ,LAPY,NABOR,load,gde,est,semya,zabyt,kesh};
