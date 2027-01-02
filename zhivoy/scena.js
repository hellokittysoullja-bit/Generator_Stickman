'use strict';
// Сцена из описания: где кот, что рядом, какие слова и на какой секунде. Остальное ставится само и в каждой сцене по-своему
// (от её имени): дыхание, моргание, взгляд на предмет, тени, подскок, вылет предметов, дрейф камеры, дрожь на ударе.
//   scena('s1', 0, 2.4, {…}) отдаёт готовую строку для PL. Точки — кадр 1920×1080, секунды — время ролика.
//   fon   'bel' (сам) | 'stol' стол сверху | 'komnata' комната с ноутбуком (ekran — что на нём) | картина владельца ('z_kof', 'k_noch'…) | function(c,T)
//   kam   [[сек,[x,y,z]],…] — ключи камеры; без него медленный наезд или отъезд;  udar [сек,…] — кадр вздрагивает
//   kot   {n поза, x, y низ, rost высота, r наклон, ot откуда 'l r d u pop', t когда, do_ когда уходит, kuda, pryg [сек,…],
//          xy function(T) → [x, y пола, насколько поднят 0…1, наклон]: кот идёт и прыгает по своему пути;
//          gl взгляд: 'z' зритель | номер предмета | [x,y] | [[сек, цель],…], ogon 'n z g' или [[сек,'z'],…], pozy [[сек, поза, рост?],…]} или список котов
//   p     предметы: {n имя из набора или d function(c,T) вокруг 0,0; x, y, h высота или w ширина, r, t, ot, do_, kuda, pryg, kach 0…1,
//          stoit:1 — стоит, y это низ; sloi, nad function(c,T)};  zad:1 — позади кота
//   nad   [[слова, x, y, кегль, {…}],…] как zag();  ruka [[текст, x, y, кегль, сек, {…}],…] как pometka()
//   pod, dop  function(c,T) — своё рисование под котом и поверх;  sloi — слои для него
//   rovno 1 — размеры важны по смыслу (ступенька по грудь, блок выше кота): razmer.js такую сцену не трогает, в остальных кот и вещи сами
//          вырастают, пока есть место
//   zv    звуки событий: [[секунда пика, звук, зачем], …], полностью [секунда, звук, дБ к речи, обрезать, зачем]. Имена — assets/sfx/reels/library.json.
//         То же поле есть у шаблонов SH.*; у сцен из L05 звуки приходят сами. Всё остальное о звуке — zvuk.py
const M=require('./mir.js'),P=require('./priemy.js');require('./veshchi.js');
const {createCanvas,cx,W,H,TAU,clamp,lerp,u,ss,eo,ei,back,spr,sprs,hash,noise,kf,IMG,POZ,GLAZ,zrach,dalko,zt,kam,naezd,pic,kot,bel,ten,shtr,komnata,iskat}=M;
const zerno=s=>{let h=7;for(const a of s)h=(h*31+a.charCodeAt(0))%9973;return h};
const KT=M.semya;
// ---------- взгляд: где зрачки нарисованы и сколько у них места в глазу; цель — точка кадра или 'z' (на зрителя)
function vzglyad(n,x,y,s,r,cel){const G=GLAZ[n],Z=zrach(n),p=POZ[n],zk=p.zk||.86;if(!Z)return null;if(cel==='z'&&p.vz)return G.map(()=>[0,0]);let vx=0,vy=.12;if(cel!=='z'){const dx=cel[0]-x,dy=cel[1]-y,X=(dx*Math.cos(r)+dy*Math.sin(r))/s+p.ax,Y=(dy*Math.cos(r)-dx*Math.sin(r))/s+p.ay,ex=G.reduce((a,e)=>a+e[0],0)/G.length,ey=G.reduce((a,e)=>a+e[1],0)/G.length,L=Math.hypot(X-ex,Y-ey)||1,k=Math.min(1,L/(G[0][2]*3.2));vx=(X-ex)/L*k;vy=(Y-ey)/L*k}
 return Z.map(z=>{if(!z)return [0,0];const t=dalko(z,vx,vy)*zk;return [z.c[0]+vx*t-z.x,z.c[1]+vy*t-z.y]})}
