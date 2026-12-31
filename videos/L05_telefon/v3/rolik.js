'use strict';
// L05, старое вместе с новым: сцены из v2, поверх и внутри них — приёмы прежнего формата (zhivoy/priemy.js) и переходы (zhivoy/perehody.js).
// nov_1…nov_4.js — что изменено, по времени ролика: PL {имя: [функция, слои, секунда — если новая]}, NAD. Склейки — perehody.js, звуки — zvuki.json.
const path=require('path'),fs=require('fs'),V2=path.resolve(__dirname,'../v2'),A={},PL=[],NAD=[],PER=[],F={};
for(let i=1;i<=15;i++){const f=`${V2}/sceny_${i}.js`;for(const q of require(f).PL){A[q[1]]=q;F[q[1]]=f}}
const Z={};for(let i=1;i<=9;i++){const f=`${__dirname}/nov_${i}.js`;if(!fs.existsSync(f))continue;const m=require(f)(A);for(const n in m.PL){if(!A[n]&&typeof m.PL[n][2]!='number')throw Error('нет сцены '+n);Z[n]=[...m.PL[n],f]}NAD.push(...m.NAD||[]);PER.push(...m.PER||[])}
for(const n in A)PL.push(Z[n]?[typeof Z[n][2]=='number'?Z[n][2]:A[n][0],n,Z[n][0],Z[n][1],[Z[n][Z[n].length-1],F[n]]]:[...A[n].slice(0,4),[F[n]]]);
// новые сцены со своим временем: [функция, слои, секунда]
for(const n in Z)if(!A[n])PL.push([Z[n][2],n,Z[n][0],Z[n][1],[Z[n][3],...Object.values(F)]]);PL.sort((a,b)=>a[0]-b[0]);
PER.push(...require('./perehody.js'));
module.exports={PL,NAD,PER};
