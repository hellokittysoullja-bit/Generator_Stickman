'use strict';
// Вещи, нарисованные кодом: холодильник, кастрюля, цветок с лейкой, клубок на нитке, долька-сторож, мысль облаком, табличка «выход», крест, черта,
// записка. Появились в L02 (02.01), доступны как D.holod, D.klubok… Координаты: где не сказано иначе, низ вещи — в 0,0, поэтому ставят их
// предметом: p:[{x,y,w,h,d:(c,T)=>D.holod(c,T,900,k),sloi:D.holod.sl}]. Как выглядят — конец листа primer/SHABLONY.jpg, примеры строк — primer/sceny_3.js
const M=require('./mir.js'),D=require('./detali.js'),P=require('./priemy.js');
const {TAU,lerp,u,ss,eo,lin_,ugl,put,akv,pic,ten,TU,krP,efekt}=M,S={};
// вещь в учёте проверки рядом с котами: край кадра не режет ей бок дольше полсекунды. a, b — половины ширины и высоты
const v_uchet=(c,x,y,a,b,n)=>{const U=M.UCH;if(!U.KT||c.canvas!==U.K)return;const m=c.getTransform(),X=m.a*x+m.c*y+m.e,Y=m.b*x+m.d*y+m.f,A=a*Math.hypot(m.a,m.b),B=b*Math.hypot(m.c,m.d),lev=A-X,prav=X+A-M.W,verh=B-Y;U.KT.push({n,v:1,lev,prav,verh,niz:Y+B-M.H,rost:2*B,dolya:+Math.min(1,Math.max(0,lev,prav)/(2*A)+Math.max(0,verh)/(2*B)).toFixed(3)})};
const obl=(c,L,col,w=8,q=1)=>{akv(c,L,col,1);lin_(c,L,w,TU,q,true)};
const ell=(x,y,a,b,r=0,n=34)=>Array.from({length:n},(_,i)=>{const t=i/n*TAU,X=Math.cos(t)*a,Y=Math.sin(t)*b;return[x+X*Math.cos(r)-Y*Math.sin(r),y+X*Math.sin(r)+Y*Math.cos(r)]});
// еда на полке: низ в x,y
const moloko=(c,x,y,h)=>{const w=h*.46;obl(c,[[x-w/2,y],[x-w/2,y-h*.7],[x-w*.3,y-h*.92],[x+w*.3,y-h*.92],[x+w/2,y-h*.7],[x+w/2,y]],'#fbfbf7',6,2);put(c,ugl(x-w/2+4,y-h*.45,w-8,h*.22,2));c.fillStyle='#5b9bf0';c.fill();lin_(c,[[x-w/2,y-h*.7],[x+w/2,y-h*.7]],5,TU,3)};
const syr=(c,x,y,w)=>{const h=w*.56;obl(c,[[x-w/2,y],[x-w/2,y-h*.45],[x+w*.3,y-h],[x+w/2,y-h*.5],[x+w/2,y]],'#ffcf4a',6,4);for(const [a,b,r] of [[-.22,-.2,.07],[.12,-.3,.09],[.3,-.14,.05]])obl(c,krP(x+a*w,y+b*w,r*w,16),'#f0b02e',4,5)};
const yabl=(c,x,y,r,col='#e8564b')=>{obl(c,ell(x,y-r,r,r*.94),col,6,6);lin_(c,[[x,y-r*1.85],[x+r*.16,y-r*2.35]],6,TU,2);c.fillStyle='rgba(255,255,255,.55)';c.beginPath();c.ellipse(x-r*.4,y-r*1.35,r*.16,r*.3,.5,0,TAU);c.fill()};
// полки с едой внутри прямоугольника
function polki(c,x,y,w,h,m=1){const sv=c.createLinearGradient(0,y,0,y+h);sv.addColorStop(0,'#fffdf0');sv.addColorStop(1,'#e9f6fb');c.fillStyle=sv;c.fillRect(x,y,w,h);const s1=y+h*.36,s2=y+h*.7;for(const s of [s1,s2]){lin_(c,[[x,s],[x+w,s]],12*m,'#a9cbd8',3);lin_(c,[[x,s-6*m],[x+w,s-6*m]],4*m,TU,4)}
 moloko(c,x+w*.2,s1-12*m,h*.25);syr(c,x+w*.62,s1-12*m,w*.42);yabl(c,x+w*.18,s2-12*m,w*.1);yabl(c,x+w*.38,s2-12*m,w*.1,'#8fd16a');pic(c,'banka',x+w*.62,s2-12*m-h*.19,h*.19*262/418,h*.19);
 const im=M.IMG.sg_pech,z=w*.46;pic(c,'sg_pech',x+w*.27,y+h*.975-z*im.height/im.width,z)}