// моргания сцены: раз в 2–4 секунды, иногда двойное, и при переводе взгляда
const morg=(q,a,b,gl)=>{const L=[];let t=a+.5+1.3*hash(q);for(let i=0;t<b;i++){L.push([t,.05+.02*hash(q+i)]);if(hash(q*3+i*7)<.2)L.push([t+.26,.05]);t+=2+2.1*hash(q+i*5.3)}for(const [t_] of gl.slice(1))L.push([t_-.02,.04]);return L};
// ---------- приход и уход: сдвиг [x,y], масштаб и насколько поднят над полом
const SB={l:[-1,0],r:[1,0],d:[0,1],u:[0,-1]};
function hod(o,T,x,y,w,h){let X=0,Y=0,m=1,vis=0;const t=o.t??-9;if(o.ot&&T<t)return null;
 if(o.ot=='pop')m=back(u(T,t,t+.24),1.7);else if(o.ot=='u'){const d=T-t,p=.24;if(d<p){Y=-(y+h*.2)*(1-(d/p)**2);vis=1-(d/p)**2}else{const e=d-p,b=Math.max(0,Math.sin(e/.26*Math.PI))*Math.exp(-e*7)*(e<.52?1:0);Y=-h*.13*b;vis=b*.4}}
 else if(o.ot){const e=back(u(T,t,t+(o.za||.34)),1.2),[a,b]=SB[o.ot],D=o.ot=='l'?x+w*.6:o.ot=='r'?W-x+w*.6:H-y+h*1.05;X=a*D*(1-e);Y=b*D*(1-e)}
 if(o.do_&&T>o.do_){const e=ei(u(T,o.do_,o.do_+.26));if(e>=1)return null;const k=o.kuda||'d';if(k=='pop')m*=1-e;else{const [a,b]=SB[k];X+=a*(k=='l'?x+w*.6:W-x+w*.6)*e;Y+=b*(k=='u'?y+h:H-y+h*1.05)*e}}
 for(const q of o.pryg||[])Y-=(o.vpr||.05)*h*Math.max(0,Math.sin(Math.PI*u(T,q,q+.3)));return{X,Y,m,vis}}
const poT=(L,T)=>{let r=L[0][1],t=-9,p=r;for(const q of L)if(T>=q[0]){p=r;r=q[1];t=q[0]}return[r,t,p]};
// ---------- предмет
function predmet(c,T,o){const im=o.n?IMG[o.n]:null;if(o.n&&!im)throw Error('нет слоя '+o.n);const w=o.w||(o.h&&im?o.h*im.width/im.height:im?im.width*.5:400),h=o.h||(im?w*im.height/im.width:400),q=hod(o,T,o.x,o.y,w,h);if(!q)return;const x=o.x+q.X,y=o.y+q.Y,r=(o.r||0)+(o.kach||0)*(.05*Math.sin(T*2.1+o.x)+.02*noise(T*1.3,o.x|0))+(o.ot=='u'&&T-o.t>.24?.04*sprs(T-o.t-.24,3,8):0)+(o.drozh&&T>o.drozh[0]&&T<o.drozh[1]?.02*Math.sin(T*70):0);
 if(o.stoit)ten(c,x,o.y-2,w*.44*(1-.3*q.vis),Math.max(9,w*.055),.34*(1-.6*q.vis)*Math.min(1,q.m));c.save();c.translate(x,y);if(r)c.rotate(r);if(q.m!==1)c.scale(q.m,q.m);if(o.a!=null)c.globalAlpha*=typeof o.a=='function'?o.a(T):o.a;
 if(o.d)o.d(c,T);else{if(!o.stoit&&o.ten!==0){const z=zt(c);c.save();c.shadowColor='rgba(74,44,32,.3)';c.shadowBlur=20*z;c.shadowOffsetX=6*z;c.shadowOffsetY=14*z;pic(c,o.n,-w/2,-h/2,w,h);c.restore()}else pic(c,o.n,-w/2,o.stoit?-h:-h/2,w,h)}
 if(o.nad)o.nad(c,T);c.restore();if(o.ot=='u'&&o.stoit){const k=u(T,o.t+.22,o.t+.5);for(const s of [-1,1])shtr(c,x+s*w*.5,o.y-8,14,90,4,Math.PI*(s<0?.98:-.32),Math.PI*(s<0?1.32:.02),k,9,s+3)}}
