'use strict';
// 0:00–1:20. Старые приёмы внутри живых сцен: надписи, лист с кругом «сколько работы», шкала дня, столбики-телефоны, карточки «залипал — перестал»
const M=require('../../../zhivoy/mir.js'),D=require('../../../zhivoy/detali.js'),P=require('../../../zhivoy/priemy.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,kf,IMG,kam,naezd,lin_,put,akv,pic,kot,hop,bel,svet,ten,shtr,TU,EW,EH,lenta,tel,SLT,SLV,lapa,budil,vremya,krP}=M,{zag,pometka,strelka,klet,pirog,shkala,kartochka}=P,{pyl,bukvy,K7,T6}=D;
const KT=n=>[n,n+'_bz','zr_'+n,'zv_'+n].filter(M.iskat);
module.exports=A=>{const S=n=>A[n][2],SLO=n=>A[n][3];
// сцена на белом листе сдвинута и уменьшена, чтобы надписи хватило чистого места
const sdv=(n,x,y,z=1)=>(c,T)=>{bel(c);c.save();c.translate(x,y);c.scale(z,z);S(n)(c,T);c.restore()};
// ---- 0:20,6–0:27,9. Стол сверху: часы пересчитаны, три с половиной — работа, остальное утянул телефон. Справа лежит лист с кругом:
// сначала вопрос, потом зелёный кусок работы, потом в оставшемся крутится лента
const CP=i=>[640+(i%8)*200,1130+(i/8|0)*318],TR=[23.4,23.74,24.06],RB=[[905,690],[1110,676],[1315,692],[1510,678]],T8=j=>25.72+j*.074,CS=.35,LI=[2716,1216,880,860];
function polov(c,T,x,y,s,r,st,cf){c.save();c.translate(x,y);c.rotate(r);c.beginPath();const Z=[[0,-280],[-16,-220],[14,-170],[-12,-118],[16,-66],[-8,-16],[4,30]].map(p=>[p[0]*s/.33,p[1]*s/.33]);Z.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.lineTo(st*260,60);c.lineTo(st*260,-340);c.closePath();c.clip();budil(c,T,0,0,s,0,{cf});c.restore();c.save();c.translate(x,y);c.rotate(r);lin_(c,[[Z[1][0]*.2+4*s,-186*s/.33],...Z.slice(2,6)],7,TU,3);c.restore()}
function list67(g,T){const X=330,Y=560,R=252;
 if(T<23.3)zag(g,T,[['СКОЛЬКО',20.95],['РАБОТЫ?',22.67]],440,164,82,{do_:23.16});
 if(T>23.2)zag(g,T,[[['РАБОТОЙ',23.42],['БЫЛО',23.75]],[['ТОЛЬКО',24.15],['ЭТО',24.76]]],440,124,82,{do_:25.5,mzh:1.06});
 if(T>25.5)zag(g,T,[[['ВСЁ',25.71]],[['ОСТАЛЬНОЕ',25.98]]],440,124,86,{cv:'r',mzh:1.06});
 const zl=ss(u(T,23.5,24.1))*.857+.143*back(u(T,24.98,25.3),1.4),tf=ss(u(T,25.72,26.7));
 pirog(g,X,Y,R,[[.22,'#7ed67a',zl],[.78,null,tf]],u(T,20.75,21.2),{w:10,d:{1:q=>{q.save();q.translate(-20,40);q.scale(1.35,1.35);q.translate(-203,-433);lenta(q,T,[25.2,26.1,26.6],{i0:1});q.restore()}}});
 // вопрос в круге дышит, пока ответа нет
 const v=back(u(T,21.2,21.4),2)*(1-ei(u(T,23.36,23.5)));if(v>0){g.save();g.translate(X,Y);g.rotate(.05*Math.sin(T*4));g.scale(v,v);g.font='270px Ruka800';g.textAlign='center';g.fillStyle='#e2433f';g.fillText('?',0,94);g.restore()}
 pometka(g,T,['3–3,5','часа'],606,366,76,24.2,{al:'l',st:[[640,480],[590,506],[504,474]],ob:0})}
const kam7=T=>naezd([1808,870,.665*(1+.02*u(T,20.6,25.7))],[K7[0],K7[1]+6,1.82],io(u(T,26.86,27.28)));
function stol(c,T){pic(c,'stol_sverhu');let n=0;for(let j=0;j<13;j++)if(T>T8(j)+.3)n=j+1;const ch=n?n-.5:0,sos=T8(0),tr=T>sos&&T<27?Math.sin(T*TAU*13)*3:0,v=n?spr(T-T8(n-1)-.3,5,10)*.05:0,ek=u(T,sos-.12,sos);
 const e0=eo5(u(T,20.62,21.0));klet(c,LI[0]+1100*(1-e0),LI[1],LI[2],LI[3],.022+.12*(1-e0),{d:g=>list67(g,T),len:'s',kl:48,w:8,lx:.5});
 tel(c,K7[0]+tr,K7[1],K7[2]*(1+v),.05,g=>{if(ek<1)lenta(g,T,[21.4,22.6,23.5,24.4,25.2],{i0:1});else vremya(g,T,T<27?ch:12.5,u(T,27.0,27.5))},{ten:1});
 const cf=i=>({ch:(9+i)/12,mn:0,cm:TU});
 for(let i=0;i<16;i++){const [x,y]=CP(i),t=T6(i),p=u(T,t,t+.15);if(p<=0)continue;let X_=x,Y_=y,r=(hash(i*3.3)-.5)*.1,vy=1-p*p,s=CS*(1+.45*vy);const d=T-t-.15;if(d>0){r+=.05*sprs(d,3,8);if(T>22.2&&T<23.36){const q=T-(22.3+(i%8)*.13);if(i<8&&q>0)Y_-=22*Math.max(0,Math.sin(u(q,0,.16)*Math.PI))}}
  if(i<3){const q=io(u(T,TR[i],TR[i]+.24));X_=lerp(x,RB[i][0],q);Y_=lerp(y,RB[i][1],q);r+=.2*Math.sin(q*Math.PI)}
  if(i==3&&T>=24.9){const q=io(u(T,24.98,25.3)),o=eo(u(T,24.9,25.0));polov(c,T,lerp(x-10*o,RB[3][0],q),lerp(y,RB[3][1],q),CS,-.12*o,-1,cf(3));if(T<T8(0))polov(c,T,x+12*o,y,CS,.12*o,1,cf(3));continue}
  if(i>=4&&T-T8(i-3)>0)continue;if(vy<1)budil(c,T,X_,Y_,s,r,{ten:1,vys:1.1*vy,cf:cf(i)})}
 for(let j=0;j<13;j++){const w=(T-T8(j))/.3;if(w<=0||w>=1)continue;const i=j+3,[x,y]=CP(i),e=w*w*(3-2*w),q=Math.pow(w,1.7),X_=lerp(x,K7[0],q)+Math.sin(e*Math.PI)*(i%2?120:-120)*(1-w),Y_=lerp(y-120,K7[1],q),s=CS*(1-.86*q);if(!j)polov(c,T,X_,Y_+120*s/CS,s,w*3,1,cf(3));else budil(c,T,X_,Y_+130*s/CS,s,w*5*(i%2?1:-1),{cf:cf(i)})}
 if(T>sos&&T<27)for(let i=0;i<9;i++){const p=(T*2.4+i/9)%1,a=i*TAU/9+.6,r0=lerp(620,240,p),r1=r0-70;lin_(c,[[K7[0]+Math.cos(a+p*.5)*r0,K7[1]+Math.sin(a+p*.5)*r0],[K7[0]+Math.cos(a+p*.5+.06)*r1,K7[1]+Math.sin(a+p*.5+.06)*r1]],7*Math.sin(p*Math.PI)+.5,'#5b87d8',i)}
 let q=null;const X0=640,X1=2040;if(T>22.05&&T<23.36){const p=u(T,22.3,23.24);q=[lerp(X0,X1,p),1235-26*Math.abs(Math.sin((T-22.3)/.13*Math.PI))*(p>0&&p<1?1:0),-.1,.3];if(T<22.3){const e=eo(u(T,22.05,22.3));q=[lerp(X0-60,X0,e),lerp(1950,1235,e),-.1,1-.7*e]}if(T>23.2){const e=ss(u(T,23.2,23.36));q=[lerp(X1,760,e),lerp(1235,1340,e),-.1,.6]}}
 if(T>=23.36&&T<24.36){const n_=TR.findIndex(t=>T<t+.28)<0?2:TR.findIndex(t=>T<t+.28),t=TR[n_],e=io(u(T,t,t+.24)),[x,y]=CP(n_),p0=n_?RB[n_-1]:[760,1340],k=ss(u(T,(n_?TR[n_-1]+.24:23.3),t));q=T<t?[lerp(p0[0]+20,x+20,k),lerp(p0[1]+60,y+70,k)-90*Math.sin(k*Math.PI),-.16,.5*Math.sin(k*Math.PI)]:[lerp(x+20,RB[n_][0]+20,e),lerp(y+70,RB[n_][1]+70,e),-.16,0]}
 if(T>=24.36&&T<25.6){const [x,y]=CP(3);q=kf(T,[[24.36,[RB[2][0]+20,RB[2][1]+70,-.16,.2]],[24.6,[x+10,y-250,.0,1.5],ss],[24.8,[x+10,y-290,.04,1.9]],[24.9,[x+6,y-70,0,.1],ei],[24.98,[x-20,y+60,-.1,0]],[25.3,[RB[3][0]+20,RB[3][1]+70,-.16,0],io],[25.36,[RB[3][0]+20,RB[3][1]+70,-.16,.1]],[25.6,[1200,2000,-.2,1],ei]])}
 if(q)lapa(c,q[0],q[1],q[2],q[3],{s:.86});shtr(c,CP(3)[0],CP(3)[1]-130,130,240,10,0,TAU*.9,u(T,24.9,25.16),12,4)}
function s67(c,T){bel(c);const m=kam7(T);let tr=0;for(let i=0;i<16;i++){const d=T-T6(i)-.15;if(d>0&&d<.3)tr+=spr(d,9,14)*4}const d=T-24.9;if(d>0)tr+=spr(d,8,9)*12;c.save();kam(c,m[0],m[1]+tr,m[2]*(1+.012*u(T,27.24,27.9)));stol(c,T);c.restore()}
// ---- 0:55,9–0:58,4. «Каждый срыв сильнее предыдущего»: лист в клетку, телефоны растут столбиками, третий пробивает верх листа
const F3=[[820,.33,56.02,'первый',0],[1165,.55,56.76,'второй',2],[1580,.93,57.32,'третий',6]],LY=868;
function s13b(c,T){bel(c);let tr=0,k3=T-57.32;F3.forEach(([,s,t])=>{const d=T-t;if(d>0)tr+=spr(d,7,7)*(8+26*(s-.3))});const z=1+.025*u(T,55.9,58.43);c.save();kam(c,960,540+tr,z);const e=back(u(T,55.9,56.14),1.15);
 c.save();c.translate(1876,560);c.scale(.93,.93);c.translate(-1876,-560);klet(c,1190,540,1360,960,-.008+.02*(k3>0?spr(k3,3,5):0),{s:lerp(.9,1,e),len:'r',lx:.3,d:g=>{bukvy(g,'каждый срыв',330,132,68,T,56.0,{ob:0});bukvy(g,'сильнее',246,222,78,T,57.0,{ob:0,col:'#e2433f'});lin_(g,[[90,LY-60],[1290,LY-60]],9,TU,3)}});
 F3.forEach(([x,s,t,n,i0],i)=>{const p=u(T,t-.02,t+.2);if(p<=0)return;const h=898*s,k=back(p,1.35),Y=LY-60+60-h*k/2;
  // столбик растёт из линии: низ телефона спрятан за ней, пока он поднимается
  c.save();c.beginPath();c.rect(-200,-600,2400,600+LY+2);c.clip();tel(c,x,LY+h/2-h*k,s,.004*Math.sin(T*2+i)+(T>t+.2?.012*sprs(T-t-.2,3,8):0),g=>lenta(g,T,[t+.6+i*.1,t+1.05+i*.1],{i0}),{ten:1,vys:.2});c.restore();
  bukvy(c,n,x,LY+72,58,T,t+.1,{ob:0,col:i==2?'#e2433f':TU});if(p<1||T<t+.5)for(const q of [-1,1])shtr(c,x+q*205*s,LY-10,20,70+60*s,4,q<0?Math.PI*.95:-.3,q<0?Math.PI*1.3:.05,u(T,t+.12,t+.36),8+4*s,i*3+q+2)});
 // стрелка роста по верхам
 strelka(c,[[740,500],[1080,420],[1366,96]],u(T,57.5,57.86),{w:15,col:'#e2433f',L:58});c.restore();
 const hh=F3.reduce((s,[, ,t],i)=>{const d=T-t-.12;return s+(d>0&&d<.4?-(26+34*i)*Math.sin(Math.PI*u(d,0,.24)):0)},0),st=u(T,56.2,57.6),X_=376-18*eo(u(k3,.05,.3));ten(c,X_,1022,230,24,.32);kot(c,'k_pech',{x:X_,y:1016+hh,s:.44,T,r:-.03*eo(u(k3,.05,.25))+(k3>0?.02*spr(k3,3,5):0),zr:[kf(T,[[55.9,-6],[56.1,10,eo],[56.76,12],[56.9,16,eo],[57.3,16],[57.42,18,eo]]),kf(T,[[55.9,6],[56.1,10,eo],[56.76,8],[56.9,-10,eo],[57.3,-10],[57.42,-34,eo]])],hv:hh<-4?-10:3,uh:[-5*st,5*st],ml:[[56.1,.05],[56.84,.05],[57.4,.06]],og:{h:lerp(.15,.07,st),st:{n:1-st,z:st}}});c.restore()}
// ---- 1:06,9–1:09,9. «Я за один вечер перестал залипать»: было и стало — две живые карточки; ныряем во вторую
const K1=[500,520,760],K2=[1400,540,800];
function s15a(c,T){if(T>=69.36){S('s15a')(c,T);return}bel(c);const q=io(u(T,69.0,69.36)),m=naezd([960,540,1+.03*u(T,66.91,69.06)],[K2[0],K2[1],1920/K2[2]],q);c.save();kam(c,...m);
 const a=back(u(T,66.95,67.27),1.2),b=back(u(T,67.72,68.04),1.2);
 kartochka(c,T,g=>S('s13d')(g,60.0+(T-66.9)*.5),lerp(-700,K1[0],a),K1[1],K1[2],-.045-.2*(1-a),{len:'r',d:(g,w,h,n)=>bukvy(g,'залипал',0,h/2+n*.74,78,T,67.3,{ob:0,col:'#e2433f'})});
 kartochka(c,T,g=>S('s15a')(g,T),lerp(2700,K2[0],b),K2[1],K2[2],(.035+.2*(1-b))*(1-q),{len:'g',d:(g,w,h,n)=>bukvy(g,'перестал',0,h/2+n*.74,78,T,68.26,{ob:0,col:'#2fa84f'})});
 // «один вечер» между ними
 if(q<.5){strelka(c,[[800,250],[960,130],[1090,236]],u(T,68.0,68.3),{w:13,L:46});bukvy(c,'один вечер',945,116,74,T,67.95,{ob:0})}c.restore()}
// ---- 1:16,3–1:19,9. «Все шаги, а не один»: ступени подписаны
const SP=(x,y)=>[330+x*.86,452+(y-300)*.86];
function s16v(c,T){S('s16v')(c,T);const z=lerp(.98,1.03,u(T,76.3,79.9)),pad=ei(u(T,78.62,78.94));c.save();kam(c,960,560,z);const e=u(T,79.0,79.1);if(true){const [x,y]=SP(300,986);bukvy(c,'шаг 1',x,y,60,T,77.12,{ob:0})}const [x,y]=SP(790,744);if(pad<1){c.save();c.beginPath();c.rect(-300,-400,2600,SP(0,803)[1]+400);c.clip();c.translate(0,pad*950);bukvy(c,'шаг 2',x,y,66,T,77.54,{ob:0});c.restore()}c.restore()}
return{
 PL:{s67:[s67,[...SLO('s67'),'bumaga']],s13b:[s13b,[...SLT,...KT('k_pech'),'bumaga','ogon_n','ogon_z']],s15a:[s15a,[...SLO('s15a'),...SLO('s13d'),'bumaga']],s16v:[s16v,[...SLO('s16v')]],
  // кот с будильником уже бежит, когда камера вылетает из ленты: пустого кадра на склейке нет
  s2:[(c,T)=>S('s2')(c,T<2.4?2.4-(2.4-T)*.6:T),SLO('s2')],
  s1:[sdv('s1',40,96,.915),SLO('s1')],s9b:[sdv('s9b',330,0),SLO('s9b')]},
 NAD:[
 [0,1.96,(c,T)=>zag(c,T,[['ЗАВИСИШЬ?',.04]],70,148,124,{al:'l'})],
 [2.6,4.08,(c,T)=>zag(c,T,[['6',2.8],['МИНУТ',3.12]],60,172,152,{cv:'g',al:'l'})],
 [5,7.12,(c,T)=>zag(c,T,[[['ПЕРЕСТАНЕШЬ',5.18]],[['ЗАЛИПАТЬ',6.09]]],1216,290,82,{cv:'g',al:'l'})],
 [10,11.95,(c,T)=>zag(c,T,[[['2',10.52],['НЕДЕЛИ',10.82]],[['ВПУСТУЮ',11.2]]],50,742,98,{cv:'r',al:'l'})],
 [15.4,17.85,(c,T)=>shkala(c,T,1000,1000,820,[[.09,'9 утра','#ffe08a',16.0,'v'],[.91,'1 ночи','#a9b8f5',17.2,'v']],io(u(T,16.42,17.26))*.9+.05*u(T,16.0,16.1),{t0:15.5,z:54,h:34}),['bumaga']],
 [17.85,19.34,(c,T)=>zag(c,T,[['16',17.9],['ЧАСОВ',18.18],['ЗА',18.34],['НОУТБУКОМ',18.42]],960,138,104)],
 [38.6,40.19,(c,T)=>zag(c,T,[['ПОЛОТЕНЦЕ?',39.14]],60,560,112,{al:'l'})],
 [46.35,48.39,(c,T)=>zag(c,T,[[['ТЕЛЕФОН-',46.42]],[['КИРПИЧ',47.0]]],1850,136,108,{al:'p'})],
 [51.8,54.48,(c,T)=>zag(c,T,[['СНОВА',51.75],['СРЫВ',51.95]],1870,170,128,{cv:'r',al:'p'})],
 [59.8,61.5,(c,T)=>zag(c,T,[['ВСЮ',60.6],['НОЧЬ',60.88]],1860,1010,150,{cv:'r',al:'p'})],
 [64.5,66.6,(c,T)=>pometka(c,T,'это я',1330,470,104,64.63,{al:'l',st:[[1312,452],[1250,440],[1186,402]],ob:14})],
 [70.5,71.8,(c,T)=>zag(c,T,[[['ОДНА',70.61]],[['СХЕМА',71.01]]],50,470,122,{cv:'g',al:'l',do_:71.5})],
 [76.9,79.93,(c,T)=>zag(c,T,[[['ВСЕ',77.0],['ШАГИ,',77.31]],[['А',78.63],['НЕ',78.75],['ОДИН',78.91]]],50,118,84,{al:'l',mzh:1.1})],
 ],PER:[]}};
