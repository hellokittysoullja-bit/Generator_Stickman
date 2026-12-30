'use strict';
// 2:39–3:07. Дыхание с рыбкой, мост без доски, «посредник» ставит доску, сделка с зеркалом, песочные часы стеной
const M=require('./mir.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,GLAZ,kam,naezd,zt,ogon,dym,zvezda,lin_,ugl,put,akv,pic,kot,hop,bel,svet,ten,shtr,nadst,R,TU,X,EW,EH,lenta,rolik,tel,SLT,SLD,znachok,lapa,nad,krP,konf,iskat,ramka,serd}=M;
const {pyl}=require('./sceny_4.js'),{bukvy}=require('./sceny_7.js'),{chert}=require('./sceny_8.js');
const KT=n=>[n,n+'_bz','zr_'+n,'zv_'+n].filter(iskat);
const PR='../../../library/predmety/';
// рука в зелёном рукаве держит вещь: v(c) рисуется между пальцами и большим пальцем, в её же координатах
function rukav(c){const g=c.createLinearGradient(0,-40,0,420);g.addColorStop(0,'#b3bf92');g.addColorStop(.5,'#a7b385');g.addColorStop(1,'#93a072');akv(c,[[990,20],[1700,-80],[2700,-150],[2700,560],[1700,440],[990,358]],g,1);lin_(c,[[1004,17],[1700,-80],[2700,-150]],9,TU,3);lin_(c,[[1004,359],[1700,440],[2700,560]],9,TU,4);for(const [a,b,d,e] of [[1120,330,1190,190],[1420,-20,1370,130],[1560,400,1640,250],[1880,-60,1820,90],[2050,440,2140,300]])lin_(c,[[a,b],[(a+d)/2+10,(b+e)/2],[d,e]],5,'#6d7a50',a)}
function ruka_v(c,x,y,s,a,v){c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);c.translate(-255,-535);rukav(c);pic(c,'r_pust');if(v)v(c);pic(c,'r_bol');c.restore()}
// ---- 31а. «На этом держится вся схема»: вся карточка держится на двух пальцах
function s31a(c,T){bel(c);const p=back(u(T,158.98,159.4),1.5),d=T-160.3,mot=.05*Math.sin((T-159.2)*2.6)*Math.exp(-(T-159.2)*.35)+(d>0?.05*spr(d,2.4,2.2):0),z=1+.05*u(T,159,162.3);c.save();kam(c,960,520,z);
 const kx=560,ky=1030;ten(c,kx,1036,300,26,.34);const h=d>0?hop(T,160.36,26):{y:0,sy:1,sx:1};kot(c,'k_pech',{x:kx,y:ky+h.y,s:.52,T,sy:h.sy,sx:h.sx,zr:[lerp(4,12,ss(u(T,159.2,159.7))),lerp(0,-26,ss(u(T,159.2,159.7)))],hv:4*Math.sin(T*2),uh:[3*Math.sin(T*1.7),0],ml:[[160.0,.05],[161.6,.06]],og:{h:.13,st:'n'}});
 c.save();c.translate(1330,lerp(-900,60,p));c.rotate(mot);ruka_v(c,60,318,.9,-.16,g=>{g.save();g.translate(168,386);g.rotate(.16);g.scale(1.25,1.25);const zz=zt(g);g.save();g.shadowColor='rgba(74,44,32,.3)';g.shadowBlur=22*zz;g.shadowOffsetX=6*zz;g.shadowOffsetY=14*zz;pic(g,'v_shema',-250,-60,420,520);g.restore();g.restore()});c.restore();
 for(const q of [0,1])shtr(c,1330,300,360,440,4,q?-.5:Math.PI+.5,q?.3:Math.PI-.3,u(T,160.3,160.56),11,q);c.restore()}
