'use strict';
// 2:06–2:39. «Представь»: очередь со спины, рука в зелёном рукаве забирает телефон, вопрос на экране, «нет», то же самое за работой
const M=require('./mir.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,GLAZ,kam,naezd,zt,ogon,dym,zvezda,lin_,ugl,put,akv,pic,kot,hop,bel,svet,ten,shtr,nadst,R,TU,X,EW,EH,lenta,rolik,tel,SLT,SLD,znachok,lapa,nad,krP,konf,iskat,ramka,komnata,skam,SID,okno}=M;
const {spina}=require('./sceny_3.js'),{pyl,naEkr}=require('./sceny_4.js'),{okno5,kartochka}=require('./sceny_6.js'),{tucha,bukvy}=require('./sceny_7.js');
const KT=n=>[n,n+'_bz','zr_'+n,'zv_'+n].filter(iskat);
// рука в зелёном рукаве: x,y — центр телефона в ней, s — размер руки (телефон ×.753), a — поворот от наклона .26; ekr — лицо экрана, zad — задняя сторона, ob 0…1 разворот
const RC=[255,535];
function ruka(c,T,x,y,s,a,o={}){c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);c.translate(-RC[0],-RC[1]);if(o.rukav!==0){const g=c.createLinearGradient(0,-40,0,420);g.addColorStop(0,'#b3bf92');g.addColorStop(.5,'#a7b385');g.addColorStop(1,'#93a072');const P=[[990,20],[1700,-80],[2700,-150],[2700,560],[1700,440],[990,358]];akv(c,P,g,1.0);lin_(c,[[1004,17],[1700,-80],[2700,-150]],9,TU,3);lin_(c,[[1004,359],[1700,440],[2700,560]],9,TU,4);for(const [a,b,d,e] of [[1120,330,1190,190],[1420,-20,1370,130],[1560,400,1640,250],[1880,-60,1820,90],[2050,440,2140,300]])lin_(c,[[a,b],[(a+d)/2+10,(b+e)/2],[d,e]],5,'#6d7a50',a)}
 if(o.pust)pic(c,'r_pust');else if(!o.ekr&&!o.ob)pic(c,'r_tel');else{const k=o.ob??1,f=Math.cos(Math.PI*k);pic(c,'r_pust');c.save();c.translate(...RC);c.rotate(.262);c.scale(Math.max(.04,Math.abs(f)),1);c.rotate(-.262);c.translate(-RC[0],-RC[1]);if(f>0)pic(c,'r_zad');else{c.save();c.translate(...RC);tel(c,0,0,.753,.262,o.ekr,{});c.restore()}c.restore();pic(c,'r_bol')}c.restore()}
