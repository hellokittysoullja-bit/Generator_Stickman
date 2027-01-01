'use strict';
// Готовые виды сцен: объяснение, исследование, график, было — стало, список, отсчёт, телефон от первого лица. Каждый отдаёт строку для PL:
//   const {scena}=require('…/scena.js'),SH=require('…/shablony.js'); PL.push(SH.statya('s7',30.2,34.8,{ist:'ward2017',kto:'uf_n',nad:'ИССЛЕДОВАНИЕ 2017',t:31.1}))
// Всё, что понимает scena() (kot, p, nad, ruka, kam, udar, dop), можно добавить и здесь: своё главнее. Как выглядит каждый — primer/SHABLONY.jpg
const M=require('./mir.js'),P=require('./priemy.js'),D=require('./detali.js'),{scena,zerno}=require('./scena.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,ei,io,back,spr,sprs,hash,kf,IMG,kam,naezd,pic,ten,shtr,lin_,put,akv,TU,krP,tel,lenta,derzh,SLT,SLD,budil,cifer,vremya}=M;
const {zag,klet,pirog,stolb,grafik,termo,lyudki,shkala,statya,stroki,poloska,kartochka,vedushchiy,strelka}=P,{bukvy,galka,glUch}=D;
const KR='#e2433f',ZE='#2fa84f',OR='#ff9d4d',SI='#5b9bf0',ZH='#ffd35c',CV=[OR,SI,'#7ed67a',ZH,'#c58bff'];
const slozh=(a,b)=>{const r={...a,...b};for(const k of ['p','nad','ruka','sloi','udar'])if(a[k]||b[k])r[k]=[...(a[k]||[]),...(b[k]||[])];return r};
const bezk=o=>{const r={...o};delete r.kot;return r};
// кегль, при котором строка влезает в ширину w
const vlez=(s,z,w)=>Math.min(z,Math.floor(z*w/P.shir(s,z+'px Ruka800')));
const st=(s,n)=>{const [a,b]=String(s).split('|');return b?[a.trim(),b.trim()]:n?[a]:a};
// зелёная или белая надпись из строки: слова раскладываются по секундам t, t+шаг…
const slova=(s,t,sh=.24)=>{const L=String(s).split('|').map(l=>l.trim().split(/\s+/));let i=0;const T_=Array.isArray(t)?t:null;const R=L.map(l=>l.map(w=>[w,T_?T_[Math.min(i++,T_.length-1)]:t+(i++)*sh]));return R.length>1?R:R[0]};
// лист в клетку справа, кот слева смотрит на него; ris(c,T,w,h) рисует на листе
const nalist=(imya,t0,t1,o,ris,z={})=>{const q=zerno(imya),nl=hash(q+2)<.5,w=z.w||1130,h=z.h||800,X=o.sprava===false||(o.sprava===undefined&&nl)?660:1290,kx=X>960?330:1508;
 return scena(imya,t0,t1,slozh({kot:o.kot===null?[]:{n:o.poza||(kx<960?'k_pech':'kot_kosit'),x:kx,y:1012,rost:kx<960?520:500,gl:[X,540],...(o.kot||{})},p:[{x:X,y:548,w,h,r:X>960?.02:-.022,ot:X>960?'r':'l',t:t0+.02,zad:1,d:(c,T)=>klet(c,0,0,w,h,0,{len:['r','g','s','zh'][q%4],d:g=>ris(g,T,w,h)})}]},bezk(o)))};
const SH={
 // кот-ведущий перед размытой сценой: scn(c,T) — сцена позади (обычно прошлая), nad — слова рядом. Кот один и тот же — наша кукла.
 // Сначала кот на чистом фоне, слова — когда сел (t0+1,4); слишком длинная строка сама станет мельче, чтобы не упереться ни в край, ни в кота. На словах nad кивает и смотрит на них, на «?» наклоняет голову
 govorit:(n,t0,t1,o)=>{if(o.poza||o.pozy)throw Error(`${n}: ведущий — только наша кукла, poza и pozy здесь не бывает`);const sl=o.nad?(o.t?slova(o.nad,o.t):o.nad):null,vr=L=>L.flatMap(q=>Array.isArray(q[0])?vr(q):[q[1]]),ts=sl?vr(sl):[],x=o.x??(hash(zerno(n))<.6?1230:520),R=o.rost||800,sv=x>800?[44,x-.46*R-30]:[x+.66*R+30,W-44],nx=o.nx??(sv[0]+sv[1])/2,ny=o.ny??420,kg=sl?Math.min(o.kg||118,Math.floor(2*Math.min(nx-sv[0],sv[1]-nx)/P.zagW(sl,1,o.cv))):0;
  // sv — чистое место сбоку от куклы: от края кадра до меха, а где хвост с пламенем — до них. Строка встаёт в его середину и не бывает шире
  if(sl&&kg<60)throw Error(`${n}: строка «${o.nad}» не помещается рядом с котом — разбей её на строки знаком | или сократи`);
  if(ts.length&&ts[0]<t0+P.SEL+.3)throw Error(`${n}: слова ведущего (${ts[0]}) раньше, чем кот сел, — не раньше ${(t0+P.SEL+.3).toFixed(2)}`);
  const vzg=o.vzg||(ts.length?[[t0,'z'],[ts[0]-.06,[nx,ny]],[ts[0]+.75,'z']]:undefined),vopros=o.vopros??(/\?/.test(JSON.stringify(sl||''))?ts[ts.length-1]:undefined);
  return[t0,n,(c,T)=>vedushchiy(c,T,t0-.05,o.do_||t1+1,o.scn,{x,y:o.y,rost:o.rost,kiv:o.kiv||ts,vopros,vzg,ogon:o.ogon,nad:sl?g=>zag(g,T,sl,nx,ny,kg,{cv:o.cv}):undefined}),[...(o.sloi||[]),'ogon_n',...M.semya('kot_ved')]]},
 // исследование: карточка с настоящим названием статьи, рядом учёная или кот; nad — «ИССЛЕДОВАНИЕ 2017»
 statya:(n,t0,t1,o)=>scena(n,t0,t1,slozh({kot:o.kot===null?[]:o.kto?[]:{n:o.poza||'kot_dumaet',x:1560,y:1012,rost:640,gl:[620,600]},p:[...(o.kto=='uf_n'?[{x:1560,y:1390,w:560,h:1300,ot:'r',t:t0+.05,sloi:['uf_n','zru_l','zru_r'],d:(c,T)=>{c.rotate(.012*Math.sin(T*1.5));c.scale(.72,.72);pic(c,'uf_n',-440,-1870);glUch(c,kf(T,[[t0,[-.9,.1]],[(o.t??t0+.5)+1.1,[-.9,.1]],[(o.t??t0+.5)+1.22,[0,.05],eo]]))}}]:o.kto?[{n:o.kto,x:1560,y:1090,h:900,stoit:1,ot:'r',t:t0+.05}]:[]),{x:700,y:640,w:1240,h:620,r:-.02,ot:'l',t:t0+.08,za:.4,d:(c)=>statya(c,o.ist,0,0,o.s||.82,0,{vid:o.vid||'stopka'})}],nad:o.nad?[[slova(o.nad,o.t??t0+.5),700,190,o.kg||(o.kto?92:104),{cv:o.cv}]]:[],kam:[[t0,[960,540,1]],[t1,[930,560,1.05]]]},{...o,nad:undefined})),
 // слова из статьи: страница, по строке идёт маркер, снизу от руки — перевод
 citata:(n,t0,t1,o)=>{const L=o.perevod?[].concat(st(o.perevod,1)):[],z=o.kg||86,h=L.length*z*1.1+70,tp=o.tp??t0+1;return[t0,n,(c,T)=>{c.fillStyle='#f4f1ea';c.fillRect(0,0,W,H);c.save();kam(c,960,540,1+.035*u(T,t0,t1));stroki(c,o.ist,o.mark,ss(u(T,o.t??t0+.3,o.t2??t0+1.5)),{y:o.y||430,s:o.s||1.04,r:-.008,chisto:L.length?(380-h/2)/1.035+540:0,chk:u(T,tp-.1,tp+.1)});c.restore();if(L.length){c.save();const k=back(u(T,tp-.1,tp+.16),1.4);if(k>0){const w=Math.max(...L.map(s=>P.shir(s,z+'px Ruka800')))+120;c.translate(960,930);c.rotate(-.012);c.scale(k,k);c.shadowColor='rgba(74,44,32,.35)';c.shadowBlur=30;c.shadowOffsetY=14;put(c,M.ugl(-w/2,-h/2,w,h,16));c.fillStyle='#fff7dd';c.fill();c.shadowColor='transparent';lin_(c,M.ugl(-w/2,-h/2,w,h,16),7,TU,3,true);L.forEach((s,i)=>bukvy(c,s,0,-h/2+35+z*.84+i*z*1.1,z,T,tp,{ob:0}))}c.restore()}},['bumaga']]},
 // доля круга: A [[доля, 'подпись', сек, цвет],…]
 krug:(n,t0,t1,o)=>nalist(n,t0,t1,o,(g,T,w,h)=>{const r=h*.35,X=w*.36,Y=h*.54;pirog(g,X,Y,r,o.A.map(([d,,t,col],i)=>[d,col||CV[i%5],ss(u(T,t,t+.55))]),u(T,t0+.2,t0+.6),{w:10});if(o.zg)bukvy(g,o.zg,w*.5,h*.14,vlez(o.zg,62,w-160),T,t0+.35,{ob:0});o.A.forEach(([,s,t,col],i)=>s&&P.pometka(g,T,st(s,1),w*.68,h*(.36+i*.26),60,t+.25,{al:'l',ob:0,col:col||CV[i%5]==ZH?TU:CV[i%5]}))}),
 // столбики: B [[высота 0…1, 'подпись', сек, цвет],…]
 stolbiki:(n,t0,t1,o)=>nalist(n,t0,t1,o,(g,T,w,h)=>{if(o.zg)bukvy(g,o.zg,w*.5,h*.14,vlez(o.zg,64,w-160),T,t0+.3,{ob:0});stolb(g,T,w*.1,h*.84,w*.8,h*.62,o.B.map(([d,s,t,col],i)=>[d,col||CV[i%5],s,t]),{z:48})}),
 // линия: P [[0…1, 0…1],…]; oy, ox — подписи осей
 liniya:(n,t0,t1,o)=>nalist(n,t0,t1,o,(g,T,w,h)=>{if(o.zg)bukvy(g,o.zg,w*.5,h*.13,vlez(o.zg,62,w-160),T,t0+.3,{ob:0});grafik(g,T,w*.12,h*.84,w*.76,h*.58,o.P,o.t??t0+.6,o.t2??t0+1.8,{col:o.col||KR,zal:'rgba(240,86,79,.16)'});if(o.ox)bukvy(g,o.ox,w*.5,h*.955,44,T,t0+.6,{ob:0})}),
 // градусник рядом с котом: K — ход столбика [[сек, 0…1],…]
 gradusnik:(n,t0,t1,o)=>scena(n,t0,t1,slozh({kot:{n:o.poza||'k_zaval',x:660,y:1012,rost:760,gl:[1300,500]},p:[{x:1330,y:900,w:260,h:900,ot:'d',t:t0+.1,d:(c,T)=>termo(c,0,0,560,kf(T,o.K),{r:78,col:o.col})}],ruka:o.podp?[[st(o.podp,1),1660,460,66,o.t??t0+.6,{al:'c',ob:0}]]:[]},o)),
 // люди из N: сколько из них; n в ряд, m рядов, kto — номера тех, кто другой
 iz:(n,t0,t1,o)=>scena(n,t0,t1,slozh({kot:[],dop:(c,T)=>lyudki(c,T,960,o.y||610,o.n||10,o.m||3,o.sh||150,o.s||1.25,o.t??t0+.8,o.d||1,o.kto||[],{tp:t0+.05,tb:o.tb,col:o.col}),nad:o.nad?[[slova(o.nad,o.tn??t0+.4),960,210,o.kg||118,{cv:o.cv}]]:[]},{...o,nad:undefined})),
 // шкала времени: F [[0…1,'слова',сек,'v|n'],…]; K — закраска [[сек, 0…1],…]
 shkala:(n,t0,t1,o)=>scena(n,t0,t1,slozh({kot:{n:o.poza||'kot_dumaet',x:o.kx||420,y:1012,rost:520,gl:[1100,330]},dop:(c,T)=>shkala(c,T,260,o.y||330,1400,o.F.map(([q,s,t,g],i)=>[q,s,['#fff3d6','#ffd9c9','#dbe6ff','#e3f6dc'][i%4],t,g||(i%2?'n':'v')]),kf(T,o.K),{t0:t0+.05,h:36})},o)),
 // было и стало: две живые карточки; A и B — function(c,T) сцен, podp — 'залипал|перестал', t — [сек, сек]
 bylo:(n,t0,t1,o)=>{const [a,b]=st(o.podp);return[t0,n,(c,T)=>{M.bel(c);const t=o.t||[t0+.1,t0+1];c.save();kam(c,960,540,1+.03*u(T,t0,t1));[[o.A,500,t[0],a,KR,-.045,'r'],[o.B,1420,t[1],b,ZE,.035,'g']].forEach(([f,x,tt,s,col,r,l])=>{const k=back(u(T,tt-.05,tt+.28),1.2);if(k<=0)return;kartochka(c,T,g=>f(g,T),x<960?lerp(-700,x,k):lerp(2620,x,k),530,790,r*(1+2*(1-k)),{len:l,d:(g,w,h,p)=>{const z=vlez(s,p*.72,w-50);bukvy(g,s,0,h/2+p*.5+z*.24,z,T,tt+.2,{ob:0,col})}})});if(o.nad)zag(c,T,slova(o.nad,o.tn??t0+.3),960,130,104,{cv:o.cv});c.restore()},[...(o.sloi||[]),'bumaga']]},
 // телефон от первого лица: лента, экран ekran(g,T) — свой; sw — когда смахнули
 telefon:(n,t0,t1,o)=>scena(n,t0,t1,slozh({fon:o.fon||'bel',kot:[],p:[{x:o.x||960,y:o.y||600,w:500,h:1100,ot:'d',t:o.vhod??t0-.02,d:(c,T)=>{const s=o.s||1.12,sw=o.sw||[t0+.7,t0+1.6,t0+2.4],kv=sw.reduce((a,t)=>a+Math.max(0,Math.sin(Math.PI*u(T,t-.14,t+.12))),0);tel(c,0,0,s,.012*Math.sin(T*2.2),g=>o.ekran?o.ekran(g,T):lenta(g,T,sw,{i0:o.i0||zerno(n)%7}),{ten:1});c.save();c.translate(0,-22*kv);derzh(c,0,0,s,0);c.restore()}}],sloi:[...SLT,...SLD,'lp_l','lp_r']},o)),
 // список на листе: S [['дело', сек],…]; галочка — сек2, если есть
 spisok:(n,t0,t1,o)=>nalist(n,t0,t1,{poza:'k_dumal',...o},(g,T,w,h)=>{const z=Math.min(...o.S.map(([s])=>vlez(s,o.kg||70,w-250))),dy=(h-190)/Math.max(3,o.S.length);if(o.zg)bukvy(g,o.zg,w*.5,120,vlez(o.zg,82,w-160),T,t0+.3,{ob:0,col:KR});o.S.forEach(([s,t,tg],i)=>{const y=(o.zg?210:120)+dy*(i+.5);if(T>t-.05){put(g,M.ugl(80,y-40,66,66,12));g.fillStyle='#fff';g.fill();lin_(g,M.ugl(80,y-40,66,66,12),7,TU,i+2,true)}bukvy(g,s,190,y+22,z,T,t,{ob:0,al:'l'});if(tg)galka(g,111,y-9,1.7,ss(u(T,tg,tg+.22)))})},{w:1060,h:860}),
 // отсчёт: большое число в круге тает к нулю, кот ждёт; ot_, do — числа, a…b — секунды
 otschet:(n,t0,t1,o)=>scena(n,t0,t1,slozh({kot:{n:o.poza||'k_zaval',x:520,y:1012,rost:700,gl:[1300,540]},p:[{x:1300,y:540,w:640,h:640,ot:'pop',t:t0+.05,d:(c,T)=>{const a=o.a??t0+.4,b=o.b??t1-.3,k=1-u(T,a,b),r=290;for(let i=0;i<30;i++){const q=i/30,A=-Math.PI/2+q*TAU,on=q<k;lin_(c,[[Math.cos(A)*(r-34),Math.sin(A)*(r-34)],[Math.cos(A)*r,Math.sin(A)*r]],17,TU,i);if(on)lin_(c,[[Math.cos(A)*(r-33),Math.sin(A)*(r-33)],[Math.cos(A)*(r-1),Math.sin(A)*(r-1)]],9,OR,i)}M.nad(c,String(Math.ceil((o.ot_||15)*k+(o.do||0)*(1-k)-.001)),0,92,264,{al:'center',ob:34});if(o.podp)bukvy(c,o.podp,0,r+90,64,T,t0+.5,{ob:0})}}]},o)),
 // картина владельца целиком, живая; свой kam — или медленный наезд к (x,y) до zum (1.12); уши, хвост и огонёк должны остаться в кадре и в конце наезда: смотреть последний кадр сцены
 kartina:(n,t0,t1,o)=>scena(n,t0,t1,{kam:[[t0,[960,540,1]],[t1,[lerp(960,o.x||960,.4),lerp(540,o.y||540,.4),o.zum||1.12]]],kot:[],p:[],...o}),
 // стол сверху: лапа приходит и делает; A — ключи лапы [[сек,[x,y,наклон,поднята 0…1]],…]
 stol:(n,t0,t1,o)=>scena(n,t0,t1,slozh({fon:'stol',kot:[],dop:(c,T)=>{if(o.na)o.na(c,T);if(o.A){const q=kf(T,o.A.map(k=>[k[0],k[1],ss]));M.lapa(c,...q,{s:.8})}},sloi:['lapa_kota']},o)),
};
module.exports={...SH,vlez,slova,slozh,nalist,CV,KR,ZE,OR,SI,ZH};
