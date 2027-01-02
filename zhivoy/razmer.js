'use strict';
// Кот и вещи сами вырастают, пока есть место: node zhivoy/razmer.js ПАПКА [сцены через запятую]. Зовёт sobrat.py перед счётом.
// 02.01: ролик, написанный за двадцать минут, вышел пустее эталона: рисунком занято 28 % кадра, в L05 — 50 %, кот на треть ниже. Размеры при письме
// ставятся с запасом, чтобы ничего не задеть, и запас остаётся белым. Здесь его занимает движок.
// Смотрим пять мест сцены: что нарисовал каждый кот и каждая вещь (кадр с ними и без них) и что остаётся без них — своё рисование и слова. По очереди
// каждому шесть процентов роста, пока не коснётся соседа, слов или края кадра. Кот растёт от лап, вещь — от своей точки; тесно с одной стороны —
// отступает в другую. То, что и так касается соседа (комикс в лапе, доска на голове), не растёт и не сдвигается, иначе разъедется. После роста сцену смотрит
// страж: новое замечание — рост вдвое меньше, потом никакого. Размер важен по смыслу (ступенька по грудь) — rovno:1 в сцене.
// Включено полем "razmer": 1 в rolik.json — его пишет novyy.js; готовые ролики не меняются. Решения — ПАПКА/razmery.json: {сцена: {otp, "кот 1": [x, y, раз]}},
// их можно править и стирать руками; изменилась запись сцены — решаем заново.
const fs=require('fs'),path=require('path'),{fork}=require('child_process'),{createHash}=require('crypto'),{rolik}=require('./rend.js'),TX=require('./tekst.js'),{zanyato}=require('./mesta.js');
const W=1920,H=1080,KL=8,GW=W/KL,GH=H/KL,N=GW*GH,SHAG=1.06,MOM=[.25,.45,.65,.82,.97],KRAY=14,KOT=[1.62,900],VESHCH=[1.5,880,1260];
const otp=(V,n)=>{const q=V.S[n],f=path.resolve(V.dir,q.f[0]);return createHash('sha1').update(TX.tekst(f,q.fn.toString()+TX.zapis(f,n))).digest('hex').slice(0,12)};
// клетки 8×8, в которых кадры разные: там и нарисован убранный кот или вещь
function raznica(a,b){const Z=new Uint8Array(N);for(let y=0;y<GH;y++)for(let x=0;x<GW;x++){let v=0;for(let j=1;j<KL;j+=2)for(let i=1;i<KL;i+=2){const k=((y*KL+j)*W+x*KL+i)*4;if(Math.abs(a[k]-b[k])+Math.abs(a[k+1]-b[k+1])+Math.abs(a[k+2]-b[k+2])>40)v++}if(v>2)Z[y*GW+x]=1}return Z}
// цветное пятно без контура для надписи — чистое место, а для роста оно сосед: жёлтая плашка в лапе
const cvetnoe=(d,Z)=>{for(let y=0;y<GH;y++)for(let x=0;x<GW;x++){let v=0;for(let j=1;j<KL;j+=3)for(let i=1;i<KL;i+=3){const k=((y*KL+j)*W+x*KL+i)*4,[r,g,b]=[d[k],d[k+1],d[k+2]];if(Math.max(r,g,b)-Math.min(r,g,b)>60)v++}if(v>4)Z[y*GW+x]=1}return Z};
const ramka=Z=>{let a=GW,b=GH,c=-1,d=-1;for(let y=0;y<GH;y++)for(let x=0;x<GW;x++)if(Z[y*GW+x]){if(x<a)a=x;if(x>c)c=x;if(y<b)b=y;if(y>d)d=y}return c<0?null:[a,b,c+1,d+1]};
// та же маска на r клеток толще: между соседями остаётся просвет
const tolshche=(Z,r=3)=>{const R=new Uint8Array(N);for(let y=0;y<GH;y++)for(let x=0;x<GW;x++)if(Z[y*GW+x])for(let j=Math.max(0,y-r);j<=Math.min(GH-1,y+r);j++)R.fill(1,j*GW+Math.max(0,x-r),j*GW+Math.min(GW-1,x+r)+1);return R};
// держит или касается: сосед вплотную, и не под лапами, а выше. Комикс в лапе, кубок, доска на голове — такое не растёт и не сдвигается
const kasaetsya=(m,C,stoit)=>{const niz=stoit?m.r[3]-Math.max(5,.2*(m.r[3]-m.r[1])):GH;let s=0;for(let y=Math.max(0,m.r[1]-1);y<Math.min(GH,niz);y++)for(let x=Math.max(0,m.r[0]-1);x<Math.min(GW,m.r[2]+1);x++){if(!C[y*GW+x])continue;let v=0;for(let j=-1;j<2&&!v;j++)for(let i=-1;i<2;i++){const a=x+i,b=y+j;if(a>=0&&b>=0&&a<GW&&b<GH&&m.Z[b*GW+a]){v=1;break}}s+=v}return s>3};
// маска, увеличенная в k раз от точки A и сдвинутая на dx, dy точек кадра; рамка — без обрезки краем кадра
function sdelat(m,k,dx,dy){const [x0,y0]=[m.A[0]/KL,m.A[1]/KL],[a,b,c,d]=m.r,X=x=>x0+(x-x0)*k+dx/KL,Y=y=>y0+(y-y0)*k+dy/KL,r=[X(a),Y(b),X(c),Y(d)],Z=new Uint8Array(N);
 for(let y=Math.max(0,Math.floor(r[1]));y<Math.min(GH,Math.ceil(r[3]));y++){const v=Math.floor((y+.5-dy/KL-y0)/k+y0);if(v<0||v>=GH)continue;for(let x=Math.max(0,Math.floor(r[0]));x<Math.min(GW,Math.ceil(r[2]));x++){const g=Math.floor((x+.5-dx/KL-x0)/k+x0);if(g>=0&&g<GW&&m.Z[v*GW+g])Z[y*GW+x]=1}}return{Z,r,A:[m.A[0]+dx,m.A[1]+dy]}}
