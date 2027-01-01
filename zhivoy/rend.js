'use strict';
// Кадры ролика. node zhivoy/rend.js ПАПКА команда …
//   list                    сцены и время
//   kadry out.png t1 t2 …   лист кадров (KOL — столбцов, SHIR — ширина листа)
//   full out.png t          один кадр целиком
//   seg out.mp4 f0 f1       кусок видео по номерам кадров
//   per                     переходы и их звуки (zv: [звук, дБ], why) — их читает zvuk.py
//   sceny out.jpg           каталог сцен: кадр каждой с именем, секундой и файлом (KOL, SHIR; DOLYA — на какой доле сцены, сам .7)
//   nadpisi [n k]           раз в полсекунды: слова на экране, запас до края, доля рисунка под ними (и раз в четверть — лучи и дым поверх морды и надписи); коты — что у них за краем кадра; srezy — ровно обрезанные края слоёв внутри кадра; при UCHET=1 — ещё и приёмы (читает proverka.py)
//   skorost [n k]           сколько мс рисуется кадр каждой сцены: самые медленные сверху (n k — кусок n из k подряд: так каждому процессу нужна только своя часть картинок)
//   proba [n k]             каждая сцена в шести местах и каждый переход в трёх: всё, что не пропускает strazh.js, списком; нашлось — код 1.
//                           Это быстрый осмотр до рендера; сам рендер (seg) остановится на первом же таком кадре, где бы он ни был
// kadry, full, sceny показывают и неправильный кадр, но пишут, что в нём не пропустит страж, и отдают код 1
// SLOI=папка — те же кадры с новыми слоями, которых в наборе ещё нет (посмотреть до упаковки). Видео с ними не пишется: сначала упаковать и принять
//   hesh t1 t2 …            отпечатки кадров: сравнить «до» и «после» правки точка в точку (heshk — то же по номерам кадров)
// Папка ролика: sceny_*.js, каждый отдаёт PL: [[секунда, имя, function(c,T), [слои]], …]. Необязательно: NAD — надписи и предметы
// поверх сцен [[с, до, function(c,T), [слои]], …] (надпись внутри одной сцены едет вместе с ней на переходе); PER — переходы [[секунда склейки, вид, {…}], …] (perehody.js).
// Если в папке есть rolik.js, он сам отдаёт {PL, NAD, PER}: так собирают ролик из готовых сцен другого ролика. Пятое поле сцены —
// файл, где она написана, и файлы, от которых зависит: по ним render.js понимает, что пересчитать.
const fs=require('fs'),path=require('path'),{spawn}=require('child_process'),SL=require('./sloy.js'),{srezy}=require('./srez.js');
// рука человека: светлая, луч или штрих поверх неё виден сразу (у лапы кота — нет)
const RUKA=/^(r_(tel|pust|bol|pes|rukav)|p57_ruka|shl_ruka)$/,MK={};
// лежит ли точка кадра на непрозрачном месте слоя; строка слоя — из UCH.SR: имя и шесть чисел его положения
function naSloe(E,[n,a,b,c,e,f,g],x,y){const im=E.IMG[n];if(!im)return false;if(!MK[n]){const k=.125,w=Math.ceil(im.width*k),h=Math.ceil(im.height*k),q=E.createCanvas(w,h),p=E.cx(q);p.drawImage(im,0,0,w,h);MK[n]={w,h,k,d:p.getImageData(0,0,w,h).data}}
 const m=MK[n],D=a*e-b*c,X=x-f,Y=y-g,u=Math.floor((e*X-c*Y)/D*m.k),v=Math.floor((a*Y-b*X)/D*m.k);return u>=0&&v>=0&&u<m.w&&v<m.h&&m.d[(v*m.w+u)*4+3]>160}
