'use strict';
// Слои по имени: сначала папки ролика (gde), потом общий набор library/nabor. Позы, зрачки и лапы — рядом со слоями.
const fs=require('fs'),{createCanvas,loadImage}=require('./holst.js'),NB=__dirname+'/../library/nabor/',ch=p=>fs.existsSync(p)?JSON.parse(fs.readFileSync(p)):{};
const NABOR=ch(NB+'nabor.json'),IMG={},POZ=ch(NB+'pozy.json'),GLAZ=ch(NB+'zrachki.json'),LAPY=ch(NB+'lapy.json'),SVOI=[];
// папка ролика со своими слоями: name.png или name.webp, рядом pozy.json и zrachki.json, если есть новые коты
const gde=d=>{SVOI.unshift(d);Object.assign(POZ,ch(d+'/pozy.json'));Object.assign(GLAZ,ch(d+'/zrachki.json'));Object.assign(LAPY,ch(d+'/lapy.json'))};
const svoy=n=>{for(const d of SVOI)for(const x of ['.webp','.png'])if(fs.existsSync(d+'/'+n+x))return d+'/'+n+x},est=n=>!!(IMG[n]||svoy(n)||NABOR[n]);
async function load(n){if(IMG[n])return;const f=svoy(n);if(f){IMG[n]=await loadImage(f);return}
 const e=NABOR[n];if(!e)throw Error('нет слоя '+n);const im=await loadImage(NB+e.p+'/'+n+'.webp');if(!e.ot){IMG[n]=im;return}
 // заплатка: основной слой, а поверх — места, где этот отличается (закрытые глаза, без зрачков)
 await load(e.ot);const c=createCanvas(e.w,e.h),g=c.getContext('2d');g.imageSmoothingEnabled=false;g.drawImage(IMG[e.ot],0,0);let y=0;for(const [X,Y,w,h] of e.r){g.clearRect(X,Y,w,h);g.drawImage(im,0,y,w,h,X,Y,w,h);y+=h}IMG[n]=c}
module.exports={IMG,POZ,GLAZ,LAPY,NABOR,load,gde,est};
