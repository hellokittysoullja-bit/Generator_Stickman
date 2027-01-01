'use strict';
// 3:23–4:47. Термометр тяги, кот задаёт вопрос, статья со скрепкой и строка под маркером, график «на треть реже»
const M=require('../../../zhivoy/mir.js'),D=require('../../../zhivoy/detali.js'),P=require('../../../zhivoy/priemy.js');
const {W,H,TAU,R,clamp,lerp,u,ss,eo,io,ei,back,spr,hop,kf,ugl,put,lin_,krP,bel,kot,pic,ten,shtr,nadst,svet,naezd,kam,lenta,tel,TU}=M,{bukvy,galka,glUch}=D,{zag,pometka,strelka,klet,grafik,termo,statya,poloska,vedushchiy,lentochka,plashka}=P;
module.exports=A=>{const S=n=>A[n][2],SLO=n=>A[n][3];
const KT=n=>[n,n+'_bz','zr_'+n,'zv_'+n].filter(M.iskat);
// ---- 3:23–3:29. «Раздражает само желание открыть ленту»: между котом и телефоном падает градусник тяги
function s37(c,T){S('s37')(c,T);const p=back(u(T,205.5,205.75),1.4);if(p<=0)return;const k=kf(T,[[205.5,.95],[205.9,1],[206.6,.8,ss],[208.3,.26,ss],[209.4,.2]]);c.save();c.translate(1062,(1-p)*700);termo(c,1000-1000,842,430,k,{r:56});c.restore();
 bukvy(c,'тянет',1062,966,58,T,205.7,{ob:0});if(T>207.6)bukvy(c,'меньше',1062,1026,58,T,207.7,{ob:0,col:'#2fa84f'})}
// ---- 3:37–3:45. «Ответь на один вопрос»: стол размыт, кот смотрит на зрителя; уходит — и на столе видно, о чём вопрос
function s39(c,T){vedushchiy(c,T,217.2,219.46,g=>S('s39')(g,T),{x:520,kiv:[218.02,218.68],nad:g=>zag(g,T,[[['ОДИН',218.58]],[['ВОПРОС',218.7]]],1420,390,140,{do_:219.42})})}
// ---- 3:45–3:50. «Это проверяли в исследовании»: на стол ложится сама статья, потом она уезжает и вырастает Техас
function s41a(c,T){bel(c);const uh=ei(u(T,226.98,227.26)),k=eo(u(T,225.26,225.6)),d=T-225.54;if(T>226.9)S('s41a')(c,T);else{const h=hop(T,225.3,20);c.save();kam(c,960,540+(d>0?spr(d,8,12)*5:0),1);c.save();c.translate(1330+600*(1-0)-lerp(0,600,0)+lerp(500,0,eo(u(T,225.15,225.6))),0);c.save();c.translate(230-600,1400+h.y);c.rotate(.012*Math.sin(T*1.5));c.scale(.74,.74);pic(c,'uf_n',-440,-1870);glUch(c,kf(T,[[225.2,[-.9,.1]],[226.3,[-.9,.1]],[226.42,[0,.05],eo]]));c.restore();c.restore();c.restore()}
 if(uh<1&&T>225.2){c.save();c.translate(-1500*uh,-140*uh);statya(c,'ward2017',lerp(-900,620,k),640,.70,-.035-.12*(1-k)-.1*uh,{vid:'stopka',vys:1-k});c.restore()}
 zag(c,T,[['ИССЛЕДОВАНИЕ',226.17],['2017',226.5]],598,170,94,{do_:227.0})}
// ---- 3:58–4:04. Три стопки ответов подписаны: у кого где лежал телефон
function s42a(c,T){S('s42a')(c,T);const m=naezd([1916,905,.418],[1916,902,.424],u(T,238.1,242.2)),m2=naezd(m,[2876,1040,.535],io(u(T,242.3,242.98)));if(T>242.5)return;c.save();c.globalAlpha=1-u(T,242.3,242.5);kam(c,...m2);
 [['на столе',470,238.5],['в сумке',1790,238.72],['за дверью',3330,238.94]].forEach(([s,x,t],i)=>bukvy(c,s,x,470,150,T,t,{ob:0,dt:.02,col:i==2?'#2fa84f':'#e2433f'}));c.restore()}
// ---- 4:04–4:07. «Даже выключенный телефон мешал»: полоска из статьи, строка под маркером и перевод от руки
function s42b(c,T){bel(c);const k=io(u(T,243.78,243.8));c.save();c.translate(190,262);c.scale(.8,.8);S('s42b')(c,T);c.restore();
 const e=eo(u(T,243.84,244.12));if(e>0){poloska(c,'ward2017','the mere presence of these devices reduces available cognitive capacity',960,lerp(-160,118,e),.86,-.012,ss(u(T,244.2,245.5)),{w:1950,z:62});lentochka(c,150,lerp(-200,46,e),150,42,-.3,'zh');lentochka(c,1776,lerp(-200,40,e),150,42,.24,'zh')}
 pometka(c,T,['телефон рядом,','и думать труднее'],1536,420,61,244.88,{dt:.022,st:[[1560,530],[1540,780],[1300,985]]})}
// ---- 4:32–4:38. Второе исследование: карточка на ленте, потом телефон с паузой и замок
// «учёные из Гейдельберга»: замок и подпись встают чуть раньше, иначе её не успеть прочитать
function s47a(c,T){S('s47a')(c,T+.5*ss(u(T,276.2,277)))}
function s47s(c,T){bel(c);const k=eo(u(T,272.78,273.1)),d=T-273.1;c.save();kam(c,960,540+(d>0?spr(d,8,12)*5:0),1+.03*u(T,272.7,274.4));statya(c,'gruning2023',960,lerp(1500,640,k),1.04,.02+.1*(1-k),{vid:'lenta',vys:1-k});c.restore();zag(c,T,[['ЭТО',272.92],['ТОЖЕ',273.24],['ПРОВЕРЯЛИ',273.46]],960,150,104)}
// ---- 4:38–4:43. «В каждом третьем случае»: строка из статьи над рядом телефонов
function s47b(c,T){S('s47b')(c,T);const e=eo(u(T,278.5,278.8));if(e>0)poloska(c,'gruning2023','on average 36% of the times participants attempted opening a target app, they closed that app again',960,lerp(-200,126,e),.80,.008,ss(u(T,279.0,281.4)),{w:1900,z:66})}
// ---- 4:43–4:47. «За шесть недель — на треть реже»: лапы отстают от телефона, на листе падает линия
const LP=[-66,-114,5,33,61.5,90,118.5,147,175].map(a=>a*R),OTST=[1,3,7];
function s47c(c,T){bel(c);const nd=clamp(Math.floor((T-283.24)/.36)+1,0,6)*(T>283.24?1:0),d=T-286.0,z=lerp(1.0,1.04,u(T,282.9,287));c.save();kam(c,960,540+(d>0?spr(d,8,12)*7:0),z);svet(c,960,600,560,'255,214,110',.3);
 LP.forEach((a,i)=>{const oi=OTST.indexOf(i),ot=oi>=0?eo(u(T,285.98+oi*.1,286.36+oi*.1)):0,tk=Math.max(0,Math.sin(T*TAU*1.25+i*2.1)),r0=lerp(286,1180,ot)+(1-tk)*46+lerp(700,0,eo(u(T,282.92+i*.03,283.26+i*.03))),x=960+Math.cos(a)*r0*1.12,y=600+Math.sin(a)*r0*1.2;nadst(c,'lapa_dl',x,y-.12*(1-tk)*46,a+Math.PI/2+Math.PI,.5*(1+.0156*(1-tk)),{px:222,py:176,vys:.12*(1-tk),fl:i%2,a:.4});if(ot==0&&tk>.93)shtr(c,x-Math.cos(a)*30,y-Math.sin(a)*30,40,80,4,a+Math.PI-.7,a+Math.PI+.7,.5,8,i)});
 tel(c,960,600,.56,.02*Math.sin(T*9)*(1-u(T,285.9,286.3)),g=>lenta(g,T,Math.floor((T-282)*1.3)+io(clamp((((T-282)*1.3)%1)/.35)),{i0:2,d:1}),{ten:1});
 // лист с графиком: шесть недель — шесть точек, линия опускается на треть
 const e=eo(u(T,283.0,283.3));klet(c,lerp(-500,404,e),262,680,440,-.02,{len:'zh',lx:.5,kl:40,d:g=>{grafik(g,T,86,350,520,280,[[.04,.87],[.23,.83],[.42,.76],[.61,.69],[.8,.62],[.98,.58]],283.3,285.6,{col:'#35b55f',zal:'rgba(120,214,122,.22)'});bukvy(g,'открывают ленту',360,60,46,T,283.2,{ob:0,dt:.02});for(let i=0;i<6;i++)bukvy(g,String(i+1),107+i*98,404,44,T,283.24+i*.36,{ob:0});
  // насколько упало: ровная черта от начала и стрелка вниз на треть
  const s1=u(T,285.8,286.1);if(s1>0){g.save();g.setLineDash([12,12]);lin_(g,[[107,106],[lerp(107,612,s1),106]],5,'#8a8078',0);g.restore()}strelka(g,[[612,112],[614,150],[612,190]],u(T,286.02,286.3),{w:8,col:'#e2433f'});
  bukvy(g,'на треть',330,262,82,T,285.62,{ob:14,col:'#e2433f'});bukvy(g,'реже',330,334,82,T,285.98,{ob:14,col:'#e2433f'})}});
 // шесть недель квадратиками
 for(let i=0;i<6;i++){const on=i<nd,k=u(T,283.24+i*.36,283.38+i*.36),x=1420+(i%3)*128,y=112+Math.floor(i/3)*128;c.save();c.translate(x,y);c.scale(1+.25*Math.sin(Math.PI*k),1+.25*Math.sin(Math.PI*k));put(c,ugl(-56,-56,112,112,20));c.fillStyle=on?'#6fd36f':'#f3ede8';c.fill();lin_(c,ugl(-56,-56,112,112,20),6,on?TU:'#cbbfb6',i,true);if(on)galka(c,0,4,1.3,k,'#fff');c.restore()}
 if(T>283.2)bukvy(c,'6 недель',1548,384,92,T,283.24,{ob:20});c.restore()}
return{
 PL:{s37:[s37,[...SLO('s37'),'bumaga']],s39:[s39,[...SLO('s39'),...M.semya('kot_ved')]],s41a:[s41a,SLO('s41a')],s41b:[(c,T)=>S('s41b')(c,T+.2*ss(u(T,236.2,236.8))),SLO('s41b')],s42a:[s42a,SLO('s42a')],s42b:[s42b,SLO('s42b')],
  s47s:[s47s,['bumaga'],272.72],s47a:[s47a,SLO('s47a'),274.3],s47b:[s47b,SLO('s47b')],s47c:[s47c,[...SLO('s47c'),'bumaga']]},
 NAD:[
 [250.9,252.3,(c,T)=>plashka(c,T,'подальше',1590,940,88,251.04,{fon:'#d9f4c4',do_:252.05})],
 [257.3,260.88,(c,T)=>zag(c,T,[['БАРЬЕР',257.39]],1864,180,88,{cv:'g',al:'p'})],
 [263.5,265.6,(c,T)=>{pometka(c,T,'one sec',1562,640,80,263.76,{al:'l',ob:0,do_:265.4});const e=u(T,264.34,264.5);if(T>263.9&&e<1){c.save();c.globalAlpha=1-e;strelka(c,[[1690,688],[1610,772],[1470,682]],u(T,263.91,264.17),{});c.restore()}}],
 [271.4,272.72,(c,T)=>zag(c,T,[[['ЕЩЁ ОДНА',271.4]],[['ПАУЗА',271.8]]],308,590,84)],
 ],PER:[]}};