// сколько точек от обводки большой надписи до ближайшей туши рисунка (до 40): надпись, прижатая к предмету, выглядит ошибкой
// буквы от руки: сколько точек от самой буквы, с её хвостиком, до чужой туши. «ц» у «в конце» стояла на кончике шерсти (01.01)
function kasanie(d,B,W=1920,H=1080,R=12){let m=R;for(const [A,P,Q] of B){if(Math.hypot(P[0]-A[0],P[1]-A[1])<2||Math.hypot(Q[0]-A[0],Q[1]-A[1])<2)continue;const U=[A,P,[P[0]+Q[0]-A[0],P[1]+Q[1]-A[1]],Q],X=U.map(q=>q[0]),Y=U.map(q=>q[1]);
 // буква лежит в наклоне листа: рамка у неё косая, поэтому расстояние — до самой рамки, а не до прямоугольника вокруг
 const do_=(x,y)=>{let r=1e9,zn=0;U.forEach((a,i)=>{const b=U[(i+1)%4],ux=b[0]-a[0],uy=b[1]-a[1],t=Math.max(0,Math.min(1,((x-a[0])*ux+(y-a[1])*uy)/(ux*ux+uy*uy)));r=Math.min(r,Math.hypot(x-a[0]-t*ux,y-a[1]-t*uy));zn+=Math.sign(ux*(y-a[1])-uy*(x-a[0]))});return Math.abs(zn)==4?0:r};
 for(let y=Math.max(0,Math.floor(Math.min(...Y)-R));y<Math.min(H-1,Math.max(...Y)+R);y++)for(let x=Math.max(0,Math.floor(Math.min(...X)-R));x<Math.min(W-1,Math.max(...X)+R);x++){const i=(y*W+x)*4;if(d[i]*.3+d[i+1]*.59+d[i+2]*.11<92)m=Math.min(m,do_(x,y))}}return Math.round(m*10)/10}