// сколько клеток маски m ложится на чужое; у стоящего полоска пола под лапами не в счёт
const nakryl=(m,O,stoit)=>{let s=0;const p=m.A[1]/KL;for(let y=0;y<GH;y++){if(stoit&&Math.abs(y+.5-p)<3.2)continue;for(let x=0;x<GW;x++)if(m.Z[y*GW+x]&&O[y*GW+x])s++}return s};
async function podobrat(V,i){const im=V.PL[i][1],{fn}=V.S[im],rz=fn.rz,{UCH,SDV}=V.E,SJ=require('./strazh.js'),{Osmotr}=require('./zamer.js');delete SDV.R[im];if(!rz||!rz.mozhno||fn.cher)return{};
 const KT=Array.from({length:rz.kotov},(_,j)=>'кот '+(j+1)),VS=Array.from({length:rz.veshchey},(_,j)=>'вещь '+(j+1)),E=[...VS,...KT];if(!E.length||E.length>6)return{};
 const [a,b]=V.kadry(i),kon=Math.min(b,Math.ceil((SDV.kon[im]??1e9)*V.FPS)),T=[...new Set(MOM.map(q=>Math.round(a+(kon-1-a)*q)))].map(f=>f/V.FPS).filter(t=>!V.per(t));if(!T.length)return{};await V.zagr(T);
 const kadr=(t,net)=>{Object.assign(UCH,{NET:net&&new Set(net.map(e=>im+' '+e)),EL:[],L:[],K:V.kadr.K});SJ.SBOR=[];try{V.kadr(t);return{d:V.kadr.K.data(),EL:UCH.EL,L:UCH.L}}finally{Object.assign(UCH,{NET:null,EL:null,L:null,K:null});SJ.SBOR=null}};
 // что где стоит в каждый из моментов: маски котов и вещей, остальное — занято
 const MO=T.map(t=>{const v=kadr(t,null),o=kadr(t,E),C=cvetnoe(o.d,zanyato(o.d)),O=tolshche(C,2),M={};
  for(const q of o.L)for(let y=Math.max(0,Math.floor((q.y0-34)/KL));y<Math.min(GH,Math.ceil((q.y1+34)/KL));y++)for(let x=Math.max(0,Math.floor((q.x0-34)/KL));x<Math.min(GW,Math.ceil((q.x1+34)/KL));x++)O[y*GW+x]=1;
  for(const e of E){const A=v.EL.find(q=>q[0]===im+' '+e);if(!A)continue;const Z=raznica(v.d,E.length>1?kadr(t,[e]).d:o.d),r=ramka(Z);if(r)M[e]={Z,r,A:[A[1],A[2]],z:A[3]}}return{C,O,M}});
 const st={},ZV=MO.map(()=>({})),stoit=e=>e[0]=='к'||rz.stoit[+e.slice(5)-1];
 // уже вышедший за край (влетает, срезан нарочно) в этот момент не мерим
 for(const m of MO)for(const e of E)if(m.M[e]){const r=m.M[e].r;if(r[0]<1||r[1]<1||r[2]>GW-1)m.M[e].mimo=1}
 for(const e of E){const L=MO.map(m=>m.M[e]).filter(q=>q&&!q.mimo);if(!L.length)continue;const h=Math.max(...L.map(q=>q.r[3]-q.r[1]))*KL,w=Math.max(...L.map(q=>q.r[2]-q.r[0]))*KL,[km,hm,wm]=e[0]=='к'?[...KOT,1e9]:VESHCH;st[e]={k:1,dx:0,dy:0,max:Math.min(km,hm/h,wm/w)};
  MO.forEach((m,j)=>{const q=m.M[e];if(q){ZV[j][e]={m:q,t:tolshche(q.Z),o:nakryl(q,m.O,stoit(e))}}})}
 const E2=E.filter(e=>st[e]),VM={};MO.forEach((m,j)=>{for(const e of E2)for(const f of E2)if(e!==f&&ZV[j][e]&&ZV[j][f])VM[`${j} ${e} ${f}`]=nakryl(ZV[j][e].m,ZV[j][f].t)});
 for(const m of MO){const L=E2.filter(e=>m.M[e]&&!m.M[e].mimo);for(const e of L)if(kasaetsya(m.M[e],m.C,stoit(e)))st[e].derzh=1;for(const e of L)for(const f of L)if(e!==f&&kasaetsya(m.M[e],m.M[f].Z,stoit(e)))st[e].derzh=st[f].derzh=1}
 const mozhno=(e,k,dx,dy)=>{const R=[];for(let j=0;j<MO.length;j++){const q=ZV[j][e];if(!q||MO[j].M[e].mimo)continue;const n=sdelat(MO[j].M[e],k,dx,dy),dop=5+.003*n.Z.reduce((s,v)=>s+v,0);if(n.r[0]*KL<KRAY||n.r[2]*KL>W-KRAY||n.r[1]*KL<KRAY+8||!stoit(e)&&n.r[3]*KL>H-KRAY)return null;if(nakryl(n,MO[j].O,stoit(e))>q.o+dop)return null;for(const f of E2)if(f!==e&&ZV[j][f]&&nakryl(n,ZV[j][f].t)>VM[`${j} ${e} ${f}`]+dop)return null;R.push([j,n])}return R};
 const X=[0,10,-10,22,-22,38,-38,60,-60],SD=e=>stoit(e)?X.map(x=>[x,0]):X.flatMap(x=>[0,-12,12,-28,28].map(y=>[x,y])).sort((p,q)=>Math.hypot(...p)-Math.hypot(...q));
 let zhiv=E2.filter(e=>!st[e].derzh);for(let krug=0;krug<14&&zhiv.length;krug++)zhiv=zhiv.filter(e=>{const s=st[e],k=Math.min(s.k*SHAG,s.max);if(k<=s.k*1.004)return false;for(const [x,y] of SD(e)){const R=mozhno(e,k,s.dx+x,s.dy+y);if(R&&R.length){Object.assign(s,{k,dx:s.dx+x,dy:s.dy+y});for(const [j,n] of R)Object.assign(ZV[j][e],{m:n,t:tolshche(n.Z)});return true}}return false});
 const itog=q=>Object.fromEntries(E2.filter(e=>st[e].k>1.04).map(e=>{const z=MO.map(m=>m.M[e]).find(Boolean).z;return[e,[Math.round(st[e].dx*q/z),Math.round(st[e].dy*q/z),+(1+(st[e].k-1)*q).toFixed(3)]]}));
 // страж смотрит сцену с новыми размерами: замечание, которого раньше не было, — рост вдвое меньше, потом никакого
 const zam=async R=>{SDV.R[im]=R;return new Set((await new Osmotr(V).sest(i,a,b)).map(s=>s.replace(/[\d.,]+/g,'')))};let bylo=null;
 for(const q of [1,.5]){const R=itog(q);if(!Object.keys(R).length)break;const n=await zam(R);if(n.size){bylo=bylo||await zam({});if([...n].some(s=>!bylo.has(s)))continue}return R}
 delete SDV.R[im];return{}}
