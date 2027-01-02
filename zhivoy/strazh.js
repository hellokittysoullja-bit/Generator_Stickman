'use strict';
// Страж: чего движок не нарисует никогда. Ошибка называет слой и останавливает сборку до рендера: sobrat.py сначала пробует все сцены (rend.js proba).
//   1. Рисунок не сплющивается: w и h у pic и kus — в его пропорциях (2 % — на округление). Хватает одной стороны, вторая считается сама.
//   2. Кот и лапы не сжимаются холстом: только едут, наклоняются и целиком становятся больше или меньше.
//   3. Буквы и логотипы не бывают в зеркале. Кот — тоже: загнутое ухо всегда слева от зрителя. Можно только отражению в зеркале и коту
//      со спины, и только явно: otrazhenie(()=>…).
//   4. Кот не мельче 200 точек в ширину: лица не видно (для аватарки — слой ava_kot). И рисунок не растянут до мутного: не больше 2,6 раза.
//      Это видно по сцене целиком, а не по кадру, поэтому размеры смотрит проба (RAZ): предмет может появляться из точки.
//   5. Рисунок не крупнее 1,25 раза: дальше штрихи меха идут рябью, а мягкий край мутнеет (так выглядела морда над «Отчётом», 01.01).
//      Ровное место — глаз, стену, рамку экрана — можно, но причина записана в rolik.json: krupno, {"сцена слой": почему}.
//   6. Полупрозрачная краска не ложится поверх туши: цифры и линии под ней бледнеют (сектор на часах, кайма у листа, 01.01). Такую краску
//      кладут умножением — globalCompositeOperation='multiply', тогда чёрное остаётся чёрным. Смотрит тоже проба (TUSH).
// Почему так: владелец находил сплющенного кота, сплющенную аватарку и буквы наоборот — каждый раз это был один лишний множитель в сцене.
const {NABOR,osn}=require('./sloy.js'),{createCanvas}=require('./holst.js'),ZA=require('./podmena.js'),PROP=.02,pr=x=>String(Math.round(x*1000)/1000);
// S.SBOR — список: проба собирает всё найденное сразу. Нет списка — ошибка останавливает кадр
const S={SBOR:null,EKR:null,OTR:0,RAZ:null,TUSH:null,MELKO:200,KRUPNO:1.25,MUTNO:2.6},stoy=s=>{if(!S.SBOR)throw Error(s);if(!S.SBOR.includes(s))S.SBOR.push(s)};
const KOT=n=>{const e=NABOR[n];return !!e&&(e.p=='koty'||e.p=='lapy')};
const storony=(n,kx,ky)=>{if(Math.abs(Math.abs(kx/ky)-1)>PROP)stoy(`рисунок «${n}» сплющен: по ширине ×${pr(Math.abs(kx))}, по высоте ×${pr(Math.abs(ky))} — задай одну сторону, вторую движок посчитает сам`)};
// во сколько раз холст тянет в одну сторону сильнее, чем в другую. Внутри экрана — относительно самого экрана: телефон в перспективе
// наклоняет картинку на нём, и это правильно, а вот кот, сжатый уже на экране, — ошибка
const M2=c=>{const t=c.getTransform(),e=S.EKR;if(!e)return[t.a,t.b,t.c,t.d];const D=e[0]*e[3]-e[1]*e[2];return[(e[3]*t.a-e[2]*t.b)/D,(e[0]*t.b-e[1]*t.a)/D,(e[3]*t.c-e[2]*t.d)/D,(e[0]*t.d-e[1]*t.c)/D]};
const krivo=c=>{const [a,b,q,d]=M2(c),e=(a*a+b*b+q*q+d*d)/2,D=Math.abs(a*d-b*q),z=Math.sqrt(Math.max(0,e*e-D*D));return D<1e-9?1:Math.sqrt((e+z)/Math.max(1e-12,e-z))};
const zerk=c=>{const t=c.getTransform();return t.a*t.d-t.b*t.c<-1e-9};
const kotu=(c,n)=>{if(KOT(n)&&krivo(c)>1+PROP)stoy(`кот «${n}» сжат холстом: кот только едет, наклоняется и целиком меняет размер`)};
// то, что рисует f, — картинка на экране этого телефона. Сам телефон сжимать тоже нельзя; поворот и перспектива — с пометкой persp
const ekran=(c,o,f)=>{if(!o.persp&&!S.EKR&&krivo(c)>1+PROP)stoy('телефон сжат холстом: поворот или перспективу помечай persp:1');const b=S.EKR,t=c.getTransform(),D=t.a*t.d-t.b*t.c;if(Math.abs(D)>1e-9)S.EKR=[t.a,t.b,t.c,t.d];try{f(c)}finally{S.EKR=b}};
const logo=(c,n)=>{const e=NABOR[n];if(!e||!zerk(c))return;if(e.p=='logo')stoy(`логотип «${n}» в зеркале`);else if(e.p=='koty'&&!S.OTR)stoy(`кот «${n}» в зеркале: загнутое ухо оказалось справа. Отражение или кот со спины — otrazhenie(()=>…)`)};
const otrazhenie=f=>{S.OTR++;try{return f()}finally{S.OTR--}};
// каждый рисунок проходит здесь: kx, ky — во сколько раз он растянут по сторонам до холста
const ris=(c,n,kx,ky)=>{storony(n,kx,ky);kotu(c,n);logo(c,n);if(S.RAZ&&c.globalAlpha>.6){const t=c.getTransform(),e=NABOR[n],z=Math.abs(kx)*Math.sqrt(Math.abs(t.a*t.d-t.b*t.c)),q=S.RAZ[n]=S.RAZ[n]||{z:0,w:null};q.z=Math.max(q.z,z);if(e&&e.p=='koty'&&!S.EKR)q.w=Math.max(q.w||0,e.w*z)}};
// R — размеры одной сцены по её моментам: {слой: [{z, w}, …]}. Меньше трёх моментов — предмет только появляется или улетает
// KR — krupno из rolik.json. Крупность — вторая из моментов: один проезд мимо не считается
const razmery=(im,R,KR={})=>{for(const n of Object.keys(R)){const L=R[n],W=L.map(q=>q.w).filter(w=>w!=null),z=L.map(q=>q.z).sort((a,b)=>a-b);if(W.length>2&&Math.max(...W)<S.MELKO)stoy(`кот «${n}» мельче ${S.MELKO} точек всю сцену (${Math.round(Math.max(...W))}): лица не видно; для аватарки есть ava_kot`);if(z.length>2&&z[z.length>>1]>S.MUTNO)stoy(`рисунок «${n}» растянут в ${pr(z[z.length>>1])} раза: будет мутно, нужен слой крупнее`);else if(z.length>2&&z[z.length-2]>S.KRUPNO&&!/^z[rv]_/.test(n)&&!(KR[`${im} ${osn(n)}`]||'').trim())stoy(`рисунок «${n}» увеличен в ${pr(z[z.length-2])} раза: мех пойдёт рябью — отодвинь камеру или возьми слой крупнее. Ровное место — можно, в rolik.json: krupno {"${im} ${osn(n)}": "почему"}`)}};
// любые буквы на любом холсте, кто бы их ни рисовал
const P=Object.getPrototypeOf(createCanvas(1,1).getContext('2d')),ft=P.fillText,st=P.strokeText;
// слова готовой сцены меняются и здесь: кнопки, окна, подписи на листах — всё, что написано прямо на холсте (podmena.js)
const bukvami=(c,kak,a)=>{const s=a[0],q=ZA.estZ(s)?ZA.chem(s):undefined;if(q===undefined||q===s)return kak.apply(c,a);if(q==='')return;const f=c.font,n=String(q),w=c.measureText(s).width,k=Math.min(1,w*1.08/Math.max(1,c.measureText(n).width));if(k<1)c.font=f.replace(/([\d.]+)px/,(_,z)=>z*k+'px');kak.call(c,n,...a.slice(1));if(k<1)c.font=f};
P.fillText=function(...a){if(zerk(this))stoy(`буквы «${String(a[0]).slice(0,24)}» в зеркале`);return bukvami(this,ft,a)};
P.strokeText=function(...a){return bukvami(this,st,a)};
// Краска поверх туши. Пока TUSH — объект, у каждого пути запоминается рамка на холсте, а у каждой цветной полупрозрачной заливки считаются
// точки туши, которые она осветлила: {краска: сколько}. Серое и белое (пар, стекло, пыль) не в счёт: пар и должен закрывать.
// Краска со своей тенью — тоже: это уже вещь, она лежит сверху (липкая лента)
const RAM=new WeakMap(),PL_=90,SV=(r,g,b)=>.3*r+.59*g+.11*b;
const tochka=(c,x,y)=>{const t=c.getTransform(),X=t.a*x+t.c*y+t.e,Y=t.b*x+t.d*y+t.f,q=RAM.get(c);if(!q)RAM.set(c,[X,Y,X,Y]);else{q[0]=Math.min(q[0],X);q[1]=Math.min(q[1],Y);q[2]=Math.max(q[2],X);q[3]=Math.max(q[3],Y)}};
const ugly=(c,x,y,w,h)=>{tochka(c,x,y);tochka(c,x+w,y);tochka(c,x,y+h);tochka(c,x+w,y+h)};
for(const [m,f] of Object.entries({beginPath:c=>RAM.delete(c),moveTo:tochka,lineTo:tochka,bezierCurveTo:(c,...a)=>{for(let i=0;i<6;i+=2)tochka(c,a[i],a[i+1])},quadraticCurveTo:(c,...a)=>{for(let i=0;i<4;i+=2)tochka(c,a[i],a[i+1])},rect:ugly,roundRect:ugly,arc:(c,x,y,r)=>ugly(c,x-r,y-r,2*r,2*r),ellipse:(c,x,y,a,b)=>{const r=Math.max(a,b);ugly(c,x-r,y-r,2*r,2*r)}})){const o=P[m];P[m]=function(...a){if(S.TUSH)f(this,...a);return o.apply(this,a)}}
const kraska=c=>{const s=c.fillStyle;if(typeof s!='string'||c.globalCompositeOperation!='source-over'||c.shadowBlur>0)return null;const q=s[0]=='#'?[1,3,5].map(i=>parseInt(s.slice(i,i+2),16)):(s.match(/[\d.]+/g)||[]).map(Number),a=(q[3]??1)*c.globalAlpha,mx=Math.max(q[0],q[1],q[2]);return a>.12&&a<.95&&mx>110&&(mx-Math.min(q[0],q[1],q[2]))/mx>.25?'#'+q.slice(0,3).map(v=>v.toString(16).padStart(2,'0')).join(''):null};
const merka=(c,r,f)=>{const k=S.TUSH&&kraska(c);if(!k||!r)return f();const W=c.canvas.width,H=c.canvas.height,x=Math.max(0,Math.floor(r[0])),y=Math.max(0,Math.floor(r[1])),w=Math.min(W,Math.ceil(r[2]))-x,h=Math.min(H,Math.ceil(r[3]))-y;if(w<PL_/4||h<PL_/4||w*h<PL_*PL_/3)return f();const A=c.getImageData(x,y,w,h).data,z=f(),B=c.getImageData(x,y,w,h).data;let n=0;for(let i=0;i<A.length;i+=8)if(A[i+3]>200&&SV(A[i],A[i+1],A[i+2])<62&&SV(B[i],B[i+1],B[i+2])-SV(A[i],A[i+1],A[i+2])>30)n++;if(n)S.TUSH[k]=(S.TUSH[k]||0)+2*n;return z};
const fl=P.fill,fr=P.fillRect;
P.fill=function(...a){return S.TUSH?merka(this,RAM.get(this),()=>fl.apply(this,a)):fl.apply(this,a)};
P.fillRect=function(x,y,w,h){if(!S.TUSH)return fr.call(this,x,y,w,h);const b=RAM.get(this);RAM.delete(this);ugly(this,x,y,w,h);const r=RAM.get(this);if(b)RAM.set(this,b);else RAM.delete(this);return merka(this,r,()=>fr.call(this,x,y,w,h))};
// T — находки одной сцены по её моментам: [{краска: точек}, …]. Один момент — вещь растворяется, два и больше — так и стоит
const tush=(im,T,KR={},por=140)=>{const q={};for(const t of T)for(const k of Object.keys(t))if(t[k]>por)(q[k]=q[k]||[]).push(t[k]);for(const k of Object.keys(q))if(q[k].length>1&&!(KR[`${im} ${k}`]||'').trim())stoy(`краска ${k} легла поверх туши и осветлила её (${Math.max(...q[k])} точек): цифры и линии под ней бледнеют — клади умножением, globalCompositeOperation='multiply'. Так и надо — в rolik.json: kraska {"${im} ${k}": "почему"}`)};
module.exports=Object.assign(S,{tush,ris,razmery,otrazhenie,storony,kotu,logo,ekran,krivo,zerk,stoy,KOT});
