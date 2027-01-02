'use strict';
// Весь ролик: node zhivoy/render.js ПАПКА [--do СЕК] [--ot СЕК] [--tolko s1,s2] [--zanovo] [--potoki 4] [--osmotr] [--sledi] [--bez-skleyki] [--plan] [--mb 95] [--crf N]
// Считает только то, что изменилось, и тут же осматривает: страж, надписи, края, лучи (zamer.js) — по тем же кадрам, которые идут в ролик.
// У каждой сцены отпечаток: её запись в файле (слова, секунды, предметы), код, все помощники, надписи и переходы поверх, слои. Изменился
// движок — сцены сверяются по проверочным кадрам и пересчитываются, только если картинка другая.
// --osmotr — только осмотр, без видео; --sledi — сцены ещё пишутся (sobrat.py --sledi): черновики ch() и сцены, которые переходят в черновик,
// ждут, последняя сцена без конца ждёт следующей, изменился файл — начатое досчитать и выйти с кодом 3; --bez-chernovikov — остались
// черновики — не считать, а назвать их; --plan — показать, что будет считаться, и выйти. Куски лежат в ПАПКА/kuski сразу в качестве сдачи:
// качество подобрано так, чтобы весь ролик влез в --mb мегабайт (GitHub не берёт файл больше 100), второго сжатия нет. Поэтому перезапуск
// машины ничего не теряет. В конце — kuski/vse.mp4 без звука; весь ролик со звуком и проверкой — sobrat.py.
const fs=require('fs'),path=require('path'),{fork,execFileSync}=require('child_process'),{createHash}=require('crypto'),{rolik,fayly}=require('./rend.js'),SL=require('./sloy.js'),{chit,tekst,zapis,kuski}=require('./tekst.js');
const A=process.argv.slice(2),opt=(n,d)=>{const i=A.indexOf('--'+n);return i<0?d:A[i+1]},est=n=>A.includes('--'+n),dir=path.resolve(A[0]),V=rolik(dir),{PL,S,NAD,PER,FPS}=V;
const KU=dir+'/kuski',sha=s=>createHash('sha1').update(s).digest('hex').slice(0,16);fs.mkdirSync(KU,{recursive:true});
const cfg=fs.existsSync(dir+'/rolik.json')?JSON.parse(chit(dir+'/rolik.json')):{},DO=+opt('do',V.dlina),OT=+opt('ot',0),N=+opt('potoki',require('os').cpus().length),T0=Date.now(),sek=()=>Math.round((Date.now()-T0)/1000)+' с';
// ---------- сжатие: один раз и сразу для сдачи. 219 КБ на секунду ролика — столько весят живые сцены при crf 26 (L05); звук — ещё 32.
// Чёткость при crf 26 — как у копии L05, которую принял владелец: 41 дБ. Короткому ролику качество выше, но не бесконечно
const kach=(d,mb)=>Math.max(20,Math.ceil((26+6*Math.log2(219/Math.max(20,mb*1000/d-32)))*2)/2),CRF=process.env.CRF||opt('crf',String(kach(cfg.dlina||DO,+opt('mb',cfg.mb||95)))),KOD=['-preset',process.env.PRESET||'veryfast','-crf',CRF,'-x264-params','trellis=1:rc-lookahead=20'],KV=KOD.join(' ');
// слой — по отпечатку его байтов, а не по размеру файла: правка, не изменившая размер, раньше оставляла в ролике старый рисунок
const OTP={},razm=n=>{const b=SL.osn(n);return n+(OTP[b]??=SL.otpechatok(b))},put_=f=>path.resolve(dir,f);
// отпечаток движка: только те файлы, которые ролик загрузил; из rend.js — только рисование кадра, без команд. OV — отпечаток осмотра
const chast=(f,s)=>/rend\.js$/.test(f)?s.slice(s.indexOf('function rolik'),s.indexOf('// ---------- рабочий')):s,OSM=/[\\/](zamer|srez|strazh)\.js$/;
const DV=(PER.length&&require('./perehody.js'),sha(Object.keys(require.cache).filter(f=>f.startsWith(__dirname+path.sep)&&!/node_modules|render\.js$/.test(f)&&!OSM.test(f)).sort().map(f=>chast(f,chit(f))).join('')+['pozy','zrachki','lapy'].map(n=>chit(__dirname+'/../library/nabor/'+n+'.json')).join(''))),OV=sha(['zamer','srez','strazh'].map(n=>chit(`${__dirname}/${n}.js`)).join(''));
// сдвинутые надписи (mesta.json) и задуманное (kray, nadpisi в rolik.json): у этой сцены и у тех, которые она берёт внутрь себя
const {SDV}=V.E,sdv=(n,t)=>[...Object.keys(SDV.R).filter(k=>Object.keys(SDV.R[k]).length>1&&(k===n||RegExp(`\\b${k}\\b`).test(t))).map(k=>k+JSON.stringify({...SDV.R[k],otp:0})),...Object.keys(SDV.M).filter(k=>k===n||RegExp(`\\b${k}\\b`).test(t)).map(k=>k+JSON.stringify(SDV.M[k])),SDV.kray[n]?'kray':'',...Object.keys(SDV.nadp).filter(k=>t.includes(k))].join('');
const kod=n=>S[n]._k||(S[n]._k=sha(tekst(put_(S[n].f[0]),S[n].fn.toString()+zapis(put_(S[n].f[0]),n))+S[n].f.slice(1).map(f=>chit(put_(f))).join('')+S[n].sl.map(razm).join()+sdv(n,zapis(put_(S[n].f[0]),n))));
// надпись поверх сцен: её код и помощники; если функция собрана с параметрами — ещё и строки NAD, где они записаны
const nk=q=>{const t=q[2].toString()+(q[4]||''),f=put_(q.f),B=kuski(f).B.filter(b=>/\bNAD\b/.test(b));return[q[0],q[1],sha(tekst(f,t+(B.some(b=>b.includes(q[2].toString()))?'':B.join('')))+(q[3]||[]).map(razm).join())]},nsc=i=>NAD.filter(q=>q.v===i).flatMap(nk);
const SLEDI=est('sledi'),PH=PER.length?require('./perehody.js'):null,plan=PL.map(([,n],i)=>{const [a,b]=V.kadry(i,OT,DO),ta=a/FPS,tb=b/FPS;if(b<=a)return null;const k=[a,b,KV,kod(n)];let zhd=S[n].fn.cher;
 for(const p of PER){const [x,y]=PH.okno(p);if(x<tb&&y>ta){const j=V.nom(p[0]);zhd=zhd||S[PL[j][1]].fn.cher||j&&S[PL[j-1][1]].fn.cher;k.push(JSON.stringify([p[0],p[1],{...p[2],zv:0,why:0}]),kod(PL[j][1]),j?kod(PL[j-1][1]):'',...nsc(j),...nsc(j-1))}}
 for(const q of NAD)if(q[0]<tb&&q[1]>ta)k.push(...nk(q));
 return{i,n,a,b,k:sha(k.join('|')),cher:S[n].fn.cher?1:0,zhd:zhd?1:0}}).filter(q=>q&&!(SLEDI&&(q.zhd||q.b-q.a>20*FPS&&q.i==PL.length-1)));