function blizko(d,q,W=1920,H=1080,R=40){let m=R;const L=(x,y)=>{const i=(y*W+x)*4;return d[i]*.3+d[i+1]*.59+d[i+2]*.11};for(let y=Math.max(0,Math.floor(q.y0-R));y<Math.min(H-2,q.y1+R);y+=2)for(let x=Math.max(0,Math.floor(q.x0-R));x<Math.min(W-2,q.x1+R);x+=2){const a=Math.max(q.x0-x,0,x-q.x1),b=Math.max(q.y0-y,0,y-q.y1);if(!a&&!b)continue;const r=Math.hypot(a,b);if(r<m&&L(x,y)<92&&L(x+2,y)<120&&L(x,y+2)<120)m=r}return Math.round(Math.max(0,m-(m<R?.07*q.z:0)))}
function rolik(dir){dir=path.resolve(dir);if(fs.existsSync(dir+'/sloi'))SL.gde(dir+'/sloi');if(process.env.SLOI)SL.gde(path.resolve(process.env.SLOI),true);
 const E=require('./mir.js'),{createCanvas,W,H,FPS,cx}=E,S={},PL=[],NAD=[],PER=[],est=fs.existsSync(dir+'/rolik.js'),F=est?['rolik.js']:fs.readdirSync(dir).filter(f=>/^sceny_\d+\.js$/.test(f)).sort((a,b)=>parseInt(a.slice(6))-parseInt(b.slice(6)));
 for(const f of F){const M=require(dir+'/'+f);for(const [t,n,fn,sl,ot] of M.PL||[]){if(S[n])throw Error('две сцены с именем '+n);PL.push([t,n]);S[n]={fn,sl:sl||[],f:[].concat(ot||f)}}NAD.push(...M.NAD||[]);PER.push(...M.PER||[])}
 PL.sort((a,b)=>a[0]-b[0]);PER.sort((a,b)=>a[0]-b[0]);
 // надпись принадлежит сцене, если не выходит за её время: q.v — номер сцены, q.kon — стоит до самого конца сцены
 for(const q of NAD){q.v=-1;for(let i=0;i<PL.length;i++){const a=PL[i][0],b=i+1<PL.length?PL[i+1][0]:1e9;if(q[0]>=a-.3&&q[0]<b&&q[1]<=b+.05&&(q[0]>=a-1e-6||q[1]>a+.3)){q.v=i;q.kon=q[1]>=b-.05;break}}}
 const nom=T=>{let i=0;while(i<PL.length-1&&T>=PL[i+1][0]-1e-6)i++;return i},PH=PER.length?require('./perehody.js'):null;
 // переход, внутри которого момент T
 const per=T=>PER.find(p=>{const [a,b]=PH.okno(p);return T>=a-1e-6&&T<b-1e-6});
 const slo=T=>{const i=nom(T),L=[...S[PL[i][1]].sl],p=PH&&per(T);if(p){const j=nom(p[0]);L.push(...S[PL[j][1]].sl,...(j?S[PL[j-1][1]].sl:[]),...PH.SLOI[p[1]]||[],...NAD.filter(q=>q.v>=0&&(q.v==j||q.v==j-1)).flatMap(q=>q[3]||[]))}for(const q of NAD)if(T>=q[0]-1e-6&&T<q[1])L.push(...q[3]||[]);return[...new Set(L)]};
 const zagr=async T=>{const L=[...new Set(T.flatMap(slo))];SL.zabyt(L);for(const s of L)await SL.load(s)};
 const chist=c=>{c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.filter='none';c.shadowColor='transparent'};
 // snova: кадр рисуется второй раз — записи проверки от первого раза убрать
 const risuy=(F,i,T)=>{const c=cx(F),U=E.UCH,D=Object.keys(U).filter(k=>Array.isArray(U[k])).map(k=>[k,U[k].length]);E.tochno(()=>{chist(c);c.save();c.fillStyle='#fff';c.fillRect(0,0,W,H);S[PL[i][1]].fn(c,T);c.restore();for(const q of NAD)if(q.v==i&&T>=q[0]-1e-6&&(T<q[1]||q.kon)){chist(c);c.save();q[2](c,T);c.restore()}},()=>D.forEach(([k,n])=>{U[k].length=n}));return F},K=createCanvas(W,H);
 function kadr(T){const p=PH&&per(T);if(p){const j=nom(p[0]);PH.kadr(K,p,T,(F,vtoraya)=>risuy(F,vtoraya?j:j-1,T))}else risuy(K,nom(T),T);
  for(const q of NAD)if(q.v<0&&T>=q[0]-1e-6&&T<q[1]){const c=cx(K);chist(c);c.save();q[2](c,T);c.restore()}return K}
 kadr.K=K;
 return{dir,PL,S,NAD,PER,E,per:T=>PH&&per(T),nom,slo,zagr,kadr,W,H,FPS}}
