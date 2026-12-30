'use strict';
// 0:14–0:36. Шестнадцать часов за ноутбуком, три с половиной — работа, остальное в телефоне; что будет за шесть минут
const M=require('./mir.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,kam,naezd,zt,ogon,dym,lin_,ugl,put,txt,pic,kot,hop,bel,svet,ten,shtr,nadst,mip,R,TU,X,EW,EH,lenta,tel,SLT,SLV,komnata,skam,okno,lampa,lapa,SID,cifer,budil,konf,derzh,strel,vremya,krP}=M;
// ---- 5а. «…с девяти утра до часу ночи»: день пролетает за окном, на стене бегут часы, на столе копятся кружки
const CH5=[1795,262],KRU=[['stakan_kofe',2450,1094,1.0,16.5],['kruzhka_lapka',1130,1098,.68,16.62],['banka',2570,1090,1.05,16.72],['kruzhka_lapka',2680,1102,.68,16.82],['stakan_kofe',960,1092,1.0,16.92],['kruzhka_sinyaya',2226,930,.86,17.02]];
const chas5=T=>T<16.42?8.35+.65*io(u(T,13.67,15.94)):9+16*io(u(T,16.42,17.26));
// кот со спины с отдельной головой: gr — поворот в градусах, gx, gy — сдвиг в точках рисунка
const spina=(c,o)=>kot(c,'sp_telo',{...o,uh:null,nad:g=>kot(g,'sp_gol',{x:745+(o.gx||0),y:800+(o.gy||0),s:1,r:(o.gr||0)*Math.PI/180,T:o.T,uh:o.uh,dyh:0})});
function s5a(c,T){bel(c);const h=chas5(T),g=u(h,9,25),d=T-17.26,sp=T>16.42&&T<17.26?Math.sin(Math.PI*u(T,16.42,17.26)):0,k=ss(u(T,14.1,15.9)),z=lerp(.86,.7,k)*(1+.02*u(T,15.9,17.85)),noch=u(g,.66,.95);
 c.save();kam(c,lerp(1600,1930,k),lerp(960,790,k)+spr(d,7,10)*7*(d>0?1:0),z);komnata(c,q=>X.ekr(q,T,{chas:noch>.5?null:'1120'}),{okno:()=>okno(c,T,g,{dx:1500*g+(T-13.67)*14})});
 if(noch>0){c.save();c.globalCompositeOperation='multiply';c.globalAlpha=noch;c.fillStyle='#c3c4e2';c.fillRect(-3400,-1700,10100,5300);c.restore();svet(c,1663,760,760,'190,215,255',.34*noch)}
 // настенные часы
 c.save();c.translate(...CH5);c.scale(.96,.96);c.rotate(.012*spr(d,3,8)*(d>0?1:0));pic(c,'d_nast',-230,-226,460,460);if(noch>0){c.save();c.globalCompositeOperation='multiply';c.globalAlpha=noch*.8;put(c,krP(0,0,206));c.fillStyle='#c3c4e2';c.fill();c.restore()}
 const mn=h%1,ch=h/12;if(sp>.12){c.save();c.globalAlpha=.55*sp;const q=c.createConicGradient(mn*TAU-Math.PI/2,0,0);q.addColorStop(0,'rgba(50,38,36,0)');q.addColorStop(.35,'rgba(50,38,36,.1)');q.addColorStop(1,'rgba(50,38,36,.8)');c.fillStyle=q;c.beginPath();c.arc(0,0,136,0,TAU);c.fill();c.restore()}strel(c,ch,88,15);if(sp<.5)strel(c,mn+.012*sprs(T-15.94,4,9)*(T>15.94?1:0)+.02*sprs(d,4,8)*(d>0?1:0),132,9.5);c.beginPath();c.arc(0,0,12,0,TAU);c.fillStyle='#e2433f';c.fill();c.lineWidth=4;c.strokeStyle=TU;c.stroke();c.restore();
 for(const [n,x,y,s,t] of KRU){const p=u(T,t,t+.2);if(p<=0)continue;const im=IMG[n],q=p<1?back(p,2.2):1,w=im.width*s,hh=im.height*s;ten(c,x,y-4,w*.6,12,.34);c.save();c.translate(x,y);c.scale(q,q);pic(c,n,-w/2,-hh,w,hh);c.restore()}
 lampa(c,clamp(u(g,.55,.62)*(1-.5*Math.abs(spr(T-16.95,9,9))*(T>16.95&&T<17.3?1:0))));const Q=1500;skam(c,Q);const pc=T<16.4?Math.abs(Math.sin((T-13.67)*TAU*2.3)):T>17.3?.5*Math.abs(Math.sin((T-17.3)*TAU*1.1)):Math.abs(Math.sin(T*TAU*4)),ust=ss(u(g,.5,1));
 // голова отдельно: кивает в такт клавишам, на «с девяти» — к часам, к часу ночи клюёт носом и вздрагивает
 const kv=T<15.75?Math.sin((T-13.67)*TAU*1.15):0,gr=kf(T,[[13.67,0],[15.72,0],[15.94,5.6,eo],[16.36,5.2],[16.5,0,ss],[17.22,0],[17.56,-6.6,ei],[17.62,-6.6],[17.7,1.6,eo],[17.85,-1]]),gy=kf(T,[[13.67,0],[15.72,0],[15.94,-16,eo],[16.36,-16],[16.5,0,ss],[17.22,4],[17.56,40,ei],[17.62,40],[17.7,-6,eo],[17.85,8]]),bys=T>16.45&&T<17.22?1:0;
 spina(c,{x:Q,y:SID+16*ust-5*pc,s:.82,T,r:.05*ust+.006*kv*(1-ust),hv:lerp(4,-9,ust)+(T<16.4?6*Math.sin(T*2.6):0),uh:[-5*ust,5*ust],og:{h:lerp(.17,.08,ust),st:'n'},gr:gr+1.5*kv+bys*1.8*Math.sin(T*TAU*3.1),gx:lerp(0,20,u(gr,0,5.6))-lerp(0,14,u(-gr,0,6.6)),gy:gy-7*Math.abs(kv)-bys*8*Math.abs(Math.sin(T*TAU*3.1))});svet(c,2790,820,900,'255,206,112',.2*noch);c.restore()}
// ---- 5б. «Шестнадцать часов»: ночь (картинка владельца), кот еле смотрит
function s5b(c,T){bel(c);const z=lerp(.66,.76,ss(u(T,17.85,19.34))),mr=.5+.5*noise(T*4.6,3);c.save();kam(c,lerp(1532,1600,u(T,17.85,19.34)),lerp(1050,1090,u(T,17.85,19.34)),z);
 const sn=ss(u(T,18.2,18.62))*(1-u(T,18.9,18.98));kot(c,'k_noch',{x:1532,y:2054,s:1,T,dyh:0,hvz:.8,zr:[kf(T,[[17.85,-6],[18.2,-10],[18.62,0,ss],[18.94,6],[19.1,14,eo]]),kf(T,[[17.85,2],[18.2,6],[18.62,16,ss],[18.94,-4],[19.1,-8,eo]])],uh:[-3*sn,3*sn],mig:0,ml:[[18.12,.05],[18.5,.36]],og:{h:.066,st:'n',dy:12,gl:1.1}});
 svet(c,560,1180,1000,'168,205,255',.2+.1*mr);for(const [x,y,r,i] of [[1105,200,13,1],[1570,390,11,2],[1650,270,9,3],[1070,500,10,4]]){const a=.35+.65*Math.abs(Math.sin(T*2.3+i*1.7));M.zvezda(c,x,y,r*2.2,`rgba(255,240,200,${a})`,false)}
 c.restore();const g=c.createRadialGradient(W/2,H/2,420,W/2,H/2,1160);g.addColorStop(0,'rgba(14,16,40,0)');g.addColorStop(1,'rgba(14,16,40,.42)');c.fillStyle=g;c.fillRect(0,0,W,H)}
// ---- 6а. «Но главное…»: чешет голову и косится вверх
function s6a(c,T){bel(c);const z=lerp(1.12,1.24,u(T,19.34,20.6)),d=T-19.36,ch=Math.sin(T*TAU*6)*(1-u(T,20.1,20.3));c.save();kam(c,960,470,z);ten(c,940,1006,360,30,.34);kot(c,'k_cheshet',{x:930,y:1000,s:.64,T,r:.02+.011*ch,sy:1-.025*spr(d,3,7),zr:[kf(T,[[19.34,-8],[19.7,-8],[19.82,14,eo],[20.2,14],[20.3,-12,eo]]),kf(T,[[19.34,-10],[19.7,-10],[19.82,-18,eo],[20.2,-18],[20.3,-6,eo]])],uh:[3*ch,-5*spr(T-20.2,3,5)*(T>20.2?1:0)],ml:[[19.72,.05],[20.22,.05]],og:{h:.12,st:'n'}});
 for(const [t,q] of [[19.4,1],[19.62,4],[19.84,7],[20.04,2]])shtr(c,585,220,60,130,3,Math.PI*.8,Math.PI*1.35,u(T,t,t+.2),8,q);c.restore()}
// ---- 6б и 7. Стол сверху: шестнадцать будильников; три с половиной — к ноутбуку, остальное засасывает телефон
const K7=[2270,412,.62],CP=i=>[1120+(i%8)*226,1092+(i/8|0)*300],T6=i=>20.7+i*.083,TR=[23.4,23.74,24.06],RB=[[935,652],[1160,640],[1385,655],[1600,642]],T8=j=>25.72+j*.074;
// половинка будильника: st −1 левая, 1 правая, трещина зигзагом
function polov(c,T,x,y,s,r,st,cf){c.save();c.translate(x,y);c.rotate(r);c.beginPath();const Z=[[0,-280],[-16,-220],[14,-170],[-12,-118],[16,-66],[-8,-16],[4,30]].map(p=>[p[0]*s/.33,p[1]*s/.33]);Z.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.lineTo(st*260,60);c.lineTo(st*260,-340);c.closePath();c.clip();budil(c,T,0,0,s,0,{cf});c.restore();c.save();c.translate(x,y);c.rotate(r);lin_(c,[[Z[1][0]*.2+4*s,-186*s/.33],...Z.slice(2,6)],7,TU,3);c.restore()}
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
const kam7=T=>naezd([1960,800,.775*(1+.02*u(T,20.6,25.7))],[K7[0],K7[1]+6,1.82],io(u(T,26.86,27.28)));
function s67(c,T){bel(c);const m=kam7(T);let tr=0;for(let i=0;i<16;i++){const d=T-T6(i)-.15;if(d>0&&d<.3)tr+=spr(d,9,14)*4}const d=T-24.9;if(d>0)tr+=spr(d,8,9)*12;c.save();kam(c,m[0],m[1]+tr,m[2]*(1+.012*u(T,27.24,27.9)));stol7(c,T);c.restore()}
// ---- 8а. «За шесть минут покажу…»: выныривает из-за стола к будильнику
function s8a(c,T){bel(c);const z=1+.035*u(T,27.84,29.25),p=back(u(T,27.88,28.14),1.5),Y=892,Q=690,d=T-28.36;c.save();kam(c,980,560,z);pic(c,'tyl_b3',-24,-14,1968,1108);
 c.save();c.beginPath();c.rect(-100,-200,2200,Y+200);c.clip();kot(c,'kot_kosit',{x:Q,y:Y+640*(1-p),s:.86,T,r:.012*spr(T-28.14,3,6)*(T>28.14?1:0),zr:[kf(T,[[27.84,0],[28.22,0],[28.32,26,eo],[28.86,26],[28.94,0,eo]]),kf(T,[[27.84,0],[28.22,0],[28.32,4,eo],[28.86,4],[28.94,0,eo]])],uh:[4*spr(T-28.14,4,6)*(T>28.14?1:0),-4*spr(T-28.14,4,6)*(T>28.14?1:0)],ml:[[28.2,.05],[28.88,.05]],og:{h:.15,st:'n'}});c.restore();
 c.save();c.drawImage(IMG.stol_sverhu,1150,1290,2150,330,-60,Y-8,2040,313);c.restore();lin_(c,[[-60,Y-6],[1980,Y-4]],6.5,TU,3);ten(c,1500,Y+66,250,26,.45);
 const t=Math.floor(T*2)/2,tk=T-t,hp=d>0?hop(T,28.36,30):{y:0};budil(c,T,1500,Y+66+hp.y,.86,.02*sprs(tk,6,14),{cf:{sek:M.ostalos(T)/60,mn:M.ostalos(T)/60,cs:'#ff7f6e'}});c.restore()}
// ---- 8б. «…почему тебя тянет к телефону»: магнит тащит кота, лапы едут по полу
function s8b(c,T){bel(c);const x=kf(T,[[29.25,330],[29.55,380,ss],[29.86,390],[30.0,560,eo],[30.32,590],[30.46,770,eo],[31.15,842]]),dr=Math.sin(T*TAU*11)*3,z=lerp(1,1.05,u(T,29.25,31.15)),Y=968;c.save();kam(c,990,540,z);
 svet(c,1500,560,680,'120,190,255',.34+.08*Math.sin(T*9));ten(c,1660,Y+4,250,30,.36);ten(c,x+60,Y+4,470,30,.34);
 for(let i=0;i<4;i++){const p=(T*1.5+i/4)%1,X_=lerp(x+470,1470,p),r=lerp(120,250,p),P=[];for(let j=-8;j<=8;j++)P.push([X_-r*.42+Math.cos(j*.085)*r*.42,560+Math.sin(j*.13)*r]);c.save();c.globalAlpha=Math.sin(p*Math.PI)*.9;lin_(c,P,9,'#4f9bea',i+2);c.restore()}
 const g=Math.sin(T*TAU*8)*2;pic(c,'v_magnit',1500+g,Y-900,900*633/1748,900);kot(c,'k_magnit',{x:x+dr*.6,y:Y,s:.52,T,r:-.03+.01*Math.sin(T*TAU*5),sx:1,hv:-9,uh:[-5,-5],zr:null,og:{h:.17,st:'n',nak:0}});
 for(const [t,q] of [[29.86,1],[30.32,5]])for(let i=0;i<7;i++){const w=T-t-.02*i;if(w<0||w>.5)continue;const p=w/.5,X_=x-300-60*i*.5-p*120,Y_=Y-10-Math.sin(p*Math.PI)*(30+20*hash(i+q));c.save();c.globalAlpha=(1-p)*.95;c.beginPath();c.arc(X_,Y_,(12+16*p)*(.7+.6*hash(i*q)),0,TAU);c.fillStyle='#e9dfd6';c.fill();c.lineWidth=4;c.strokeStyle=TU;c.stroke();c.restore()}
 lin_(c,[[x-330,Y+8],[x-330-Math.min(330,(x-330)*.9),Y+11]],7,'#8d817a',4);lin_(c,[[x-60,Y+12],[x-60-Math.min(300,(x-330)*.8),Y+15]],7,'#8d817a',8);c.restore()}
// ---- 8в. «…чтобы он не мешал работать»: колпак накрывает звенящий телефон
function s8c(c,T){bel(c);const t0=32.24,p=u(T,t0-.2,t0),d=T-t0,z=lerp(1.0,1.07,ss(u(T,31.15,33.35))),tr=d>0?spr(d,7,10)*9:0,zv=d<0?1:.25*(1-u(d,0,.5)),TX=1370,TY=700;c.save();kam(c,960,540+tr,z);
 const vh=back(u(T,31.2,31.42),1.3),nk=ss(u(T,32.62,32.86)),X_=560+nk*92;ten(c,X_-20,1006,380,30,.34);ten(c,TX,1016,350,26,.34);
 pic(c,'d_stolik',TX-400*.92,TY-150*.92,800*.92,640*.92);const jx=Math.sin(T*TAU*17)*5*zv,jr=.012*Math.sin(T*TAU*14)*zv;c.save();c.translate(TX+jx,TY-12);c.rotate(jr);ten(c,0,60,200,24,.34);pic(c,'v_tlezh',-176,-104,352,200);c.restore();
 // звонок: дуги и пузыри, после колпака — тишина
 if(d<0)for(const q of [-1,1])for(let i=0;i<3;i++){const r0=250+i*34,P=[];for(let j=-5;j<=5;j++)P.push([TX+q*(r0-90)*1+Math.cos(j*.12)*q*70,TY-30+Math.sin(j*.13)*(120+i*26)]);c.save();c.globalAlpha=.4+.6*Math.abs(Math.sin(T*22+i*1.3));lin_(c,P,9-i*1.4,TU,i+3);c.restore()}
 [['uv_video',31.26,1160,300],['uv_kto',31.56,1500,190],['uv_skid',31.86,1250,100]].forEach(([n,t,x,y],i)=>{const k=u(T,t,t+.18);if(k<=0)return;const uy=ei(u(T,t0-.1,t0+.1)),q=back(k,2);if(uy>=1)return;c.save();c.globalAlpha=1-uy;c.translate(x+(x<1370?-1:1)*uy*300,y-60*uy+4*Math.sin(T*9+i));c.rotate((i-1)*.05);c.scale(q*.98,q*.98);pic(c,n,-194,-61,388,122);c.restore()});
 const yk=p<1?lerp(-820,0,p*p):0;if(p>0){c.save();c.translate(TX,TY+34+yk);c.rotate(d>0?.012*sprs(d,3,7):-.06*(1-p));pic(c,'d_kolp',-300*.92,-600*.92,600*.92,700*.92);c.restore()}shtr(c,TX,TY+30,260,370,6,-.35,.35,u(d,0,.26),13,3);shtr(c,TX,TY+30,260,370,6,Math.PI-.35,Math.PI+.35,u(d,0,.26),13,8);
 kot(c,'k_kolpak',{x:X_-700*(1-vh),y:1000-(d>0?14*Math.max(0,sprs(d,2,7)):0),s:.47,T,r:lerp(-.05,.0,nk)+(d>0?-.02*spr(d,3,6):0),hv:6*Math.sin(T*3)+(d>0?9*spr(d,2.6,5):0),uh:[d>0?-5*spr(d,3,4):0,d>0?5*spr(d,3,4):0],og:{h:.15,st:'n'}});c.restore()}
// ---- 8г. «…и что делать, когда он уже в руке»: шлагбаум падает поперёк ленты
function shlag(c,x,y,s,a,o={}){c.save();c.translate(x,y);c.scale(s,s);if(o.st!==0)pic(c,'d_shl_s',-119,-76,260,560);c.save();c.rotate(a);pic(c,'d_shl_b',-930,-60,1010,120);c.restore();pic(c,'d_shl_o',-70,-70,140,140);c.restore()}
function s8d(c,T){bel(c);const t0=34.74,p=u(T,t0-.16,t0),d=T-t0,a=p<1?lerp(1.42,0,p*p):-.05*Math.abs(sprs(d,2.6,8)),z=lerp(1.02,1.1,ss(u(T,33.35,35.7))),tr=d>0?spr(d,8,10)*10:0;c.save();c.translate(960,540);c.scale(.95,.95);c.translate(-1597,-592);komnata(c,g=>{g.fillStyle='#eef3fb';g.fillRect(-20,-20,1960,1340)},{n:'komn_bk'});c.restore();c.fillStyle='rgba(255,252,246,.42)';c.fillRect(0,0,W,H);
 c.save();kam(c,960,560+tr,z,-.006*Math.sin(T*1.3));const y=500+4*Math.sin(T*2.1),r=.02+.006*Math.sin(T*1.7),SW=[33.62,34.04,34.42];svet(c,960,y,820,'170,210,255',.22);tel(c,960,y,1.24,r,g=>lenta(g,T,SW,{i0:0,d:.24}),{ten:1,vys:.6});derzh(c,960,y,1.24,r,{kto:['lp_l']});
 // лапа листает, после шлагбаума упирается в него
 let q=[1290,1130,1];SW.forEach((t,i)=>{const n=SW[i+1]||34.62;if(T>=t-.2&&T<n-.2)q=kf(T,[[t-.2,[1290,1130,1]],[t-.04,[1110,900,.2],eo],[t,[1100,870,0]],[t+.15,[1080,560,0],eo],[t+.3,[1290,820,1],ss],[t+.42,[1290,1130,1],ss]])});if(T>34.42+.42)q=kf(T,[[34.84,[1290,1130,1]],[35.06,[1090,860,.1],eo],[35.12,[1090,860,0]],[35.24,[1085,700,0],eo],[35.32,[1096,740,.1]],[35.42,[1088,694,0],eo],[35.7,[1120,790,.3],ss]]);
 lapa(c,q[0],q[1],-.3,q[2]*.8,{fl:1,s:.98});const td=T-35.24;shlag(c,1430,472+(td>0?-9*spr(td,4,10):0),1.0,a+(td>0?.02*spr(td,4,9):0));shtr(c,900,470,60,180,8,-Math.PI*.95,-.05,u(d,0,.24),13,5);c.restore()}
const SLK=['bumaga','stena','komn','skam','sp_telo','sp_gol','obl1','obl2','kusty','lampa','ogon_n','ogon_z'];
const PL=[[13.67,'s5a',s5a,[...X.SL,...SLK,'d_nast','stakan_kofe','kruzhka_lapka','banka','kruzhka_sinyaya']],[17.85,'s5b',s5b,['k_noch','k_noch_bz','zr_k_noch','zv_k_noch','ogon_n']],[19.34,'s6a',s6a,['k_cheshet','k_cheshet_bz','zr_k_cheshet','zv_k_cheshet','ogon_n']],[20.6,'s67',s67,[...SLT,...SLV,'stol_sverhu','lapa_kota','v_bud','d_cif']],
 [27.9,'s8a',s8a,['tyl_b3','stol_sverhu','kot_kosit','kot_kosit_bz','zr_kot_kosit','zv_kot_kosit','v_bud','d_cif','ogon_n']],[29.25,'s8b',s8b,['k_magnit','v_magnit','ogon_n']],[31.15,'s8c',s8c,['k_kolpak','d_stolik','d_kolp','v_tlezh','uv_video','uv_kto','uv_skid','ogon_n']],[33.35,'s8d',s8d,[...SLT,'stena','komn_bk','nb_pered','lp_l','lp_r','lapa_kota','d_shl_b','d_shl_s','d_shl_o']]];
module.exports={PL,shlag,stol7,spina};
