'use strict';
// Детали сцен: готовые куски, из которых собираются кадры. Первый параметр c — холст, T — время в секундах, k — ход 0…1.
// Описание каждой — в README.md. Вынуты из сцен L05 без правок.
const M=require('./mir.js'),fs=require('fs'),ZA=require('./podmena.js'),D={};
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,kam,naezd,zt,ogon,dym,zvezda,lin_,ugl,put,akv,txt,pic,kus,mip,kot,hop,bel,svet,ten,shtr,shtrT,nadst,R,TU,X,EW,EH,rolik,lenta,vremya,tel,SLT,SLD,domoy,ikM,znachok,createCanvas,cx,lapa,cifer,strel,budil,konf,derzh,nad,krP,krug3,ovalP,uved,sred,POR,serd}=M;
{ // 0:02–0:14. «Дай мне шесть минут» … «и только из-за телефона»
 // тянучка от экрана A к лапе B: w — толщина, k — уже лопнула 0…1
 function tyan(c,A,B,w,k,q){if(k>=1)return;const e=k>0?ei(k):0,P=[lerp(A[0],B[0],e),lerp(A[1],B[1],e)],dx=B[0]-P[0],dy=B[1]-P[1],L=Math.hypot(dx,dy),pr=Math.hypot(B[0]-A[0],B[1]-A[1]);if(pr<6)return;
 // приклеена: лепёшка на стекле и жгут к лапе; отлипла — круглая капля летит за лапой
 const nx=L>1?-dy/L:0,ny=L>1?dx/L:0,ton=clamp(1.1-pr/330,.26,1),a=[],b=[],n=18,v=k>0?Math.sin(k*9+q)*9*(1-k):0;for(let i=0;i<=n;i++){const t=i/n,h=w*(k>0?lerp(.62,1.05,t)*(1-.5*Math.sin(Math.PI*t)):lerp(1.02,ton,Math.pow(Math.sin(Math.PI*Math.min(1,t*1.02)),.5))),m=v*Math.sin(Math.PI*t);a.push([P[0]+dx*t+nx*(h+m),P[1]+dy*t+ny*(h+m)]);b.push([P[0]+dx*t-nx*(h-m),P[1]+dy*t-ny*(h-m)])}
 const kap=()=>{c.beginPath();if(k>0)c.arc(P[0],P[1],w*.86,0,TAU);else c.ellipse(P[0],P[1]+w*.1,w*1.42,w*1.04,0,0,TAU)},zh=()=>put(c,a.concat(b.slice().reverse()));
 c.lineJoin='round';c.strokeStyle=TU;c.lineWidth=12;if(L>8){zh();c.stroke()}kap();c.stroke();c.fillStyle='#ff9db4';if(L>8){zh();c.fill()}kap();c.fill();
 if(L>40)lin_(c,a.slice(3,n-2).map((p,i)=>[lerp(p[0],b[i+3][0],.3),lerp(p[1],b[i+3][1],.3)]),4.5,'#ffd7e0',q);c.save();c.translate(P[0]-w*(k>0?.3:.62),P[1]-w*(k>0?.34:.34));c.rotate(-.5);c.beginPath();c.ellipse(0,0,w*.3,w*.15,0,0,TAU);c.fillStyle='#fff';c.globalAlpha=.85;c.fill();c.restore()}
 const OW=[504,372];
 const KB=[OW[0]+304,OW[1]+300];
 // окно «Большой проект» с кнопкой «Сдать» на экране ноутбука: нажата в t0, дальше «Проект сдан»
 function sdat(g,T,t0){const zh=T>=t0&&T<t0+.13,go=T>=t0+.13;if(!go){pic(g,'d_sdat0',OW[0],OW[1],960,490);pic(g,zh?'d_kn_sdat1':'d_kn_sdat0',KB[0],KB[1],300,120)}else{const k=u(T,t0+.13,t0+.3),s=k<1?lerp(.86,1,back(k,2.4)):1;g.save();g.translate(OW[0]+480,OW[1]+245);g.scale(s,s);pic(g,'d_sdat1',-480,-245,960,490);g.restore()}}
 // листок отрывного календаря n (1–14) летит: sy — сплющен по высоте
 function listok(c,n,x,y,r,s,sy){c.save();c.translate(x,y);c.scale(1,sy);c.rotate(r);c.scale(s,s);pic(c,'d_l'+n,-160,-185,320,370);c.restore()}
 Object.assign(D,{listokD:listok,sdat,tyan,KB});
}
{ // 0:14–0:36. Шестнадцать часов за ноутбуком, три с половиной — работа, остальное в телефоне; что будет за шесть 
 // кот со спины с отдельной головой: gr — поворот головы в градусах, gx, gy — сдвиг
 const spina=(c,o)=>kot(c,'sp_telo',{...o,uh:null,nad:g=>kot(g,'sp_gol',{x:745+(o.gx||0),y:800+(o.gy||0),s:1,r:(o.gr||0)*Math.PI/180,T:o.T,uh:o.uh,dyh:0})});
 const K7=[2270,412,.62];
 const CP=i=>[1120+(i%8)*226,1092+(i/8|0)*300];
 const T6=i=>20.7+i*.083;
 const TR=[23.4,23.74,24.06];
 const RB=[[935,652],[1160,640],[1385,655],[1600,642]];
 const T8=j=>25.72+j*.074;
 function polov(c,T,x,y,s,r,st,cf){c.save();c.translate(x,y);c.rotate(r);c.beginPath();const Z=[[0,-280],[-16,-220],[14,-170],[-12,-118],[16,-66],[-8,-16],[4,30]].map(p=>[p[0]*s/.33,p[1]*s/.33]);Z.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.lineTo(st*260,60);c.lineTo(st*260,-340);c.closePath();c.clip();budil(c,T,0,0,s,0,{cf});c.restore();c.save();c.translate(x,y);c.rotate(r);lin_(c,[[Z[1][0]*.2+4*s,-186*s/.33],...Z.slice(2,6)],7,TU,3);c.restore()}
 // стол сверху: телефон, часы и печенье, часы затягивает в телефон (0:21–0:28)
 function stol7(c,T){pic(c,'stol_sverhu');let n=0;for(let j=0;j<13;j++)if(T>T8(j)+.3)n=j+1;const ch=n?n-.5:0,sos=T8(0),tr=T>sos&&T<27?Math.sin(T*TAU*13)*3:0,v=n?spr(T-T8(n-1)-.3,5,10)*.05:0,ek=u(T,sos-.12,sos);
 tel(c,K7[0]+tr,K7[1],K7[2]*(1+v),.05,g=>{if(ek<1)lenta(g,T,[21.4,22.6,23.5,24.4,25.2],{i0:1});else vremya(g,T,T<27?ch:12.5,u(T,27.0,27.5))},{ten:1});
 const cf=i=>({ch:(9+i)/12,mn:0,cm:TU});
 // стоят на столе
 for(let i=0;i<16;i++){const [x,y]=CP(i),t=T6(i),p=u(T,t,t+.15);if(p<=0)continue;let X_=x,Y_=y,r=(hash(i*3.3)-.5)*.1,vy=1-p*p,s=.33*(1+.45*vy);const d=T-t-.15;if(d>0){r+=.05*sprs(d,3,8);if(T>22.2&&T<23.36){const q=T-(22.3+(i%8)*.13);if(i<8&&q>0)Y_-=22*Math.max(0,Math.sin(u(q,0,.16)*Math.PI))}}
  if(i<3){const q=io(u(T,TR[i],TR[i]+.24));X_=lerp(x,RB[i][0],q);Y_=lerp(y,RB[i][1],q);r+=.2*Math.sin(q*Math.PI)}
  if(i==3&&T>=24.9){const q=io(u(T,24.98,25.3)),o=eo(u(T,24.9,25.0));polov(c,T,lerp(x-10*o,RB[3][0],q),lerp(y,RB[3][1],q),.33,-.12*o,-1,cf(3));if(T<T8(0))polov(c,T,x+12*o,y,.33,.12*o,1,cf(3));continue}
  if(i>=4){const j=i-3,w=T-T8(j);if(w>.3)continue;if(w>0)continue}
  if(vy<1)budil(c,T,X_,Y_,s,r,{ten:1,vys:1.1*vy,cf:cf(i)})}
 // летят в телефон
 for(let j=0;j<13;j++){const w=(T-T8(j))/.3;if(w<=0||w>=1)continue;const i=j+3,[x,y]=CP(i),e=w*w*(3-2*w),q=Math.pow(w,1.7),X_=lerp(x,K7[0],q)+Math.sin(e*Math.PI)*(i%2?120:-120)*(1-w),Y_=lerp(y-120,K7[1],q),s=.33*(1-.86*q);if(!j)polov(c,T,X_,Y_+120*s/.33,s,w*3,1,cf(3));else budil(c,T,X_,Y_+130*s/.33,s,w*5*(i%2?1:-1),{cf:cf(i)})}
 if(T>sos&&T<27)for(let i=0;i<9;i++){const p=(T*2.4+i/9)%1,a=i*TAU/9+.6,r0=lerp(620,240,p),r1=r0-70;lin_(c,[[K7[0]+Math.cos(a+p*.5)*r0,K7[1]+Math.sin(a+p*.5)*r0],[K7[0]+Math.cos(a+p*.5+.06)*r1,K7[1]+Math.sin(a+p*.5+.06)*r1]],7*Math.sin(p*Math.PI)+.5,'#5b87d8',i)}
 // лапа: пересчитывает, отодвигает рабочие, рубит пополам
 let q=null;if(T>22.05&&T<23.36){const p=u(T,22.3,23.24);q=[lerp(1120,2700,p),1190-26*Math.abs(Math.sin((T-22.3)/.13*Math.PI))*(p>0&&p<1?1:0),-.1,.3];if(T<22.3){const e=eo(u(T,22.05,22.3));q=[lerp(1000,1120,e),lerp(1900,1190,e),-.1,1-.7*e]}if(T>23.2){const e=ss(u(T,23.2,23.36));q=[lerp(2560,1240,e),lerp(1190,1300,e),-.1,.6]}}
 if(T>=23.36&&T<24.36){const n_=TR.findIndex((t,i)=>T<t+.28)<0?2:TR.findIndex(t=>T<t+.28),t=TR[n_],e=io(u(T,t,t+.24)),[x,y]=CP(n_),p0=n_?RB[n_-1]:[1240,1300],k=ss(u(T,(n_?TR[n_-1]+.24:23.3),t));q=T<t?[lerp(p0[0]+20,x+20,k),lerp(p0[1]+60,y+70,k)-90*Math.sin(k*Math.PI),-.16,.5*Math.sin(k*Math.PI)]:[lerp(x+20,RB[n_][0]+20,e),lerp(y+70,RB[n_][1]+70,e),-.16,0]}
 if(T>=24.36&&T<25.6){const [x,y]=CP(3);q=kf(T,[[24.36,[1405,725,-.16,.2]],[24.6,[x+10,y-250,.0,1.5],ss],[24.8,[x+10,y-290,.04,1.9]],[24.9,[x+6,y-70,0,.1],ei],[24.98,[x-20,y+60,-.1,0]],[25.3,[RB[3][0]+20,RB[3][1]+70,-.16,0],io],[25.36,[RB[3][0]+20,RB[3][1]+70,-.16,.1]],[25.6,[1300,1900,-.2,1],ei]])}
 if(q)lapa(c,q[0],q[1],q[2],q[3],{s:.86});shtr(c,CP(3)[0],CP(3)[1]-130,130,240,10,0,TAU*.9,u(T,24.9,25.16),12,4)}
 // шлагбаум: x,y — ось, a — угол балки; o.st:0 — без стойки
 function shlag(c,x,y,s,a,o={}){c.save();c.translate(x,y);c.scale(s,s);if(o.st!==0)pic(c,'d_shl_s',-119,-76,260,560);c.save();c.rotate(a);pic(c,'d_shl_b',-930,-60,1010,120);c.restore();pic(c,'d_shl_o',-70,-70,140,140);c.restore()}
 Object.assign(D,{shlag,stol7,spina,K7,T6});
}
{ // 0:36–1:07. Полотенце, «я пробовал всё», пять способов, телефон-бумеранг, каждый срыв сильнее, ночь, гора листк
 // одно облачко радиусом r, видно на q: контур и заливка — одной фигурой, поэтому тает целиком и колец внутри не видно
 const KLUB=[[-.75,.1,.7],[.7,.15,.65],[0,-.25,1]];
 function klub(c,x,y,r,q,kont='#8a7f78',zal='#f3ece3'){if(q<=0)return;const krug=(g,d)=>{g.beginPath();for(const [a,b,k] of KLUB){g.moveTo(x+a*r+k*r+d,y+b*r);g.arc(x+a*r,y+b*r,k*r+d,0,TAU)}},dva=g=>{krug(g,3.5);g.fillStyle=kont;g.fill();krug(g,0);g.fillStyle=zal;g.fill()};
  c.save();c.globalAlpha*=q;if(q>.98)dva(c);else{const m=c.getTransform(),z=Math.hypot(m.a,m.b),R_=(r*1.9+6)*z,cx_=m.a*x+m.c*y+m.e,cy_=m.b*x+m.d*y+m.f,D=Math.ceil(R_*2)+2;if(D>2&&D<1400){const h=createCanvas(D,D),g=h.getContext('2d');g.setTransform(m.a,m.b,m.c,m.d,m.e-cx_+D/2,m.f-cy_+D/2);dva(g);c.setTransform(1,0,0,1,0,0);c.drawImage(h,cx_-D/2,cy_-D/2)}}c.restore()}
 // пыль при ударе о пол в момент t0: n — клубов, o:{d,r,w,v,h}
 function pyl(c,T,t0,x,y,n=10,o={}){for(let i=0;i<n;i++){const L=(o.d||.5)*(.8+.4*hash(i*3.7+(o.q||0))),p=u(T,t0+.012*i,t0+.012*i+L);if(p<=0||p>=1)continue;const zn=i%2?1:-1,r=(o.r||26)*(.65+.6*hash(i*1.9))*(.45+.75*eo(u(p,0,.4)));
  klub(c,x+zn*((o.w||60)+(o.v||210)*(.4+.8*hash(i*5.1))*eo(p)),y-10-(o.h||60)*hash(i*2.3)*Math.sin(p*Math.PI*.8),r,1-ss(u(p,.42,1)))}}
 // выдох с момента t0: три облачка выходят изо рта (x,y) одно за другим, растут и сжимаются в точку; ug — куда, dl — как далеко, r — какими станут.
 // Дыхание всегда начинается у рта: штрихи воздуха в пустом месте висели сами по себе, и что это такое, было не понять (02.01).
 // Пар из ушей — тоже он: im:'пар', kont и zal — цвет. Облачко не просвечивает: на мехе и на огоньке просвет читался кружками с кольцами внутри
 function vydoh(c,T,t0,x,y,o={}){const {ug=2.37,dl=378,r=46,d=.85,im='выдох',kont='#71889a',zal='#e9f5fc'}=o;for(let i=2;i>=0;i--){const p=u(T,t0+i*.11,t0+i*.11+d),s=eo(p),R_=r*s*[1,.72,.48][i]*(1-ei(u(p,.66,1))),m=dl*s*[1,.63,.34][i],b=10*Math.sin(p*3+i*2.1)*s,X_=x+Math.cos(ug)*m-Math.sin(ug)*b,Y_=y+Math.sin(ug)*m+Math.cos(ug)*b;
  if(R_>2.5){M.efekt(c,im,[[X_,Y_]]);klub(c,X_,Y_,R_,1,kont,zal)}}}
 // точка экрана телефона (ix,iy) → точка сцены; x,y,s,r — как у tel()
 const naEkr=(x,y,s,r,ix,iy)=>{const a=(ix-203)*s,b=(iy-433)*s,C=Math.cos(r),S=Math.sin(r);return[x+a*C-b*S,y+a*S+b*C]};
 // карточка «Схема» с закрытыми шагами: tik — моменты появления цифр, pe — бумажка первого шага откинута
 function shema(c,T,x,y,s,r,o={}){nadst(c,'v_shema',x,y,r,s,{w:420,h:520,vys:o.vys||0,a:.38,nad:g=>{g.translate(-210,-260);
 (o.tik||[]).forEach((t,i)=>{const b=T-t;if(b<=0)return;const k=1+.5*Math.max(0,spr(b,2.6,6)),Y=i?356:210;g.save();g.translate(84,Y);g.scale(k,k);put(g,krP(0,0,34));g.fillStyle=i?'#ffb25a':'#8fc7ff';g.fill();g.lineWidth=5;g.strokeStyle=TU;g.stroke();g.font='48px Ruka800';g.textAlign='center';g.fillStyle=TU;g.fillText(''+(i+1),0,16);g.restore();shtrT(g,[-2.3,-1.9,-1.5,1.5,1.9,2.3].map(a=>[84+51*Math.cos(a),Y+51*Math.sin(a),a]),u(b,0,.26),{w:6,dl:19,otst:9,q:3+i})});
 const pe=o.pe||0;if(Math.abs(pe)<.004)return;const P=[[137,169],[374,165],[371,251],[137,247]];g.save();put(g,P);g.clip();g.fillStyle='#fffaf7';g.fillRect(130,158,250,100);for(let i=0;i<6;i++){put(g,ugl(133+i*43,156+(i%2)*2,25,104,5));g.fillStyle='#f58fb4';g.fill();lin_(g,[[133+i*43+31,176+i*3],[133+i*43+33,206],[133+i*43+31,240-i*2]],2,'rgba(150,90,110,.35)',i)}const t=g.createLinearGradient(0,165,0,205);t.addColorStop(0,'rgba(60,24,30,.34)');t.addColorStop(1,'rgba(60,24,30,0)');g.fillStyle=t;g.fillRect(130,160,250,60);g.restore();lin_(g,P.concat([P[0]]),4.6,TU,5,true);
 g.save();g.translate(362,175);g.rotate(pe);g.shadowColor='rgba(74,44,32,.35)';g.shadowBlur=16;g.shadowOffsetY=12;put(g,[[-225,-6],[12,-10],[9,76],[-225,72]]);g.fillStyle='#e6c98f';g.fill();g.shadowColor='transparent';put(g,[[-227,-8],[14,-12],[11,78],[-227,74]]);g.clip();const im=IMG.v_shema,q=im.width/420;kus(g,'v_shema',133*q,160*q,246*q,96*q,-229,-15,246,96);g.restore();put(g,krP(362,175,5.5));g.fillStyle='#e2433f';g.fill();g.lineWidth=2.6;g.strokeStyle=TU;g.stroke()}})}
 const K1=[203,268];
 const K2=[203,470];
 const T11=49.06;
 // экран «Кто смотрит?»: выбор рабочего аккаунта
 const akk=(g,T,go)=>{if(!go||T<T11+.42)pic(g,'te_akk',0,0,EW,EH);if(!go){[[K1,'te_akk0',48.36],[K2,'te_akk1',48.48]].forEach(([q,n,t],i)=>{const k=T<t+.18?back(u(T,t,t+.18),2):1,n_=i&&T>=T11?.95:1;if(k<=0)return;g.save();g.translate(...q);g.scale(k*n_,k*n_);pic(g,n,-180,-95,360,190);g.restore();if(i&&T>=T11){const w=u(T,T11,T11+.1);g.save();g.globalAlpha=1-w*.3;g.lineWidth=9*(1-w*.6);g.strokeStyle='#2f80ed';put(g,ugl(q[0]-172-16*w,q[1]-88-16*w,344+32*w,176+32*w,34+12*w));g.stroke();g.restore()}})}else{const k=eo(u(T,T11+.1,T11+.34));g.save();if(k<1){g.beginPath();g.arc(203,470,k*760,0,TAU);g.clip()}lenta(g,T,[50.06],{i0:0});g.restore()}};
 // лапа сверху держит карандаш, остриё в x,y; v — поднята
 // пишущая лапа закрывает своё слово, пока пишет, — так и должно быть: проверка надписей (BEZ 2) её не видит, и перенос к следующей строке тоже (.6–.7), а поднятую насовсем (1) видит
 function lapaKar(c,x,y,v){if(M.UCH.BEZ===2&&v<.75)return;const r=2.52,D=196,S=.98*(1+.13*v),a=-.4,V=v*46,G=[x+Math.sin(r)*D,y-Math.cos(r)*D],q=[(97-222)*S,(128-176)*S],X_=G[0]-(q[0]*Math.cos(a)-q[1]*Math.sin(a)),Y_=G[1]-(q[0]*Math.sin(a)+q[1]*Math.cos(a));lapa(c,X_,Y_+V,a,v,{s:.98});nadst(c,'karand_z',x,y,r,.76,{w:120,h:720,px:60,py:706,vys:.12+v,a:.3});
 c.save();c.translate(X_,Y_);c.rotate(a);c.scale(S,S);c.beginPath();[[86,40],[88,96],[97,132],[112,172],[121,196],[128,250],[60,420],[60,1168],[445,1168],[445,-10],[86,-10]].forEach((p,i)=>i?c.lineTo(p[0]-222,p[1]-176):c.moveTo(p[0]-222,p[1]-176));c.closePath();c.save();c.clip();pic(c,'lapa_kota',-222,-176);c.restore();lin_(c,[[104,150],[113,176],[121,198],[128,250],[126,272]].map(p=>[p[0]-222,p[1]-176]),8,TU,3);c.restore()}
 // подушка под сидящим котом — настоящая, из набора (слой podushka в sloi сцены): низ её на y, ширина 760*s, цвет col — если не голубая.
 // Возвращает опору для лап: kot(…,{y:puf(…)})
 function puf(c,x,y,s,col){const w=760*s,h=w*395/1484,n=col?'podushka'+col:'podushka';if(!IMG[n]){const im=IMG.podushka;if(!im)throw Error('puf: добавь podushka в sloi сцены');const k=createCanvas(im.width,im.height),g=cx(k);g.drawImage(im,0,0);g.globalCompositeOperation='color';g.fillStyle=col;g.fillRect(0,0,k.width,k.height);g.globalCompositeOperation='destination-in';g.drawImage(im,0,0);IMG[n]=k}pic(c,n,x-w/2,y-h,w,h);return y-h*.54}
 Object.assign(D,{pyl,vydoh,naEkr,puf,shema,akk,lapaKar,T11,K2});
}
{ // 1:24–1:47. По привычке, «Сохранить» и 25 секунд, полчаса в шортсах, файл давно сохранён, очередь за продуктами
 const KAR={};
 // ролик ленты отдельной карточкой: летает, лежит, падает
 function kartochka(c,n,x,y,s,r=0,o={}){let k=KAR[n];if(!k){k=KAR[n]=createCanvas(446,906);const g=cx(k);g.translate(20,20);g.save();put(g,ugl(0,0,EW,EH,44));g.clip();ZA.tiho(()=>rolik(g,n,3.1));g.restore();lin_(g,ugl(0,0,EW,EH,44),13,TU,3,true)}c.save();c.translate(x,y);c.rotate(r);c.scale(s*(o.sx??1),s);if(o.ten){const z=zt(c);c.shadowColor='rgba(74,44,32,.3)';c.shadowBlur=22*z;c.shadowOffsetY=16*z}c.imageSmoothingQuality='high';c.drawImage(k,-223,-453);c.restore()}
 // окно «Сохраняю файл» отдельной вещью: o:{pr,sek,t0}
 function okno5(c,T,x,y,s,r,o){c.save();c.translate(x,y);if(r)c.rotate(r);c.scale(s,s);c.translate(-X.WX-X.WW/2,-X.WY-X.WH/2);X.okoshko(c,T,o);c.restore()}
 Object.assign(D,{kartochka,okno5});
}
{ // 1:47–2:06. Скука в каждом моменте, чем её забить, советы отваливаются, бокс с телефоном — а дело в туче
 // надпись от руки появляется буква за буквой: x — середина (o.al:'l' — левый край), z — кегль, t0 — когда; o:{col,ob,dt,al,r}
 function bukvy(c,s,x,y,z,T,t0,o={}){if(T<t0)return;if(ZA.t){const f=o.f||'Ruka800';[s,z]=ZA.stroka(s,z,(a,b)=>{c.save();c.font=`${b}px ${f}`;const w=ZA.tiho(()=>c.measureText(a).width);c.restore();return w});if(s==='')return 0;return ZA.tiho(()=>bukvy_(c,s,x,y,z,T,t0,o))}return bukvy_(c,s,x,y,z,T,t0,o)}
 function bukvy_(c,s,x,y,z,T,t0,o){const sd=M.sdvig(s);if(sd){x+=sd[0];y+=sd[1];z*=sd[2]}c.save();c.translate(x,y);if(o.r)c.rotate(o.r);c.font=`${z}px ${o.f||'Ruka800'}`;c.lineJoin='round';const w=c.measureText(s).width,X0=o.al=='l'?0:-w/2;M.mesto(c,(X,Y)=>X>X0-8&&X<X0+w+8&&Y>-z*.82&&Y<z*.24,1);if(M.UCH.L){const X=X0,n=Math.min(s.length,Math.floor((T-t0)/(o.dt||.035))+1);let x_=X;const B=[...s.slice(0,n)].map(q=>{const t=c.measureText(q),b=[x_-t.actualBoundingBoxLeft,-t.actualBoundingBoxAscent,x_+t.actualBoundingBoxRight,t.actualBoundingBoxDescent];x_+=t.width;return b}),e=M.uchet(c,s,X,-z*.74,X+w,z*.12,z,T>=t0+(s.length-1)*(o.dt||.035)+.08,'',[[X,-z*.74,X+c.measureText(s.slice(0,n)).width,z*.12]],B);if(e)e.al=o.al||'c'}if(M.UCH.BEZ){c.restore();return w}let X_=X0;for(let i=0;i<s.length;i++){const k=u(T,t0+i*(o.dt||.035),t0+i*(o.dt||.035)+.1),ww=c.measureText(s[i]).width;if(k>0){c.save();c.translate(X_+ww/2,0);const q=k<1?lerp(.55,1,back(k,2)):1;c.rotate((hash(i*3.3+s.length)-.5)*.06);c.scale(q,q);c.globalAlpha*=clamp(k*3);if(o.ob!==0){c.lineWidth=o.ob||z*.2;c.strokeStyle='#fff';c.strokeText(s[i],-ww/2,0)}c.fillStyle=o.col||TU;c.fillText(s[i],-ww/2,0);c.restore()}X_+=ww}c.restore();return w}
 // туча скуки: vk — веки, gl — взгляд, rot — рот 'n','u','o'
 function tucha(c,T,x,y,s,o={}){c.save();c.translate(x,y);if(o.r)c.rotate(o.r);c.scale(s*(o.sx||1),s*(o.sy||1));if(o.a!=null)c.globalAlpha*=o.a;c.translate(-240,-150);pic(c,'v_tucha',0,0,480,300);
 const f=(T+(o.q||0)*1.7)%3.4,mg=f<.16?Math.sin(f/.16*Math.PI):0,vk=lerp(o.vk??.46,1,mg),[gx,gy]=o.gl||[9,-7],E1=[[186,166],[292,166]],r=34;
 for(const [ex,ey] of E1){const ly=ey-r+2*r*vk;if(vk<.97){c.save();c.beginPath();c.rect(ex-r-8,ly,2*r+16,3*r);c.clip();put(c,krP(ex,ey,r));c.fillStyle='#fff';c.fill();c.save();c.clip();c.beginPath();c.arc(ex+gx,ey+gy*(1-vk)+vk*4,13.5,0,TAU);c.fillStyle=TU;c.fill();c.restore();lin_(c,krP(ex,ey,r),6,TU,ex);c.restore()}lin_(c,[[ex-46,ly-3],[ex-40,ly],[ex,ly+1],[ex+40,ly],[ex+46,ly-7]],7,TU,ex+2)}
 const mx=242,my=236;if(o.rot=='o'){c.beginPath();c.ellipse(mx,my-4,11,14,0,0,TAU);c.fillStyle='#4a3438';c.fill();lin_(c,Array.from({length:20},(_,i)=>[mx+11*Math.cos(i/19*TAU),my-4+14*Math.sin(i/19*TAU)]),4.6,TU,3)}else if(o.rot=='u')lin_(c,[[mx-26,my-8],[mx-6,my+3],[mx+18,my-3],[mx+32,my-17]],6.5,TU,4);else lin_(c,[[mx-19,my+4],[mx-10,my-6],[mx,my-9],[mx+10,my-6],[mx+19,my+4]],6.5,TU,4);c.restore()}
 // бьющая лапа в перчатке для k_boks: v — удар 0…1
 function boksr(g,v){g.save();g.beginPath();g.rect(-200,-200,3200,3200);g.ellipse(925,1000,186,194,0,0,TAU);g.clip('evenodd');g.translate(1213+130*v-26,566-20*v);g.translate(70,440);g.rotate(-.05*v+.03);g.translate(-70,-440);pic(g,'boks_ruka2',-260,0);g.restore()}
 Object.assign(D,{boksr,tucha,bukvy});
}
{ // 2:06–2:39. «Представь»: очередь со спины, рука в зелёном рукаве забирает телефон, вопрос на экране, «нет», то 
 const RC=[255,535];
 // рукав дальше края картинки: слой из той же ткани (library/nabor/veshchi.py, RUK)
 const rukav=c=>pic(c,'r_rukav',930,-190);
 // рука в зелёном рукаве держит телефон: x,y — телефон, a — наклон; o.ekr рисует экран
 function ruka(c,T,x,y,s,a,o={}){c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);c.translate(-RC[0],-RC[1]);if(o.rukav!==0)rukav(c);
 if(o.pust)pic(c,'r_pust');else if(!o.ekr&&!o.ob)pic(c,'r_tel');else{const k=o.ob??1,f=Math.cos(Math.PI*k);pic(c,'r_pust');c.save();c.translate(...RC);c.rotate(.262);c.scale(Math.max(.04,Math.abs(f)),1);c.rotate(-.262);c.translate(-RC[0],-RC[1]);if(f>0)pic(c,'r_zad');else{c.save();c.translate(...RC);tel(c,0,0,.753,.262,o.ekr,{persp:k<1});c.restore()}c.restore();pic(c,'r_bol')}c.restore()}
 // человек со спины по имени слоя (l_muzh, l_zhen), k — рост
 function lyudi(c,n,x,y,s,r,k=1){const im=IMG[n];c.save();c.translate(x+im.width*s/2,y+im.height*s);c.rotate(r);c.scale(s,s*k);pic(c,n+'_n',-im.width/2,-2);pic(c,n,-im.width/2,-im.height);c.restore()}
 // зачёркнутый круг секунд: ost — сколько осталось
 function chert(c,x,y,rx,ry,r,k,ost,T,dug=1){c.save();c.translate(x,y);c.rotate(r);for(let i=0;i<15;i++){const e=back(u(k,i*.045,i*.045+.3),2);if(e<=0)continue;const a=dug<1?-Math.PI/2+(i/14-.5)*TAU*dug:-Math.PI/2+(i+.5)/15*TAU,d=Math.hypot(Math.cos(a)*ry,Math.sin(a)*rx),q=rx*ry/d,on=i<ost,L=on?70:44;if(!M.chisto(c,[0,35,70].map(t=>[Math.cos(a)*(q+t),Math.sin(a)*(q+t)])))continue;M.efekt(c,'луч',[[Math.cos(a)*q,Math.sin(a)*q],[Math.cos(a)*(q+L*e),Math.sin(a)*(q+L*e)]]);lin_(c,[[Math.cos(a)*q,Math.sin(a)*q],[Math.cos(a)*(q+L*e),Math.sin(a)*(q+L*e)]],on?24:12,TU,i);lin_(c,[[Math.cos(a)*(q+3),Math.sin(a)*(q+3)],[Math.cos(a)*(q+(L-6)*e),Math.sin(a)*(q+(L-6)*e)]],on?13:4,on?'#ff8a3c':'#e9dfd6',i)}c.restore()}
 const S27=[['Тебе',138.68,0],['правда',139.1,1],['сейчас',139.34,2],['туда',139.66,3],['надо?',139.9,4]];
 // экран паузы «Точно хочешь?» с кнопками
 function vopros(g,T,t){const b=g.createLinearGradient(0,0,0,EH);b.addColorStop(0,'#7cc4ff');b.addColorStop(1,'#4d86f0');g.fillStyle=b;g.fillRect(0,0,EW,EH);for(let i=0;i<9;i++){g.fillStyle='rgba(255,255,255,.09)';g.beginPath();g.arc((i*137)%EW,(i*211+T*14)%EH,30+i*7,0,TAU);g.fill()}g.save();g.translate(203,150);g.scale(1.6,1.6);znachok(g,12,{bez:1});g.restore();{const k=back(u(t,137.06,137.26),1.7)*(1-ei(u(t,138.5,138.64)));if(k>0){g.save();g.translate(203,424);g.scale(k,k);put(g,ugl(-104,-50,208,100,50));g.fillStyle='#fff';g.fill();g.lineWidth=7;g.strokeStyle=TU;g.stroke();for(let i=0;i<3;i++){const p=(T*1.5-i*.16)%1;g.beginPath();g.arc(-50+i*50,-(p>0&&p<.45?20*Math.sin(p/.45*Math.PI):0),14,0,TAU);g.fillStyle='#4d86f0';g.fill()}g.restore()}}S27.forEach(([s,a,i])=>{const k=u(t,a-.03,a+.12);if(k<=0)return;const e=back(k,2);g.save();g.translate(203,352+i*93);g.scale(e,e);g.rotate((hash(i*3.1)-.5)*.05);nad(g,s,0,28,i==3?96:88,{al:'center',ob:20,col:i==3?'#ffe04a':'#fff'});g.restore()})}
 Object.assign(D,{ruka,rukav,chert,vopros,lyudi});
}
{ // 2:39–3:07. Дыхание с рыбкой, мост без доски, «посредник» ставит доску, сделка с зеркалом, песочные часы стеной
 // рука держит вещь: v(c) рисует вещь между пальцами
 function ruka_v(c,x,y,s,a,v){c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);c.translate(-255,-535);D.rukav(c);pic(c,'r_pust');if(v)v(c);pic(c,'r_bol');c.restore()}
 const VD=165.32;
 const VY=166.06;
 function ryba(c,T,x,y,s){const f=T*.9,X_=x+Math.sin(f)*92*s,na=Math.cos(f),k=Math.sign(na)*Math.max(.12,Math.min(1,Math.abs(na)*3)),vz=kf(T,[[VD-.05,1],[VY-.12,1.2,ss],[VY+.4,1,eo]]);c.save();c.translate(X_,y+Math.sin(T*1.7)*14*s);c.rotate(.06*Math.sin(T*2.3));c.scale(s*.62*k*vz,s*.62*vz);const im=IMG.rybka;c.drawImage(im,-im.width/2,-im.height/2);c.restore()}
 // аквариум с живой рыбкой
 function akvarium(c,T,x,y,s,ryb=true){c.save();c.translate(x,y);c.scale(s,s);c.translate(-430,-745);c.save();put(c,[[60,215],[430,235],[790,215],[826,330],[838,460],[800,600],[720,690],[430,728],[150,690],[60,600],[22,460],[34,330]]);c.clip();pic(c,'akva');if(ryb)ryba(c,T,430,470,1);for(let i=0;i<7;i++){const t0=162.4+i*.62,p=((T-t0)%2.2+2.2)%2.2/2.2,X_=300+hash(i*3.7)*260+Math.sin(p*9+i)*12,Y_=640-p*420,r=6+hash(i*1.7)*12;if(T<t0||p>.97)continue;c.beginPath();c.arc(X_,Y_,r,0,TAU);c.lineWidth=4.5;c.strokeStyle='#5fa9dd';c.stroke();c.fillStyle='rgba(255,255,255,.5)';c.beginPath();c.arc(X_-r*.3,Y_-r*.3,r*.3,0,TAU);c.fill()}c.restore();c.save();c.beginPath();c.rect(-100,-100,1100,330);c.clip();pic(c,'akva');c.restore();c.globalCompositeOperation='multiply';pic(c,'akva');c.restore()}
 // песочные часы с живой струйкой; ru — вместе с рукой
 function pesok(c,T,x,y,s,ru){c.save();c.translate(x,y);c.scale(s,s);if(ru)pic(c,'r_pes',-240,-1372);else pic(c,'pes',-208,-640);const X_=ru?0:20,b=ru?-1372:-640;
 // живая струйка
 const y0=ru?1000-1372:345-640,y1=ru?1235-1372:500-640;for(let i=0;i<9;i++){const p=((T*2.6+i/9)%1),yy=lerp(y0,y1,p*p*.5+p*.5);c.fillStyle='#e9b53a';c.beginPath();c.ellipse(X_+(ru?2:1)+Math.sin(i*5.1)*2,yy,3.4,7,0,0,TAU);c.fill()}c.restore()}
 Object.assign(D,{ruka_v,akvarium,pesok,VD,VY});
}
{ // 2:26–2:39 и 3:07–3:23. За работой та же рука, «нет» и двадцать секунд, мозг жмёт кнопку, дело прямо перед тобо
 const {kartochka,pyl}=D;
 const NZ=[189.98,190.36,190.7,191.02,191.32,191.6,191.88,192.5,192.98];
 const KOL=193.72;
 // комната внутри мозга: кот и кнопка
 function komnatka(c,T){// координаты картинки с кнопкой (×2)
 const d=T-KOL,nz=NZ.some(t=>T>=t&&T<t+.15)&&T<KOL,pos=nz||T>192.98&&T<193.1,kn=NZ.reduce((s,t)=>Math.max(s,T>=t?1-u(T,t+.1,t+.22):0),0)*(T<KOL?1:0),ot=d>0?eo(u(d,0,.16)):0;
 // телефонная лента, куда мозг смотрит: лоток, откуда вылетает удовольствие
 ten(c,1040,1884,480,26,.34);ten(c,1840,1890,460,26,.34);pic(c,'kn_stul',630,1030);
 // карточки-удовольствия выпрыгивают из-за тумбочки
 NZ.forEach((t0,i)=>{const p=T-t0-.03;if(p<0||p>1.5||T>KOL+.7&&p>1.2)return;const k=u(p,0,.2),x=1980+i%3*70+p*210+hash(i*3)*60,y=1330-620*Math.sin(Math.min(Math.PI*.5,p*4.4))+(p>.36?1300*(p-.36)**2:0),r=(hash(i*5.1)-.5)*.5+p*.5;c.save();c.globalAlpha=1-u(p,1.1,1.5);kartochka(c,POR[(i*2+1)%POR.length],x,y,.34*back(k,1.7),r,{ten:1});c.restore();if(i%2==0)for(let j=0;j<3;j++){const q=u(p,.08+j*.06,.95);if(q>0&&q<1)serd(c,1690+j*90+Math.sin(q*7+j)*24,1120-q*430-j*30,(1.5+.5*hash(i+j))*Math.sin(Math.PI*Math.min(1,q*1.4+.1)),1-ei(q),'#ff4d6d')}});
 pic(c,'kn_tumba',1430,1240);c.save();c.beginPath();c.moveTo(1500,900);c.lineTo(2200,900);c.lineTo(2200,1284);c.lineTo(1986,1284);c.quadraticCurveTo(1838,1318,1690,1284);c.lineTo(1500,1284);c.closePath();c.clip();pic(c,'kn_kup',1680,1190+20*kn);c.restore();
 const zv=T<189.7?[0,0]:[0,0],hv=5*Math.sin(T*(T<KOL?7:2.4)),uh=[d>0?-8*spr(d,3,4):0,d>0?8*spr(d,3,4):0];
 if(pos)kot(c,'kn_a',{x:1157,y:1500,s:1,T,dyh:.3,zr:zv,hv,uh,og:{h:.2,st:'n'}});
 else{const h=d>0?hop(T,KOL+.02,40):{y:0};kot(c,'kn_b',{x:1180-46*ot,y:1490+h.y,s:1,r:-.05*ot,T,dyh:.4,zr:d>0?[kf(T,[[KOL,0],[KOL+.15,8,eo]]),kf(T,[[KOL,0],[KOL+.15,-16,eo],[194.4,-16],[194.7,14,ss]])]:zv,hv,uh,ml:[[189.3,.05],[194.15,.05]],og:{h:d>0?lerp(.2,.12,ot):.17,st:'n'}})}
 // стеклянный колпак
 if(d>-.16){const f=Math.min(1,(d+.16)/.16),y=lerp(-900,0,f*f),s=.98;if(d>0){for(const q of [0,1])shtr(c,1838,1330,330,470,7,q?-.5:Math.PI-.5,q?.5:Math.PI+.5,u(d,0,.26),15,q)}c.save();c.translate(1838,1462+y);c.rotate(d>0?.014*sprs(d,3,7):0);pic(c,'d_kolp',-300*s,-600*s-10,600*s,700*s);c.restore();if(d>0)pyl(c,T,KOL,1838,1450,12,{r:22,v:70,w:285})}
 if(d>.1){const k=back(u(d,.1,.3),2);c.save();c.translate(1838,740);c.scale(k,k);nad(c,'15 секунд',0,0,130,{al:'center',ob:30});c.restore()}}
 // мозг-дом: стена закрывается и открывается (otkr)
 function domik(c,T,s,otkr){// домик-мозг: x,y — середина пола
 c.save();c.scale(s,s);c.shadowColor='rgba(74,44,32,.3)';c.save();pic(c,'mozg_dom',-880,-1106);c.restore();
 const AR=(q)=>{const w=486-q,h=606-q;c.beginPath();c.moveTo(-w,4);c.lineTo(-w,-h*.42);c.bezierCurveTo(-w,-h*1.06,-w*.5,-h*1.14,0,-h*1.14);c.bezierCurveTo(w*.5,-h*1.14,w,-h*1.06,w,-h*.42);c.lineTo(w,4);c.closePath()};
 AR(-26);c.fillStyle='#e58a90';c.fill();c.lineWidth=9;c.strokeStyle=TU;c.stroke();AR(0);const g=c.createLinearGradient(0,-800,0,0);g.addColorStop(0,'#ffe9d2');g.addColorStop(1,'#fff6ea');c.fillStyle=g;c.fill();c.save();AR(0);c.clip();
 // пол
 c.fillStyle='#f0a7a4';c.fillRect(-700,-96,1400,120);lin_(c,[[-700,-96],[700,-96]],5,'#9c4e55',3);
 c.save();c.translate(-588,-46-1884*.42+8);c.scale(.42,.42);komnatka(c,T);c.restore();
 // створки
 if(otkr<1){const w=510*(1-otkr);for(const zn of [-1,1]){c.save();c.translate(zn*(510-w/2),0);c.scale(w/590,1);c.fillStyle='#f3b57c';c.fillRect(-295,-840,590,860);for(let i=1;i<5;i++)lin_(c,[[-295+i*118,-840],[-295+i*118,10]],5,'#a5683a',i);lin_(c,[[-295,-840],[-295,10],[295,10],[295,-840]],9,TU,2);c.beginPath();c.arc(-zn*230,-330,24,0,TAU);c.fillStyle='#ffd23f';c.fill();c.lineWidth=7;c.strokeStyle=TU;c.stroke();c.restore()}}
 c.restore();AR(0);c.lineWidth=9;c.strokeStyle=TU;c.stroke();lin_(c,[[-900,4],[900,4]],8,TU,6);c.restore()}
 Object.assign(D,{domik,komnatka,KOL});
}
{ // 3:23–4:01. Неделя злит, шаг первый, телефона нет рядом, исследование в Техасе и трое учеников
 // голова кота сверху над столом
 const golova=(c,x,y,r)=>nadst(c,'golova_kota',x,y+800,r,.9,{px:585,py:40+800/.9,vys:.5,a:.36});
 // экран паузы перед лентой: отсчёт
 function pauza(g,T,k){k=clamp(k);const b=g.createLinearGradient(0,0,0,EH);b.addColorStop(0,'#7cc4ff');b.addColorStop(1,'#4d86f0');g.fillStyle=b;g.fillRect(0,0,EW,EH);g.save();g.translate(203,120);g.scale(1.25,1.25);znachok(g,12,{bez:1});g.restore();g.save();g.translate(203,430);for(let i=0;i<15;i++){const a=-Math.PI/2+i/15*TAU,on=i/15<k;g.save();g.rotate(a);g.beginPath();g.roundRect(112,-13,44,26,13);g.fillStyle=on?'#ffb03a':'rgba(255,255,255,.35)';g.fill();if(on){g.lineWidth=5;g.strokeStyle=TU;g.stroke()}g.restore()}nad(g,String(Math.max(0,Math.ceil(15*k-.001))),0,44,124,{al:'center',ob:20});g.restore();nad(g,'подожди',203,700,62,{al:'center',ob:15})}
 // настенные часы, 4 часа: sek — закрашенный сектор
 function chasy4(c,T,x,y,s,h,sek){c.save();c.translate(x,y);c.scale(s,s);pic(c,'d_nast',-230,-230,460,460);const C=[0,0];if(sek>0){c.save();c.globalAlpha=.8;c.globalCompositeOperation='multiply';c.beginPath();c.moveTo(-5,-8);const a0=-Math.PI/2+9/12*TAU;c.arc(-5,-8,150,a0,a0+sek/12*TAU);c.closePath();c.fillStyle='#ffb03a';c.fill();c.lineWidth=5;c.strokeStyle='#d9772a';c.stroke();c.restore()}
 const st=(a,l,w,col)=>{c.save();c.translate(-5,-8);c.rotate(a);c.beginPath();c.roundRect(-w/2,-l,w,l+22,w/2);c.fillStyle=col;c.fill();c.restore()};st(h/12*TAU,88,15,TU);st(h%1*TAU,136,10,TU);c.beginPath();c.arc(-5,-8,13,0,TAU);c.fillStyle='#e2433f';c.fill();c.lineWidth=4;c.strokeStyle=TU;c.stroke();c.restore()}
 const GL={u_1:[[416,338,20,22],[534,366,20,19]],u_2:[[398,420,20,22],[515,428,20,24]],u_3:[[393,434,20,20],[507,455,20,20]]};
 const BEL_={u_1:[[425,313,42,43],[553,350,36,39]],u_2:[[386,398,34,43],[532,411,39,43]],u_3:[[384,413,36,40],[526,443,35,34]]};
 // ученик за партой u_1, u_2, u_3: gl — взгляд
 function uchenik(c,n,x,y,s,T,o={}){c.save();c.translate(x,y);c.scale(s,s);pic(c,'uf_'+n[2],0,0);if(n=='u_3')lin_(c,[[1268,28],[1268,470],[1267,933]],5,TU,3);const g=o.gl||[0,0];if(g[0]||g[1])BEL_[n].forEach(([ex,ey,rx,ry],i)=>{const [px,py,a,b]=GL[n][i];c.save();c.beginPath();c.ellipse(ex,ey,rx-3.5,ry-3.5,0,0,TAU);c.clip();c.fillStyle='#fdf6ee';c.beginPath();c.ellipse(px,py,a+3.5,b+3.5,0,0,TAU);c.fill();c.beginPath();c.ellipse(px+g[0],py+g[1],a,b,.1,0,TAU);c.fillStyle='#2b2324';c.fill();c.beginPath();c.arc(px+g[0]+5,py+g[1]-9,4,0,TAU);c.fillStyle='#fff';c.fill();c.restore()});c.restore()}
 // галочка тушью: k — дописана
 const galka=(c,x,y,s,k,col='#35b55f')=>{if(k<=0)return;lin_(c,[[x-22*s,y],[x-5*s,y+18*s],[x+26*s,y-24*s]],13*s,TU,3,false,k);lin_(c,[[x-22*s,y],[x-5*s,y+18*s],[x+26*s,y-24*s]],7.5*s,col,3,false,k)};
 // взгляд учёной: g = [вбок, вниз] от −1 до 1
 function glUch(c,g){[['zru_l',493.7,429.9,54.2,52.6,26.4,39],['zru_r',670.2,384,39.2,47.4,22.2,37.4]].forEach(([n,ex,ey,rx,ry,a,b])=>{const im=IMG[n];c.save();c.translate(-440,-1870);c.beginPath();c.ellipse(ex,ey,rx,ry,0,0,TAU);c.clip();c.drawImage(im,ex+g[0]*(rx-a+3)-im.width/2,ey+g[1]*(ry-b+7)-im.height/2);c.restore()})}
 Object.assign(D,{glUch,uchenik,galka,golovaM:golova,chasy4,pauza});
}
{ // 4:07–4:47. Телефон закатан в полотенце, шкаф, шлагбаум, «Ван сек», вторая пауза, Гейдельберг и каждый третий
 // тень прямо под предметом по его нижнему краю P
 const tpod=(c,P,a=.4)=>{c.save();c.globalCompositeOperation='multiply';c.filter=`blur(${9*zt(c)}px)`;put(c,P);c.fillStyle=`rgba(116,86,70,${a})`;c.fill();c.restore()};
 // створка в перспективе: x0→x1, высоты h0,h1; o.im — слой
 function stvorka(c,x0,x1,h0,h1,o={}){const zer=x1<x0,D=Math.abs(x1-x0);if(D<2)return;const im=IMG[o.im],kos=Math.abs((h1[1]-h0[1])-(h1[0]-h0[0])),n=Math.min(700,Math.max(8,Math.ceil(D/10),Math.ceil(kos*zt(c)*1.4))),w=im.width/n;c.save();c.imageSmoothingQuality='high';c.translate(x0,0);if(zer)c.scale(-1,1);for(let i=0;i<n;i++){const a=i/n,b=(i+1)/n,t=lerp(h0[0],h1[0],a),t2=lerp(h0[0],h1[0],b),d=lerp(h0[1],h1[1],a),d2=lerp(h0[1],h1[1],b);c.save();c.transform(1,(t2-t)/(D/n),0,1,D*a,t);c.drawImage(im,i*w,0,w,im.height,-.5,0,D/n+1.2,(d+d2)/2-(t+t2)/2);c.restore()}if(o.t>0){put(c,[[0,h0[0]],[D,h1[0]],[D,h1[1]],[0,h0[1]]]);c.globalCompositeOperation='multiply';c.fillStyle='#6a4a3c';c.globalAlpha*=o.t;c.fill()}c.restore()}
 // экран дыхания «one sec»: k — волна, tx — надпись, n — секунды
 function vansek(g,T,k,tx,n,o={}){const b=g.createLinearGradient(0,0,0,EH);b.addColorStop(0,'#1d2a5e');b.addColorStop(1,'#2f3f86');g.fillStyle=b;g.fillRect(0,0,EW,EH);for(let i=0;i<16;i++){g.fillStyle='rgba(255,255,255,'+(.25+.25*Math.sin(T*2+i))+')';g.beginPath();g.arc((i*97)%EW,(i*151)%EH,1.6+i%3,0,TAU);g.fill()}
 const y0=EH*(1-k*1.06);for(const [dy,am,fz,cl] of [[-26,15,1.9,'#4fb6f0'],[0,18,2.5,'#6fd0ff'],[26,13,3.1,'#98e2ff']]){g.beginPath();g.moveTo(0,EH+4);for(let x=0;x<=EW;x+=14)g.lineTo(x,y0+dy+am*Math.sin(x/62+T*fz+dy));g.lineTo(EW,EH+4);g.closePath();g.fillStyle=cl;g.fill();if(dy==-26){g.lineWidth=6;g.strokeStyle=TU;g.stroke()}}
 for(let i=0;i<7;i++){const p=(T*.35+i*.143)%1,y=lerp(EH,y0+40,p);g.beginPath();g.arc(50+i*52+8*Math.sin(T*3+i),y,5+i%3*3,0,TAU);g.lineWidth=4;g.strokeStyle='rgba(255,255,255,.8)';if(y>y0+50)g.stroke()}
 if(o.nm)nad(g,'Ван сек',203,130,62,{al:'center',ob:15});if(tx)nad(g,tx,203,300,o.tz||86,{al:'center',ob:o.tz?15:20});if(n!=null){const tn=o.tn||0,z=T<tn?1:1+.12*Math.exp(-(T-tn)*8);g.save();g.translate(203,500);g.scale(z,z);nad(g,String(n),0,0,190,{al:'center',ob:32});g.restore();nad(g,'секунд',203,580,54,{al:'center',ob:14})}
 // ползунок 15–40
 if(o.pz!=null){const x=lerp(74,332,o.pz);lin_(g,[[62,690],[344,690]],22,TU,2);lin_(g,[[62,690],[344,690]],11,'#fff',2);lin_(g,[[62,690],[x,690]],11,'#ffb03a',2);g.beginPath();g.arc(x,690,27,0,TAU);g.fillStyle='#ffb03a';g.fill();g.lineWidth=7;g.strokeStyle=TU;g.stroke();nad(g,'15',66,765,46,{al:'center',ob:12});nad(g,'40',340,765,46,{al:'center',ob:12})}}
 Object.assign(D,{vansek,stvorkaS:stvorka,tenPod:tpod});
}
{ // 5:03–5:39. Первые три дня хуже: мозг злится и успокаивается; один вечер, тридцать дней, «до и после», четыре ч
 // след лапки
 const sled=(c,x,y,s,col,r=0)=>{c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);c.fillStyle=col;for(const [X_,Y_,a,b,q] of [[-58,-14,19,26,-.5],[-22,-52,20,28,-.15],[22,-52,20,28,.15],[58,-14,19,26,.5]]){c.beginPath();c.ellipse(X_,Y_,a,b,q,0,TAU);c.fill()}c.beginPath();c.moveTo(0,-10);c.bezierCurveTo(34,-10,60,32,48,54);c.bezierCurveTo(38,72,16,60,0,60);c.bezierCurveTo(-16,60,-38,72,-48,54);c.bezierCurveTo(-60,32,-34,-10,0,-10);c.fill();c.restore()};
 // паутина из угла
 const pautina=(c,x,y,r,a0,a1,k=1,col='rgba(128,120,126,.85)',w=4)=>{if(k<=0)return;for(let i=0;i<5;i++){const a=lerp(a0,a1,i/4);lin_(c,[[x,y],[x+Math.cos(a)*r*.5*k,y+Math.sin(a)*r*.5*k],[x+Math.cos(a)*r*k,y+Math.sin(a)*r*k]],w,col,i)}for(let j=1;j<=3;j++){const P=[];for(let i=0;i<5;i++){const a=lerp(a0,a1,i/4),q=r*j/3.4*k;P.push([x+Math.cos(a)*q,y+Math.sin(a)*q]);if(i<4){const b=lerp(a0,a1,(i+.5)/4);P.push([x+Math.cos(b)*q*.86,y+Math.sin(b)*q*.86])}}lin_(c,P,w*.8,col,j)}};
 // отрывной календарь с числом n, прежний лист улетает в t0
 // листок отрывается и улетает вверх; v — куда лететь, если вверху надпись: [влево, вниз]
 function listok(c,x,y,s,n,T,t0,v=[-120,-330]){c.save();c.translate(x,y);c.scale(s,s);pic(c,'kalendar',-128,-160,256,319);const cf=(g,m)=>{g.textAlign='center';g.font='42px Ruka800';g.fillStyle=TU;g.fillText('день',6,-34);g.font='150px Ruka800';g.fillStyle='#e2433f';g.fillText(String(m),2,88)};cf(c,n);const k=u(T,t0,t0+.42);if(n>1&&k>0&&k<1){c.save();c.translate(v[0]*k,v[1]*(v[1]<0?eo(k):ei(k)));c.rotate(-1.1*k);c.globalAlpha=1-u(k,.8,1);put(c,[[-88,-92],[112,-96],[96,112],[-104,122]]);c.fillStyle='#fffaf3';c.fill();c.lineWidth=5;c.strokeStyle=TU;c.stroke();cf(c,n-1);c.restore()}c.restore()}
 Object.assign(D,{sled,pautina,listokO:listok});
}
{ // 5:38–6:21. Три часа в день, дела сделались, пропущенный праздник, «Напарник», домино, «шесть минут прошли», мы
 const {galka}=D;
 // зелёная печать «сделано» в t0
 function sdel(c,x,y,s,T,t0){const d=T-t0,k=back(u(T,t0-.05,t0+.13),2.2);if(k<=0)return;c.save();c.translate(x,y);c.rotate(-.1);c.scale(s*k,s*k);c.beginPath();c.arc(0,0,100,0,TAU);c.fillStyle='#5fcf5a';c.fill();c.lineWidth=9;c.strokeStyle=TU;c.stroke();galka(c,-1,5,2.6,u(T,t0,t0+.16),'#fff');c.restore();shtr(c,x,y,124*s,210*s,12,0,TAU,u(d,0,.26),11,x|0)}
 const SEK0=357.48;
 // экран приложения «Напарник»: кот рядом, таймер
 function seans(g,T,o={}){pic(g,'np_fon',0,0,EW,EH);g.fillStyle='rgba(8,12,24,.26)';g.fillRect(0,0,EW,EH);const id=T>=SEK0,s=Math.max(0,T-SEK0),ost=Math.max(0,1500-Math.floor(s)-(id?1:0)),R_=136,X0=EW/2,Y0=360;g.save();g.textAlign='center';g.font='30px Ruka800';g.fillStyle='#fff';g.fillText('дописать отчёт',X0,140);
 g.lineCap='round';g.beginPath();g.arc(X0,Y0,R_,0,TAU);g.lineWidth=11;g.strokeStyle='rgba(255,255,255,.16)';g.stroke();const k=id?1-(s*.012+.02*eo(u(s,0,.5))):eo(u(T,357.0,357.3)),a1=-Math.PI/2+TAU*k;if(k>0){g.save();g.shadowColor='rgba(157,240,76,.8)';g.shadowBlur=16*zt(g);g.beginPath();g.arc(X0,Y0,R_,-Math.PI/2,a1);g.strokeStyle='#9df04c';g.stroke();g.restore();zvezda(g,X0+Math.cos(a1)*R_,Y0+Math.sin(a1)*R_,id?19+4*Math.sin(T*8):0,'#f4ffd8')}
 if(!o.bez)pic(g,'np_kot_c',X0-104,Y0-88+2*Math.sin(T*2.4),208,152);
 g.font='76px Ruka800';g.fillStyle='#fff';g.fillText(Math.floor(ost/60)+':'+String(ost%60).padStart(2,'0'),X0,588);g.font='23px Ruka600';g.fillStyle='rgba(255,255,255,.75)';g.fillText('я рядом, пока ты делаешь',X0,630);
 if(!id){const p=T>SEK0-.12?.93:1+.02*Math.sin(T*6);g.save();g.translate(X0,738);g.scale(p,p);put(g,ugl(-136,-40,272,80,40));g.fillStyle='#b8f25a';g.fill();g.font='38px Ruka800';g.fillStyle='#17210d';g.fillText('Начали',0,13);g.restore()}
 else{const e=back(u(s,.05,.3),1.6);for(const [x,t] of [[82,'+5'],[203,'II'],[324,'…']]){g.save();g.translate(x,738);g.scale(e,e);g.beginPath();g.arc(0,0,41,0,TAU);g.fillStyle='rgba(255,255,255,.15)';g.fill();g.lineWidth=2.5;g.strokeStyle='rgba(255,255,255,.4)';g.stroke();g.fillStyle='#fff';if(t=='II'){g.fillRect(-11,-15,8,30);g.fillRect(4,-15,8,30)}else{g.font='32px Ruka800';g.fillText(t,0,t=='+5'?11:4)}g.restore()}}g.restore()}
 Object.assign(D,{seans,sdel,SEK0});
}
{ // ноутбук спереди с живым экраном и браузер на нём
 // ноутбук: x,y — середина, w — ширина; f(g) рисует экран 1920×1296, рамка ложится сверху и закрывает края, внизу мягкая тень
 function nout(c,x,y,w,f){const k=w/2360;c.save();c.translate(x,y);c.scale(k,k);c.translate(-960,-750);ten(c,960,1566,1120,34,.34);c.save();c.beginPath();c.rect(-4,-4,1928,1304);c.clip();M.naliste(()=>f(c));c.restore();c.beginPath();c.rect(-230,-140,2380,1704);c.clip();pic(c,'nb_pered',-220,-130,2360,1760);c.restore()}
 const BR=372,CVK=['#ff9d4d','#5b9bf0','#e2433f','#ffd35c','#2fa84f','#c58bff','#5ac8c0','#f28bb5'];
 // браузер: вкладки прибывают и сжимаются до одних значков; t — секунды, когда открылась каждая, последняя открытая — белая; str(g) — страница под ними, 1920×924
 function brauzer(g,T,t,str){const k=t.map((a,i)=>i?eo(u(T,a,a+.22)):1),w1=Math.min(600,1872/k.reduce((a,b)=>a+b,0)),Y=44,N=BR-152;let x=24;const L=k.map((v,i)=>{const q=[x,w1*v,i];x+=q[1];return q}).filter(q=>q[1]>6),akt=L[L.length-1];
  g.fillStyle='#fff';g.fillRect(-4,-4,1928,1304);if(str){g.save();g.beginPath();g.rect(-4,BR,1928,1304-BR);g.clip();g.translate(0,BR);str(g);g.restore()}
  g.fillStyle='#cfdcf0';g.fillRect(-4,-4,1928,N+4);
  const vk=([X,w,i],a)=>{const A=X+4,B=X+w-4,r=Math.min(28,w*.3),z=Math.min(92,w*.6),cx_=w>210?A+38+z/2:(A+B)/2,cy=Y+92,P=[[A,N+4],[A,Y+r],[A+r*.3,Y+r*.3],[A+r,Y],[B-r,Y],[B-r*.3,Y+r*.3],[B,Y+r],[B,N+4]];if(B-A<8)return;put(g,[...P,[B,N+16],[A,N+16]]);g.fillStyle=a?'#fff':'#eef2f8';g.fill();lin_(g,P,9,TU,i+2);
   if(z>14){const f=i%3?ugl(cx_-z/2,cy-z/2,z,z,z*.24):krP(cx_,cy,z*.52);akv(g,f,CVK[i%8],1);lin_(g,f,7,TU,i+5,true);g.fillStyle='#fff';if(i%3==1){put(g,[[cx_-z*.16,cy-z*.24],[cx_+z*.26,cy],[cx_-z*.16,cy+z*.24]]);g.fill()}else if(i%3==2){for(const d of [-.2,0,.2]){put(g,ugl(cx_-z*.27,cy+z*d-z*.055,z*(d>.1?.34:.54),z*.11,z*.05));g.fill()}}else{put(g,krP(cx_,cy,z*.2));g.fill()}}
   if(w>330)lin_(g,[[A+66+z,cy],[B-96,cy]],16,'rgba(60,50,46,.34)',i);if(w>270)for(const d of [-1,1])lin_(g,[[B-62,cy-15*d],[B-32,cy+15*d]],8,'rgba(60,50,46,.6)',i+d)};
  for(const q of L)if(q!==akt)vk(q);g.fillStyle='#fff';g.fillRect(-4,N,1928,152);lin_(g,[[-20,N],[1940,N]],9,TU,7);vk(akt,1);
  const s=N+78;lin_(g,[[92,s-26],[62,s],[92,s+26]],10,TU,3);lin_(g,[[158,s-26],[188,s],[158,s+26]],10,'rgba(60,50,46,.4)',4);const f=ugl(262,s-46,1560,92,46);akv(g,f,'#f3eee4',1);lin_(g,f,7,TU,6,true);put(g,krP(318,s,17));g.fillStyle='#2fa84f';g.fill();lin_(g,[[366,s],[980,s]],15,'rgba(60,50,46,.3)',5);lin_(g,[[-20,BR],[1940,BR]],6,'rgba(60,50,46,.3)',9)}
 Object.assign(D,{nout,brauzer,BR},require('./multik.js'));
}
module.exports=D;