// у людей с картинки видно только до колен — ниже отдельный слой с продолжением брюк (lyudi7.py)
function lyudi(c,n,x,y,s,r,k=1){const im=IMG[n];c.save();c.translate(x+im.width*s/2,y+im.height*s);c.rotate(r);c.scale(s,s*k);pic(c,n+'_n',-im.width/2,-2);pic(c,n,-im.width/2,-im.height);c.restore()}
// ---- 26а. «Ты в очереди, открываешь ролики»: из-за плеча кота, впереди спины, в лапе лента
function s26a(c,T,vn){if(!vn)bel(c);const q=ss(u(T,128.9,131.1)),m=naezd([1330,1010,.68],[1290,960,.80],q),SW=[130.05,130.5,130.86,131.14],hv=ss(u(T,131.2,131.72)),ot=ei(u(T,131.86,132.05));c.save();kam(c,...(vn?[1330,1010,.68]:m));
 // касса и люди далеко впереди
 c.save();c.translate(2020,560);c.scale(.72,.72);c.save();c.translate(0,Math.sin(T*2.2)*2);pic(c,'l_kass',300,-60);c.restore();akv(c,[[-420,414],[1300,400],[1300,2300],[-420,2300]],'#f0c48e',.9);akv(c,[[-450,366],[1300,356],[1300,440],[-450,450]],'#fbe0b8',.9);lin_(c,[[-450,450],[-450,366],[1300,356]],7,TU,3);lin_(c,[[-450,450],[1300,440]],6,TU,4);pic(c,'m_mon',-260,-130);c.restore();
 pic(c,'m_polka',150,120);
 for(const [n,x,y,s,f] of [['l_zhen',1905,420,.94,.4],['l_muzh',1560,240,1,0]])lyudi(c,n,x,y,s,.011*Math.sin(T*1.3+f*9),1+.004*Math.sin(T*1.8+f*7));
 const P=[1650,1090+6*Math.sin(T*1.7),.09];svet(c,P[0],P[1],640,'160,208,255',.3+.06*noise(T*8,2));tel(c,P[0],P[1],.9,P[2],g=>lenta(g,T,SW,{i0:7}),{ten:1,vys:.3});
 spina(c,{x:1010,y:1960,s:1.02,T,r:.02+.006*Math.sin(T*2),gr:kf(T,[[126.2,0],[126.5,-2.4,ss],[126.84,-2.4],[127.1,3.6,eo],[127.62,3.2],[128.0,0,ss]]),gx:kf(T,[[126.2,0],[126.5,-12,ss],[126.84,-12],[127.1,16,eo],[127.62,14],[128.0,0,ss]]),gy:kf(T,[[126.2,0],[126.5,6,ss],[126.84,6],[127.1,-10,eo],[127.62,-8],[128.0,-14,ss]]),hv:5*Math.sin(T*1.7),uh:[T>131.3?-5*spr(T-131.3,3,5):0,T>131.3?5*spr(T-131.3,3,5):0],og:{h:.15,st:'n'}});
 c.save();c.translate(P[0]+165,P[1]+300);c.rotate(-.62);c.scale(.92,.92);pic(c,'lapa_kota',-222,-120);c.restore();c.restore()}
// ---- 25. «А теперь представь такую ситуацию»: лапы держат картинку — и камера ныряет в неё
function s25(c,T){bel(c);const q=x=>x*x*(3-2*x),k=q(u(T,127.62,128.94)),p=back(u(T,126.2,126.52),1.4),s=lerp(.56,1,k),X_=960,Y_=lerp(1500,lerp(470,540,k),p),r=lerp(-.045,0,k)+.012*Math.sin(T*2.2)*(1-k),B=26*(1-k*.2);c.save();c.translate(X_,Y_);c.rotate(r);c.scale(s,s);
 {const z=zt(c);c.save();c.shadowColor='rgba(74,44,32,.36)';c.shadowBlur=40*z;c.shadowOffsetX=10*z;c.shadowOffsetY=26*z;put(c,ugl(-960-B*1.7,-540-B*1.7,1920+B*3.4,1080+B*3.4,26));c.fillStyle='#fffaf0';c.fill();c.restore()}lin_(c,ugl(-960-B*1.7,-540-B*1.7,1920+B*3.4,1080+B*3.4,26),11,TU,3,true);c.save();c.beginPath();c.rect(-960,-540,1920,1080);c.clip();c.translate(-960,-540);c.fillStyle='#fff';c.fillRect(0,0,W,H);s26a(c,T,true);c.restore();lin_(c,[[-960,-540],[960,-540],[960,540],[-960,540],[-960,-540]],7*(1-k),TU,5);c.restore();
 const v=ei(u(T,127.7,128.2));for(const zn of [-1,1])lapa(c,X_+zn*(430+160*k),Y_+300+v*760,zn*-.12,.08,{s:.9,fl:zn>0?1:0})}