// холодильник: низ в 0,0, h — высота, k — дверца открыта 0…1; петли справа, открывается к коту
S.holod=(c,T,h,k=0,o={})=>{const w=h*.47,x=-w/2,y=-h,mz=h*.27,CV=o.cv||'#9fd8cf';ten(c,0,-4,w*.6,20,.34);obl(c,[...ugl(x+w*.08,-16,w*.16,20,4)],'#55616a',5,2);obl(c,[...ugl(x+w*.76,-16,w*.16,20,4)],'#55616a',5,3);
 const K=ugl(x,y,w,h-12,26);obl(c,K,CV,10,5);if(k>.01){const X=x+18,Y=y+mz+14,W_=w-36,H_=h-mz-48;c.save();put(c,ugl(X,Y,W_,H_,10));c.clip();polki(c,X,Y,W_,H_);c.restore();lin_(c,ugl(X,Y,W_,H_,10),7,TU,7,true);
  c.save();c.globalAlpha*=Math.min(1,k);const g=c.createRadialGradient(x,y+h*.6,20,x,y+h*.6,h*.62);g.addColorStop(0,'rgba(255,236,150,.5)');g.addColorStop(1,'rgba(255,236,150,0)');c.fillStyle=g;c.fillRect(x-h*.62,y,h*.62+18,h);c.restore()}
 lin_(c,[[x+8,y+mz],[x+w-8,y+mz]],8,TU,4);obl(c,ugl(x+w*.1,y+mz*.42,w*.07,mz*.42,8),'#f4f7f5',6,6);
 const a=k*1.95,dx=Math.cos(a)*(w-8),per=Math.sin(a)*h*.05,x1=x+w-4,x0=x1-dx,Y0=y+mz+6,Y1=-22,Dv=[[x1,Y0],[x0,Y0-per],[x0,Y1+per],[x1,Y1]];
 if(k<.02||Math.abs(dx)>6){obl(c,Dv,k>.8?'#dff2ee':CV,9,8);const q=.86,hx=lerp(x1,x0,q);if(k<.8){obl(c,[[hx-w*.03,Y0+h*.05],[hx+w*.035,Y0+h*.05],[hx+w*.035,Y0+h*.25],[hx-w*.03,Y0+h*.25]],'#f4f7f5',6,9);if(k<.3)for(const [mx,my,r] of [[0,0,.045],[-.055,-.05,.02],[-.02,-.075,.02],[.02,-.075,.02],[.055,-.05,.02]]){put(c,krP(lerp(x1,x0,.42)+mx*w*1.6,Y0+h*.17+my*w*1.6,r*w*1.6,20));c.fillStyle='#ef6f61';c.fill();lin_(c,krP(lerp(x1,x0,.42)+mx*w*1.6,Y0+h*.17+my*w*1.6,r*w*1.6,20),4,TU,3,true)}}}};
