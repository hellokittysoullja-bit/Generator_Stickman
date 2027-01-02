'use strict';
// Кадры ролика. node zhivoy/rend.js ПАПКА команда …
//   list                    сцены и время
//   kadry out.png t1 t2 …   лист кадров (KOL — столбцов, SHIR — ширина листа)
//   full out.png t          один кадр целиком
//   per                     переходы
//   zvuki                   звуки переходов (zv: [звук, дБ], why) и сцен (zv у сцены, звуки сцен L05) — их читает zvuk.py
//   sceny out.jpg           каталог сцен: кадр каждой с именем, секундой и файлом (KOL, SHIR; DOLYA — на какой доле сцены, сам .7)
//   skorost [n k]           сколько мс рисуется кадр каждой сцены: самые медленные сверху (n k — кусок n из k подряд: так каждому процессу нужна только своя часть картинок)
//   proba [n k]             каждая сцена в шести местах и каждый переход в трёх: всё, что не пропускает strazh.js, списком; нашлось — код 1
//   rab                     рабочий: его запускает render.js и даёт задания сообщениями — осмотреть сцену и посчитать её кадры (zamer.js)
// kadry, full, sceny показывают и неправильный кадр, но пишут, что в нём не пропустит страж, и отдают код 1
// SLOI=папка — те же кадры с новыми слоями, которых в наборе ещё нет (посмотреть до упаковки). Видео с ними не пишется: сначала упаковать и принять
//   hesh t1 t2 …            отпечатки кадров: сравнить «до» и «после» правки точка в точку
// Папка ролика: sceny_*.js, каждый отдаёт PL: [[секунда, имя, function(c,T), [слои]], …]. Необязательно: NAD — надписи и предметы
// поверх сцен [[с, до, function(c,T), [слои]], …] (надпись внутри одной сцены едет вместе с ней на переходе); PER — переходы [[секунда склейки, вид, {…}], …] (perehody.js).
// Если в папке есть rolik.js, он сам отдаёт {PL, NAD, PER}: так собирают ролик из готовых сцен другого ролика. Пятое поле сцены —
// файл, где она написана, и файлы, от которых зависит: по ним render.js понимает, что пересчитать. {ot: [файлы]} — написана здесь, а зависит ещё и от них.
const fs=require('fs'),path=require('path'),{spawn}=require('child_process'),SL=require('./sloy.js'),TX=require('./tekst.js');
function rolik(dir){dir=path.resolve(dir);if(fs.existsSync(dir+'/sloi'))SL.gde(dir+'/sloi');if(process.env.SLOI)SL.gde(path.resolve(process.env.SLOI),true);
 const E=require('./mir.js'),{createCanvas,W,H,FPS,cx}=E,S={},PL=[],NAD=[],PER=[],est=fs.existsSync(dir+'/rolik.js'),mj=dir+'/mesta.json',F=est?['rolik.js']:fs.readdirSync(dir).filter(f=>/^sceny_\d+\.js$/.test(f)).sort((a,b)=>parseInt(a.slice(6))-parseInt(b.slice(6)));
 // сдвиги надписей — только от своего ролика: сцены, взятые из L05, читают и его папку
 const rj=dir+'/rolik.json',cfg=fs.existsSync(rj)?JSON.parse(fs.readFileSync(rj)):{},svoy=!E.SDV.d;if(svoy)Object.assign(E.SDV,{d:dir,M:fs.existsSync(mj)?require(mj):{},R:fs.existsSync(dir+'/razmery.json')?JSON.parse(fs.readFileSync(dir+'/razmery.json')):{},kray:cfg.kray||{},nadp:cfg.nadpisi||{}});
 for(const f of F){const M=require(dir+'/'+f);for(const [t,n,fn,sl,ot] of M.PL||[]){if(S[n])throw Error('две сцены с именем '+n);PL.push([t,n]);S[n]={fn,sl:sl||[],f:ot&&ot.ot?[f,...ot.ot]:[].concat(ot||f)}}for(const q of M.NAD||[]){q.f=f;NAD.push(q)}PER.push(...M.PER||[])}
 PL.sort((a,b)=>a[0]-b[0]);PER.sort((a,b)=>a[0]-b[0]);
 // слои из кода сцены и её помощников подключаются сами; сцена, которая зависит от всего файла, называет свои
 const POM={...E,...require('./priemy.js'),...require('./detali.js')},SV=fs.existsSync(dir+'/svoe.js')?require(dir+'/svoe.js'):{};
 for(const [,n] of PL){const q=S[n],f=path.resolve(dir,q.f[0]),z=TX.zapis(f,n);if(z.length<TX.chit(f).length){const N=TX.sloi_koda(TX.tekst(f,q.fn.toString()+z),POM,SL.est,SV).flatMap(SL.semya).filter(x=>!q.sl.includes(x));if(N.length)q.sl=[...new Set([...q.sl,...N])]}}
 // надпись принадлежит сцене, если не выходит за её время: q.v — номер сцены, q.kon — стоит до самого конца сцены
 for(const q of NAD){q.v=-1;for(let i=0;i<PL.length;i++){const a=PL[i][0],b=i+1<PL.length?PL[i+1][0]:1e9;if(q[0]>=a-.3&&q[0]<b&&q[1]<=b+.05&&(q[0]>=a-1e-6||q[1]>a+.3)){q.v=i;q.kon=q[1]>=b-.05;break}}}
 const nom=T=>{let i=0;while(i<PL.length-1&&T>=PL[i+1][0]-1e-6)i++;return i},PH=PER.length?require('./perehody.js'):null;
 // до какой секунды сцена видна целиком: дальше её уводит переход. По ней надпись успевает дописаться
 if(svoy)for(const p of PER){const j=nom(p[0]);if(j)E.SDV.kon[PL[j-1][1]]=Math.min(PH.okno(p)[0],p[0])}
 // переход, внутри которого момент T
 const per=T=>PER.find(p=>{const [a,b]=PH.okno(p);return T>=a-1e-6&&T<b-1e-6});
 const slo=T=>{const i=nom(T),L=[...S[PL[i][1]].sl],p=PH&&per(T);if(p){const j=nom(p[0]);L.push(...S[PL[j][1]].sl,...(j?S[PL[j-1][1]].sl:[]),...PH.SLOI[p[1]]||[],...NAD.filter(q=>q.v>=0&&(q.v==j||q.v==j-1)).flatMap(q=>q[3]||[]))}for(const q of NAD)if(T>=q[0]-1e-6&&T<q[1])L.push(...q[3]||[]);return[...new Set(L)]};
 const zagr=async T=>{const L=[...new Set(T.flatMap(slo))];SL.zabyt(L);for(const s of L)await SL.load(s)};
 const chist=c=>{c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.filter='none';c.shadowColor='transparent'};
 // snova: кадр рисуется второй раз — записи проверки от первого раза убрать
 const risuy=(F,i,T)=>{const c=cx(F),U=E.UCH,D=Object.keys(U).filter(k=>Array.isArray(U[k])).map(k=>[k,U[k].length]);E.SDV.im=PL[i][1];E.tochno(()=>{chist(c);c.save();c.fillStyle='#fff';c.fillRect(0,0,W,H);S[PL[i][1]].fn(c,T);c.restore();for(const q of NAD)if(q.v==i&&T>=q[0]-1e-6&&(T<q[1]||q.kon)){chist(c);c.save();q[2](c,T);c.restore()}},()=>D.forEach(([k,n])=>{U[k].length=n}));E.SDV.im=null;return F},K=createCanvas(W,H);
 function kadr(T,X=K){const p=PH&&per(T);if(p){const j=nom(p[0]);PH.kadr(X,p,T,(F,vtoraya)=>risuy(F,vtoraya?j:j-1,T))}else risuy(X,nom(T),T);
  for(const q of NAD)if(q.v<0&&T>=q[0]-1e-6&&T<q[1]){const c=cx(X);chist(c);c.save();q[2](c,T);c.restore()}return X}
 kadr.K=K;
 const dlina=+process.env.DO||cfg.dlina||PL[PL.length-1][0]+5;
 // первый кадр не раньше секунды t; сцена i — от какого кадра и до какого
 const nomer=t=>Math.ceil((t-1e-6)*FPS-1e-9),kadry=(i,ot=0,do_=dlina)=>[Math.max(nomer(PL[i][0]),nomer(ot)),nomer(Math.min(do_,i+1<PL.length?PL[i+1][0]:do_))];
 return{dir,PL,S,NAD,PER,E,per:T=>PH&&per(T),nom,slo,zagr,kadr,kadry,dlina,W,H,FPS}}
