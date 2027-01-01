'use strict';
// Весь ролик: node zhivoy/render.js ПАПКА [--do СЕК] [--ot СЕК] [--tolko s1,s2] [--zanovo] [--potoki 4] [--bez-dvizhka] [--bez-skleyki] [--plan]
// Считает только то, что изменилось: у каждой сцены отпечаток — её код, все помощники, от которых он зависит, надписи и переходы поверх,
// слои. Изменился движок — сцены сверяются по проверочным кадрам и пересчитываются, только если картинка другая. --plan — показать, что
// будет считаться, и выйти; --bez-dvizhka — не сверять. Куски лежат в ПАПКА/kuski сразу в качестве сдачи,
// поэтому перезапуск машины ничего не теряет. В конце — kuski/vse.mp4 без звука; весь ролик со звуком и проверкой — sobrat.py.
const fs=require('fs'),path=require('path'),{spawn,execFileSync}=require('child_process'),{createHash}=require('crypto'),{rolik,PROB}=require('./rend.js'),SL=require('./sloy.js');
const A=process.argv.slice(2),opt=(n,d)=>{const i=A.indexOf('--'+n);return i<0?d:A[i+1]},est=n=>A.includes('--'+n),dir=path.resolve(A[0]),V=rolik(dir),{PL,S,NAD,PER,FPS}=V;
const K=t=>Math.ceil((t-1e-6)*FPS-1e-9),KU=dir+'/kuski',sha=s=>createHash('sha1').update(s).digest('hex').slice(0,16);fs.mkdirSync(KU,{recursive:true});
const cfg=fs.existsSync(dir+'/rolik.json')?JSON.parse(fs.readFileSync(dir+'/rolik.json')):{},DO=+opt('do',cfg.dlina||PL[PL.length-1][0]+5),OT=+opt('ot',0),N=+opt('potoki',require('os').cpus().length),T0=Date.now();
// ---------- код сцены со всем, от чего он зависит: верхний уровень файла начинается с первого столбца, продолжения — с пробела
const FA={};function kuski(f){if(FA[f])return FA[f];const L=fs.readFileSync(f,'utf8').split('\n'),B=[];for(const l of L){if(/^\S/.test(l)&&!/^\/\//.test(l)&&!/^[}\])]/.test(l))B.push(l);else if(B.length&&!/^\/\//.test(l))B[B.length-1]+='\n'+l}
 const I={};for(const b of B){const m=b.match(/^(?:async\s+)?function\s+([\w$]+)/);if(m)I[m[1]]=b;else if(/^(const|let|var)\b/.test(b))for(const q of b.matchAll(/(?:^(?:const|let|var)\s+|[,}\]\)'"\d\s])([A-Za-z_$][\w$]*)\s*=(?![=>])/g))I[q[1]]=I[q[1]]||b}return FA[f]={B,I}}
function tekst(f,nach){const {I}=kuski(f),V_=new Set(),Q=[nach],D=[];while(Q.length){const s=Q.pop();for(const m of s.matchAll(/[A-Za-z_$][\w$]*/g)){const b=I[m[0]];if(b&&!V_.has(b)){V_.add(b);D.push(b);Q.push(b)}}}return nach+D.sort().join('')}
// слой — по отпечатку его байтов, а не по размеру файла: правка, не изменившая размер, раньше оставляла в ролике старый рисунок
const OTP={},razm=n=>{const b=SL.osn(n);return n+(OTP[b]??=SL.otpechatok(b))};
// отпечаток движка: только те файлы, которые ролик загрузил; из rend.js — только рисование кадра, без команд
const chast=(f,s)=>/rend\.js$/.test(f)?s.slice(s.indexOf('function rolik'),s.indexOf('// проверочные кадры')):s;
const DV=(V.PER.length&&require('./perehody.js'),sha(Object.keys(require.cache).filter(f=>f.startsWith(__dirname+path.sep)&&!/node_modules|render\.js$/.test(f)).sort().map(f=>chast(f,fs.readFileSync(f,'utf8'))).join('')+['pozy','zrachki','lapy'].map(n=>fs.readFileSync(__dirname+'/../library/nabor/'+n+'.json','utf8')).join('')));
const kod=n=>S[n]._k||(S[n]._k=sha(tekst(path.resolve(dir,S[n].f[0]),S[n].fn.toString())+S[n].f.slice(1).map(f=>fs.readFileSync(path.resolve(dir,f),'utf8')).join('')+S[n].sl.map(razm).join()));
const PH=PER.length?require('./perehody.js'):null,KV=[process.env.CRF||'18',process.env.PRESET||'medium'].join();
const nk=q=>[q[0],q[1],sha(q[2].toString()+(q[4]||'')+(q[3]||[]).map(razm).join())],nsc=i=>NAD.filter(q=>q.v===i).flatMap(nk);
const plan=PL.map(([t,n],i)=>{const a=Math.max(K(t),K(OT)),b=K(Math.min(DO,i+1<PL.length?PL[i+1][0]:DO)),ta=a/FPS,tb=b/FPS;let k=[a,b,KV,kod(n)];
 for(const p of PER){const [x,y]=PH.okno(p);if(x<tb&&y>ta){const j=V.nom(p[0]);k.push(JSON.stringify([p[0],p[1],{...p[2],zv:0,why:0}]),kod(PL[j][1]),j?kod(PL[j-1][1]):'',...nsc(j),...nsc(j-1))}}
 for(const q of NAD)if(q[0]<tb&&q[1]>ta)k.push(...nk(q));
 return{n,a,b,k:sha(k.join('|'))}}).filter(q=>q.b>q.a);
const tol=opt('tolko','').split(',').filter(Boolean),kl=n=>{try{return JSON.parse(fs.readFileSync(`${KU}/${n}.key`,'utf8'))}catch(_){return{}}},zap=(q,o)=>fs.writeFileSync(`${KU}/${q.n}.key`,JSON.stringify({k:q.k,d:DV,o}));
// движок изменился, а сама сцена нет: рисуем её проверочные кадры и сверяем отпечатки. Совпали — кусок годится, считать заново не нужно
async function sverka(L,n=Math.min(N,Math.ceil(L.length/3))){const R=[],ubit=[];await Promise.all(Array.from({length:n},(_,i)=>new Promise((ok,no)=>{const Q=L.slice(Math.floor(L.length*i/n),Math.floor(L.length*(i+1)/n)),F=Q.flatMap(q=>PROB(q.a,q.b)),p=spawn(process.execPath,[__dirname+'/rend.js',dir,'heshk',...F]);let o='';p.stdout.on('data',d=>o+=d);p.stderr.on('data',d=>o+=d);p.on('close',c=>{if(c)return no(Error('сверка: '+o.slice(-400)));if(c===null){ubit.push(...Q);return ok()}const H=Object.fromEntries(o.trim().split('\n').map(l=>l.split(' ')));for(const q of Q){const s=kl(q.n).o||{},f=PROB(q.a,q.b);if(f.every(x=>s[x]===H[x]))zap(q,s);else R.push(q)}ok()})})));
 // процесс убила нехватка памяти — его сцены сверяем ещё раз, уже по одному процессу
 return ubit.length&&n>1?[...R,...await sverka(ubit,1)]:[...R,...ubit]}
let sboy=0,got=0,vsego=0,kadrov=0,sl=0;
const odna=q=>new Promise(r=>{const p=spawn(process.execPath,[__dirname+'/rend.js',dir,'seg',`${KU}/${q.n}.tmp.mp4`,q.a,q.b],{stdio:['ignore','pipe','pipe']});let o='';p.stdout.on('data',d=>o+=d);p.stderr.on('data',d=>o+=d);p.on('close',c=>{const g=o.match(/готово (\{.*\})/);if(c===0&&g){fs.renameSync(`${KU}/${q.n}.tmp.mp4`,`${KU}/${q.n}.mp4`);zap(q,JSON.parse(g[1]))}else if(c===null&&!q.eshche){q.eshche=1;console.log('не хватило памяти, ещё раз:',q.n);return odna(q).then(r)}else{sboy++;console.log('СБОЙ',q.n,o.trim().split('\n').slice(-4).join(' ').slice(0,400))}got++;kadrov+=q.b-q.a;if(kadrov/vsego*10>=sl+1){sl=Math.floor(kadrov/vsego*10);console.log(`${sl*10} % за ${Math.round((Date.now()-T0)/1000)} с`)}r()})});
(async()=>{const est_=q=>fs.existsSync(`${KU}/${q.n}.mp4`),ZA=est('zanovo'),dv=est('bez-dvizhka');let nado=plan.filter(q=>ZA||tol.includes(q.n)||!est_(q)||kl(q.n).k!==q.k);let pod=dv?[]:plan.filter(q=>!nado.includes(q)&&kl(q.n).d!==DV);
 // отпечатков этих кадров у куска нет — сверять не с чем, сразу считаем заново
 const bez=pod.filter(q=>{const o=kl(q.n).o||{};return !PROB(q.a,q.b).every(x=>o[x])});nado.push(...bez);pod=pod.filter(q=>!bez.includes(q));
 if(pod.length){const R=await sverka(pod);console.log(`движок изменился: сверил ${pod.length} сцен за ${Math.round((Date.now()-T0)/1000)} с, картинка другая у ${R.length}`);nado.push(...R)}
 nado.sort((x,y)=>(y.b-y.a)-(x.b-x.a));vsego=nado.reduce((s,q)=>s+q.b-q.a,0);console.log(`сцен ${plan.length}, считать ${nado.length}: ${nado.length>40?'…':nado.map(q=>q.n).join(' ')}`);if(est('plan'))return est('json')?console.log(JSON.stringify({DV,plan})):0;
 const Q=[...nado];await Promise.all(Array.from({length:N},async()=>{while(Q.length)await odna(Q.shift())}));if(sboy)return process.exit(1);
 fs.writeFileSync(KU+'/plan.json',JSON.stringify(plan));fs.writeFileSync(KU+'/spisok.txt',plan.map(q=>`file '${q.n}.mp4'`).join('\n'));if(est('bez-skleyki'))return console.log(`сцены готовы, ${Math.round((Date.now()-T0)/1000)} с`);
 execFileSync('ffmpeg',['-y','-v','error','-f','concat','-safe','0','-i',KU+'/spisok.txt','-c','copy',KU+'/vse.mp4']);
 const kv=execFileSync('ffprobe',['-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',KU+'/vse.mp4']).toString().trim(),nd=plan.reduce((s,q)=>s+q.b-q.a,0);console.log(`${+kv===nd?'склеено':'НЕ СХОДИТСЯ'}: кадров ${kv} из ${nd}, ${Math.round((Date.now()-T0)/1000)} с`)})();
