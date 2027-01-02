'use strict';
// Осмотр кадров — тех самых, которые идут в ролик (rend.js, rab): отдельного прохода по всему ролику больше нет, он занимал столько же
// времени, сколько сам счёт. Два вида:
//   sest  — страж на шести местах сцены: сплющенное, зеркальное, мелкое, краска поверх туши. Нашёл — сцену дальше не считаем;
//   kadr  — каждый кадр сцены: что под надписями и сколько они стоят, где край кадра режет кота, виден ли огонёк, ложатся ли лучи и дым
//           на морду, руку и буквы, ровно обрезанные края слоёв.
// Здесь только измерения. Что ошибка, а что так задумано, решают proverka.py и rolik.json.
const fs=require('fs'),path=require('path'),SJ=require('./strazh.js'),{srezy}=require('./srez.js');
// рука человека: светлая, луч или штрих поверх неё виден сразу (у лапы кота — нет)
const RUKA=/^(r_(tel|pust|bol|pes|rukav)|p57_ruka|shl_ruka)$/,MK={};
// лежит ли точка кадра на непрозрачном месте слоя; строка слоя — из UCH.SR: имя и шесть чисел его положения
function naSloe(E,[n,a,b,c,e,f,g],x,y){const im=E.IMG[n];if(!im)return false;if(!MK[n]){const k=.125,w=Math.ceil(im.width*k),h=Math.ceil(im.height*k),q=E.createCanvas(w,h),p=E.cx(q);p.drawImage(im,0,0,w,h);MK[n]={w,h,k,d:p.getImageData(0,0,w,h).data}}
 const m=MK[n],D=a*e-b*c,X=x-f,Y=y-g,u=Math.floor((e*X-c*Y)/D*m.k),v=Math.floor((a*Y-b*X)/D*m.k);return u>=0&&v>=0&&u<m.w&&v<m.h&&m.d[(v*m.w+u)*4+3]>160}
// буквы от руки: сколько точек от самой буквы, с её хвостиком, до чужой туши. «ц» у «в конце» стояла на кончике шерсти (01.01)
function kasanie(d,B,W=1920,H=1080,R=12){let m=R;for(const [A,P,Q] of B){if(Math.hypot(P[0]-A[0],P[1]-A[1])<2||Math.hypot(Q[0]-A[0],Q[1]-A[1])<2)continue;const U=[A,P,[P[0]+Q[0]-A[0],P[1]+Q[1]-A[1]],Q],X=U.map(q=>q[0]),Y=U.map(q=>q[1]);
 // буква лежит в наклоне листа: рамка у неё косая, поэтому расстояние — до самой рамки, а не до прямоугольника вокруг
 const do_=(x,y)=>{let r=1e9,zn=0;U.forEach((a,i)=>{const b=U[(i+1)%4],ux=b[0]-a[0],uy=b[1]-a[1],t=Math.max(0,Math.min(1,((x-a[0])*ux+(y-a[1])*uy)/(ux*ux+uy*uy)));r=Math.min(r,Math.hypot(x-a[0]-t*ux,y-a[1]-t*uy));zn+=Math.sign(ux*(y-a[1])-uy*(x-a[0]))});return Math.abs(zn)==4?0:r};
 for(let y=Math.max(0,Math.floor(Math.min(...Y)-R));y<Math.min(H-1,Math.max(...Y)+R);y++)for(let x=Math.max(0,Math.floor(Math.min(...X)-R));x<Math.min(W-1,Math.max(...X)+R);x++){const i=(y*W+x)*4;if(d[i]*.3+d[i+1]*.59+d[i+2]*.11<92)m=Math.min(m,do_(x,y))}}return Math.round(m*10)/10}
