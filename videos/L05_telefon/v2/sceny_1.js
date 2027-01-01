'use strict';
// Первая минута, 0:00–1:07. Каждая сцена — на своих словах голоса (время слов — slova.json из speech_timing)
const M=require('../../../zhivoy/mir.js');
const {createCanvas,W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,POZ,kam,naezd,cx,zt,ogon,dym,zvezda,lin_,ugl,put,akv,txt,pic,kus,pom3,kot,hop,bel,svet,ten,shtr,nadst,mip,R,TU,X,nad,krP,serd,EW,EH,rolik,lenta,tel,uved,sred,POR,ROL,SLT,komnata,skam,okno,lampa,lapa,golova,SID,okr}=M;
// холсты для частей кадра: рисуем отдельно, потом кладём с маской
const HL={},holst=(n,w=W,h=H)=>{const q=HL[n]||(HL[n]=createCanvas(w,h)),c=cx(q);c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.clearRect(0,0,w,h);return[q,c]};
// ---- 1. «Зависишь от телефона?» Лента кадров вокруг кота живая: ролики бегут по ней от телефона
// клетка: левый верх, правый верх, правый низ, левый низ; куда бежит лента (±1 вдоль верхнего края); порядок от телефона
const KL=[[[1770,390],[1942,376],[2040,446],[1866,466],1,2],[[1885,490],[2063,465],[2165,640],[1978,683],1,3],[[2027,735],[2213,673],[2337,810],[2172,922],1,4],
 [[2440,435],[2612,527],[2625,625],[2473,560],1,5],[[2461,583],[2622,650],[2562,836],[2400,775],1,6],[[2370,817],[2507,870],[2420,1010],[2218,968],1,7],[[2785,655],[2936,788],[2876,930],[2738,812],1,8],[[2725,838],[2860,956],[2796,1036],[2588,980],1,9],
 [[1648,781],[1762,794],[1730,935],[1625,925],-1,1],[[1788,795],[1922,815],[1900,945],[1750,940],-1,2],
 [[1880,1062],[2045,1022],[2155,1173],[1975,1252],-1,13],[[2105,1027],[2450,1040],[2470,1190],[2213,1187],-1,12],[[2465,1042],[2712,1055],[2672,1268],[2430,1256],-1,11],[[2741,1060],[2962,1112],[2922,1330],[2699,1271],-1,10],
 [[2808,1248],[2998,1138],[3122,1312],[2943,1426],1,14],[[2468,1562],[2690,1497],[2816,1632],[2605,1693],-1,15],
 [[1938,1601],[2232,1621],[2288,1783],[1945,1808],-1,16],[[1637,1522],[1903,1617],[1852,1805],[1550,1712],-1,17],[[1333,1385],[1580,1493],[1488,1686],[1282,1590],-1,18],[[1021,1304],[1268,1372],[1228,1588],[994,1513],-1,19],[[787,1128],[1071,1126],[1080,1337],[802,1332],-1,20],[[445,1064],[698,1130],[640,1335],[391,1250],-1,21]];