// ---- 26б. «кто-то забирает его у тебя. Всего на пятнадцать секунд»: рука уводит телефон, вокруг него пятнадцать чёрточек
const T26=131.96,NR=133.86;
function rasst(T,t0,n=15){return clamp(n-Math.floor((T-t0)/1),0,n)}
function chert(c,x,y,rx,ry,r,k,ost,T){c.save();c.translate(x,y);c.rotate(r);for(let i=0;i<15;i++){const e=back(u(k,i*.045,i*.045+.3),2);if(e<=0)continue;const a=-Math.PI/2+(i+.5)/15*TAU,d=Math.hypot(Math.cos(a)*ry,Math.sin(a)*rx),q=rx*ry/d,on=i<ost,L=on?70:44;lin_(c,[[Math.cos(a)*q,Math.sin(a)*q],[Math.cos(a)*(q+L*e),Math.sin(a)*(q+L*e)]],on?24:12,TU,i);lin_(c,[[Math.cos(a)*(q+3),Math.sin(a)*(q+3)],[Math.cos(a)*(q+(L-6)*e),Math.sin(a)*(q+(L-6)*e)]],on?13:4,on?'#ff8a3c':'#e9dfd6',i)}c.restore()}
function s26b(c,T){bel(c);const d=T-T26,k=eo(u(T,T26,T26+.42)),pd=ss(u(T,131.5,T26)),z=lerp(1.02,1.07,u(T,131.5,135.5));c.save();kam(c,960,560,z);
 pic(c,'m_polka',-30,20,1146*.62,774*.62);const kx=560,ky=1040,s=.56;ten(c,kx+20,1044,330,26,.34);
 // телефон у кота в лапе → в руке
 const A=[kx+(1040-740)*s,ky+(830-1546)*s],B=[1260,452],pp=[lerp(A[0],B[0],k),lerp(A[1],B[1],k)-120*Math.sin(Math.PI*k)],sz=lerp(.62,.92,k),na=lerp(-.02,-.09,k)+.02*Math.sin(T*2.4)*k;
 if(d<0){kot(c,'k_ochered',{x:kx,y:ky,s,T,zr:[lerp(0,6,pd),lerp(0,-10,pd)],hv:3*Math.sin(T*2),uh:[0,5*pd],og:{h:.12,st:'n'}});c.save();c.translate(lerp(900,0,pd),lerp(-460,0,pd));ruka(c,T,A[0],A[1],.62,-.02,{pust:1});c.restore()}
 else{const pr=26*Math.abs(Math.sin((T-T26)*TAU*1.15))*(T<133.6?1:.25);shtr(c,A[0]+40,A[1],110,210,8,-2.6,.6,u(d,0,.24),12,5);kot(c,'k_magaz',{x:kx-10,y:ky-pr,s:s*.98,T,r:-.03+.03*Math.sin(d*7)*Math.exp(-d*1.2),zr:[10,-12],hv:9*Math.sin(T*5),uh:[-4*spr(d,3,4),4*spr(d,3,4)],ml:[[132.9,.05],[134.4,.05]],og:{h:.12,st:'n'}});}
 if(d>=0){const kk=u(T,NR-.06,NR+.6);if(T>NR-.1){c.save();c.translate(pp[0],pp[1]);c.restore()}ruka(c,T,pp[0],pp[1],sz,na);if(T>NR-.1){chert(c,pp[0],pp[1],250,352,.262+na,u(T,NR-.06,NR+.5),15-Math.floor(Math.max(0,T-134.5)),T);c.save();c.translate(pp[0]-10,pp[1]+78);c.rotate(.262+na);const e=back(u(T,NR,NR+.18),2.2);if(e>0){c.scale(e,e);nad(c,'15',0,34,210,{al:'center',ob:30});c.font='58px Ruka800';nad(c,'секунд',0,104,64,{al:'center',ob:14})}c.restore()}}c.restore()}
