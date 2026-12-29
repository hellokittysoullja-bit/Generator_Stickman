// партитуры через пустой холст (как режим звука), без KAT-пропусков, скорость
const{I,L}=require('./pol.js');const{createCanvas}=require('@napi-rs/canvas');const RL=createCanvas(8,8).getContext('2d'),NO=()=>{},NG={addColorStop(){}};
const PX=new Proxy({},{get:(_,k)=>k=='measureText'?s=>RL.measureText(s):/^create/.test(k)?()=>NG:typeof RL[k]=='function'?NO:RL[k],set:()=>true});
const kto=['mama','ryzhiy','sestra','kollega','nachalnik','babushka'];let n=0;
for(const k of[...Object.keys(I.REAK),...Object.keys(I.DVIZH)])for(let t=.9;t<4;t+=.31){I.akt(PX,t,[[1,k]],{x:300,kto:n++%3?undefined:kto[n%6]});I.morda(PX,t,[[1,k]]);for(const p of['sidit_rovno','lezhit'])I.akt(PX,t,[[1,k]],{x:300,nachalo:p})}
console.log('через пустой холст: ок');const c=createCanvas(1920,1080).getContext('2d'),a=Date.now();for(let i=0;i<60;i++)I.akt(c,i/15,[[.3,'идёт к 900'],[2.6,'осенило']],{x:200});console.log('кадр героя, мс',(Date.now()-a)/60);
for(const k in I)if(k!='KAT'&&!I.KAT[k])console.log('нет в KAT',k);for(const k in I.KAT)if(!I[k])console.log('лишнее в KAT',k);
for(const w of['хлопает','Осёл','спрятал лицо','расхохотался','потянулся и одёрнул лапу','удивился вещи в лапе','его толкнули','споткнулся'])if(!I.dlina(w))console.log('нет имени',w);