// ---------- кот
// где кот в секунду T: поза, место, размер. Отдельно от рисования: по ней же считается точка лапы
function gde(T,o,S){const rz=S.rz?S.rz(o):[0,0,1],dx=(S.dx.get(o)||0)+rz[0];if(o.xy){const [X,Y,v=0,r=0]=o.xy(T);o={...o,xy:null,x:X,y:Y,_v:v,_h:v*(o.vp??.3)*(o.rost||700),r:(o.r||0)+r}}const pz=o.pozy?poT([[-9,o.n],...o.pozy],T):[o.n,-9],n=pz[0],p=POZ[n];if(!p)throw Error('нет позы '+n);const rs=(o.pozy||[]).find(q=>q[0]==pz[1]),s=(rs&&rs[2]||o.rost||700)/p.ay*rz[2],im=IMG[n],w=im.width*s,h=p.ay*s,y0=(o.y??1010)+rz[1],q=hod(o,T,o.x,y0,w,h);if(!q)return null;const hp=pz[1]>0?M.hop(T,pz[1],30):{y:0},x=o.x+q.X+dx,y=y0+q.Y+hp.y-(o._h||0),vis=Math.max(q.vis,o._v||0),r=(o.r||0)+.012*Math.sin(T*1.7+S.q),sm=s*q.m;return{o,n,p,s,w,h,x,y,y0,r,vis,sm,q}}
// где в секунду T поднятая лапа кота этой сцены: ch — 'p' правая на экране, 'l' левая; i — который кот. К ней вяжут нитку, верёвку, вещь. Кота нет — null
const LAP=require('../library/nabor/ladoni.json');
M.lapka=(T,ch='p',i=0)=>{const S=M.SC,g=S&&S.K[i]?gde(T,S.K[i],S):null;if(!g)return null;const a=(LAP[g.n]||{})[ch];if(!a)throw Error(`lapka: у позы «${g.n}» нет поднятой лапы ${ch=='p'?'справа':'слева'}. Есть: ${Object.keys(LAP).filter(n=>LAP[n][ch]).join(', ')}`);const X=(a[0]-g.p.ax)*g.sm,Y=(a[1]-g.p.ay)*g.sm;return[g.x+X*Math.cos(g.r)-Y*Math.sin(g.r),g.y+X*Math.sin(g.r)+Y*Math.cos(g.r)]};
function kotik(c,T,o_,S){if(M.FL.bezk>=1)return;const g_=gde(T,o_,S);if(!g_)return;const {o,n,p,s,w,x,y,y0,r,vis,sm,q}=g_;
 if(o.ten!==0)ten(c,x,y0-4,w*.36*(1-.25*vis),Math.max(12,w*.036),.32*(1-.6*vis)*Math.min(1,q.m)*(1-M.FL.bezk));
 const cel=g=>{if(typeof g=='number'&&!S.p[g])throw Error(`gl: ${g} — кот смотрит на предмет № ${g}, а предметов ${S.p.length} (счёт с нуля)`);return g==='z'?'z':typeof g=='number'?[S.p[g].x,S.p[g].stoit?S.p[g].y-(S.p[g].h||300)/2:S.p[g].y]:typeof g=='function'?g(T):g},GL=S.gl(o);let zr=o.zr?o.zr(T):undefined;
 if(!zr&&GL.length&&GLAZ[n]){let i=GL.length-1;while(i>0&&T<GL[i][0])i--;const a=vzglyad(n,x,y,s,r,cel(GL[i][1]));if(a){const b=i?vzglyad(n,x,y,s,r,cel(GL[i-1][1])):a,k=eo(u(T,GL[i][0],GL[i][0]+.12)),d=GLAZ[n][0][2]*.022;zr=a.map((v,j)=>[lerp(b[j][0],v[0],k)+d*noise(T*1.3,S.q),lerp(b[j][1],v[1],k)+d*noise(T*1.1,S.q+5)])}}
 const og=typeof o.ogon=='string'||!o.ogon?{[o.ogon||'n']:1}:(()=>{const [a,t,b]=poT([[-9,o.ogon[0][0]>S.t0+.05?'n':o.ogon[0][1]],...o.ogon],T),k=ss(u(T,t,t+.35));return a==b?{[a]:1}:{[a]:k,[b]:1-k}})();
 kot(c,n,{x,y,s:sm,T,r,zr,ml:o.ml||S.ml(o),hv:o.hv||0,uh:o.uh,gr:o.gr?o.gr(T):p.telo?M.R*(2.2*Math.sin(T*TAU/2.9+S.q)+.8*noise(T*.8,S.q)):0,og:o.og===0||!(p.hv||p.telo)?null:{h:o.ogh||.15,st:og},nad:o.nad?g=>o.nad(g,T):undefined})}
