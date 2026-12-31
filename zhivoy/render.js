'use strict';
// Весь ролик: node zhivoy/render.js ПАПКА [--do СЕК] [--ot СЕК] [--tolko s1,s2] [--zanovo] [--potoki 4] [--bez-dvizhka]
// Считает только то, что изменилось: у каждой сцены отпечаток — её код, все помощники, от которых он зависит, надписи и переходы поверх,
// слои и движок. Куски лежат в ПАПКА/kuski, поэтому перезапуск машины ничего не теряет. В конце — kuski/vse.mp4 без звука.
const fs=require('fs'),path=require('path'),{spawn,execFileSync}=require('child_process'),{createHash}=require('crypto'),{rolik}=require('./rend.js'),SL=require('./sloy.js');
const A=process.argv.slice(2),opt=(n,d)=>{const i=A.indexOf('--'+n);return i<0?d:A[i+1]},est=n=>A.includes('--'+n),dir=path.resolve(A[0]),V=rolik(dir),{PL,S,NAD,PER,FPS}=V;
const K=t=>Math.ceil((t-1e-6)*FPS-1e-9),KU=dir+'/kuski',sha=s=>createHash('sha1').update(s).digest('hex').slice(0,16);fs.mkdirSync(KU,{recursive:true});
const cfg=fs.existsSync(dir+'/rolik.json')?JSON.parse(fs.readFileSync(dir+'/rolik.json')):{},DO=+opt('do',cfg.dlina||PL[PL.length-1][0]+5),OT=+opt('ot',0),N=+opt('potoki',require('os').cpus().length),T0=Date.now();
// ---------- код сцены со всем, от чего он зависит: верхний уровень файла начинается с первого столбца, продолжения — с пробела
const FA={};function kuski(f){if(FA[f])return FA[f];const L=fs.readFileSync(f,'utf8').split('\n'),B=[];for(const l of L){if(/^\S/.test(l)&&!/^\/\//.test(l)&&!/^[}\])]/.test(l))B.push(l);else if(B.length&&!/^\/\//.test(l))B[B.length-1]+='\n'+l}
 const I={};for(const b of B){const m=b.match(/^(?:async\s+)?function\s+([\w$]+)/);if(m)I[m[1]]=b;else if(/^(const|let|var)\b/.test(b))for(const q of b.matchAll(/(?:^(?:const|let|var)\s+|[,}\]\)'"\d\s])([A-Za-z_$][\w$]*)\s*=(?![=>])/g))I[q[1]]=I[q[1]]||b}return FA[f]={B,I}}
function tekst(f,nach){const {I}=kuski(f),V_=new Set(),Q=[nach],D=[];while(Q.length){const s=Q.pop();for(const m of s.matchAll(/[A-Za-z_$][\w$]*/g)){const b=I[m[0]];if(b&&!V_.has(b)){V_.add(b);D.push(b);Q.push(b)}}}return nach+D.sort().join('')}
const razm=n=>{const e=SL.NABOR[n];if(e)return n+e.b+(e.ot||'');for(const x of ['.webp','.png'])try{const q=fs.statSync(dir+'/sloi/'+n+x);return n+q.size+Math.round(q.mtimeMs)}catch(_){ }return n};
const DV=est('bez-dvizhka')?'':sha(fs.readdirSync(__dirname).filter(f=>/\.js$/.test(f)&&!/^(render|novyy)\.js$/.test(f)).sort().map(f=>fs.readFileSync(__dirname+'/'+f,'utf8')).join('')+['pozy','zrachki','lapy'].map(n=>fs.readFileSync(__dirname+'/../library/nabor/'+n+'.json','utf8')).join(''));
const kod=n=>S[n]._k||(S[n]._k=sha(tekst(path.resolve(dir,S[n].f[0]),S[n].fn.toString())+S[n].f.slice(1).map(f=>fs.readFileSync(path.resolve(dir,f),'utf8')).join('')+S[n].sl.map(razm).join()));
const PH=PER.length?require('./perehody.js'):null,KV=[process.env.CRF||'16',process.env.PRESET||'medium'].join();
const nk=q=>[q[0],q[1],sha(q[2].toString()+(q[4]||'')+(q[3]||[]).map(razm).join())],nsc=i=>NAD.filter(q=>q.v===i).flatMap(nk);
const plan=PL.map(([t,n],i)=>{const a=Math.max(K(t),K(OT)),b=K(Math.min(DO,i+1<PL.length?PL[i+1][0]:DO)),ta=a/FPS,tb=b/FPS;let k=[a,b,KV,DV,kod(n)];
 for(const p of PER){const [x,y]=PH.okno(p);if(x<tb&&y>ta){const j=V.nom(p[0]);k.push(JSON.stringify([p[0],p[1],{...p[2],zv:0,why:0}]),kod(PL[j][1]),j?kod(PL[j-1][1]):'',...nsc(j),...nsc(j-1))}}
 for(const q of NAD)if(q[0]<tb&&q[1]>ta)k.push(...nk(q));
 return{n,a,b,k:sha(k.join('|'))}}).filter(q=>q.b>q.a);
const tol=opt('tolko','').split(',').filter(Boolean),nado=plan.filter(q=>est('zanovo')||tol.includes(q.n)||!fs.existsSync(`${KU}/${q.n}.mp4`)||!fs.existsSync(`${KU}/${q.n}.key`)||fs.readFileSync(`${KU}/${q.n}.key`,'utf8')!==q.k).sort((x,y)=>(y.b-y.a)-(x.b-x.a));
console.log(`сцен ${plan.length}, считать ${nado.length}: ${nado.length>40?'…':nado.map(q=>q.n).join(' ')}`);
let sboy=0,got=0;const vsego=nado.reduce((s,q)=>s+q.b-q.a,0);let kadrov=0,sl=0;
const odna=q=>new Promise(r=>{const p=spawn(process.execPath,[__dirname+'/rend.js',dir,'seg',`${KU}/${q.n}.tmp.mp4`,q.a,q.b],{stdio:['ignore','pipe','pipe']});let o='';p.stdout.on('data',d=>o+=d);p.stderr.on('data',d=>o+=d);p.on('close',c=>{if(c===0&&/готово/.test(o)){fs.renameSync(`${KU}/${q.n}.tmp.mp4`,`${KU}/${q.n}.mp4`);fs.writeFileSync(`${KU}/${q.n}.key`,q.k)}else{sboy++;console.log('СБОЙ',q.n,o.trim().split('\n').slice(-4).join(' ').slice(0,400))}got++;kadrov+=q.b-q.a;if(kadrov/vsego*10>=sl+1){sl=Math.floor(kadrov/vsego*10);console.log(`${sl*10} % за ${Math.round((Date.now()-T0)/1000)} с`)}r()})});
(async()=>{const Q=[...nado];await Promise.all(Array.from({length:N},async()=>{while(Q.length)await odna(Q.shift())}));if(sboy)return process.exit(1);
 fs.writeFileSync(KU+'/spisok.txt',plan.map(q=>`file '${q.n}.mp4'`).join('\n'));execFileSync('ffmpeg',['-y','-v','error','-f','concat','-safe','0','-i',KU+'/spisok.txt','-c','copy',KU+'/vse.mp4']);
 const kv=execFileSync('ffprobe',['-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',KU+'/vse.mp4']).toString().trim(),nd=plan.reduce((s,q)=>s+q.b-q.a,0);console.log(`${+kv===nd?'склеено':'НЕ СХОДИТСЯ'}: кадров ${kv} из ${nd}, ${Math.round((Date.now()-T0)/1000)} с`)})();