const CHER=plan.filter(q=>q.cher).map(q=>q.n);if(est('bez-chernovikov')&&CHER.length){console.log(`✗ черновики ещё не разобраны, ${CHER.length}: ${CHER.slice(0,20).join(' ')}${CHER.length>20?' …':''}. Реши, что в них происходит, и убери ch()`);process.exit(1)}
// ---------- рабочие: N процессов, слои остаются у них в памяти. Раздулся — уходит сам, упал — берём нового
const FV=fayly();function rabochiy(){return new Promise((ok,no)=>{const p=fork(__dirname+'/rend.js',[dir,'rab'],{execArgv:['--expose-gc'],env:{...process.env,UCHET:'1'},stdio:['ignore','pipe','pipe','ipc']});p.er='';for(const q of [p.stdout,p.stderr])q.on('data',d=>p.er=(p.er+d).slice(-900));
 const k=()=>no(Error('рабочий не запустился: '+p.er));p.once('exit',k);p.once('message',m=>{p.off('exit',k);if(m.fayly!==FV){p.kill();return no(Error('файлы ролика изменились, пока шла сборка: запусти ещё раз'))}ok(p)})})}
const FAY=Object.keys(require.cache).filter(f=>!/node_modules/.test(f)).concat(dir),mt=()=>FAY.map(f=>{try{return fs.statSync(f).mtimeMs}catch(_){return 0}}).join(),MT=mt();let smena=false;
async function razdat(L,zadanie,gotovo){const Q=[...L];await Promise.all(Array.from({length:Math.min(N,L.length)},async()=>{let p=null;while(Q.length){if(SLEDI&&(smena=smena||mt()!==MT))break;const q=Q.shift();p=p||await rabochiy();
  const r=await new Promise(ok=>{const m=r=>{p.off('exit',x);ok(r)},x=(c,s)=>{p.off('message',m);ok({upal:s||c})};p.once('message',m);p.once('exit',x);p.send(zadanie(q))});
  if(r.upal!==undefined){const er=p.er;p=null;if(!q.eshche){q.eshche=1;console.log('не хватило памяти, ещё раз:',q.n);Q.unshift(q);continue}r.sboy='рабочий упал: '+er}if(r.polon)p=null;await gotovo(q,r)}if(p)p.disconnect()}))}