S.holod.sl=['banka','sg_pech'];S.polki=polki;
// кастрюля на плите: низ в 0,0, w — ширина, k — насколько кипит 0…1
S.kastr=(c,T,w,k)=>{const h=w*.56,d=k*9*Math.abs(Math.sin(T*23)),r=k*.035*Math.sin(T*19);obl(c,ugl(-w*.78,-10,w*1.56,34,10),'#5a6069',8,2);for(let i=-3;i<=3;i++){const x=i*w*.1,z=18+10*Math.abs(Math.sin(T*9+i*1.7));obl(c,[[x-13,-12],[x-7,-12-z*.6],[x,-12-z],[x+7,-12-z*.6],[x+13,-12]],'#6fb6ff',4,i+5)}
 c.save();c.translate(0,-44);for(const s of [-1,1])lin_(c,[[s*w*.5,-h*.66],[s*w*.64,-h*.66],[s*w*.64,-h*.44],[s*w*.5,-h*.44]],15,TU,3);obl(c,ugl(-w/2,-h,w,h,22),'#ef6f61',10,4);c.fillStyle='rgba(255,255,255,.4)';put(c,ugl(-w*.42,-h*.84,w*.07,h*.6,10));c.fill();
 c.save();c.translate(0,-h-6-d);c.rotate(r);obl(c,[[-w*.53,0],[-w*.47,-w*.07],[-w*.2,-w*.135],[w*.2,-w*.135],[w*.47,-w*.07],[w*.53,0]],'#f58d80',9,5);obl(c,krP(0,-w*.175,w*.05,24),'#3b3f46',7,6);c.restore();c.restore();
 if(k>.2)for(let i=0;i<4;i++){const t0=Math.floor((T-i*.35)/1.4)*1.4+i*.35;D.vydoh(c,T,t0,(i-1.5)*w*.24,-h-w*.16,{ug:-Math.PI/2+(i-1.5)*.16,dl:210,r:34,d:1.2,im:'пар'})}};
// цветок в горшке: низ в 0,0, h — высота; v — воды сверх меры 0…1
S.cvetok=(c,T,h,v=0)=>{const w=h*.36,g=h*.34,kl=.05*Math.sin(T*1.9)+v*.16;if(v>.05){const L=ell(0,-2,w*(.7+1.5*v),16+22*v);obl(c,L,'#8cc8f5',6,3)}
 c.save();c.translate(0,-g+6);c.rotate(kl);lin_(c,[[0,0],[-8,-h*.2],[4,-h*.42]],13,'#3f8f4b',2);for(const [s,y,r] of [[-1,.12,-.5],[1,.2,.55],[-1,.3,-.75]])obl(c,ell(s*h*.1,-h*y,h*.1,h*.045,r+v*s*.7),'#6fc46a',6,s+4);c.translate(4,-h*.46);for(let i=0;i<7;i++){const a=i/7*TAU+.1*Math.sin(T*1.4);obl(c,ell(Math.cos(a)*h*.088,Math.sin(a)*h*.088,h*.068,h*.045,a),'#ffb347',5,i+2)}obl(c,krP(0,0,h*.055,26),'#7b4a2c',6,3);c.restore();
 const G=[[-w*.52,-g],[w*.52,-g],[w*.36,0],[-w*.36,0]];obl(c,G,'#d97a4c',9,5);obl(c,ugl(-w*.58,-g-12,w*1.16,g*.22,8),'#e88c5d',8,6);if(v>.1)for(const s of [-1,1]){const q=(T*1.6+(s>0?.4:0))%1;lin_(c,[[s*w*.5,-g+10],[s*w*(.5+.04*q),-g+10+g*.8*q]],10*(1-q*.4),'#8cc8f5',4)}};