// ---- 27. «спрашивает только одно: тебе правда сейчас туда надо?»: разворот экраном, слова встают по голосу
const S27=[['Тебе',138.68,0],['правда',139.1,1],['сейчас',139.34,2],['туда',139.66,3],['надо?',139.9,4]];
function vopros(g,T,t){const b=g.createLinearGradient(0,0,0,EH);b.addColorStop(0,'#7cc4ff');b.addColorStop(1,'#4d86f0');g.fillStyle=b;g.fillRect(0,0,EW,EH);for(let i=0;i<9;i++){g.fillStyle='rgba(255,255,255,.09)';g.beginPath();g.arc((i*137)%EW,(i*211+T*14)%EH,30+i*7,0,TAU);g.fill()}g.save();g.translate(203,150);g.scale(1.6,1.6);znachok(g,12,{bez:1});g.restore();{const k=back(u(t,137.06,137.26),1.7)*(1-ei(u(t,138.5,138.64)));if(k>0){g.save();g.translate(203,424);g.scale(k,k);put(g,ugl(-104,-50,208,100,50));g.fillStyle='#fff';g.fill();g.lineWidth=7;g.strokeStyle=TU;g.stroke();for(let i=0;i<3;i++){const p=(T*1.5-i*.16)%1;g.beginPath();g.arc(-50+i*50,-(p>0&&p<.45?20*Math.sin(p/.45*Math.PI):0),14,0,TAU);g.fillStyle='#4d86f0';g.fill()}g.restore()}}S27.forEach(([s,a,i])=>{const k=u(t,a-.03,a+.12);if(k<=0)return;const e=back(k,2);g.save();g.translate(203,352+i*93);g.scale(e,e);g.rotate((hash(i*3.1)-.5)*.05);nad(g,s,0,28,i==3?96:88,{al:'center',ob:20,col:i==3?'#ffe04a':'#fff'});g.restore()})}
function s27(c,T){bel(c);const ob=io(u(T,136.7,137.12)),q=ss(u(T,136.6,138.5)),m=naezd([980,560,1.05],[1040,506,1.22],q),x=1190,y=500,d=T-137.0;c.save();kam(c,m[0],m[1],m[2]*(1+.02*u(T,138.5,140.8)));
 ten(c,470,1050,300,26,.34);kot(c,'k_magaz',{x:460,y:1046,s:.5,T,r:-.02,zr:[14,-14+3*Math.sin(T*2)],hv:5*Math.sin(T*2.6),uh:[-4*spr(T-137,3,5)*(d>0?1:0),4*spr(T-137,3,5)*(d>0?1:0)],ml:[[136.3,.05],[137.9,.05],[140.3,.06]],og:{h:.12,st:'n'}});
 svet(c,x,y,700,'150,205,255',.26*ob);ruka(c,T,x,y,1.06,-.2+.016*Math.sin(T*2.1)+.03*spr(d,3,5)*(d>0?1:0),{ekr:g=>vopros(g,T,T),ob});c.restore()}
// ---- 28. «Подумав, ты честно отвечаешь себе: нет, это я скуку забиваю»: думает, мотает головой, туча тает
function s28(c,T){bel(c);const nt=143.5,mot=Math.sin((T-nt)*TAU*2.6)*Math.exp(-(T-nt)*2.2)*(T>nt?1:0),v=back(u(T,141.0,141.4),1.4),z=lerp(1.0,1.035,ss(u(T,140.8,144.2))),L=ss(u(T,143.98,144.12));c.save();kam(c,975,lerp(532,522,ss(u(T,140.8,144.2))),z);ten(c,850,1040,360,30,.34);
 // взгляд: на тучку → на телефон → «нет» головой → снова на тучку
 kot(c,'k_dumal',{x:830,y:1036,s:.5,T,r:.012*Math.sin(T*1.6)+.034*mot,zr:[lerp(kf(T,[[140.9,0],[141.2,0],[141.32,42,eo],[142.1,42],[142.22,18,eo],[143.0,18],[143.14,-10,eo]]),44,L)+30*mot,lerp(kf(T,[[140.9,0],[141.2,0],[141.32,-34,eo],[142.1,-34],[142.22,30,eo],[143.0,30],[143.14,-14,eo]]),-34,L)],hv:4*Math.sin(T*1.8)+8*mot,uh:[6*mot+4*spr(T-141.36,3,4)*(T>141.36?1:0),-6*mot-4*spr(T-141.36,3,4)*(T>141.36?1:0)],ml:[[142.16,.05],[143.07,.05],[143.42,.05]],og:{h:.12,st:{n:1,z:0}}});
 tucha(c,T,1490+(T>nt?16*mot:0),lerp(-260,300+8*Math.sin(T*1.8),v),1.12,{vk:.5,gl:[lerp(-9,-15,L),lerp(-2,8,L)],rot:T>143.6?'o':'n',r:.03*Math.sin(T*1.5)});c.restore()}