// сколько точек от обводки большой надписи до ближайшей туши рисунка (до 40): надпись, прижатая к предмету, выглядит ошибкой
function blizko(d,q,W=1920,H=1080,R=40){let m=R;const L=(x,y)=>{const i=(y*W+x)*4;return d[i]*.3+d[i+1]*.59+d[i+2]*.11};for(let y=Math.max(0,Math.floor(q.y0-R));y<Math.min(H-2,q.y1+R);y+=2)for(let x=Math.max(0,Math.floor(q.x0-R));x<Math.min(W-2,q.x1+R);x+=2){const a=Math.max(q.x0-x,0,x-q.x1),b=Math.max(q.y0-y,0,y-q.y1);if(!a&&!b)continue;const r=Math.hypot(a,b);if(r<m&&L(x,y)<92&&L(x+2,y)<120&&L(x,y+2)<120)m=r}return Math.round(Math.max(0,m-(m<R?.07*q.z:0)))}
// какая доля пламени видна: в его середине точки рыжие или жёлтые, а не мех, стол или лист поверх
const ognik=(d,[x,y,h],W=1920,H=1080)=>{let v=0,n=0;if(h>=14)for(let j=-3;j<=3;j++)for(let i=-3;i<=3;i++){if(i*i+j*j>10)continue;const X=Math.round(x+i*.037*h),Y=Math.round(y-.38*h+j*.067*h);if(X<0||Y<0||X>=W||Y>=H)continue;const k=(Y*W+X)*4;n++;if(d[k]>110&&d[k]-d[k+2]>45)v++}return n>20?+(v/n).toFixed(2):null};
// тёмные точки под самой строкой, а не под её прямым габаритом: у наклонённой подписи на карточке в габарит попадала рамка. Отдаёт долю и число точек
const podStrokoy=(d,[A,B,C],W=1920,H=1080)=>{const ab=Math.hypot(B[0]-A[0],B[1]-A[1]),ac=Math.hypot(C[0]-A[0],C[1]-A[1]),nx=Math.max(1,ab/3|0),ny=Math.max(1,ac/3|0);let v=0,b=0;for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){const x=Math.round(A[0]+(B[0]-A[0])*i/nx+(C[0]-A[0])*j/ny),y=Math.round(A[1]+(B[1]-A[1])*i/nx+(C[1]-A[1])*j/ny);if(x<0||y<0||x>=W||y>=H)continue;const k=(y*W+x)*4;v++;if(d[k]*.3+d[k+1]*.59+d[k+2]*.11<92)b++}return[b/Math.max(1,v),b*ab/nx*ac/ny]};
// какая доля кадра занята рисунком, а не белым листом: в L05 — половина. 02.01: быстрые ролики вышли вдвое пустее, и никто этого не мерил
const zanyat=(d,W=1920,H=1080)=>{let v=0,n=0;for(let y=6;y<H;y+=12)for(let x=6;x<W;x+=12){const k=(y*W+x)*4;n++;if(d[k]*.3+d[k+1]*.59+d[k+2]*.11<240)v++}return+(v/n).toFixed(3)};
const kray=(q,W=1920,H=1080)=>Math.round(Math.min(q.x0,q.y0,W-q.x1,H-q.y1));
// как часто смотрим: в секунде два главных кадра (всё), два между ними (лучи живут меньше полсекунды) и ещё восемь, пока на экране есть надпись:
// листок календаря и падающий знак пролетали под словами за 0,2 с, и проверка раз в четверть секунды их не видела (01.01)
// нет такого помощника — назвать похожие: «D.uch» → uchenik (02.01)
const MOD={D:'detali',P:'priemy',M:'mir',SH:'shablony'},podskaz=s=>{const m=s.match(/^(D|P|M|SH)\.(\w+) is not a function/);if(!m)return s;const L=Object.keys(require(`./${MOD[m[1]]}.js`)),q=m[2].toLowerCase(),obshch=n=>{let i=0;while(i<q.length&&q[i]===n[i])i++;return i},
 P=L.map(n=>[n,Math.max(obshch(n.toLowerCase()),n.toLowerCase().includes(q)?q.length:0)]).filter(a=>a[1]>1).sort((a,b)=>b[1]-a[1]||a[0].length-b[0].length).slice(0,4).map(a=>`${m[1]}.${a[0]}`);return`нет ${m[1]}.${m[2]}${P.length?', есть '+P.join(', '):''}`};