// лейка: носик в 0,0 слева; a — наклон, lit — льёт
S.leyka=(c,T,s,a,lit,dn=300)=>{if(lit)for(let i=0;i<9;i++){const q=(T*2.3+i/9)%1;obl(c,ell((i%3-1)*16*s-10*q,(20+q*dn)*1,7*s,13*s),'#8cc8f5',4,i+1)}c.save();c.rotate(a);c.scale(s,s);lin_(c,[[10,4],[120,96]],40,TU,2);lin_(c,[[10,4],[120,96]],24,'#7fb2f0',2);obl(c,[[-26,18],[22,-26],[34,-14],[-14,30]],'#a8ccf7',7,3);lin_(c,[[330,30],[400,-10],[420,90],[330,170]],22,TU,5);lin_(c,[[330,30],[400,-10],[420,90],[330,170]],9,'#5b8fd6',5);obl(c,ugl(106,10,236,190,26),'#7fb2f0',10,4);lin_(c,[[150,10],[224,-52],[298,10]],20,TU,6);lin_(c,[[150,10],[224,-52],[298,10]],8,'#5b8fd6',6);c.fillStyle='rgba(255,255,255,.4)';put(c,ugl(130,40,20,110,9));c.fill();c.restore()};
// нитка от точки a до точки b: pr — провис, vol — волна. Лежит на морде или на словах — проверка скажет
S.nitka=(c,T,a,b,o={})=>{const n=26,L=[],pr=o.pr??70,w=o.w||17;for(let i=0;i<=n;i++){const q=i/n;L.push([lerp(a[0],b[0],q),lerp(a[1],b[1],q)+Math.sin(Math.PI*q)*pr+(o.vol||0)*Math.sin(q*16+T*6)*Math.sin(Math.PI*q)])}efekt(c,'нитка',L);lin_(c,L,w,TU,2);lin_(c,L,w*.5,o.col||'#7c94cc',2)};
// клубок на нитке из поднятой лапы кота этой сцены (или из точки o.a): x,y — середина, r — радиус, v — поворот. Слой sg_klubok1
S.klubok=(c,T,x,y,r,v,o={})=>{const a=o.a||M.lapka(T,o.ch);if(a)S.nitka(c,T,a,[x-Math.cos(.5)*r*.7,y+r*.82],o);ten(c,x,y+r*.98,r*.9,12,.3);c.save();c.translate(x,y);c.rotate(v);c.beginPath();c.arc(0,0,r*1.015,0,TAU);c.clip();const m=r*2/548;pic(c,'sg_klubok1',-500*m,-288*m,780*m,710*m);c.restore()};S.klubok.sl=['sg_klubok1'];
// долька внимания — сторож: остриё в 0,0 вниз, r — радиус
S.dolka=(c,T,r,o={})=>{const a=.62,L=[[0,0]];for(let i=0;i<=14;i++){const t=-Math.PI/2-a+2*a*i/14;L.push([Math.cos(t)*r,Math.sin(t)*r])}c.save();c.translate(0,-r*.2+4*Math.sin(T*5));c.rotate(.05*Math.sin(T*2.3));for(const s of [-1,1])lin_(c,[[s*r*.1,-r*.06],[s*r*.14,r*.2]],11,TU,3+s);obl(c,L,o.cv||'#ef5f55',10,4);const mg=Math.sin(T*1.7+1)>.97?.1:1,gx=(o.gl||0)*r*.045;for(const s of [-1,1]){const X=s*r*.2,Y=-r*.64;obl(c,ell(X,Y,r*.125,r*.14*mg),'#fff',6,5);if(mg>.5){put(c,krP(X+gx,Y+r*.02,r*.058,20));c.fillStyle=TU;c.fill()}}lin_(c,[[-r*.09,-r*.4],[0,-r*.37],[r*.09,-r*.4]],8,TU,6);
 obl(c,[[-r*.34,-r*.95],[-r*.24,-r*1.17],[0,-r*1.25],[r*.24,-r*1.17],[r*.34,-r*.95]],'#5b8fd6',9,7);lin_(c,[[-r*.42,-r*.94],[r*.42,-r*.94]],16,TU,8);lin_(c,[[r*.5,r*.2],[r*.56,-r*1.16]],13,TU,9);lin_(c,[[r*.5,r*.2],[r*.56,-r*1.16]],5,'#cf9159',9);obl(c,[[r*.49,-r*1.14],[r*.57,-r*1.44],[r*.64,-r*1.14]],'#dfe6ee',7,9);c.restore()};
