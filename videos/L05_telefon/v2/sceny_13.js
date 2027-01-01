'use strict';
// 4:47–5:03. «Что легче: закончить работу или идти в коридор…»: карта, где до работы один шаг, а до телефона целая дорога
const M=require('../../../zhivoy/mir.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,GLAZ,kam,naezd,zt,ogon,dym,zvezda,lin_,ugl,put,akv,pic,kot,hop,bel,svet,ten,shtr,nadst,R,TU,X,EW,EH,lenta,rolik,tel,SLT,SLD,znachok,lapa,nad,krP,konf,iskat,ramka,serd,POR,strel}=M;
const {pyl,puf,bukvy,chert,pesok,galka}=require('../../../zhivoy/detali.js');
const KT=n=>[n,n+'_bz','zr_'+n,'zv_'+n].filter(iskat);
// дорога: 13 камней до поворота, поворот, обратно
const KAM=[];for(let i=0;i<13;i++)KAM.push([440+i*272,1010+16*Math.sin(i*1.7)]);KAM.push([3985,1190],[4090,1450],[3985,1710]);for(let i=0;i<15;i++)KAM.push([3720-i*272,1890+16*Math.sin(i*1.9)]);
const CV=['#ffc9d2','#ffe08a','#bfe0ff','#c9efb8','#dccbff'],DELO=[-1010,1010],TL=[-560,1880];
function kamen(c,x,y,i,k,on){if(k<=0)return;const s=back(k,1.5);c.save();c.translate(x,y);c.scale(s,s);c.beginPath();c.ellipse(0,20,112,46,0,0,TAU);c.fillStyle='#8d7a72';c.fill();c.lineWidth=7;c.strokeStyle=TU;c.stroke();c.beginPath();c.ellipse(0,0,112,46,0,0,TAU);c.fillStyle=on?'#ffb03a':CV[i%5];c.fill();c.stroke();c.beginPath();c.ellipse(-26,-14,46,12,-.12,0,TAU);c.fillStyle='rgba(255,255,255,.6)';c.fill();c.restore()}
function stolik(c,T,gl){const [x,y]=DELO;ten(c,x,y+16,420,40,.35);c.save();c.translate(x,y);pic(c,'d_stolik',-400*.96,-620*.96,800*.96,640*.96);if(gl>0)svet(c,-20,-700,560,'255,214,110',.55*gl);c.save();c.translate(66,-468);ten(c,-30,6,250,22,.3);c.scale(.42,.42);pic(c,'nb_bok',-740,-690);c.restore();
 // экран виден сбоку светлой полосой, рядом лист
 c.save();c.translate(-206,-452);c.rotate(-.05);put(c,[[-110,-14],[70,-40],[126,14],[-60,44]]);c.fillStyle='#fffdf6';c.fill();lin_(c,[[-110,-14],[70,-40],[126,14],[-60,44]],5.5,TU,2,true);c.restore();c.restore()}
function shkaf(c,T,x,y,s){c.save();c.translate(x,y);c.scale(s,s);c.beginPath();c.rect(-1150,-1790,2300,1830);c.clip();pic(c,'shk3_fon',-1672,-1760);c.restore()}
// свёрток раскатывается: o 0…1
function raskat(c,T,x,y,o){const L=620*o,r=.42*(1-.62*o);if(o>0){c.save();c.translate(x-190,y+6);put(c,[[0,-46],[L+40,-46],[L+64,46],[-24,46]]);c.save();c.clip();c.fillStyle='#ff9cb0';c.fillRect(-60,-60,1000,140);for(let i=0;i<4;i++){c.fillStyle='#fffaf6';const y0=-40+i*24;c.fillRect(-60,y0,1000,11)}c.restore();lin_(c,[[0,-46],[L+40,-46],[L+64,46],[-24,46],[0,-46]],6,TU,3);c.restore()}
 if(o<1){c.save();c.translate(x+L,y-90*(1-.5*o));c.rotate(o*9);c.restore();c.save();c.translate(x+L,y+40);c.scale(r/.42*.46,r/.42*.46);pic(c,'p_rulon',-660,-540,1320,600);c.restore()}}
// где кот: точки пути [время, камень]
const HOD=[[293.2,-1],[293.42,0],[293.6,1],[293.78,2],[293.96,3],[294.16,4],[294.34,5],[294.52,6],[294.7,7],[295.92,7],[296.0,9],[296.1,11],[296.2,12],[296.28,13],[296.36,14],[296.44,15],[296.56,17],[296.7,18],[298.02,18],[298.14,20],[298.26,22],[298.38,23],[299.26,23],[299.36,25],[299.48,27]];
const TK=i=>i<0?[0,1000]:KAM[i];
function gde(T){let a=HOD[0],b=HOD[0];for(let i=0;i<HOD.length-1;i++)if(T>=HOD[i][0]&&T<HOD[i+1][0]){a=HOD[i];b=HOD[i+1]}if(T>=HOD[HOD.length-1][0])a=b=HOD[HOD.length-1];const k=b[0]>a[0]?clamp((T-a[0])/(b[0]-a[0])):0,A=TK(a[1]),B=TK(b[1]),dv=a[1]!=b[1];return{x:lerp(A[0],B[0],k),y:lerp(A[1],B[1],k)-(dv?Math.min(170,30+.35*Math.hypot(B[0]-A[0],B[1]-A[1]))*Math.sin(Math.PI*k):0),dv,n:a[1]}}
const KR1=[3000,1856],KR2=[1096+0,1856];
function karta(c,T,o={}){const kk=i=>o.vse?1:u(T,289.7+i*.035,289.95+i*.035);
 // дверь, шкаф, песочные часы, телефон в самом конце
 const st=t=>o.vse?1:back(u(T,t,t+.22),1.5);
 {const k=st(290.0);c.save();c.translate(1240,960);c.scale(k,k);ten(c,20,6,230,22,.3);pic(c,'dv_kom',-232*.98,-930*.98,464*.98,945*.98);c.restore()}
 {const k=st(290.1);c.save();c.translate(2610,968);c.scale(k,k);shkaf(c,T,0,0,.50);c.restore()}
 KAM.forEach(([x,y],i)=>kamen(c,x,y,i,kk(i),i==3||i==7||i==18||i==23||i==27));
 kamen(c,-440,1010,3,o.vse?1:1,1);
 stolik(c,T,o.gl||0);
 {const k=st(290.7);c.save();c.translate(TL[0],TL[1]);c.scale(k,k);svet(c,0,-260,430,'150,205,255',.5);ten(c,0,10,150,22,.4);tel(c,0,-262,.56,-.04,g=>lenta(g,T,Math.floor(T*.8),{i0:4,d:1}),{ten:1});c.restore()}}
function ukaz(c,T,k,ml,mr){if(k<=0)return;c.save();c.translate(312,1000);c.scale(k,k);ten(c,0,8,120,16,.35);pic(c,'v_uk_stolb',-60,-1010,120,1022);c.save();c.translate(0,-905);c.rotate(.02+ml*.05);pic(c,'v_uk_l',-470,-95,520,190);c.restore();c.save();c.translate(0,-722);c.rotate(-.02-mr*.05);pic(c,'v_uk_r',-50,-95,580,190);c.restore();c.restore()}
// пятнадцать чёрточек — дугой над камнем: на сами камни не ложатся
const DG=.6;
function s48(c,T){bel(c);const g=gde(T),A=[352,526,.98],LV=[-256,560,.858];let m=naezd([368,541,.955],A,ss(u(T,287,289.6)));const q1=io(u(T,290.35,291.05)),q2=io(u(T,292.75,293.4));if(q1>0)m=naezd(A,LV,q1);if(q2>0)m=naezd(LV,[520,640,.80],q2);
 // дальше камера едет за котом
 if(T>293.3){const F=t=>{const p=gde(t),r2=p.y>1300;return[p.x+(r2?-40:260),r2?1490:690]};let sx=0,sy=0,n=0;for(let i=-9;i<=9;i++){const t=T+i*.045,w=1-Math.abs(i)/10,p=F(t);sx+=p[0]*w;sy+=p[1]*w;n+=w}const w=ss(u(T,293.3,293.75));m=[lerp(m[0],sx/n,w),lerp(m[1],sy/n,w),lerp(m[2],.80,w)]}
 const ot=io(u(T,300.02,300.62));if(ot>0)m=naezd(m,[1420,1150,.325],ot);
 c.save();kam(c,...m);const lg=T>289.6?Math.sin((T-289.6)*20)*Math.exp(-(T-289.6)*3):0,pg=T>289.95?Math.sin((T-289.95)*20)*Math.exp(-(T-289.95)*3):0;
 const gl=ss(u(T,291.0,291.4))*(1-ss(u(T,293.0,293.4)));karta(c,T,{gl:Math.max(gl,ot)});ukaz(c,T,back(u(T,287.9,288.12),1.6),lg,pg);
 // работа прямо перед тобой: один шаг
 if(T>291.9&&T<293.6){const a=1-ei(u(T,293.2,293.5));c.save();c.globalAlpha=a;strel(c,[[-250,700],[-360,610],[-520,600],[-640,690]],u(T,291.95,292.25),{w:13,col:'#e2433f'});bukvy(c,'1 шаг',-486,866,124,T,292.2,{dt:.05,ob:26,col:'#e2433f'});c.restore()}
 // дверь: кот проходит
 // шкаф: раскопал полотенце
 if(T>294.3){const o=io(u(T,295.1,295.62)),dr=T<295.1&&T>294.7?Math.sin(T*60)*7:0;if(T<297.4){raskat(c,T,2540+dr,930-(1-Math.pow(u(T,294.5,294.72),2))*430*(T<294.72?1:0),o);if(T>294.72)pyl(c,T,294.72,2540,960,9,{r:26,v:300,w:300});if(o>=1&&T<295.95){const p=T-295.62;c.save();c.translate(3190,800-60*Math.sin(Math.min(Math.PI,p*9)));c.rotate(-.1+.08*sprs(p,3,4));c.scale(.62,.62);pic(c,'v_tlezh',-318,-181);c.restore();shtr(c,3190,800,130,230,9,-2.9,-.2,u(p,0,.24),13,5)}}}
 // кружок пятнадцати секунд, дважды; пять минут песка
 const r1=u(T,296.6,297.0),o1=15-Math.floor(15*u(T,297.02,297.95)),r2=u(T,299.36,299.66),o2=15-Math.floor(15*u(T,299.64,300.5));
 const KA=KAM[18],KB=KAM[23],KC=KAM[27];
 if(r1>0&&T<298.3){c.save();c.globalAlpha=1-u(T,298.0,298.2);chert(c,KA[0],KA[1]-250,330,330,0,r1,o1,T,DG);c.restore();if(T>296.9&&T<298.1){const n=o1;c.save();c.translate(KA[0]+470,KA[1]-420);nad(c,String(n),0,0,190,{al:'center',ob:34});c.restore()}}
 {const k=o_(T,290.4);c.save();c.translate(KB[0]-330,KB[1]+20);c.scale(k,k);pesok2(c,T);c.restore()}
 if(T>298.4&&T<299.26){const mi=5*(1-u(T,298.5,299.12));c.save();c.globalAlpha=1-u(T,299.16,299.26);c.translate(KB[0]-330,KB[1]-560);nad(c,Math.floor(mi)+':'+String(Math.floor(mi%1*60)).padStart(2,'0'),0,0,150,{al:'center',ob:30});c.restore()}
 if(r2>0){chert(c,KC[0],KC[1]-250,330,330,0,r2,o2,T,DG);if(T>299.5&&T<300.3){c.save();c.translate(KC[0]+470,KC[1]-420);nad(c,String(o2),0,0,190,{al:'center',ob:34});c.restore()}}
 // кот
 const nd=T<293.2?0:1,DY=(T>296.72&&T<298.0)||T>299.5,W8=T>298.4&&T<299.26,vz=DY?Math.sin((T-296.72)*TAU*.75)*.5+.5:0;
 ten(c,g.x,(T<293.2?1000:lerp(g.y,TK(g.n)[1],1))+6,150,20,.32);
 if(!nd){const h=hop(T,289.62,20);kot(c,'kot_plechi',{x:0,y:1006+h.y,s:.62,sy:h.sy,sx:h.sx,T,zr:[kf(T,[[287,0],[288.0,0],[288.15,26,eo],[288.7,26],[288.85,0,eo],[289.62,0],[289.75,-34,eo],[289.98,-34],[290.1,34,eo],[290.3,34],[290.5,-40,eo],[292.8,-40],[293.0,34,eo]]),kf(T,[[287,0],[288.0,0],[288.15,-26,eo],[288.7,-26],[288.85,0,eo],[289.62,-14],[290.5,6,ss],[292.8,6]])],hv:5*Math.sin(T*2.2),uh:[5*lg,5*pg],ml:[[287.5,.05],[288.8,.05],[291.4,.06],[292.6,.05]],og:{h:.12,st:'n'}})}
 else if(DY)kot(c,'k_dysh',{x:g.x,y:g.y+4,s:.27+.004*vz,T,dyh:.2,sy:1+.03*vz,sx:1+.015*vz,hv:3*Math.sin(T*2),og:{h:.13,st:'n'}});
 else if(W8)kot(c,'k_pech',{x:g.x,y:g.y+4,s:.30,T,zr:[-34,20],hv:3*Math.sin(T*3),ml:[[298.7,.08],[299.0,.08]],og:{h:.11,st:'n'}});
 else kot(c,T>296.2?'k_pech':'k_shag',{x:g.x,y:g.y+4,s:T>296.2?.30:.31,T,r:g.dv?.05*Math.sin(T*30):0,hv:9*Math.sin(T*12),uh:[4*Math.sin(T*18),-4*Math.sin(T*18)],og:{h:.13,st:'n'}});
 if(ot>.4){const k=back(u(T,300.4,300.6),2);c.save();c.translate(-760,-70);c.scale(k,k);nad(c,'1 шаг',0,0,262,{al:'center',ob:50});c.restore();c.save();c.translate(2206,1520);c.scale(k,k);nad(c,KAM.length+' шаг',0,0,252,{al:'center',ob:48});c.restore()}
 c.restore()}
const o_=(T,t)=>back(u(T,t,t+.22),1.5);
const pesok2=(c,T)=>{const t=T>298.4&&T<299.3?T*1:T;pesok(c,t,0,0,.62,0)};
// ---- 49. «Согласись, легче доделать работу»
function s49(c,T){bel(c);const G=302.3,d=T-G,q=io(u(T,301.75,302.55)),m=naezd([1420,1150,.325*(1+.03*u(T,300.7,301.8))],[-337,574,.80],q);c.save();kam(c,m[0],m[1]+(d>0?spr(d,8,12)*8:0),m[2]);karta(c,T,{vse:1,gl:.4+.6*u(d,0,.2)});{c.save();c.translate(KAM[23][0]-330,KAM[23][1]+20);pesok2(c,T);c.restore()}ukaz(c,T,1,0,0);
 if(q<.9)for(const i of [18,27]){c.globalAlpha=1-ss(u(q,.5,.9));chert(c,KAM[i][0],KAM[i][1]-250,330,330,0,1,15,T,DG);nad(c,'15',KAM[i][0],KAM[i][1]-196,200,{al:'center',ob:38});c.globalAlpha=1}
 const a=1-ei(u(T,301.7,301.95));if(a>0){c.save();c.globalAlpha=a;c.save();c.translate(-760,-70);nad(c,'1 шаг',0,0,262,{al:'center',ob:50});c.restore();c.save();c.translate(2206,1520);nad(c,KAM.length+' шаг',0,0,252,{al:'center',ob:48});c.restore();c.restore()}
 // один прыжок через один камень
 const p1=u(T,301.86,302.06),p2=u(T,302.08,G),x=p2>0?lerp(-440,-500,p2):lerp(0,-440,p1),y=p2>0?lerp(994,990,p2)-120*Math.sin(Math.PI*p2):lerp(1006,994,p1)-230*Math.sin(Math.PI*p1),gt=T>=302.08;
 const sid=puf(c,-500,1082,.72);ten(c,x,1018,170,22,.35);if(!gt)kot(c,'kot_plechi',{x,y,s:.62,T,zr:[T<301.2?34*ss(u(T,300.8,300.95)):lerp(34,-40,eo(u(T,301.2,301.35))),0],hv:5*Math.sin(T*3),ml:[[301.15,.05]],og:{h:.12,st:'n'}});
 else{const h=d>0?hop(T,G,24):{y:0,sy:1,sx:1};kot(c,'kot_otdyh',{x:-474,y:p2<1?y+h.y:sid+h.y,s:.60,sy:h.sy,sx:h.sx,T,hv:5*Math.sin(T*3.4),uh:[d>0?5*spr(d,3,4):0,d>0?-5*spr(d,3,4):0],og:{h:.15,st:'g'}})}
 if(d>.3){const k=u(T,302.72,302.92);if(k>0){c.save();c.translate(-1210,190);c.scale(1+.3*Math.sin(Math.PI*k),1+.3*Math.sin(Math.PI*k));c.beginPath();c.arc(0,0,120,0,TAU);c.fillStyle='#5fcf5a';c.fill();c.lineWidth=11;c.strokeStyle=TU;c.stroke();galka(c,0,6,3.1,k,'#fff');c.restore();konf(c,T,302.76,-1210,190,30,{v:1100,sh:1.1});shtr(c,-1210,190,155,250,12,0,TAU,u(T,302.76,303.02),15,4)}}
 c.restore()}
const PL=[[286.95,'s48',s48,[...SLT,'dv_kom','shk3_fon','d_stolik','nb_bok','v_uk_stolb','v_uk_l','v_uk_r','p_rulon','v_tlezh','pes','bumaga','ogon_n',...KT('kot_plechi'),...KT('k_shag'),...KT('k_pech'),...KT('k_dysh')]],[300.72,'s49',s49,[...SLT,'podushka','dv_kom','shk3_fon','d_stolik','nb_bok','v_uk_stolb','v_uk_l','v_uk_r','pes','bumaga','ogon_n','ogon_g',...KT('kot_plechi'),...KT('kot_otdyh')]]];
module.exports={PL};