const VID={20:[[787,1128],[1071,1126],[1071,1206],[1002,1262],[996,1337],[802,1332]],10:[[2741,1060],[2950,1108],[2768,1212],[2756,1284],[2699,1271]]};
const MIN={};function mini(c,T,n,vid){const [q,g]=MIN[n]&&MIN[n].T===T?[MIN[n].q]:holst('mini'+n,392,312);if(g){g.save();g.scale(392/366,392/366);g.translate(-20,-345);const r=ROL[n];if(r.f)pic(g,'sh_f_'+r.f,0,0,EW,EH);r.d(g,T+hash(r.t.length)*3);g.restore();MIN[n]={q,T}}return q}
// лента продвигается рывками, как под пальцем
const RYV=[[.12,.24],[.52,.24],[.95,.22],[1.32,.22],[1.66,.2]],shag=T=>RYV.reduce((s,[t,d])=>s+eo(u(T,t,t+d)),0);
function kletki(c,T,ph){const z=c.getTransform(),[q,g]=holst('kletki');g.setTransform(z);for(const [a,b,d,e,zn,n] of KL){const P=VID[n]||[a,b,d,e];g.save();put(g,P);g.clip();
  // картинка кладётся по трём углам с запасом: четвёртый угол почти на месте
  const mx=(a[0]+b[0]+d[0]+e[0])/4,my=(a[1]+b[1]+d[1]+e[1])/4,ux=((b[0]-a[0])+(d[0]-e[0]))/2,uy=((b[1]-a[1])+(d[1]-e[1]))/2,vx=((e[0]-a[0])+(d[0]-b[0]))/2,vy=((e[1]-a[1])+(d[1]-b[1]))/2,k=1.16;
  g.transform(ux*k,uy*k,vx*k,vy*k,mx-(ux+vx)*k/2,my-(uy+vy)*k/2);const f=ph-Math.floor(ph),i0=((n-Math.floor(ph))%POR.length+POR.length*3)%POR.length,i1=(i0+POR.length-1)%POR.length;g.imageSmoothingQuality='high';g.drawImage(mini(g,T,POR[i0]),0,0,392,312,zn*f,0,1,1);if(f>0){g.drawImage(mini(g,T,POR[i1]),0,0,392,312,zn*(f-1),0,1,1);g.fillStyle='#fff';g.fillRect(zn>0?f-.025:-f+.975,-.1,.05,1.2)}g.restore()}
 g.globalCompositeOperation='destination-in';pic(g,'s1_maska');g.setTransform(1,0,0,1,0,0);c.save();c.setTransform(1,0,0,1,0,0);c.drawImage(q,0,0);c.restore()}
function s1(c,T){bel(c);const L=.34,k=eo5(u(T,-.04,.5)),d=T-.96,ud=spr(d,2.6,5.5)*.035+.03*u(T,.5,1.96);
 // начинаем вплотную у глаз и телефона, вылетаем на весь ковёр
 const A=[1130,560,1.62,-.05],B=[1672,980,.562,0],q=naezd(A,B,k),z=q[2]*(1+ud);c.save();kam(c,q[0]-(q[0]-1500)*ud,q[1],z,q[3]);
 const ph=shag(T);kletki(c,T,ph);c.save();c.globalCompositeOperation='multiply';pic(c,'s1_fon');c.restore();
 // зрачки бегают за лентой
 const [zc,g]=holst('zr1',900,560),dv=[kf(T,[[0,0],[.12,0],[.24,9],[.5,-5],[.6,8],[.93,-6],[1.03,10],[1.3,-5],[1.4,8],[1.66,-6],[1.76,8]]),kf(T,[[0,0],[.12,2],[.24,12],[.5,-3],[.6,11],[.93,-3],[1.03,14],[1.3,-3],[1.4,11],[1.66,-3],[1.76,10]])];g.scale(2,2);pic(g,'s1_zr',dv[0],dv[1],450,280);g.globalCompositeOperation='destination-in';pic(g,'s1_gm',0,0,450,280);c.imageSmoothingQuality='high';c.drawImage(zc,860,580,450,280);
 // свет экрана на морде меняется вместе с роликом
 const cv=['255,140,160','255,214,90','150,130,255','255,130,90','255,170,120','110,225,190','130,215,140','140,200,255','255,225,120','170,215,255'][Math.floor(ph+.5)%10];{const q=c.getTransform(),[lx,lg]=holst('svet1');lg.setTransform(q);svet(lg,1180,640,430,cv,.42);lg.globalCompositeOperation='destination-out';pic(lg,'s1_maska');lg.setTransform(1,0,0,1,0,0);c.save();c.setTransform(1,0,0,1,0,0);c.globalCompositeOperation='overlay';c.drawImage(lx,0,0);c.restore()}
 ogon(c,2356,1138,262,T,'n',{q:3,gl:.7});c.restore()}
const PL=[[0,'s1',s1,[...SLT,'bumaga','ogon_n','ogon_z','ogon_g','s1_fon','s1_maska','s1_zr','s1_gm']]];
module.exports={PL};
