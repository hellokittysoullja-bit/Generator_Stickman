'use strict';
// 1:24–1:47. По привычке, «Сохранить» и 25 секунд, полчаса в шортсах, файл давно сохранён, очередь за продуктами
const M=require('./mir.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,GLAZ,kam,naezd,zt,ogon,dym,zvezda,lin_,ugl,put,akv,txt,pic,kot,hop,bel,svet,ten,shtr,nadst,R,TU,X,EW,EH,lenta,rolik,tel,SLT,SLD,domoy,ikM,znachok,createCanvas,cx,lapa,cifer,strel,nad,krP,uved,konf,iskat,ramka,derzh,POR}=M;
const {pyl,naEkr}=require('./sceny_4.js');
const KT=n=>[n,n+'_bz','zr_'+n,'zv_'+n].filter(iskat);
// карточка ролика: один раз рисуется в запас, дальше летает картинкой
const KAR={};function kartochka(c,n,x,y,s,r=0,o={}){let k=KAR[n];if(!k){k=KAR[n]=createCanvas(446,906);const g=cx(k);g.translate(20,20);g.save();put(g,ugl(0,0,EW,EH,44));g.clip();rolik(g,n,3.1);g.restore();lin_(g,ugl(0,0,EW,EH,44),13,TU,3,true)}c.save();c.translate(x,y);c.rotate(r);c.scale(s*(o.sx??1),s);if(o.ten){const z=zt(c);c.shadowColor='rgba(74,44,32,.3)';c.shadowBlur=22*z;c.shadowOffsetY=16*z}c.imageSmoothingQuality='high';c.drawImage(k,-223,-453);c.restore()}
// окно загрузки с экрана ноутбука отдельной вещью: x,y — центр
function okno5(c,T,x,y,s,r,o){c.save();c.translate(x,y);if(r)c.rotate(r);c.scale(s,s);c.translate(-X.WX-X.WW/2,-X.WY-X.WH/2);X.okoshko(c,T,o);c.restore()}
// ---- 18а. «Ты берёшь его по привычке»: лапа сама проходит мимо тетради к телефону
function s18a(c,T){bel(c);const t1=84.66,t2=85.2,k=ss(u(T,t1+.12,t2)),SW=[85.5,85.76,86.0],fl=t=>{const q=T-t;return q<-.1||q>.2?0:q<0?ei(u(q,-.1,0)):1-eo(u(q,0,.2))},f=SW.reduce((a,t)=>a+fl(t),0),z=lerp(1,1.05,u(T,84.25,86.2)),P=[lerp(1470,1090,k),lerp(390,548,k),lerp(.42,-.03,k),lerp(.62,.98,k)];c.save();kam(c,960,540,z);
 nadst(c,'bloknot',560,560,-.07,.52,{vys:0});nadst(c,'karand',930,640,.32,.52,{vys:0});
 const von=T>t2-.06,g0=von?1-eo(u(T,t2-.06,t2+.12)):1;tel(c,P[0],P[1],P[3],P[2],g=>lenta(g,T,SW,{i0:1}),{ten:1,vys:.2+.5*Math.sin(Math.PI*k),gas:g0*.96});
 const q=kf(T,[[84.25,[560,1230,.5]],[t1,[P[0]-0,P[1]+90,.0],io]]),L=T<t1?q:[P[0]+lerp(0,60,k),P[1]+lerp(90,300,k)-150*f,.08+.35*f];const w=T<t1?.75*Math.sin(Math.PI*u(T,84.25,t1)):L[2];lapa(c,L[0],L[1],lerp(.3,.05,ss(u(T,84.3,t2))),w,{s:1.02});
 shtr(c,1470,300,170,240,6,-2.6,-.4,u(T,t1,t1+.22),9,4);c.restore()}
// ---- 18б. «Нажал „сохранить“, и файл грузится двадцать пять секунд»
const KL8=86.66;
function s18b(c,T){bel(c);const q=ss(u(T,87.0,87.6)),q2=ss(u(T,88.3,88.95)),d=T-KL8;let m=naezd([1470,350,1.5],[960,606,1.6],q);if(q2>0)m=naezd([960,606,1.6],[1010,622,2.05],q2);c.save();kam(c,m[0],m[1]+(d>0?spr(d,7,13)*5:0),m[2]*(1+.02*u(T,86.2,90.3)));
 const kx=kf(T,[[86.15,[1190,600]],[86.54,[1640,184],io],[86.95,[1640,184]],[87.5,[1520,850],ss],[90.4,[1540,866]]]),sk=T<88.52?null:25-Math.floor(T-88.52);
 X.ekr(c,T,{pech:1,kn:T>KL8&&T<KL8+.16,kur:kx,chas:'1431',ok:T>87.0?{k:u(T,87.0,87.24),pr:.02+.055*u(T,87.8,90.5),sek:sk,t0:88.52+Math.floor(Math.max(0,T-88.52))}:null});ramka(c,1541,172,262,74,18,u(T,KL8,KL8+.3),'#e2433f',10);pic(c,'nb_pered',-220,-130,2360,1760);c.restore()}
// ---- 19а. «Какой смысл ждать…»: кот висит на окне загрузки, рядом выпрыгивает телефон
function s19a(c,T){bel(c);const t1=92.2,d=T-t1,z=lerp(1,1.05,u(T,90.3,93.05)),S=1.6,YO=812,KR_=YO-165*S+16,p=back(u(T,t1-.1,t1+.2),1.7);c.save();kam(c,960,540,z);ten(c,960,1072,640,24,.26);
 const PH=[1530,lerp(KR_+330,KR_-150,p),.1+.03*Math.sin(T*46)*(d>.2&&d<.7?1:0)];if(T>t1-.1)tel(c,PH[0],PH[1],.5,PH[2],g=>{domoy(g,T,{});uved(g,'uv_video',330,u(T,t1+.12,t1+.3));uved(g,'uv_video2',470,u(T,t1+.34,t1+.52))},{ten:1,vys:.4});
 const v=ss(u(T,90.75,91.2))*(1-ss(u(T,91.3,91.7)));
 if(T<t1)kot(c,'kot_skuka',{x:880,y:KR_+5*v,s:.6,T,uh:[-3*v,3*v],hv:-4,ml:[[90.62,.08],[91.0,.36]],og:{h:lerp(.17,.12,u(T,90.3,92)),st:'n'}});
 else{const h=hop(T,t1,24);kot(c,'kot_kosit',{x:880,y:KR_+h.y,s:.52,T,sy:h.sy,sx:h.sx,zr:[lerp(-14,16,eo(u(T,t1,t1+.14))),lerp(4,-4,eo(u(T,t1,t1+.14)))],uh:[4*spr(d,4,6),-4*spr(d,4,6)],hv:7*spr(d,2.2,4),ml:[[92.72,.05]],og:{h:.14,st:'n'}})}
 if(v>.15)dym(c,884,KR_-120,70*v,T*2.2,.8*v,2);
 okno5(c,T,960,YO,S,0,{pr:.075+.02*(T-90.3),sek:25-Math.floor(T-88.52),t0:88.52+Math.floor(T-88.52)});shtr(c,1530,KR_-160,240,320,7,-2.7,-.45,u(T,t1+.02,t1+.28),11,5);c.restore()}
// ---- 19б. «…если можно взять телефон и открыть ролики?»: тычет в TikTok, окно загрузки осталось позади
function s19b(c,T){bel(c);const tp=93.34,x=1090,y=548,s=1.06,r=.02,z=lerp(1,1.07,ss(u(T,93.05,94.7))),SW=[94.1,94.42],I=ikM(12),P=naEkr(x,y,s,r,...I),go=T>tp+.05,k=eo(u(T,tp+.05,tp+.32)),f=SW.reduce((a,t)=>a+Math.max(0,1-Math.abs(T-t)/.14),0);c.save();kam(c,lerp(900,1010,u(T,93.05,94.7)),540,z);
 okno5(c,T,400,330,.82,-.05,{pr:.13+.02*(T-93),sek:Math.max(20,25-Math.floor(T-88.52)),t0:88.52+Math.min(5,Math.floor(T-88.52))});
 tel(c,x,y,s,r+.008*(T>tp?spr(T-tp,5,9):0),g=>{domoy(g,T,{mod:i=>i==12?{s:T<tp?1+.06*Math.sin((T-93)*18):.9,bezt:1}:null});if(go){g.save();if(k<1){g.beginPath();g.arc(...I,k*960,0,TAU);g.clip()}lenta(g,T,SW,{i0:4});g.restore();if(k<1){g.beginPath();g.arc(...I,k*960,0,TAU);g.lineWidth=12*(1-k);g.strokeStyle='#fff';g.stroke()}}},{ten:1,vys:.5});
 derzh(c,x,y,s,r,{kto:['lp_l']});const q=kf(T,[[93.0,[1500,1290,.9]],[tp,[P[0]+6,P[1]+36,0],io],[tp+.12,[P[0]+6,P[1]+36,0]],[93.9,[x+150,y+330,.35],ss],[94.7,[x+150,y+330,.35]]]);lapa(c,q[0],q[1]-190*f,-.16,q[2]+.2*f,{fl:1,s:.9});shtr(c,P[0],P[1],60,120,6,-2.9,-.2,u(T,tp,tp+.2),8,3);c.restore()}
// ---- 20а. «Через тридцать минут ты ловишь себя на том, что всё ещё листаешь шортсы»: гора просмотренного растёт
const CB=[1508,312,1.02],T20=[95.02,95.95],K20=(()=>{const a=[];let t=94.72,i=0;while(t<98.95){a.push(t);t+=t<T20[0]-.05?.26:t<T20[1]-.05?.062:t<97.7?(t<96.2?.32:.5):.27;i++;if(i>60)break}return a})(),
 KUCH=i=>{const r=i%2?1:-1,j=i>>1,ryad=j%6,sl=Math.floor(j/6);return[r<0?120+ryad*78-sl*16:1290+ryad*92+sl*12,1010-sl*46-26*hash(i*1.7)-(r<0?14*(5-Math.abs(ryad-2)):14*(5-Math.abs(ryad-2))),(hash(i*2.9)-.5)*1.5]};
function s20a(c,T){bel(c);const z=lerp(1,1.07,ss(u(T,95.9,98.95))),b=ss(u(T,...T20)),bg=T>T20[0]&&T<T20[1]?Math.sin(Math.PI*u(T,...T20)):0,x=880,y=968,s=.7,lov=eo(u(T,96.05,96.2))*(1-ss(u(T,97.25,97.5))),kl=K20.reduce((a,t)=>a+Math.max(0,1-Math.abs(T-t)/.11)*(T<T20[0]||T>T20[1]?1:.5),0);c.save();kam(c,960,540,z);
 // часы: прошло полчаса
 c.save();c.translate(CB[0],CB[1]);c.rotate(.03*(T>T20[1]?spr(T-T20[1],3,5):0));c.scale(CB[2],CB[2]);pic(c,'d_nast',-230,-226,460,460);const mn=.05+.5*b;if(b>0){c.save();c.globalCompositeOperation='multiply';c.beginPath();c.moveTo(0,0);c.arc(0,0,158,(.05-.25)*TAU,(mn-.25)*TAU);c.closePath();c.fillStyle='#ffb3a6';c.fill();c.restore()}if(bg>.05){c.save();c.globalAlpha=.4*bg;const g=c.createConicGradient(mn*TAU-Math.PI/2,0,0);g.addColorStop(0,'rgba(60,44,40,0)');g.addColorStop(.55,'rgba(60,44,40,0)');g.addColorStop(1,'rgba(60,44,40,.7)');c.fillStyle=g;c.beginPath();c.arc(0,0,150,0,TAU);c.fill();c.restore()}strel(c,.215+.042*b,84,15);strel(c,mn,134,10);c.beginPath();c.arc(0,0,13,0,TAU);c.fillStyle=TU;c.fill();c.restore();
 shtr(c,CB[0],CB[1],240,300,10,0,TAU*.9,u(T,T20[1],T20[1]+.26),11,3);
 const PH=[x+(1340-800)*s,y+(925-1310)*s];K20.forEach((t,i)=>{const p=u(T,t,t+.5);if(p<1||i>70)return;const [kx,ky,kr]=KUCH(i);kartochka(c,POR[(i+2)%10],kx,ky,.27,kr,{ten:1})});
 const let_=l=>K20.forEach((t,i)=>{const p=u(T,t,t+.5);if(p<=0||p>=1)return;const [kx,ky,kr]=KUCH(i),e=p;if((kx<900)!==l)return;kartochka(c,POR[(i+2)%10],lerp(PH[0]+30,kx,e),lerp(PH[1],ky,e)-(1500*e*(1-e))*(kx>900?.62:.86),lerp(.12,.27,Math.min(1,p*2.4)),lerp(.3,kr,e))});let_(true);
 ten(c,x+30,1032,560,34,.4);pic(c,'podushka',x-(800-105)*s,y+(1139-1310)*s,1484*s,395*s);
 kot(c,'k_podush',{x,y,s,T,r:.006*Math.sin(T*2)+.012*lov,zr:[lerp(10,24,lov),lerp(2,-26,lov)],hv:4*Math.sin(T*1.6),uh:[-4*lov,4*lov],ml:[[95.4,.06],[96.02,.06],[97.4,.07],[98.3,.05]],og:{h:lerp(.13,.085,b),st:{n:1-b,z:b}},nad:g=>{g.save();g.transform(176/438,-15/438,-168/898,332/898,1322,918);tel(g,0,0,1,0,e=>lenta(e,T,K20,{i0:2,d:T>T20[0]&&T<T20[1]?.06:.2}));g.restore();g.save();put(g,[[1347,981],[1350,972],[1359,962],[1373,956],[1390,953],[1408,956],[1420,967],[1424,981],[1420,1002],[1415,1019],[1406,1040],[1389,1063],[1366,1079],[1344,1083],[1327,1078],[1317,1069],[1313,1056],[1315,1045],[1326,1037],[1324,1027],[1324,1016],[1331,1004],[1348,996]]);g.clip();pic(g,'k_podush',0,0);g.restore()}});
 svet(c,PH[0],PH[1],300,'170,212,255',.2+.05*noise(T*8,1));
 let_(false);c.restore()}
// ---- 20б. «…а файл давно сохранился»: окно затянуло паутиной
function s20b(c,T){bel(c);const z=lerp(1.62,1.44,ss(u(T,98.95,100.4))),d=T-100.0;c.save();kam(c,lerp(960,1000,u(T,98.95,101.3)),586,z);X.ekr(c,T,{got:1,chas:'1501'});
 const {WX,WY,WW,WH}=X;c.save();c.globalAlpha=.95;c.translate(WX+WW,WY-6);c.scale(-1.05,1.05);pic(c,'v_pautina',0,0,300,300);c.restore();c.save();c.translate(WX,WY+WH+2);c.scale(.8,-.8);pic(c,'v_pautina',0,0,300,300);c.restore();
 // паучок спускается на нитке
 const py=lerp(-150,196,back(u(T,99.3,100.0),1.2))+8*Math.sin(T*2.6),px=WX+WW-196+7*Math.sin(T*1.9);lin_(c,[[WX+WW-190,WY+4],[px,WY+py-26]],2.4,'#8d8a94',2);if(T>99.3){c.save();c.translate(px,WY+py);c.rotate(.08*Math.sin(T*1.9));for(const q of [-1,1])for(let i=0;i<4;i++){const a=-.75+i*.5+.08*Math.sin(T*7+i*2);lin_(c,[[q*14,-4+i*4],[q*(34+2*i),-20+a*16],[q*(40+3*i),6+i*9+4*Math.sin(T*7+i)]],4,TU,i)}put(c,krP(0,0,23));c.fillStyle='#3f3a42';c.fill();for(const q of [-9,9]){c.beginPath();c.arc(q,2,7.4,0,TAU);c.fillStyle='#fff';c.fill();c.beginPath();c.arc(q-2,3.5,3.4,0,TAU);c.fillStyle=TU;c.fill()}c.restore()}
 pic(c,'nb_pered',-220,-130,2360,1760);c.restore()}
// ---- 21. «Или очередь за продуктами…»: мимо кассы и людей к коту; лента вместо очереди
const LUD=[['l_zhen',1923,278,.35],['l_muzh',1395,107,0]];
function s21(c,T){bel(c);const q=ss(u(T,101.5,103.5)),q2=ss(u(T,104.6,106.2));let m=naezd([2660,640,.94],[1250,636,.70],q);if(q2>0)m=naezd([1250,636,.70],[1160,733,.80],q2);const uh=ss(u(T,105.9,107.0)),sk=ss(u(T,104.1,104.5))*(1-ss(u(T,104.9,105.4)));c.save();kam(c,m[0],m[1],m[2]);
 pic(c,'m_polka',90,40);
 // касса: продавец, стойка, экран
 c.save();const kb=Math.sin(T*2.2)*2;pic(c,'l_kass',2960,336+kb);c.restore();c.save();c.translate(2380,850);akv(c,[[0,14],[1700,0],[1700,900],[0,900]],'#f0c48e',.9);akv(c,[[-26,-34],[1700,-42],[1700,38],[-26,46]],'#fbe0b8',.9);lin_(c,[[-26,46],[-26,-34],[1700,-42]],7,TU,3);lin_(c,[[-26,46],[1700,38]],6,TU,4);lin_(c,[[2,48],[2,900]],6,TU,5);for(const x of [240,520,800,1080,1360])lin_(c,[[x,60],[x,900]],3,'#c98f52',x);c.restore();pic(c,'m_mon',2440,340);
 for(const [n,x,y,f] of LUD){const w=uh*(n=='l_zhen'?1500:1250),st=uh>0&&uh<1?Math.abs(Math.sin((T-105.9)*TAU*1.5+f*9))*16:0,k=1+.004*Math.sin(T*1.8+f*7),im=IMG[n];c.save();c.translate(x+im.width/2+w,y+im.height-st);c.rotate(.012*Math.sin(T*1.3+f*5)+(uh>0&&uh<1?.02*Math.sin((T-105.9)*TAU*1.5+f*9):0));c.scale(1,k);pic(c,n+'_n',-im.width/2,-2);pic(c,n,-im.width/2,-im.height);c.restore()}
 // ролики встают в очередь к его телефону
 const G=[1210,1010],V=[];for(let i=0;i<7;i++){const t0=106.06+i*.27,p=u(T,t0-.5,t0+.5);if(p<=0||p>=1)continue;const x=lerp(3000,G[0],p<.8?p/.8*.86:.86+(p-.8)/.2*.14),kk=p<.8?1:1-ei((p-.8)/.2)*.88;V.push([i,x,lerp(700,G[1],p<.8?0:(p-.8)/.2)-26*Math.abs(Math.sin(p*9)),.8*kk,-.05*Math.sin(p*9)])}V.reverse().forEach(([i,x,y,s,r])=>kartochka(c,POR[(i+5)%10],x,y,s,r,{ten:1}));
 const on=u(T,105.76,105.9);if(on>0)shtr(c,1210,1020,210,280,6,-2.6,-.6,u(T,105.78,106.02),14,2);kot(c,'k_ochered',{x:205+740,y:411+1546+6*sk,s:1,T,r:.01*Math.sin(T*1.4)-.012*sk,zr:[lerp(0,-20,sk),lerp(0,-4,sk)],hv:3*Math.sin(T*1.5),uh:[-4*sk,4*sk],ml:[[103.7,.06],[104.5,.3],[105.7,.06],[106.7,.05]],og:{h:.115,st:{n:1-u(T,103.9,104.6),z:u(T,103.9,104.6)}}});if(sk>.2)dym(c,900,900,110*sk,T*2,.8*sk,2);
 if(on>0){svet(c,1020,980,420,'150,205,255',on*(.34+.1*noise(T*9,4)))}c.restore()}
const PL=[[84.3,'s18a',s18a,[...SLT,'bloknot','karand','lapa_kota']],[86.18,'s18b',s18b,[...X.SL,'ogon_n']],[90.35,'s19a',s19a,[...X.SL,...SLT,...KT('kot_skuka'),...KT('kot_kosit'),...SLD,'uv_video','uv_video2','ogon_n','ogon_z']],[93.05,'s19b',s19b,[...X.SL,...SLT,...SLD,'lp_l','lapa_kota','ogon_n']],[94.7,'s20a',s20a,[...SLT,...KT('k_podush'),'podushka','d_nast','ogon_n','ogon_z']],[98.95,'s20b',s20b,[...X.SL,'v_pautina','ek_ch_1501']],[101.35,'s21',s21,[...SLT,...KT('k_ochered'),'m_polka','l_kass','l_zhen','l_zhen_n','l_muzh','l_muzh_n','m_mon','bumaga','ogon_n','ogon_z']]];
module.exports={PL,kartochka,okno5};