// проверочные кадры куска f0…f1: каждый четвёртый — штрихи удара живут 6 кадров, и по семи кадрам на сцену их правка терялась (01.01)
const PROB=(f0,f1)=>[...new Set([...Array.from({length:Math.ceil((f1-f0)/4)},(_,i)=>f0+i*4),f1-1])],otp=b=>require('crypto').createHash('sha1').update(b).digest('hex').slice(0,16);
module.exports={rolik,PROB};
if(require.main===module)(async()=>{const [,,dir,cmd,out,...a]=process.argv,V=rolik(dir),{PL,zagr,kadr,W,H,FPS,slo}=V,{createCanvas,cx}=V.E,SJ=require('./strazh.js');
 // на листах неправильный кадр тоже показываю — видно, что чинить; в ролик он не пойдёт: seg останавливается на первой ошибке
 if(['kadry','full','sceny'].includes(cmd)){SJ.SBOR=[];process.on('exit',()=>{const L=[...new Set(SJ.SBOR)];if(L.length){console.log('✗ страж не пропустит:\n  '+L.join('\n  '));process.exitCode=1}})}
 if(cmd=='list')return console.log(PL.map(p=>p.join(' ')).join('\n'));
 if(cmd=='per')return console.log(JSON.stringify(V.PER));
 if(cmd=='kadry'){await zagr(a.map(Number));const n=a.length,k=Math.min(n,+(process.env.KOL||Math.ceil(Math.sqrt(n)))),w=Math.floor((+process.env.SHIR||1920)/k),h=Math.round(w*9/16),cn=createCanvas(w*k,Math.ceil(n/k)*h),c=cx(cn),t0=Date.now();a.forEach((t,i)=>{const f=kadr(+t);c.imageSmoothingQuality='high';c.drawImage(f,(i%k)*w,(i/k|0)*h,w-3,h-3);if(process.env.BEZ)return;c.font='22px Ruka800';c.lineWidth=5;c.strokeStyle='#fff';c.fillStyle='#c00';c.strokeText(t,(i%k)*w+8,(i/k|0)*h+h-12);c.fillText(t,(i%k)*w+8,(i/k|0)*h+h-12)});fs.writeFileSync(out,/jpg$/.test(out)?cn.toBuffer('image/jpeg',88):cn.toBuffer('image/png'));console.log(n,'кадров,',Math.round((Date.now()-t0)/n),'мс на кадр')}
 else if(cmd=='sceny'){const n=PL.length,k=+(process.env.KOL||8),w=Math.floor((+process.env.SHIR||2400)/k),h=Math.round(w*9/16),q=30,cn=createCanvas(w*k,Math.ceil(n/k)*(h+q)),c=cx(cn);c.fillStyle='#fff';c.fillRect(0,0,cn.width,cn.height);for(let i=0;i<n;i++){const [t0,im]=PL[i],t1=i+1<n?PL[i+1][0]:+(process.env.DO||t0+3),t=t0+(t1-t0)*(+process.env.DOLYA||.7),X=(i%k)*w,Y=(i/k|0)*(h+q);await zagr([t]);c.imageSmoothingQuality='high';c.drawImage(kadr(t),X+2,Y,w-4,h);c.strokeStyle='#1d1716';c.lineWidth=2;c.strokeRect(X+2,Y,w-4,h);c.font='17px Ruka800';c.fillStyle='#1d1716';c.fillText(`${im}  ${t0.toFixed(1)}  ${path.basename(V.S[im].f[0],'.js')}`,X+6,Y+h+20)}fs.writeFileSync(out,cn.toBuffer('image/jpeg',88));console.log(n,'сцен на листе',out)}
 else if(cmd=='nadpisi'){const n=+(out||0),k=+(a[0]||1),{UCH}=V.E,T1=+(process.env.DO||PL[PL.length-1][0]+5),VR=process.env.VREM&&process.env.VREM.split(',').map(Number),R=[],PR=[],KT=[],SR=[],EF=[],ST=[],TT=[];if(VR)TT.push(...VR);else for(let t=Math.ceil(T1*n/k*2)/2+.25;t<T1*(n+1)/k+.25&&t<T1;t+=.25)TT.push(t);
  // один момент ролика. ch — замер между основными: лучи живут меньше полсекунды; gu — частый, двенадцать раз в секунду, пока на экране есть
  // надпись: листок календаря и падающий знак пролетали под словами за 0,2 с, и проверка раз в четверть секунды их не видела (01.01)
  const zamer=async(t,gu)=>{if(V.per(t))return 0;const ch=gu||!VR&&Math.abs(t*2%1-.5)>.1;await zagr([t]);UCH.L=[];UCH.KT=[];UCH.EF=[];UCH.SR=VR?null:[];UCH.K=kadr.K;UCH.P=new Set();SJ.SBOR=[];const K=kadr(t),L=UCH.L,S=ch?null:UCH.SR,SV=UCH.SR||[],im=PL[V.nom(t)][1],na=(s,n)=>{if(!EF.some(q=>q.im==im&&q.s==s))EF.push({t:+t.toFixed(2),im,s,n})};
   for(const s of SJ.SBOR)if(!ST.some(q=>q.im==im&&q.s==s))ST.push({t:+t.toFixed(2),im,s});SJ.SBOR=null;
   // луч и стрелку смотрим по всей длине: оба конца могут быть в стороне, а середина — на букве или на пальцах
   for(const {n,k,s,p:p_} of UCH.EF){const luch=n!='дым',p=n=='луч'?[...Array(13)].map((_,i)=>[0,1].map(j=>p_[0][j]+(p_[1][j]-p_[0][j])*i/12)):p_;if(SV.slice(0,s).some(q=>RUKA.test(q[0])&&p.filter(([x,y])=>naSloe(V.E,q,x,y)).length>=(luch?2:p.length/2)))na('рука',n);UCH.KT.slice(0,k).forEach(({n:kot,lico:l})=>{if(l&&p.some(([x,y])=>((x-l[0])/l[2])**2+((y-l[1])/l[3])**2<1))na('морда кота '+kot,n)});for(const q of L)if(p.some(([x,y])=>x>q.x0+6&&x<q.x1-6&&y>q.y0+6&&y<q.y1-6))na('надпись «'+q.s+'»',n)}UCH.EF=null;
   if(!ch)PR.push([+t.toFixed(2),[...UCH.P]]);if(!ch)for(const q of UCH.KT)KT.push({t:+t.toFixed(2),im,...Object.fromEntries(Object.entries(q).map(([a,b])=>[a,typeof b=='number'&&a!='dolya'?Math.round(b):b]))});UCH.L=UCH.K=UCH.P=UCH.KT=UCH.SR=null;const d=VR||ch&&!L.length?null:cx(K).getImageData(0,0,W,H).data;if(d&&S)for(const q of srezy(V.E,S,d))SR.push({t:+t.toFixed(2),im,...q});
   // смотрим под самой строкой, а не под её прямым габаритом: у наклонённой подписи на карточке в габарит попадала рамка
   const schet=([A,B,C])=>{const ab=Math.hypot(B[0]-A[0],B[1]-A[1]),ac=Math.hypot(C[0]-A[0],C[1]-A[1]),nx=Math.max(1,ab/3|0),ny=Math.max(1,ac/3|0);let v=0,b=0;for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){const x=Math.round(A[0]+(B[0]-A[0])*i/nx+(C[0]-A[0])*j/ny),y=Math.round(A[1]+(B[1]-A[1])*i/nx+(C[1]-A[1])*j/ny);if(x<0||y<0||x>=W||y>=H)continue;const k=(y*W+x)*4;v++;if(d[k]*.3+d[k+1]*.59+d[k+2]*.11<92)b++}return[b/Math.max(1,v),b*ab/nx*ac/ny]};
   // tush — доля туши под всей строкой, pl — сколько её точек под уже написанными словами
   for(const q of L)R.push({t:+t.toFixed(2),ch:gu?2:ch?1:0,s:q.s,g:q.g,kray:Math.round(Math.min(q.x0,q.y0,W-q.x1,H-q.y1)),tush:d?+schet(q.P)[0].toFixed(3):0,pl:d?Math.round(q.V.reduce((s,P)=>s+schet(P)[1],0)):0,z:Math.round(q.z),tes:d&&!gu&&q.v=='zag'?blizko(d,q):null,kas:d&&!gu&&!q.v&&q.B.length?kasanie(d,q.B):null,ekr:q.v=='ekran'?1:0,im,r:[q.x0,q.y0,q.x1,q.y1].map(Math.round)});
   return L.length};
  let pred=-9,byli=0;for(const t of TT){const est=await zamer(t,false);if(!VR&&(est||byli)&&t-pred<.3)for(const q of [1/3,2/3])await zamer(pred+(t-pred)*q,true);pred=t;byli=est}
  console.log(JSON.stringify({nadpisi:R,priemy:PR,koty:KT,srezy:SR,efekty:EF,strazh:ST}))}
 else if(cmd=='skorost'){const n=+(out||0),k=+(a[0]||1),R=[];for(let i=Math.floor(PL.length*n/k);i<Math.floor(PL.length*(n+1)/k);i++){const t0=PL[i][0],t1=i+1<PL.length?PL[i+1][0]:t0+3,t=[.35,.5,.65].map(q=>t0+(t1-t0)*q);await zagr(t);kadr(t[0]);const s=process.hrtime.bigint();for(const q of t)kadr(q).data();R.push([Number(process.hrtime.bigint()-s)/3e6,PL[i][1],t1-t0])}R.sort((x,y)=>y[0]-x[0]).forEach(q=>console.log(q[0].toFixed(0),q[1],q[2].toFixed(1)))}
 else if(cmd=='proba'){const n=+(out||0),k=+(a[0]||1),PH=V.PER.length?require('./perehody.js'):null,T=[],N={},RZ={};const moy=(i,L)=>i>=Math.floor(L*n/k)&&i<Math.floor(L*(n+1)/k);PL.forEach(([t0,im],i)=>{if(!moy(i,PL.length))return;const t1=i+1<PL.length?PL[i+1][0]:+(process.env.DO||t0+4);for(const q of [.02,.2,.4,.6,.8,.98])T.push([t0+(t1-t0)*q,im]);if(PH)for(const p of V.PER)if(V.nom(p[0])==i){const [x,y]=PH.okno(p);for(const q of [.25,.5,.75])T.push([x+(y-x)*q,'переход '+p[1]+' '+p[0]])}});
  for(const [t,im] of T){SJ.SBOR=[];await zagr([t]);const scn=!im.startsWith('переход');SJ.RAZ=scn?{}:null;try{kadr(t)}catch(e){SJ.SBOR.push(e.message)}if(scn)for(const q of Object.keys(SJ.RAZ))((RZ[im]=RZ[im]||{})[q]=RZ[im][q]||[]).push(SJ.RAZ[q]);SJ.RAZ=null;for(const s of SJ.SBOR){const q=im+': '+s.replace(/×[\d.]+/g,'×…');(N[q]=N[q]||[s]).push(t.toFixed(2))}}const rj=path.resolve(dir,'rolik.json'),KR=fs.existsSync(rj)?JSON.parse(fs.readFileSync(rj)).krupno:{};for(const im of Object.keys(RZ)){SJ.SBOR=[];SJ.razmery(im,RZ[im],KR);for(const s of SJ.SBOR)N[im+': '+s]=[s,'всю сцену']}for(const q of Object.keys(N))console.log(q.split(':')[0]+':',N[q][0],'— на секундах',N[q].slice(1,7).join(' '));if(Object.keys(N).length)process.exit(1)}
 else if(cmd=='hesh'){for(const t of [out,...a]){await zagr([+t]);console.log(t,otp(Buffer.from(kadr(+t).data())))}}
 else if(cmd=='heshk'){for(const f of [out,...a]){await zagr([f/FPS]);console.log(f,otp(Buffer.from(kadr(f/FPS).data())))}}
 else if(cmd=='full'){await zagr([+a[0]]);const f=kadr(+a[0]);fs.writeFileSync(out,/jpg$/.test(out)?f.toBuffer('image/jpeg',92):f.toBuffer('image/png'))}
 else if(cmd=='seg'){if(process.env.SLOI)throw Error('SLOI — только для листов: в ролик идут слои, упакованные в набор и принятые (library/nabor/osmotr.py)');const f0=+a[0],f1=+a[1],ff=spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',W+'x'+H,'-r',FPS,'-i','-','-c:v','libx264','-preset',process.env.PRESET||'medium','-crf',process.env.CRF||'18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-threads','1',out],{stdio:['pipe','inherit','inherit']});let zn='';const pr=new Set(PROB(f0,f1)),O={};for(let f=f0;f<f1;f++){const L=slo(f/FPS),q=L.length+L[0]+L[L.length-1];if(q!==zn){zn=q;for(const s of L)await SL.load(s)}const b=Buffer.from(kadr(f/FPS).data());if(pr.has(f))O[f]=otp(b);if(!ff.stdin.write(b))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log('готово',JSON.stringify(O))}})();
