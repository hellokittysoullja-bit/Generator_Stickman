// какие ИИ-картинки целиком видны в каждом плане: v1 против нового
global.BG=()=>{};const L=require('./lib');const used=new Set();
(async()=>{await L.load();const back=new Map();const fs=require('fs');for(const f of fs.readdirSync('../pic'))if(f.endsWith('.png')||f.endsWith('.jpg')||f.endsWith('.webp')){const n=f.replace(/\.\w+$/,'');const i=L.get(n);if(i)back.set(i,n)}
const c=L.createCanvas(L.W,L.H),x=c.getContext('2d');const P=Object.getPrototypeOf(x),d=P.drawImage;P.drawImage=function(i,...a){if(back.has(i))used.add(back.get(i));return d.call(this,i,...a)};
const run=f=>{const{X,END}=require(f);const o={};X.forEach((p,i)=>{used.clear();const e=(X[i+1]||{t:END}).t;for(const k of[.3,.9]){x.setTransform(1,0,0,1,0,0);p.f(x,p.t+(e-p.t)*k,p.t,e)}o[p.t.toFixed(2)]=[...used]});return o};
const a=run('./story_v1.js'),b=run('./story.js');let n=0;for(const t in a){n+=a[t].length?1:0;const l=a[t].filter(q=>!(b[t]||[]).includes(q));if(l.length)console.log('ПРОПАЛА',t,l)}console.log('планов с картинками было',n,'стало',Object.values(b).filter(q=>q.length).length)})()
