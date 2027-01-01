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
// Почему так: владелец находил сплющенного кота, сплющенную аватарку и буквы наоборот — каждый раз это был один лишний множитель в сцене.
const {NABOR,osn}=require('./sloy.js'),{createCanvas}=require('./holst.js'),PROP=.02,pr=x=>String(Math.round(x*1000)/1000);
// S.SBOR — список: проба собирает всё найденное сразу. Нет списка — ошибка останавливает кадр
const S={SBOR:null,EKR:null,OTR:0,RAZ:null,MELKO:200,KRUPNO:1.25,MUTNO:2.6},stoy=s=>{if(!S.SBOR)throw Error(s);if(!S.SBOR.includes(s))S.SBOR.push(s)};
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
const P=Object.getPrototypeOf(createCanvas(1,1).getContext('2d')),ft=P.fillText;
P.fillText=function(...a){if(zerk(this))stoy(`буквы «${String(a[0]).slice(0,24)}» в зеркале`);return ft.apply(this,a)};
module.exports=Object.assign(S,{ris,razmery,otrazhenie,storony,kotu,logo,ekran,krivo,zerk,stoy,KOT});
