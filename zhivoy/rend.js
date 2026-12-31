'use strict';
// Кадры ролика. node zhivoy/rend.js ПАПКА команда …
//   list                    сцены и время
//   kadry out.png t1 t2 …   лист кадров (KOL — столбцов, SHIR — ширина листа)
//   full out.png t          один кадр целиком
//   seg out.mp4 f0 f1       кусок видео по номерам кадров
//   per                     переходы и их звуки (zv: [звук, дБ], why) — их читает zvuk.py
//   hesh t1 t2 …            отпечатки кадров: сравнить «до» и «после» правки точка в точку
// Папка ролика: sceny_*.js, каждый отдаёт PL: [[секунда, имя, function(c,T), [слои]], …]. Необязательно: NAD — надписи и предметы
// поверх сцен [[с, до, function(c,T), [слои]], …] (надпись внутри одной сцены едет вместе с ней на переходе); PER — переходы [[секунда склейки, вид, {…}], …] (perehody.js).
// Если в папке есть rolik.js, он сам отдаёт {PL, NAD, PER}: так собирают ролик из готовых сцен другого ролика. Пятое поле сцены —
// файл, где она написана, и файлы, от которых зависит: по ним render.js понимает, что пересчитать.
const fs=require('fs'),path=require('path'),{spawn}=require('child_process'),SL=require('./sloy.js');
function rolik(dir){dir=path.resolve(dir);if(fs.existsSync(dir+'/sloi'))SL.gde(dir+'/sloi');
 const E=require('./mir.js'),{createCanvas,W,H,FPS,cx}=E,S={},PL=[],NAD=[],PER=[],est=fs.existsSync(dir+'/rolik.js'),F=est?['rolik.js']:fs.readdirSync(dir).filter(f=>/^sceny_\d+\.js$/.test(f)).sort((a,b)=>parseInt(a.slice(6))-parseInt(b.slice(6)));
 for(const f of F){const M=require(dir+'/'+f);for(const [t,n,fn,sl,ot] of M.PL||[]){if(S[n])throw Error('две сцены с именем '+n);PL.push([t,n]);S[n]={fn,sl:sl||[],f:[].concat(ot||f)}}NAD.push(...M.NAD||[]);PER.push(...M.PER||[])}
 PL.sort((a,b)=>a[0]-b[0]);PER.sort((a,b)=>a[0]-b[0]);
 // надпись принадлежит сцене, если не выходит за её время: q.v — номер сцены, q.kon — стоит до самого конца сцены
 for(const q of NAD){q.v=-1;for(let i=0;i<PL.length;i++){const a=PL[i][0],b=i+1<PL.length?PL[i+1][0]:1e9;if(q[0]>=a-.3&&q[0]<b&&q[1]<=b+.05&&(q[0]>=a-1e-6||q[1]>a+.3)){q.v=i;q.kon=q[1]>=b-.05;break}}}
 const nom=T=>{let i=0;while(i<PL.length-1&&T>=PL[i+1][0]-1e-6)i++;return i},PH=PER.length?require('./perehody.js'):null;
 // переход, внутри которого момент T
 const per=T=>PER.find(p=>{const [a,b]=PH.okno(p);return T>=a-1e-6&&T<b-1e-6});
 const slo=T=>{const i=nom(T),L=[...S[PL[i][1]].sl],p=PH&&per(T);if(p){const j=nom(p[0]);L.push(...S[PL[j][1]].sl,...(j?S[PL[j-1][1]].sl:[]),...PH.SLOI[p[1]]||[],...NAD.filter(q=>q.v>=0&&(q.v==j||q.v==j-1)).flatMap(q=>q[3]||[]))}for(const q of NAD)if(T>=q[0]-1e-6&&T<q[1])L.push(...q[3]||[]);return[...new Set(L)]};
 const zagr=async T=>{for(const s of new Set(T.flatMap(slo)))await SL.load(s)};
 const chist=c=>{c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.filter='none';c.shadowColor='transparent'};
 const risuy=(F,i,T)=>{const c=cx(F);chist(c);c.save();c.fillStyle='#fff';c.fillRect(0,0,W,H);S[PL[i][1]].fn(c,T);c.restore();for(const q of NAD)if(q.v==i&&T>=q[0]-1e-6&&(T<q[1]||q.kon)){chist(c);c.save();q[2](c,T);c.restore()}return F},K=createCanvas(W,H);
 function kadr(T){const p=PH&&per(T);if(p){const j=nom(p[0]);PH.kadr(K,p,T,(F,vtoraya)=>risuy(F,vtoraya?j:j-1,T))}else risuy(K,nom(T),T);
  for(const q of NAD)if(q.v<0&&T>=q[0]-1e-6&&T<q[1]){const c=cx(K);chist(c);c.save();q[2](c,T);c.restore()}return K}
 return{dir,PL,S,NAD,PER,E,nom,slo,zagr,kadr,W,H,FPS}}
module.exports={rolik};
if(require.main===module)(async()=>{const [,,dir,cmd,out,...a]=process.argv,V=rolik(dir),{PL,zagr,kadr,W,H,FPS,slo}=V,{createCanvas,cx}=V.E;
 if(cmd=='list')return console.log(PL.map(p=>p.join(' ')).join('\n'));
 if(cmd=='per')return console.log(JSON.stringify(V.PER));
 if(cmd=='kadry'){await zagr(a.map(Number));const n=a.length,k=Math.min(n,+(process.env.KOL||Math.ceil(Math.sqrt(n)))),w=Math.floor((+process.env.SHIR||1920)/k),h=Math.round(w*9/16),cn=createCanvas(w*k,Math.ceil(n/k)*h),c=cx(cn),t0=Date.now();a.forEach((t,i)=>{const f=kadr(+t);c.imageSmoothingQuality='high';c.drawImage(f,(i%k)*w,(i/k|0)*h,w-3,h-3);if(process.env.BEZ)return;c.font='22px Ruka800';c.lineWidth=5;c.strokeStyle='#fff';c.fillStyle='#c00';c.strokeText(t,(i%k)*w+8,(i/k|0)*h+h-12);c.fillText(t,(i%k)*w+8,(i/k|0)*h+h-12)});fs.writeFileSync(out,/jpg$/.test(out)?cn.toBuffer('image/jpeg',88):cn.toBuffer('image/png'));console.log(n,'кадров,',Math.round((Date.now()-t0)/n),'мс на кадр')}
 else if(cmd=='hesh'){await zagr([out,...a].map(Number));for(const t of [out,...a])console.log(t,require('crypto').createHash('sha1').update(Buffer.from(kadr(+t).data())).digest('hex').slice(0,16))}
 else if(cmd=='full'){await zagr([+a[0]]);const f=kadr(+a[0]);fs.writeFileSync(out,/jpg$/.test(out)?f.toBuffer('image/jpeg',92):f.toBuffer('image/png'))}
 else if(cmd=='seg'){const f0=+a[0],f1=+a[1],ff=spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',W+'x'+H,'-r',FPS,'-i','-','-c:v','libx264','-preset',process.env.PRESET||'medium','-crf',process.env.CRF||'16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-threads','1',out],{stdio:['pipe','inherit','inherit']});let zn='';for(let f=f0;f<f1;f++){const L=slo(f/FPS),q=L.length+L[0]+L[L.length-1];if(q!==zn){zn=q;for(const s of L)await SL.load(s)}const b=Buffer.from(kadr(f/FPS).data());if(!ff.stdin.write(b))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log('готово',f0,f1)}})();