// ---- 31б. «пятнадцать секунд дыхания, один глубокий вдох и выдох»: кот и рыбка дышат вместе
const VD=165.32,VY=166.06;
function ryba(c,T,x,y,s){const f=T*.9,X_=x+Math.sin(f)*92*s,na=Math.cos(f),k=Math.sign(na)*Math.max(.12,Math.min(1,Math.abs(na)*3)),vz=kf(T,[[VD-.05,1],[VY-.12,1.2,ss],[VY+.4,1,eo]]);c.save();c.translate(X_,y+Math.sin(T*1.7)*14*s);c.rotate(.06*Math.sin(T*2.3));c.scale(s*.62*k*vz,s*.62*vz);const im=IMG.rybka;c.drawImage(im,-im.width/2,-im.height/2);c.restore()}
function akvarium(c,T,x,y,s,ryb=true){c.save();c.translate(x,y);c.scale(s,s);c.translate(-430,-745);c.save();put(c,[[60,215],[430,235],[790,215],[826,330],[838,460],[800,600],[720,690],[430,728],[150,690],[60,600],[22,460],[34,330]]);c.clip();pic(c,'akva');if(ryb)ryba(c,T,430,470,1);for(let i=0;i<7;i++){const t0=162.4+i*.62,p=((T-t0)%2.2+2.2)%2.2/2.2,X_=300+hash(i*3.7)*260+Math.sin(p*9+i)*12,Y_=640-p*420,r=6+hash(i*1.7)*12;if(T<t0||p>.97)continue;c.beginPath();c.arc(X_,Y_,r,0,TAU);c.lineWidth=4.5;c.strokeStyle='#5fa9dd';c.stroke();c.fillStyle='rgba(255,255,255,.5)';c.beginPath();c.arc(X_-r*.3,Y_-r*.3,r*.3,0,TAU);c.fill()}c.restore();c.save();c.beginPath();c.rect(-100,-100,1100,330);c.clip();pic(c,'akva');c.restore();c.globalCompositeOperation='multiply';pic(c,'akva');c.restore()}
function s31b(c,T){bel(c);const vd=kf(T,[[VD-.04,0],[VY-.1,1,ss],[VY+.5,0,eo]]),z=lerp(1.0,1.1,ss(u(T,162.2,166.6))),ds=.012*Math.sin((T-162)*2.1);c.save();kam(c,960,560,z);
 const kx=560,ky=1010;ten(c,kx+30,1016,420,30,.34);const S=.52*(1+.045*vd+ds*.35);kot(c,'k_dysh',{x:kx,y:ky,s:S,T,dyh:0,hv:4*Math.sin(T*1.3),uh:[4*vd,-4*vd],og:{h:lerp(.13,.2,ss(u(T,163,166.5))),st:'n'}});
 // табурет и аквариум
 const ax=1470;ten(c,ax,1012,250,22,.32);const ta=IMG.taburet;c.drawImage(ta,ax-250,1012-500*ta.height/ta.width,500,500*ta.height/ta.width);const Y=1012-500*ta.height/ta.width+42;akvarium(c,T,ax,Y,.67);
 // пятнадцать чёрточек вокруг аквариума; на выдохе улетают, как пух
 for(let i=0;i<15;i++){const e=back(u(T,162.98+i*.052,163.18+i*.052),2);if(e<=0)continue;const a=-Math.PI/2+(i+.5)/15*TAU,q0=[ax+Math.cos(a)*340,Y-240+Math.sin(a)*322],f=u(T,VY+.02+hash(i*2.3)*.16,VY+.95+hash(i*2.3)*.2),v=eo(f);if(f>=1)continue;const s=vd*(T<VY?1:0),X_=q0[0]-Math.cos(a)*30*s+v*(520+hash(i)*420),Y_=q0[1]-Math.sin(a)*30*s-v*(160+hash(i*5.1)*330)+Math.sin(f*8+i)*26*f;c.save();c.translate(X_,Y_);c.rotate(a+f*4*(hash(i*7.7)-.3));c.globalAlpha=1-ei(f);lin_(c,[[-30*e,0],[30*e,0]],24,TU,i);lin_(c,[[-26*e,0],[26*e,0]],13,'#ff8a3c',i);c.restore()}
 // вдох — воздух тянется к носу, выдох — уходит струйками
 const nos=[kx+(640-680)*S+16,ky+(560-1690)*S+30];for(let i=0;i<7;i++){const a=-.62+i*.2,ku=u(T,VD+i*.03,VD+.5+i*.03),kd=u(T,VY+i*.02,VY+.7+i*.03);const st=(r0,r1,al,w)=>{c.save();c.globalAlpha=al;const P=[];for(let j=0;j<=8;j++){const r=lerp(r0,r1,j/8);P.push([nos[0]+Math.cos(a)*r,nos[1]+Math.sin(a)*r+Math.sin(j*1.2+i*2+T*5)*9])}lin_(c,P,w,'#8fc4ea',i);c.restore()};if(ku>0&&ku<1)st(lerp(640,330,ku),lerp(520,300,ku),Math.sin(Math.PI*ku)*.95,8);if(kd>0&&kd<1)st(lerp(300,620,kd),lerp(320,860,eo(kd)),Math.sin(Math.PI*kd)*.95,9)}
 c.restore()}