// мысль облаком: середина x,y; хвост — к точке k
S.mysl=(c,T,x,y,w,h,k,m=1)=>{if(m<=0)return;v_uchet(c,x,y,w*.56*m,h*.56*m,'мысль облаком');c.save();c.translate(x,y);c.scale(m,m);const n=11,L=[];for(let i=0;i<n;i++){const a=i/n*TAU,b=(i+1)/n*TAU;for(let j=0;j<7;j++){const q=j/7,t=lerp(a,b,q),z=1+.1*Math.sin(Math.PI*q)+.008*Math.sin(T*2+i);L.push([Math.cos(t)*w/2*z,Math.sin(t)*h/2*z])}}c.save();c.shadowColor='rgba(74,44,32,.22)';c.shadowBlur=20*M.zt(c);c.shadowOffsetY=10*M.zt(c);put(c,L);c.fillStyle='#fff';c.fill();c.restore();lin_(c,L,9,TU,3,true);c.restore();
 if(k)[[.2,34],[.52,24],[.8,15]].forEach(([q,r],i)=>{const a=Math.atan2(k[1]-y,k[0]-x),X0=x+Math.cos(a)*w*.52,Y0=y+Math.sin(a)*h*.54,X=lerp(X0,k[0],q),Y=lerp(Y0,k[1],q);put(c,krP(X,Y,r*m,26));c.fillStyle='#fff';c.fill();lin_(c,krP(X,Y,r*m,26),8,TU,i+2,true)})};
// табличка «выход»: середина в 0,0
S.vyhod=(c,w,t='ВЫХОД')=>{const h=w*.36;lin_(c,[[-w*.3,-h/2],[-w*.3,-h*1.6]],8,TU,2);lin_(c,[[w*.3,-h/2],[w*.3,-h*1.6]],8,TU,3);c.save();c.shadowColor='rgba(60,170,90,.55)';c.shadowBlur=40*M.zt(c);put(c,ugl(-w/2,-h/2,w,h,18));c.fillStyle='#35a75a';c.fill();c.restore();lin_(c,ugl(-w/2,-h/2,w,h,18),10,TU,4,true);M.nad(c,t,0,h*.24,h*.62,{al:'center',ob:0,col:'#fff'})};
// красный крест от руки поверх вещи
S.krest=(c,T,x,y,r,t,col='#e2433f')=>{const a=eo(u(T,t,t+.12)),b=eo(u(T,t+.13,t+.25));if(a>0)lin_(c,[[x-r,y-r*.8],[x+r,y+r*.8]],r*.13+6,col,2,false,a);if(b>0)lin_(c,[[x+r,y-r*.8],[x-r,y+r*.8]],r*.13+6,col,3,false,b)};
// черта по слову: зачеркнуть
S.zacherk=(c,T,x0,x1,y,t,col='#e2433f')=>{const k=ss(u(T,t,t+.24));if(k>0)lin_(c,[[x0,y+5],[lerp(x0,x1,.5),y-7],[x1,y+3]],13,col,3,false,k)};
Object.assign(S,{obl,ell,moloko,syr,yabl});
// записка возврата: лист в клетку и строки [слова, кегль, цвет]
S.zapiska=(c,w,L=[],h=w*.6)=>{P.klet(c,0,0,w,h,0,{len:'zh'});M.naliste(()=>L.forEach(([t,z,col],i)=>D.bukvy(c,t,-w*.42,(i-(L.length-1)/2)*z*1.5+z*.36,Math.min(z,Math.floor(z*w*.82/P.shir(t,z+'px Ruka800'))),99,0,{al:'l',ob:0,col})))};
for(const n of Object.keys(S))if(D[n])throw Error('veshchi.js: имя '+n+' уже занято в detali.js');
module.exports=Object.assign(D,S);