// ---------- сцена сама следит, чтобы край кадра не резал кота и чтобы надпись успели прочесть (02.01: в черновике ролика это было 8 и 6 замечаний).
// Правит только то, что иначе назовёт ошибкой проверка, остальное остаётся как написано. Так и задумано — rolik.json: kray, nadpisi
const MYAG=(m,k,dy=0)=>[lerp(W/2,m[0],k),lerp(H/2,m[1],k)+dy,1+(m[2]-1)*k,(m[3]||0)*k],RK={};
const ramka=n=>{if(RK[n])return RK[n];const L=M.kletki(n,n,POZ[n]),X=L.map(q=>q[0]),Y=L.map(q=>q[1]);return RK[n]=L.length?[Math.min(...X),Math.min(...Y),Math.max(...X),Math.max(...Y)]:[0,0,0,0]};
// на сколько точек кот вышел за край кадра при камере m; 0 — целиком внутри или ушёл больше чем наполовину (уходит совсем)
const vyshel=(g,m)=>{const [a,b,c,d]=ramka(g.n),z=m[2]*g.sm,w=(c-a)*z,X=W/2+(g.x-m[0])*m[2],Y=H/2+(g.y-m[1])*m[2],l=-(X+(a-g.p.ax)*z),p=X+(c-g.p.ax)*z-W,v=-(Y+(b-g.p.ay)*z),L=Math.max(l,p,v);return !w||(d-b)*z<170||Math.max(l,p)>w*.45||v>(d-b)*z*.45?[-99,0]:[L,L==l?1:L==p?-1:0]};
// сколько ещё стоит дописанное слово, если писать с секунды t по dt на букву, и как успеть: писать быстрее, не хватило — начать раньше слова, до 0,35 с
const uspet=(t,n,dt,kon,t0)=>{const ost=(t,dt)=>kon-t-(n-1)*dt-.08;if(ost(t,dt)>=.33)return null;dt=Math.min(dt,Math.max(.012,(kon-.6-t)/Math.max(1,n-1)));return[ost(t,dt)>=.5?t:Math.max(t-.35,t0+.03,Math.min(t,kon-.6-(n-1)*dt)),dt]};
function poprav(S,o,KM,kamera,kart,imya){const {t0,t1,K}=S,R={k:1,dy:0,nad:o.nad||[],ruka:o.ruka||[]},kon=Math.min(M.SDV.kon[imya]??t1,t1);
 R.ruka=R.ruka.map(e=>{const s=[].concat(e[0]),f=e[5]||{};if(s.some(l=>M.SDV.nadp[l]))return e;const q=uspet(e[4],s.reduce((a,l)=>a+l.length,0),f.dt||.03,Math.min(kon,f.do_??1e9),t0);return q?[...e.slice(0,4),q[0],{...f,dt:q[1]}]:e});
 R.nad=R.nad.map(e=>{const L=Array.isArray(e[0][0][0])?e[0]:[e[0]],f=e[4]||{},k=Math.min(kon,f.do_??1e9);if(M.SDV.nadp[L.map(l=>l.map(p=>p[0]).join(' ')).join(' / ')]||k-Math.max(...L.flat().map(p=>p[1]))-.1>=.33)return e;return[L.map(l=>l.map(([s,t])=>[s,t>k-.62?Math.max(t-.35,t0,k-.62):t])),...e.slice(1)]});
 if(M.SDV.kray[imya])return R;const TT=[];for(let t=t0+.05;t<kon;t+=.25)TT.push(t);const im=kart&&IMG[kart],KT_=[...K.map(k=>T=>gde(T,k,S)),...(im&&POZ[kart]?[()=>({n:kart,p:POZ[kart],sm:W/im.width,x:W/2,y:H})]:[])];
 // режет дольше полсекунды подряд: самый большой выход за край за это время, или null
 const rezhet=(f,k,por)=>{let n=0,h=null,r=null;for(const T of TT){const g=f(T),[v,zn]=g?vyshel(g,MYAG(kamera(T),k,R.dy)):[-99,0];if(v>por){n++;if(!h||v>h[0])h=[v,zn]}else{n=0;h=null}if(n>2&&(!r||h[0]>r[0]))r=h}return r};
 // порядок: кот отступает от края, до 90 точек; в картинке владельца камера поднимается к его ушам; не хватило — наезд мягче, ровно настолько, насколько нужно
 KT_.forEach((f,i)=>{const r=rezhet(f,1,10);if(!r)return;const kot_=K[i],podbor=()=>{for(let k=20;k>=0;k--)if(!rezhet(f,k/20,-4))return k/20;return null};
  if(kot_&&!kot_.xy&&r[1])S.dx.set(kot_,r[1]*Math.min(90,r[0]+14));else if(!kot_&&!r[1])R.dy=-Math.max(0,Math.min(r[0]+14,...TT.map(T=>{const m=kamera(T);return m[1]-H/2/m[2]-(H-im.height*W/im.width)})));
  let k=podbor();if(k===null&&kot_&&S.dx.has(kot_)){const q=rezhet(f,0,-4);S.dx.set(kot_,S.dx.get(kot_)+q[1]*(q[0]+14));k=podbor()}if(k===null){S.dx.delete(kot_);if(!kot_)R.dy=0}else R.k=Math.min(R.k,k)});
 return R}