// ---- 32. «есть одна вещь, без которой ни один шаг не сработает»: доска выпадает прямо под лапой
const MX=[300,60],D0=167.82;
function most_(c,T,o={}){const h=T>D0?hop(T,D0+.02,34):{y:0,sy:1,sx:1};pic(c,h.y<-2?'most1':'most0');return h}
function s32(c,T){bel(c);const d=T-D0,k=ss(u(T,170.6,171.3)),q=ss(u(T,167.1,167.9)),tr=d>0?spr(d,8,8)*9:0,m=naezd([1560,1000,.60],[1560,1066,.565],ss(u(T,167.6,168.3)));c.save();kam(c,m[0],m[1]+tr,m[2]);
 // доска падает, переворачивается и ложится перед мостом
 const f=u(T,D0,D0+.38),na=f>=1,h=most_(c,T);
 const kt=()=>kot(c,'k_most',{x:486+800,y:93+1280+h.y,s:1,T,sy:h.sy,sx:h.sx,dyh:.4,zr:d<0?[kf(T,[[167.1,26],[167.8,20]]),-26]:[kf(T,[[D0,20],[D0+.2,-30,eo],[170.4,-30],[170.6,30,ss],[171.0,-16,ss]]),kf(T,[[D0,-20],[D0+.2,18,eo],[170.4,18],[170.6,-20,ss],[171.0,10,ss]])],hv:d>0?10*spr(d,2,3)+4*Math.sin(T*3):4*Math.sin(T*2),uh:[d>0?-7*spr(d,3,4):0,d>0?7*spr(d,3,4):0],ml:[[168.9,.05],[170.3,.06]],og:{h:.14,st:'n'}});
 if(d<0)pic(c,'doska_m',1290,1240);
 // «почти все её пропускают»: мышки бегут по мосту и проваливаются одна за другой
 for(let i=0;i<5;i++){const t0=170.5+i*.24,p=T-t0;if(p<0)continue;const L=.62,x=p<L?lerp(-160,1500,p/L):1500+Math.min(p-L,.12)*300,y=p<L?1296-Math.abs(Math.sin(p*26))*16:1296+2600*(p-L)*(p-L);if(y>2300)continue;c.save();if(p>=L){c.beginPath();put(c,[[1404,1000],[1640,1000],[1760,1520],[1316,1520]]);c.clip()}c.translate(x,y);c.rotate(p<L?0:(p-L)*5);c.scale(-1.0,1.0);pic(c,'sg_mysh1',-195,-125);c.restore();if(p>=L){c.save();c.beginPath();c.rect(1000,1560,900,900);c.clip();c.translate(x,y);c.rotate((p-L)*5);c.scale(-1,1);pic(c,'sg_mysh1',-195,-125);c.restore()}}
 kt();
 if(d>=0){const A=[1535,1420],B=[1010,1790],x=lerp(A[0],B[0],eo(f)),y=lerp(A[1],B[1],f*f)-0;ten(c,B[0]+20,B[1]+100,480*Math.max(.3,f),50,.34*f);c.save();c.translate(x,y);c.rotate(lerp(-1.1,0,eo(f))+(na?.03*spr(T-D0-.38,6,8):0));c.scale(1,lerp(.5,1,f));pic(c,'doska',-445,-220);c.restore();pyl(c,T,D0+.36,1010,1890,14,{r:34,v:300,w:420})}
 c.restore()}