// ---- 28б. «я скуку забиваю»: телефоном, как молотком, — тучку вбивают в пол
const UD=[144.56,144.95,145.36],POL=868;
function s28b(c,T){bel(c);let n=0;while(n<3&&T>=UD[n])n++;const d=n?T-UD[n-1]:9,tr=n?spr(d,9,9)*(12+6*n):0,z=1.02+.05*u(T,144.2,145.72);c.save();kam(c,1010,560+tr,z);
 // куда вбита тучка: каждый удар — на треть ниже
 const G=[640,772,888,968],yc=n?lerp(G[n-1],G[n],eo(u(d,0,.07)))+(n<3?-14:-6)*Math.max(0,spr(d-.07,4,9))*(d>.07?1:0):G[0]+6*Math.sin(T*5),szh=n?1-.2*Math.exp(-d*14):1;
 // лапа с телефоном: замах — удар — подъём; ось за левым краем
 const O=[-400,560],R0=1400,vys=i=>G[i]-198-O[1]-160,uo=i=>Math.asin((vys(i)+[62,36,8][i])/R0),VV=-.42;let a=VV;
 for(let i=0;i<3;i++){const t=UD[i];if(T>=t-.13&&T<t)a=lerp(i?VV:-.5,uo(i),ei(u(T,t-.13,t)));else if(T>=t&&T<(i<2?UD[i+1]-.13:999))a=lerp(uo(i)+(yc-G[i])/R0+.09*eo(u(T,t,t+.07)),i<2?VV:-.2,ss(u(T,t+.1,t+(i<2?.25:.34))))}
 if(T<UD[0]-.13)a=lerp(-.3,-.5,ss(u(T,144.2,144.42)));
 // пол: тучка уходит под него
 ten(c,1010,POL+6,560,22,.3);c.save();c.beginPath();c.rect(-200,-400,2400,POL+400);c.clip();tucha(c,T,1010,yc+(1-szh)*150,1.62,{sx:1/szh**.6,sy:szh,vk:n?(d<.16?.92:.25):.3,gl:n<3?[-14,-10]:[-12,-14],rot:'o',r:n?.05*spr(d,5,7):.015*Math.sin(T*3)});c.restore();
 lin_(c,[[230,POL],[700,POL+3],[1300,POL-2],[1800,POL+1]],9,TU,5);
 c.save();c.translate(O[0],O[1]);c.rotate(a);c.save();c.translate(1190,0);c.rotate(Math.PI/2);c.shadowColor='rgba(70,50,44,.28)';c.shadowBlur=26;c.shadowOffsetY=20;pic(c,'tel_zad',-160,-294,321,588);c.restore();c.save();c.translate(985,4);c.rotate(Math.PI/2);c.scale(.92,.92);c.translate(-222,-60);pic(c,'lapa_kota',0,0,445,1170);c.restore();c.restore();
 // удар: штрихи, пыль у пола, трещины
 if(n){const y=G[n-1]-190;shtr(c,1010,y,250,390,13,-Math.PI*.94,-Math.PI*.06,u(d,0,.24),15,5+n);pyl(c,T,UD[n-1],1010,POL-6,16,{r:22,v:330+60*n,w:330,h:70,d:.55,q:n})}
 for(let i=0;i<n;i++){const k=eo(u(T-UD[i],0,.12)),L=[[[640,0],[590,22],[566,58],[520,78]],[[1390,0],[1440,26],[1452,62],[1510,90]],[[1010,4],[990,40],[1030,70],[1010,112]]][i];lin_(c,L.map(q=>[q[0],POL+q[1]]),7,TU,3+i,false,k)}
 c.restore()}
const PL=[[126.22,'s25',s25,['bumaga',...SLT,'sp_telo','sp_gol','l_muzh','l_muzh_n','l_zhen','l_zhen_n','l_kass','m_polka','m_mon','lapa_kota','ogon_n']],[128.95,'s26a',s26a,['bumaga',...SLT,'sp_telo','sp_gol','l_muzh','l_muzh_n','l_zhen','l_zhen_n','l_kass','m_polka','m_mon','lapa_kota','ogon_n']],[131.5,'s26b',s26b,[...SLT,...KT('k_ochered'),...KT('k_magaz'),'m_polka','bumaga','r_tel','r_pust','r_zad','r_bol','ogon_n']],[135.5,'s27',s27,[...SLT,...KT('k_magaz'),'ik_tt','bumaga','r_tel','r_pust','r_zad','r_bol','ogon_n']],[140.85,'s28',s28,[...KT('k_dumal'),'v_tucha','ogon_n']],[144.2,'s28b',s28b,['lapa_kota','tel_zad','v_tucha']]];
module.exports={PL,ruka,chert,vopros,lyudi};