// ---------- сцена целиком
function scena(imya,t0,t1,o){const q=zerno(imya),K=[].concat(o.kot||[]),PR=o.p||[],napr=hash(q)<.5?1:-1,glK=new Map(),mlK=new Map();
 const S={q,t0,t1,p:PR,K,dx:new Map(),gl:k=>{if(!glK.has(k)){const g=k.gl===undefined?(PR.length?0:'z'):k.gl;glK.set(k,Array.isArray(g)&&Array.isArray(g[0])?g:[[t0-1,g]])}return glK.get(k)},ml:k=>{if(!mlK.has(k))mlK.set(k,morg(q+K.indexOf(k)*11,t0,t1,S.gl(k)))
  return mlK.get(k)},rz:k=>RZ('кот',K.indexOf(k))||[0,0,1]};
 // размеры, которые подобрал razmer.js, и учёт для него: где стоит каждый кот и каждая вещь
 const RZ=(v,i)=>(M.SDV.R[imya]||{})[v+' '+(i+1)],elem=(c,v,i,x,y,f)=>{const k=`${imya} ${v} ${i+1}`,U=M.UCH;if(U.NET&&U.NET.has(k))return;if(U.EL&&c.canvas===U.K){const m=c.getTransform();U.EL.push([k,m.a*x+m.c*y+m.e,m.b*x+m.d*y+m.f,Math.hypot(m.a,m.b)])}f()},
  kot_=(c,T,k)=>{const g=M.UCH.EL&&gde(T,k,S);elem(c,'кот',K.indexOf(k),g?g.x:0,g?g.y0:0,()=>kotik(c,T,k,S))},
  veshch=(c,T,e)=>{const i=PR.indexOf(e),z=RZ('вещь',i);elem(c,'вещь',i,e.x,e.y,()=>{if(!z)return predmet(c,T,e);c.save();c.translate(e.x+z[0],e.y+z[1]);c.scale(z[2],z[2]);c.translate(-e.x,-e.y);predmet(c,T,e);c.restore()})};
 const KM=o.kam||(napr>0?[[t0,[960,540,1]],[t1,[960,530,1.045]]]:[[t0,[960,532,1.045]],[t1,[960,540,1]]]),kart=typeof o.fon=='string'&&!['bel','stol','komnata'].includes(o.fon)?o.fon:null;
 const kamera=T=>{let i=1;while(i<KM.length-1&&T>=KM[i][0])i++;const a=KM[i-1]||KM[0],b=KM[i]||a;return naezd(a[1],b[1],(b[2]||(KM.length>2?ss:x=>x))(u(T,a[0],b[0])))};let PO=null;
 const ris=(c,T)=>{bel(c);PO=PO||poprav(S,o,KM,kamera,kart,imya);const m=PO.k<1||PO.dy?MYAG(kamera(T),PO.k,PO.dy):kamera(T),d=(o.udar||[]).reduce((s,t)=>s+(T>t?spr(T-t,8,9)*12:0),0);c.save();kam(c,m[0],m[1]+d,m[2],m[3]||0);
  if(typeof o.fon=='function')o.fon(c,T);else if(kart){const im=IMG[kart],s=W/im.width;if(POZ[kart])kot(c,kart,{x:W/2,y:H,s,T,dyh:0,ml:morg(q,t0,t1,[]),og:POZ[kart].hv&&o.og!==0?{h:o.ogh||.07,st:o.ogon||'n'}:null});else{const h=W*im.height/im.width;pic(c,kart,0,Math.min(0,H-h),W,h)}}
  else if(o.fon=='stol')pic(c,'stol_sverhu',-294,-166);else if(o.fon=='komnata'){c.save();c.scale(W/3344,W/3344);komnata(c,o.ekran?g=>o.ekran(g,T):null,{});c.restore()}
  if(o.pod)o.pod(c,T);for(const e of PR)if(e.zad)veshch(c,T,e);for(const k of K)if(k.zad)kot_(c,T,k);for(const e of PR)if(!e.zad&&!e.pered)veshch(c,T,e);for(const k of K)if(!k.zad)kot_(c,T,k);for(const e of PR)if(e.pered)veshch(c,T,e);if(o.dop)o.dop(c,T);c.restore();
  for(const e of PO.nad)P.zag(c,T,...e);for(const e of PO.ruka)P.pometka(c,T,...e)};
 // сцена внутри другой сцены берёт свои сдвиги надписей, а не чужие, и её слова — часть рисунка
 const fn=(c,T)=>{const p=M.SDV.im,v=M.SC;M.SDV.im=imya;M.SC=S;try{v?M.vnutri(()=>ris(c,T)):ris(c,T)}finally{M.SDV.im=p;M.SC=v}};
 fn.rz={kotov:K.length,veshchey:PR.length,stoit:PR.map(e=>e.stoit?1:0),mozhno:!o.rovno&&!K.some(k=>k.rovno)&&(!o.fon||o.fon=='bel')};
 const L=[...(o.sloi||[]),...(o.fon?.sl||[]),...K.flatMap(k=>[k.n,...(k.pozy||[]).map(p=>p[1])]).flatMap(KT),...PR.flatMap(e=>[...(e.n?[e.n]:[]),...(e.sloi||[])]),...(kart?KT(kart):[]),...(o.fon=='stol'?['stol_sverhu']:[]),...(o.fon=='komnata'?['komn','stena','nb_pered']:[]),'bumaga'];if(K.length||kart)L.push('ogon_n','ogon_z','ogon_g');
 return so_zvukom([t0,imya,fn,[...new Set(L)].filter(iskat)],o)}
// звуки едут вместе со сценой: сдвинули её — сдвинулись и они
const so_zvukom=(q,o)=>{if(o&&o.zv)q[2].zv=o.zv.map(z=>typeof z[2]=='string'?[z[0],z[1],null,null,z[2]]:z);return q};
// черновик: сцену предложил novyy.js, и её ещё никто не решил. Пока такие есть, sobrat.py ролик не собирает; написал свою — ch() убрать
const ch=q=>{q[2].cher=true;return q};
module.exports={ch,so_zvukom,scena,predmet,kotik,vzglyad,morg,hod,KT,zerno};