// ---- 33а. «Эта вещь называется посредник»: рука возвращает доску на место
const D1=174.36;
function s33a(c,T){bel(c);const d=T-D1,k=io(u(T,172.95,D1)),up=d>0?ei(u(T,174.6,175.0)):0,h=d>0?hop(T,D1+.02,20):{y:0,sy:1,sx:1},tr=d>0?spr(d,8,9)*8:0,m=naezd([1620,1010,.62],[1700,980,.68],ss(u(T,172.9,174.6)));c.save();kam(c,m[0],m[1]+tr,m[2]);pic(c,h.y<-2?'most1':'most0');
 const x=lerp(2050,1535,k)+up*1900,y=lerp(120,1420,k)-up*160-70*Math.sin(Math.PI*k);
 if(d>=0)pic(c,'doska_m',1290,1240);
 kot(c,'k_most',{x:486+800,y:93+1280+h.y,s:1,T,sy:h.sy,sx:h.sx,dyh:.4,zr:[clamp((x-1500)*.05,-14,30)+(d>0?-6:0),lerp(-34,14,k)*(1-up)-20*up],hv:4*Math.sin(T*2.4),uh:[d>0?5*spr(d,3,4):0,d>0?-5*spr(d,3,4):0],ml:[[173.5,.05],[174.9,.06]],og:{h:lerp(.14,.2,eo(u(T,D1,D1+.3))),st:'n'}});
 if(d<0||up<1){c.save();c.translate(x-1535,y-1420);ruka_v(c,1770-(d>0?0:0),1590,1.1,-.12,d<0?g=>{g.save();g.translate(255,535);g.rotate(.12);g.scale(1/1.1,1/1.1);g.translate(-1770,-1590);pic(g,'doska_m',1290,1240);g.restore()}:null);c.restore()}
 if(d>0){pyl(c,T,D1,1535,1560,10,{r:22,v:240,w:240});bukvy(c,'посредник',2556,474,160,T,D1+.02,{al:'c',dt:.035,col:'#ff8a3c',ob:36})}
 c.restore()}