async function rabota(dir,imena){const V=rolik(dir);for(const n of imena){const i=V.PL.findIndex(q=>q[1]===n);let R={};try{R=await podobrat(V,i)}catch(e){process.send({n,er:e.stack.split('\n').slice(0,2).join(' ')});continue}process.send({n,otp:otp(V,n),R})}process.disconnect()}
if(require.main===module&&process.argv[2]=='--chast')rabota(process.argv[3],process.argv[4].split(','));
else if(require.main===module)(async()=>{const dir=path.resolve(process.argv[2]),cfg=JSON.parse(fs.readFileSync(dir+'/rolik.json','utf8')),f=dir+'/razmery.json',J=fs.existsSync(f)?JSON.parse(fs.readFileSync(f)):{};if(!cfg.razmer)return;
 const V=rolik(dir),tol=(process.argv[3]||'').split(',').filter(Boolean),est=new Set(V.PL.map(q=>q[1])),L=V.PL.map(q=>q[1]).filter(n=>tol.length?tol.includes(n):!V.S[n].fn.cher&&(J[n]||{}).otp!==otp(V,n)),t0=Date.now();for(const n of Object.keys(J))if(!est.has(n))delete J[n];if(!L.length)return;
 const k=Math.min(require('os').cpus().length,Math.ceil(L.length/3)),G=[];await Promise.all(Array.from({length:k},(_,i)=>new Promise(ok=>{const p=fork(__filename,['--chast',dir,L.filter((_,j)=>j%k==i).join(',')],{stdio:['ignore','inherit','inherit','ipc'],execArgv:['--expose-gc']});p.on('message',q=>{if(q.er)return console.log(`размер ${q.n}: ${q.er}`);J[q.n]={otp:q.otp,...q.R};const s=Object.entries(q.R).map(([e,r])=>`${e} ×${r[2].toFixed(2)}`).join(', ');if(s)G.push([q.n,s])});p.on('exit',ok)})));
 fs.writeFileSync(f,'{\n'+Object.keys(J).sort((a,b)=>a.localeCompare(b,'en',{numeric:true})).map(s=>` ${JSON.stringify(s)}: ${JSON.stringify(J[s])}`).join(',\n')+'\n}\n');
 G.sort((a,b)=>a[0].localeCompare(b[0],'en',{numeric:true}));console.log(`размеры: смотрел ${L.length} сцен, увеличил в ${G.length}, ${Math.round((Date.now()-t0)/1000)} с${G.length?': '+G.map(q=>q.join(' ')).join('; '):''}`)})().catch(e=>{console.log('✗ размеры: '+e.stack.split('\n').slice(0,2).join(' '));process.exit(1)});
module.exports={podobrat,otp};
