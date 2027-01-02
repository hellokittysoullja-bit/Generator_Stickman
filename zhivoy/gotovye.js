'use strict';
// Готовые движения эталона L05 одной строкой: сцена целиком — кот, вещи, камера, надписи, — а слова, секунды и вещи свои.
//   const L5=require(Z+'gotovye.js');
//   add(L5('s15b','s9',45.0,49.2,{k:[[70.98,45.4],[73.2,47.9]],t:{'Схема':'План'},sl:{v_birka:'v_list'}}));
// Первое имя — сцена из каталога: zhivoy/primer/L05.md — что в ней происходит, на какой секунде, что написано и какие вещи; как
// выглядит — videos/L05_telefon/v3/SCENY.jpg. Второе имя и секунды — новой сцены.
//   k    [[секунда в L05, секунда здесь], …] — события, которые должны встать на своё слово. Само движение идёт со своей скоростью, между
//        событиями время тянется. Без k сцена просто укладывается в своё время
//   t    {что написано в L05: что написать здесь}: '' — убрать, 1 — оставить как есть; большая надпись — 'СЛОВА|ВТОРАЯ СТРОКА' или
//        [[слово, секунда], …]. Слова из L05, о которых не сказано ничего, страж не пропустит: чужая надпись в новом ролике — ошибка
//   sl   {слой L05: свой слой} — вещь, поза кота, человек, логотип; место и размер те же, [слой, 'n'] — стоит на нижнем крае, 0 — убрать;
//        статья — {gruning2023:['ward2017','слова под маркером']}
//   ot, do  взять не всю сцену, а кусок: секунды L05
//   pod, x  function(c,T) — нарисовать своё под ней и поверх;  sloi — слои для него
//   nad, ruka  свои надписи поверх, как в scena()
//   zv   звуки сцены приходят вместе с ней, на своих событиях; 0 — без них, [[секунда, звук, зачем], …] — свои вместо них
// Одну и ту же сцену — не больше раза на ролик, и не подряд с соседней по L05: зритель узнает. Смешивать с scena() и SH.*
const path=require('path'),fs=require('fs'),Z=require('./podmena.js'),SJ=require('./strazh.js'),{semya}=require('./sloy.js'),{so_zvukom}=require('./scena.js'),P=require('./priemy.js');
const L05=path.resolve(__dirname,'../videos/L05_telefon/v3'),DL=JSON.parse(fs.readFileSync(L05+'/rolik.json','utf8')).dlina;let V_=null,ZV=null;const V5=()=>V_||(V_=require('./rend.js').rolik(L05));
// звуки L05 на событиях сцены: [[секунда, звук, дБ, обрезать, зачем], …]
const zvuki=(a,b)=>(ZV=ZV||JSON.parse(fs.readFileSync(L05+'/zvuki.json','utf8'))).filter(q=>q[0]>=a-.05&&q[0]<b-.05);
// время: здесь → в L05. У события ход свой (скорость 1), между событиями — тянется или сжимается
function karta(t0,t1,A0,A1,k=[]){const K=[[t0,A0],...k.map(([a,b])=>[b,a]).sort((x,y)=>x[0]-y[0]),[t1,A1]].filter((q,i,L)=>!i||i==L.length-1||q[0]>t0+.02&&q[0]<t1-.02),N=[];
 K.forEach(([x,y],i)=>{if(i&&(x<=K[i-1][0]||y<=K[i-1][1]))throw Error(`k: события идут не по порядку: ${y} в L05 на ${x}`);const L=i?Math.min(x-K[i-1][0],y-K[i-1][1]):0,R=i<K.length-1?Math.min(K[i+1][0]-x,K[i+1][1]-y):0;if(i&&i<K.length-1){const a=Math.min(.12,L*.3),b=Math.min(.55,R*.55);N.push([x-a,y-a],[x+b,y+b])}else N.push([x,y])});
 const po=(P,a,b)=>t=>{if(t<=P[0][a])return P[0][b]+t-P[0][a];for(let i=1;i<P.length;i++)if(t<=P[i][a]){const q=P[i-1],r=P[i];return q[b]+(r[b]-q[b])*(t-q[a])/Math.max(1e-9,r[a]-q[a])}const q=P[P.length-1];return q[b]+t-q[a]};
 const sk=N.slice(1).map((q,i)=>(q[1]-N[i][1])/(q[0]-N[i][0]));return{vr:po(N,0,1),ob:po(N,1,0),sk:[Math.min(...sk),Math.max(...sk)]}}
function L5(iz,imya,t0,t1,o={}){const V=V5(),i=V.PL.findIndex(q=>q[1]===iz);if(i<0)throw Error(`в L05 нет сцены «${iz}»: имена — zhivoy/primer/L05.md`);if(!(t1>t0))throw Error(`«${imya}»: конец раньше начала`);
 const S=V.S[iz],A0=o.ot??V.PL[i][0],A1=o.do??(i+1<V.PL.length?V.PL[i+1][0]:DL),{vr,ob,sk}=karta(t0,t1,A0,A1,o.k),NA=V.NAD.filter(q=>q.v===i),t=o.t===1?{'*':1}:o.t||{},sl=o.sl||{};
 const fn=(c,T)=>{if(o.pod){c.save();o.pod(c,T);c.restore()}Object.assign(Z,{t,sl,vr,ost:s=>SJ.stoy(`«${imya}»: осталось из L05 «${s}» — замени в t, убери ('') или оставь явно (1)`)});const A=vr(T);
  try{c.save();S.fn(c,A);c.restore();for(const q of NA)if(A>=q[0]-1e-6&&(A<q[1]||q.kon)){c.save();q[2](c,A);c.restore()}}finally{Object.assign(Z,{t:null,sl:null,vr:null,ost:null})}if(o.x){c.save();o.x(c,T);c.restore()}for(const e of o.nad||[])P.zag(c,T,...e);for(const e of o.ruka||[])P.pometka(c,T,...e)};
 fn.zv=o.zv===0?[]:zvuki(A0,A1).map(q=>[+ob(q[0]).toFixed(2),...q.slice(1,4),'L05: '+q[4]]);fn.sk=sk;fn.iz=iz;
 const nov=Object.values(sl).map(q=>[].concat(q)[0]).flatMap(semya);return so_zvukom([t0,imya,fn,[...new Set([...S.sl,...NA.flatMap(q=>q[3]||[]),...nov,...(o.sloi||[])])],{ot:S.f.map(f=>path.resolve(L05,f))}],o)}
module.exports=Object.assign(L5,{V5,karta,zvuki});