// ---- 33б. «Не твоя собственная голова»: кот договаривается с собой в зеркале — и телефон уже выезжает из-за спины
function s33b(c,T){bel(c);const m0=naezd([556,372,2.02],[960,540,1.02],io(u(T,177.26,177.86))),m=T<178?[m0[0],m0[1],m0[2]*(1+.03*u(T,175.3,177.2)*(1-u(T,177.26,177.86)))]:naezd([960,540,1.02],[820,560,1.12],ss(u(T,180.0,181.1)));c.save();kam(c,...m);const s=.56,kx=560,ky=1010,zx=1200,zy=1012,zs=.545;
 const pz=T>178.1&&T<179.0?Math.sin((T-178.1)*TAU*2.9)*Math.min(1,(T-178.1)*8)*ss(u(179.0-T,0,.3)):0,net=T>175.42&&T<176.1?Math.sin((T-175.42)*TAU*2.4)*ss(u(T,175.42,175.52))*ss(u(176.1-T,0,.2)):0,golo=ss(u(T,176.4,176.5))*(1-ss(u(T,177.02,177.14))),vdoh=ss(u(T,179.3,179.72))*(1-ss(u(T,179.95,180.3))),vy=eo(u(T,180.42,180.86)),lk=ss(u(T,180.3,180.5)),mg=[[176.24,.05],[177.6,.05]],zak=T>179.02&&T<180.16;
 const odin=(o)=>{const d=o.otr?-1:1;c.save();
  // телефон из-за спины
  if(vy>0){const px=lerp(-60,-330,vy)*1,py=lerp(-330,-470,vy);c.save();c.translate(px,py);svet(c,0,0,420,'160,208,255',.34*vy);tel(c,0,0,.62,-.2*vy+.02*Math.sin(T*3),g=>lenta(g,T,[180.98,181.34,181.66],{i0:4}),{ten:o.otr?0:1,vys:.2,gas:1-u(T,180.5,180.6)});c.restore()}
  kot(c,'k_zerk',{x:0,y:-7*Math.abs(pz),s:o.s*(1+.022*vdoh),T,r:.026*pz+.014*net,zr:[lerp(-34*net-10*golo,-50,lk),lerp(-46*golo,16,lk)],hv:5*Math.sin(T*2.1)+6*pz,uh:[3*pz+4*net-3*golo,-3*pz+4*net+3*golo],ml:zak?[[179.05,1.08]]:mg,og:{h:lerp(.14,.1,lk),st:lk>.5?'z':'n'}});c.restore()};
 ten(c,kx,ky+8,330,26,.34);ten(c,zx+60,zy+4,420,26,.3);
 // зеркало: отражение — тот же кот, живой
 c.save();c.translate(zx,zy);c.scale(zs,zs);c.translate(-600,-1860);pic(c,'zerk_rama');c.save();put(c,[[206,196],[1104,76],[1134,98],[1030,1712],[1004,1738],[104,1712],[84,1690]]);c.clip();c.save();c.translate(806,1690);c.scale(-1/zs*.94,1/zs*.94);c.translate(0,0);odin({s:s,otr:1});c.restore();
 // блики стекла
 c.globalAlpha=.34;c.fillStyle='#fff';put(c,[[700,60],[800,60],[420,1800],[330,1800]]);c.fill();put(c,[[850,60],[884,60],[500,1800],[470,1800]]);c.fill();c.restore();c.restore();
 c.save();c.translate(kx,ky+0);odin({s});c.restore();
 // искорки сделки там, где сошлись кулаки
 const fx=kx+(1480-720)*s,fy=ky+(830-1486)*s;shtr(c,fx+10,fy,70,150,9,0,TAU,u(T,178.12,178.36),11,2);if(T>178.2&&T<179.4)for(let i=0;i<4;i++){const a=i/4*TAU+.6,e=Math.sin(Math.PI*u(T,178.2+i*.08,178.9+i*.08));zvezda(c,fx+Math.cos(a)*130,fy+Math.sin(a)*110,26*e,'#ffd23f')}c.restore()}
// ---- 34. «Нужно что-то снаружи, что на пятнадцать секунд отрезает тебя от телефона»: рука ставит песочные часы стеной
const P0=184.84;
function pesok(c,T,x,y,s,ru){c.save();c.translate(x,y);c.scale(s,s);if(ru)pic(c,'r_pes',-240,-1372);else pic(c,'pes',-208,-640);const X_=ru?0:20,b=ru?-1372:-640;
 // живая струйка
 const y0=ru?1000-1372:345-640,y1=ru?1235-1372:500-640;for(let i=0;i<9;i++){const p=((T*2.6+i/9)%1),yy=lerp(y0,y1,p*p*.5+p*.5);c.fillStyle='#e9b53a';c.beginPath();c.ellipse(X_+(ru?2:1)+Math.sin(i*5.1)*2,yy,3.4,7,0,0,TAU);c.fill()}c.restore()}