const kl=n=>{try{return JSON.parse(fs.readFileSync(`${KU}/${n}.key`,'utf8'))}catch(_){return{}}},zap=(q,r,video)=>{fs.writeFileSync(`${KU}/${q.n}.osm.json`,JSON.stringify(r.osm));fs.writeFileSync(`${KU}/${q.n}.key`,JSON.stringify({k:q.k,d:DV,v:OV,o:r.o,video,ms:r.ms}))};
const tol=opt('tolko','').split(',').filter(Boolean),OSMOTR=est('osmotr');let sboy=0,zamech=0,kadrov=0,sl=0;
const ploho=(q,r)=>{if(r.sboy){sboy++;console.log('СБОЙ',q.n,r.sboy)}else{zamech++;for(const s of r.zam)console.log('✗',s)}};
(async()=>{for(const q of plan)Object.assign(q,{z:kl(q.n),f:`${KU}/${q.n}.mp4`});const svezh=q=>q.z.k===q.k&&!est('zanovo')&&!tol.includes(q.n),video=q=>q.z.video&&fs.existsSync(q.f);
 // считать — новое и изменённое; сверить — то же самое, но другой движок или осмотр
 let nado=plan.filter(q=>!svezh(q)||!OSMOTR&&!video(q));const sver=plan.filter(q=>!nado.includes(q)&&(q.z.d!==DV||q.z.v!==OV));
 if(est('plan'))return est('json')?console.log(JSON.stringify({DV,plan:plan.map(({n,a,b,k})=>({n,a,b,k}))})):console.log(`сцен ${plan.length}, считать ${nado.length}: ${nado.map(q=>q.n).join(' ')}; сверить ${sver.length}`);
 fs.writeFileSync(KU+'/plan.json',JSON.stringify(plan.map(({n,a,b,k})=>({n,a,b,k}))));
 if(sver.length){const R=[];await razdat(sver,({i,a,b})=>({i,a,b}),(q,r)=>{if(!r.osm)return ploho(q,r);const ta=Object.keys(r.o).every(f=>q.z.o[f]===r.o[f]);zap(q,r,ta&&video(q));if(!ta)R.push(q)});console.log(`движок или осмотр изменился: сверил ${sver.length} сцен за ${sek()}, картинка другая у ${R.length}`);if(!OSMOTR)nado.push(...R)}
 nado.sort((x,y)=>(y.b-y.a)-(x.b-x.a));const vsego=nado.reduce((s,q)=>s+q.b-q.a,0);console.log(`сцен ${plan.length}, ${OSMOTR?'осмотреть':'считать'} ${nado.length}${nado.length>40?'':': '+nado.map(q=>q.n).join(' ')}${OSMOTR||!nado.length?'':', crf '+CRF}`);
 await razdat(nado,({i,a,b,n})=>({i,a,b,kod:KOD,kuda:OSMOTR?undefined:`${KU}/${n}.tmp.mp4`}),(q,r)=>{kadrov+=q.b-q.a;if(!r.osm)ploho(q,r);else{if(!OSMOTR)fs.renameSync(`${KU}/${q.n}.tmp.mp4`,q.f);zap(q,r,!OSMOTR)}if(kadrov/vsego*10>=sl+1){sl=Math.floor(kadrov/vsego*10);console.log(`${sl*10} % за ${sek()}`)}});
 if(smena)return process.exit(3);if(sboy||zamech)return process.exit(1);if(OSMOTR)return console.log('осмотр готов, '+sek());
 fs.writeFileSync(KU+'/spisok.txt',plan.map(q=>`file '${q.n}.mp4'`).join('\n'));if(est('bez-skleyki'))return console.log('сцены готовы, '+sek());
 execFileSync('ffmpeg',['-y','-v','error','-f','concat','-safe','0','-i',KU+'/spisok.txt','-c','copy',KU+'/vse.mp4']);
 const kv=execFileSync('ffprobe',['-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',KU+'/vse.mp4']).toString().trim(),nd=plan.reduce((s,q)=>s+q.b-q.a,0);console.log(`${+kv===nd?'склеено':'НЕ СХОДИТСЯ'}: кадров ${kv} из ${nd}, ${sek()}`)})().catch(e=>{console.log('✗ '+e.message);process.exit(1)});