// ---------- рабочий: считает сцены одну за другой, слои и их уменьшенные копии остаются в памяти. Его зовёт render.js, задания — сообщениями:
//   {i, a, b, kuda, kod} — осмотреть сцену i и посчитать её кадры a…b в файл kuda (kod — настройки сжатия); без kuda — только осмотреть
// Отдаёт {zam: замечания стража — кусок не считался} или {o: отпечатки проверочных кадров, osm: что намерил осмотр, ms: [рисование, всё вместе]}
const otp=b=>require('crypto').createHash('sha1').update(b).digest('hex').slice(0,16),PAMYAT=2.2e9;
// что именно загружено: render.js сверяет со своим — сцену могли переписать, пока рабочий запускался
const fayly=dir=>otp(Object.keys(require.cache).filter(f=>!/node_modules|[\\/]zhivoy[\\/](rend|render|zamer|srez|strazh)\.js$/.test(f)).sort().map(f=>fs.readFileSync(f,'utf8')).join(''));
function rabochiy(V){const {W,H,FPS}=V,{Osmotr,VID}=require('./zamer.js');if(process.env.SLOI)throw Error('SLOI — только для листов: в ролик идут слои, упакованные в набор и принятые (library/nabor/osmotr.py)');
 const scena=async({i,a,b,kuda,kod})=>{const Z=new Osmotr(V),gotov=new Map(),O={},t0=Date.now();let ris=0;const zam=await Z.sest(i,a,b,(f,d)=>gotov.set(f,d));ris=Date.now()-t0;if(zam.length)return{zam};
  const kadr=f=>{const t=Date.now(),d=gotov.get(f)||Z.kadr(f);gotov.delete(f);if(VID(f)||f==b-1)O[f]=otp(d);ris+=Date.now()-t;return d};
  // только осмотр: частые кадры — лишь пока рядом есть надпись
  // между кадрами — выдох: точки прошлых кадров освобождаются, только когда работа отпустит поток (сцена с надписью на 155 кадров съедала 6 ГБ)
  if(!kuda){let est=0,zhd=[];const ras=async L=>{for(const f of L){kadr(f);await new Promise(setImmediate);if(global.gc&&process.memoryUsage().rss>PAMYAT)global.gc()}};
   for(let f=a;f<b;f++){const v=VID(f);if(v=='ch'&&f<b-1)zhd.push(f);else if(v||f==b-1){await ras([f]);const e=Z.est;if(e||est)await ras(zhd);zhd=[];est=e}}if(est)await ras(zhd);return{o:O,osm:Z.itog(),ms:[ris,Date.now()-t0]}}
  const ff=spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',W+'x'+H,'-r',FPS,'-i','-','-c:v','libx264',...kod,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-threads','1',kuda],{stdio:['pipe','ignore','pipe']});
  let er='',kon=null;ff.stderr.on('data',d=>er+=d);ff.stdin.on('error',()=>{});const konec=new Promise(r=>ff.on('close',c=>r(kon=c)));
  try{for(let f=a;f<b&&kon===null;f++)if(!ff.stdin.write(kadr(f)))await Promise.race([konec,new Promise(r=>ff.stdin.once('drain',r))]);ff.stdin.end();await konec}catch(e){ff.kill();throw e}
  if(kon)throw Error('сжатие: '+er.slice(-300));return{o:O,osm:Z.itog(),ms:[ris,Date.now()-t0]}};
 process.on('message',async q=>{let r;try{r=await scena(q)}catch(e){r={sboy:e.stack.split('\n').slice(0,3).join(' ')}}if(global.gc)global.gc();r.polon=process.memoryUsage().rss>PAMYAT;process.send(r,()=>{if(r.polon)process.exit(0)})});
 process.on('disconnect',()=>process.exit(0));process.send({fayly:fayly(V.dir)})}