const VID=f=>({7:'g',0:'m',2:'ch',5:'ch',10:'ch',12:'ch'}[f%15]),POLE=44;
class Osmotr{
 constructor(V){Object.assign(this,{V,ZP:[],R:[],PR:[],KT:[],SR:[],EF:[],ST:[],OG:[],VI:{}})}
 // считает кадр номер f, осматривает его и отдаёт точки; polno — ещё размеры рисунков и краска поверх туши: [размеры, краска]
 kadr(f,polno){const {V}=this,{UCH}=V.E,t=f/V.FPS,im=V.PL[V.nom(t)][1],vid=V.per(t)?null:VID(f);Object.assign(UCH,{L:[],K:V.kadr.K},vid&&{KT:[],EF:[],SR:[],P:new Set()});SJ.SBOR=[];if(polno)Object.assign(SJ,{RAZ:polno[0],TUSH:polno[1]});let Z,S;
  try{V.kadr(t)}finally{Z={...UCH};S=SJ.SBOR;Object.assign(UCH,{L:null,K:null,KT:null,EF:null,SR:null,P:null});Object.assign(SJ,{SBOR:null,RAZ:null,TUSH:null})}
  // надпись, которая почти растаяла, уже не читают: за неё и не спрашивают
  Z.L=Z.L.filter(q=>q.V.length);const d=V.kadr.K.data();for(const s of S)if(!this.ST.some(q=>q.im==im&&q.s==s))this.ST.push({t:+t.toFixed(2),im,s});
  if(!V.per(t))for(const s of Z.L)if(s.g&&s.v!='ekran'&&kray(s)>-.2*s.z)(this.VI[s.s]=this.VI[s.s]||new Set()).add(f);this.est=Z.L.length;if(vid&&(vid!='ch'||Z.L.length))this.moment(t,im,vid,Z,d);return d}
 // тот же кадр без букв: под надписью должен быть виден рисунок. L — только вокруг этих надписей, так рисуется втрое быстрее; без L — целиком
 bez_bukv(t,L){const {V}=this,{UCH}=V.E,z=V.zap=V.zap||V.E.createCanvas(V.W,V.H),c=V.E.cx(z);c.save();if(L){c.setTransform(1,0,0,1,0,0);c.beginPath();for(const q of L)c.rect(Math.floor(q.x0-POLE),Math.floor(q.y0-POLE),Math.ceil(q.x1-q.x0+2*POLE),Math.ceil(q.y1-q.y0+2*POLE));c.clip()}UCH.BEZ=L?2:true;SJ.SBOR=[];try{V.kadr(t,z)}finally{UCH.BEZ=false;SJ.SBOR=null;c.restore()}return z.data()}
 moment(t,im,vid,{L,KT,EF,SR,P},d){const {V}=this,ch=vid!='g',gu=vid=='ch',t_=+t.toFixed(2),na=(s,n)=>{if(!this.EF.some(q=>q.im==im&&q.s==s))this.EF.push({t:t_,im,s,n})};
  // луч и стрелку смотрим по всей длине: оба конца могут быть в стороне, а середина — на букве или на пальцах
  for(const {n,k,s,p:p_} of EF){const luch=n=='луч'||n=='стрелка',p=n=='луч'?[...Array(13)].map((_,i)=>[0,1].map(j=>p_[0][j]+(p_[1][j]-p_[0][j])*i/12)):p_;if(SR.slice(0,s).some(q=>RUKA.test(q[0])&&p.filter(([x,y])=>naSloe(V.E,q,x,y)).length>=(luch?2:p.length/2)))na('рука',n);KT.slice(0,k).forEach(({n:kot,lico:l})=>{if(l&&n!='выдох'&&p.some(([x,y])=>((x-l[0])/l[2])**2+((y-l[1])/l[3])**2<1))na('морда кота '+kot,n)});for(const q of L)if(p.some(([x,y])=>x>q.x0+6&&x<q.x1-6&&y>q.y0+6&&y<q.y1-6))na('надпись «'+q.s+'»',n)}
  // под прожектором темнеет всё, и огонёк тоже: он на месте, его просто притушили
  if(!gu&&!P.has('prozhektor'))for(const q of KT)if(q.pl){const v=ognik(d,q.pl);if(v!=null&&v<.6)this.OG.push({t:t_,im,n:q.n,v})}
  if(!ch){this.ZP.push({t:t_,im,v:zanyat(d)});this.PR.push([t_,[...P]]);for(const q of KT)this.KT.push({t:t_,im,...Object.fromEntries(Object.entries(q).map(([a,b])=>[a,typeof b=='number'&&a!='dolya'?Math.round(b):b]))});
   // буква рядом с краем слоя похожа на срез, поэтому найденное с буквами перепроверяем без них
   let s=srezy(V.E,SR,d);if(s.length&&L.length)s=srezy(V.E,SR,this.bez_bukv(t));for(const q of s)this.SR.push({t:t_,im,...q})}
  if(!L.length)return;const b=this.bez_bukv(t,L);
  // tush — доля туши под всей строкой, pl — сколько её точек под уже написанными словами; g — дописана целиком; kas и tes — сколько точек до рисунка
  for(const q of L)this.R.push({t:t_,ch:gu?2:ch?1:0,s:q.s,g:q.g,kray:kray(q),tush:+podStrokoy(b,q.P)[0].toFixed(3),pl:Math.round(q.V.reduce((s,P)=>s+podStrokoy(b,P)[1],0)),z:Math.round(q.z),tes:!gu&&q.v=='zag'?blizko(b,q):null,kas:!gu&&!q.v&&q.B.length?kasanie(b,q.B):null,ekr:q.v=='ekran'?1:0,li:q.li||q.v=='karta'?1:0,im,r:[q.x0,q.y0,q.x1,q.y1].map(Math.round)})}
 // vidno — по каким кадрам каждая надпись стоит дописанной: {слова: [[с, по], …]}
 itog(){const zap=this.ZP.sort((a,b)=>a.t-b.t),vidno={},po=L=>L.sort((a,b)=>a.t-b.t);for(const [s,k] of Object.entries(this.VI)){const L=vidno[s]=[];for(const f of [...k].sort((a,b)=>a-b))if(L.length&&f-L[L.length-1][1]<=3)L[L.length-1][1]=f;else L.push([f,f])}return{nadpisi:po(this.R),priemy:this.PR.sort((a,b)=>a[0]-b[0]),koty:po(this.KT),srezy:po(this.SR),efekty:po(this.EF),strazh:po(this.ST),ogon:po(this.OG),vidno,zap}}
 // страж сцены i, между кадрами a и b: грузит её слои (их допуск — sloy.js) и смотрит шесть мест; kuda(f, точки) — эти кадры потом не
 // рисуются второй раз. Отдаёт замечания словами
 async sest(i,a,b,kuda){const {V}=this,im=V.PL[i][1],M=[...new Set([.02,.2,.4,.6,.8,.98].map(q=>Math.min(b-1,Math.round(a+(b-a)*q))))],RZ={},TZ=[],N={},do_=this.ST.length;SJ.SBOR=[];await V.zagr(Array.from({length:b-a},(_,j)=>(a+j)/V.FPS));for(const s of SJ.SBOR)this.ST.push({t:+(a/V.FPS).toFixed(2),im,s,vsya:1});SJ.SBOR=null;for(const f of M){const P=[{},{}];let d=null;try{d=this.kadr(f,P)}catch(e){this.ST.push({t:+(f/V.FPS).toFixed(2),im,s:podskaz(e.message)})}for(const n of Object.keys(P[0]))(RZ[n]=RZ[n]||[]).push(P[0][n]);TZ.push(P[1]);if(d&&kuda)kuda(f,d)}
  const sk=V.S[im].fn.sk;if(sk&&(sk[0]<.3||sk[1]>2.5))this.ST.push({t:+(a/V.FPS).toFixed(2),im,s:`движение из L05 идёт ${sk[1]>2.5?sk[1].toFixed(1)+' раза быстрее':'в '+(1/sk[0]).toFixed(1)+' раза медленнее'}, чем там: возьми кусок (ot, do), сдвинь k или возьми другую сцену`,vsya:1});
  const rj=path.resolve(V.dir,'rolik.json'),RJ=fs.existsSync(rj)?JSON.parse(fs.readFileSync(rj)):{};SJ.SBOR=[];SJ.razmery(im,RZ,{...nasled(V.S[im].fn.iz,im,'krupno'),...RJ.krupno});SJ.tush(im,TZ,{...nasled(V.S[im].fn.iz,im,'kraska'),...RJ.kraska});for(const s of SJ.SBOR)this.ST.push({t:+(a/V.FPS).toFixed(2),im,s,vsya:1});SJ.SBOR=null;
  // одно и то же замечание с другим числом — одна строка
  for(const q of this.ST.slice(do_)){const k=q.s.replace(/×[\d.]+/g,'×…');(N[k]=N[k]||[q.s]).push(q.vsya?'всю сцену':q.t.toFixed(2))}return Object.values(N).map(([s,...t])=>`${im}: ${s} — на секундах ${t.slice(0,6).join(' ')}`)}}
// сцена из L05 (gotovye.js) приходит вместе с его разрешениями: что там проверено глазами и записано в rolik.json, заново не спрашивается
let R5=null;const nasled=(iz,im,k)=>{if(!iz)return{};R5=R5||JSON.parse(fs.readFileSync(path.resolve(__dirname,'../videos/L05_telefon/v3/rolik.json'),'utf8'));return Object.fromEntries(Object.entries(R5[k]||{}).filter(([q])=>q.split(' ')[0]===iz).map(([q,v])=>[im+q.slice(iz.length),v]))};
module.exports={Osmotr,VID};