function s34(c,T){bel(c);const d=T-P0,f=ei(u(T,184.36,P0)),tr=d>0?spr(d,9,8)*16:0,z=lerp(1.0,1.07,ss(u(T,182.1,184.8)))+(d>0?.05*eo(u(d,0,.12)):0),otv=d>0?ss(u(T,185.7,186.3)):0;c.save();kam(c,960,560+tr,z);
 const kx=430,ky=1010,tx=1530,ty=600,h=d>0?hop(T,P0+.02,42):{y:0,sy:1,sx:1};
 ten(c,tx,1016,230,22,.34);svet(c,tx,ty,620,'160,208,255',.34);tel(c,tx,ty+26,.88,.05+.012*Math.sin(T*2.2),g=>lenta(g,T,[182.6,183.3,184.0,184.7,185.4,186.1],{i0:1}),{ten:1,vys:.2});
 ten(c,kx,1016,320,26,.34);const tn=d<0?ss(u(T,182.5,184.6))*46:0;kot(c,'k_pech',{x:kx+tn,y:ky+h.y,s:.54,T,sy:h.sy,sx:h.sx,r:d<0?.05*ss(u(T,182.5,184.6)):-.02,zr:d<0?[14,-4]:[kf(T,[[P0,14],[P0+.16,4,eo]]),kf(T,[[P0,-4],[P0+.16,-24,eo],[185.6,-24],[186.0,10,ss]])],hv:d>0?9*spr(d,2,3)+3*Math.sin(T*2):5*Math.sin(T*3.4),uh:[d>0?-7*spr(d,3,4):0,d>0?7*spr(d,3,4):4*Math.sin(T*7)*.3],ml:[[183.2,.05],[185.5,.07]],og:{h:.14,st:'n'}});
 // приманки летят от телефона к коту; после удара бьются о часы и сползают
 for(let i=0;i<15;i++){const t0=182.25+i*.27,p=T-t0;if(p<0)continue;const L=1.15,yy=ty-40+(hash(i*3.3)-.5)*260,x0=tx-150,x1=kx+440,st=t0+L*.36>P0;let x,y,a=1,ro=Math.sin(p*5+i)*.25,sz=(38+hash(i*1.9)*16)*back(u(p,0,.2),1.8);if(!st){const k=p/L;if(k>1)continue;x=lerp(x0,x1,k);y=yy+Math.sin(k*5+i)*36;a=1-u(k,.86,1);sz*=1-.55*u(k,.8,1)}else{const xs=1150,ts=L*(x0-xs)/(x0-x1);if(p<ts){x=lerp(x0,xs,p/ts);y=yy}else{const q=p-ts;x=xs+90*(1-Math.exp(-q*5));y=yy+900*q*q;ro=q*5;if(y>985){y=985;a=1-u(q,.5,.9)}}}if(a<=0)continue;c.save();c.globalAlpha=a;c.translate(x,y);c.rotate(i%3?clamp(ro,-.3,.3):ro);if(i%3==1){c.scale(sz/34,sz/34);znachok(c,12,{bez:1})}else if(i%3==0)serd(c,0,0,sz/20,1,'#ff4d6d');else{c.beginPath();c.arc(0,0,sz*.9,0,TAU);c.fillStyle='#ff8a3c';c.fill();c.lineWidth=6;c.strokeStyle=TU;c.stroke();c.beginPath();c.moveTo(-sz*.28,-sz*.42);c.lineTo(sz*.5,0);c.lineTo(-sz*.28,sz*.42);c.closePath();c.fillStyle='#fff';c.fill()}c.restore()}
 // часы с рукой
 const hx=1000,hy=lerp(-300,1014,f);if(f>0){if(d>0)ten(c,hx,1016,260,26,.5);c.save();c.translate(hx,hy);c.rotate(.02*(d>0?spr(d,7,8):0));if(otv<1){c.save();c.beginPath();c.restore()}pesok(c,T,0,0,1.02,true);c.restore();if(d>0)pyl(c,T,P0,hx,1010,18,{r:36,v:420,w:260})}
 c.restore()}
const PL=[[158.92,'s31a',s31a,[...KT('k_pech'),'bumaga','r_pust','r_bol','v_shema','ogon_n']],[162.2,'s31b',s31b,['k_dysh','akva','rybka','taburet','ogon_n']],[167.0,'s32',s32,[...KT('k_most'),'most0','most1','doska','doska_m','sg_mysh1','ogon_n']],[172.7,'s33a',s33a,[...KT('k_most'),'most0','most1','doska_m','bumaga','r_pust','r_bol','ogon_n']],[175.3,'s33b',s33b,[...SLT,...KT('k_zerk'),'zerk_rama','ogon_n','ogon_z']],[182.0,'s34',s34,[...SLT,...KT('k_pech'),'r_pes','ik_tt','ogon_n']]];
module.exports={PL,ruka_v,rukav,akvarium,pesok};