module.exports={rolik,fayly};
if(require.main===module)(async()=>{const [,,dir,cmd,out,...a]=process.argv,V=rolik(dir),{PL,zagr,kadr,W,H,FPS,slo}=V,{createCanvas,cx}=V.E,SJ=require('./strazh.js');
 // на листах неправильный кадр тоже показываю — видно, что чинить; в ролик он не пойдёт: seg останавливается на первой ошибке
 if(['kadry','full','sceny'].includes(cmd)){SJ.SBOR=[];process.on('exit',()=>{const L=[...new Set(SJ.SBOR)];if(L.length){console.log('✗ страж не пропустит:\n  '+L.join('\n  '));process.exitCode=1}})}
 if(cmd=='list')return console.log(PL.map(p=>p.join(' ')).join('\n'));
 if(cmd=='per')return console.log(JSON.stringify(V.PER));
 if(cmd=='zvuki')return console.log(JSON.stringify({per:V.PER,sceny:PL.flatMap(([,im])=>(V.S[im].fn.zv||[]).map(q=>[...q,im]))}));
 if(cmd=='kadry'){await zagr(a.map(Number));const n=a.length,k=Math.min(n,+(process.env.KOL||Math.ceil(Math.sqrt(n)))),w=Math.floor((+process.env.SHIR||1920)/k),h=Math.round(w*9/16),cn=createCanvas(w*k,Math.ceil(n/k)*h),c=cx(cn),t0=Date.now();a.forEach((t,i)=>{const f=kadr(+t);c.imageSmoothingQuality='high';c.drawImage(f,(i%k)*w,(i/k|0)*h,w-3,h-3);if(process.env.BEZ)return;c.font='22px Ruka800';c.lineWidth=5;c.strokeStyle='#fff';c.fillStyle='#c00';c.strokeText(t,(i%k)*w+8,(i/k|0)*h+h-12);c.fillText(t,(i%k)*w+8,(i/k|0)*h+h-12)});fs.writeFileSync(out,/jpg$/.test(out)?cn.toBuffer('image/jpeg',88):cn.toBuffer('image/png'));console.log(n,'кадров,',Math.round((Date.now()-t0)/n),'мс на кадр')}
 else if(cmd=='sceny'){const n=PL.length,k=+(process.env.KOL||8),w=Math.floor((+process.env.SHIR||2400)/k),h=Math.round(w*9/16),q=30,cn=createCanvas(w*k,Math.ceil(n/k)*(h+q)),c=cx(cn);c.fillStyle='#fff';c.fillRect(0,0,cn.width,cn.height);for(let i=0;i<n;i++){const [t0,im]=PL[i],t1=i+1<n?PL[i+1][0]:+(process.env.DO||t0+3),t=t0+(t1-t0)*(+process.env.DOLYA||.7),X=(i%k)*w,Y=(i/k|0)*(h+q);await zagr([t]);c.imageSmoothingQuality='high';c.drawImage(kadr(t),X+2,Y,w-4,h);c.strokeStyle='#1d1716';c.lineWidth=2;c.strokeRect(X+2,Y,w-4,h);c.font='17px Ruka800';c.fillStyle='#1d1716';c.fillText(`${im}  ${t0.toFixed(1)}  ${path.basename(V.S[im].f[0],'.js')}`,X+6,Y+h+20)}fs.writeFileSync(out,cn.toBuffer('image/jpeg',88));console.log(n,'сцен на листе',out)}
 else if(cmd=='skorost'){const n=+(out||0),k=+(a[0]||1),R=[];for(let i=Math.floor(PL.length*n/k);i<Math.floor(PL.length*(n+1)/k);i++){const t0=PL[i][0],t1=i+1<PL.length?PL[i+1][0]:t0+3,t=[.35,.5,.65].map(q=>t0+(t1-t0)*q);await zagr(t);kadr(t[0]);const s=process.hrtime.bigint();for(const q of t)kadr(q).data();R.push([Number(process.hrtime.bigint()-s)/3e6,PL[i][1],t1-t0])}R.sort((x,y)=>y[0]-x[0]).forEach(q=>console.log(q[0].toFixed(0),q[1],q[2].toFixed(1)))}
 else if(cmd=='proba'){const n=+(out||0),k=+(a[0]||1),{Osmotr}=require('./zamer.js'),moy=i=>i>=Math.floor(PL.length*n/k)&&i<Math.floor(PL.length*(n+1)/k),L=[];
  for(let i=0;i<PL.length;i++)if(moy(i)){const [f0,f1]=V.kadry(i),Z=new Osmotr(V);L.push(...await Z.sest(i,f0,f1));for(const p of V.PER)if(V.nom(p[0])==i){const [x,y]=require('./perehody.js').okno(p);SJ.SBOR=[];for(const q of [.25,.5,.75]){const t=x+(y-x)*q;await zagr([t]);kadr(t)}for(const s of new Set(SJ.SBOR))L.push(`переход ${p[1]} ${p[0]}: ${s}`);SJ.SBOR=null}}
  L.forEach(q=>console.log(q));if(L.length)process.exit(1)}
 else if(cmd=='hesh'){for(const t of [out,...a]){await zagr([+t]);console.log(t,otp(Buffer.from(kadr(+t).data())))}}
 else if(cmd=='full'){await zagr([+a[0]]);const f=kadr(+a[0]);fs.writeFileSync(out,/jpg$/.test(out)?f.toBuffer('image/jpeg',92):f.toBuffer('image/png'))}
 else if(cmd=='rab')rabochiy(V)})();
