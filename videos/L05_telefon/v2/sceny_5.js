'use strict';
// 1:07–2:06. «За один вечер», схема, все шаги, «почему залипаешь», файл и 25 секунд, очередь, скука, «забить», советы и бокс
const M=require('../../../zhivoy/mir.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,GLAZ,kam,naezd,zt,ogon,dym,zvezda,lin_,ugl,put,akv,txt,pic,kot,hop,bel,svet,ten,shtr,nadst,R,TU,X,EW,EH,lenta,rolik,tel,SLT,SLD,domoy,ikM,znachok,createCanvas,cx,lapa,cifer,strel,nad,krP,uved,konf,komnata,okno,lampa,iskat,ramka,derzh,LAM}=M;
const {pyl,puf}=require('../../../zhivoy/detali.js');
const KT=n=>[n,n+'_bz','zr_'+n,'zv_'+n].filter(iskat);
// ---- 15а. «за один вечер перестал залипать»: вечер, книга; телефон зовёт — взгляд на него и обратно в книгу
function s15a(c,T){bel(c);const q=ss(u(T,68.75,69.5)),m=naezd([1240,1180,.80],[1440,1190,.93],q),zv=u(T,69.02,69.08)*(1-u(T,69.62,69.74)),jx=Math.sin(T*TAU*19)*3*zv;c.save();kam(c,m[0]+8*Math.sin(T),m[1],m[2]*(1+.03*u(T,66.91,68.7)));
 kot(c,'z_015',{x:1535,y:2048,s:1,T,dyh:0,hvz:.9,zr:[kf(T,[[66.9,0],[67.5,-9,ss],[68.1,7,ss],[69.1,7],[69.2,27,eo],[69.66,27],[69.8,-6,eo]]),kf(T,[[66.9,0],[69.1,0],[69.2,3,eo],[69.66,3],[69.8,0,eo]])],uh:[0,6*spr(T-69.1,3,6)*(T>69.1?1:0)],mig:0,ml:[[67.9,.05],[69.74,.06]],og:{h:.05,st:'n',dy:10}});
 dym(c,1672,1330,120,T,.5,2);for(const [x,y,r,i] of [[2440,760,10,1],[2560,640,8,2],[2380,640,7,3]])zvezda(c,x,y,r*(1.5+.7*Math.sin(T*2.4+i*2)),'#fff0c4',false);
 if(zv>0){svet(c,1928,1440,330,'150,205,255',.34*zv);c.save();c.translate(jx,0);put(c,[[1846,1482],[1940,1455],[2016,1468],[1930,1497]]);c.fillStyle=`rgba(196,228,255,${.95*zv})`;c.fill();c.restore()}
 const k=u(T,69.04,69.22)*(1-u(T,69.62,69.74));if(k>0){const z=k<1?lerp(.6,1,back(k,2)):1;c.save();c.globalAlpha*=clamp(k*3);c.translate(1960,1290);c.rotate(.03+jx*.004);c.scale(1.05*z,1.05*z);pic(c,'uv_video',-194,-61,388,122);c.restore()}
 c.restore()}
// ---- 15б–16а. «благодаря одной схеме. Она простая и бесплатная»: лапа кладёт лист, два шага, ценник
const KA=[1306,556,1.72],KP=(x,y)=>[(x-210)*KA[2],(y-260)*KA[2]];
function s15b(c,T){bel(c);const t0=70.98,p=u(T,69.76,t0),e=eo(p),d=T-t0,z=lerp(1,1.05,u(T,71,74))*(1+.012*(d>0?spr(d,5,9):0)),sdv=back(u(T,71.6,71.9),1.25),x=lerp(960,KA[0],sdv),y=lerp(1500,KA[1],e),r=lerp(.22,-.022,e)+.05*Math.sin(Math.PI*u(T,71.6,71.9));c.save();kam(c,960,540,z*lerp(1.1,1,ss(u(T,71.5,71.9))));
 const L=e<1||T<71.5,k2=ei(u(T,71.12,71.5));
 nadst(c,'v_shema',x,y,r,KA[2],{w:420,h:520,vys:1-e*.9,a:.4,nad:g=>{g.save();g.scale(1/KA[2],1/KA[2]);
  const o=u(T,71.02,71.4);if(o>0){const P=[];for(let i=0;i<=34;i++){const a=-2.4+i/34*TAU*1.07;P.push([KP(208,82)[0]+Math.cos(a)*(236+i*.5),KP(208,82)[1]+Math.sin(a)*(84+i*.4)])}lin_(g,P,13,'#e2433f',5,false,o)}
  for(const [i,t] of [[0,72.42],[1,72.72]]){const b=T-t;if(b<=0)continue;const s_=1+.55*Math.max(0,spr(b,2.6,6)),[X_,Y_]=KP(84,i?356:210);g.save();g.translate(X_,Y_);g.scale(s_,s_);put(g,krP(0,0,58));g.fillStyle=i?'#ffb25a':'#8fc7ff';g.fill();g.lineWidth=8;g.strokeStyle=TU;g.stroke();g.font='82px Ruka800';g.textAlign='center';g.fillStyle=TU;g.fillText(''+(i+1),0,28);g.restore();shtr(g,X_,Y_,74,118,8,0,TAU*.875,u(b,0,.24),8,3+i)}g.restore()}});
 // ценник на верёвочке качается у угла листа
 const f=T-73.2;if(f>-.14){const P=u(f,-.14,0),A=[x+296,y-300],a=.16+.55*(f>0?spr(f,1.5,2.1):1-P)+.03*Math.sin(T*2.2),D=126;c.save();c.translate(A[0],A[1]-600*(1-P*P));c.rotate(a);lin_(c,[[0,0],[2,D*.5],[0,D]],6,'#c98a3c',2);c.save();c.translate(0,D+4);c.rotate(Math.PI/2-1.32);pic(c,'v_birka',-50*1.35,-68*1.35,230*1.35,150*1.35);c.restore();c.beginPath();c.arc(0,0,11,0,TAU);c.fillStyle='#e2433f';c.fill();c.lineWidth=5;c.strokeStyle=TU;c.stroke();c.restore();shtr(c,A[0]+150,A[1]+150,150,230,6,-1,1.3,u(f,0,.26),10,7)}
 const q=T-71.72,Y=q<0?1:1-back(u(q,0,.3),1.5);if(q>0){ten(c,440,1040,350*(1-.6*Math.max(0,Y)),28,.34*(1-Math.max(0,Y)));const sid=puf(c,414,1044+900*Y,.84,'#ef8077');kot(c,'kot_otdyh',{x:446,y:sid,s:.68,T,r:.012*Math.sin(T*2.1)+(T>73.2?.03*spr(T-73.2,2.6,5):0),hv:6*Math.sin(T*2.4),uh:[4*spr(T-72.42,3,6)*(T>72.42?1:0),-4*spr(T-73.2,3,6)*(T>73.2?1:0)],og:{h:.14,st:'g'}})}
 if(T<71.5)lapa(c,x+40,y+430+k2*820,-.05,.1+.5*k2,{s:.95});c.restore()}
// ---- 16б. «Проверить её можно сегодня вечером»: за окном садится солнце, кот включает лампу
function s16b(c,T){bel(c);const k=kf(T,[[74.0,.12],[75.5,1,x=>x*x*(3-2*x)]]),on=75.52,lk=u(T,on,on+.12)*(1-.3*Math.max(0,spr(T-on,7,14)*(T>on?1:0))),z=lerp(.94,1.02,u(T,74,76.3)),nz=ei(u(T,on-.16,on))*(1-eo(u(T,on+.05,on+.4)));c.save();kam(c,2452,712,z*.905);
 komnata(c,g=>X.ekr(g,T,{got:1,chas:'1840'}),{okno:()=>okno(c,T,k,{dx:1500*ss(u(T,74,75.6))})});lampa(c,lk);c.save();c.translate(2046,1106);c.rotate(-.05);ten(c,0,-4,110,14,.4);pic(c,'v_shema',-100,-248,202,250);c.restore();
 ten(c,2420,1096,250,22,.42);kot(c,'k_bar',{x:2394+10*nz,y:1096,s:.42,T,r:.035*nz,zr:[kf(T,[[74,-60],[75.1,-52,ss],[75.3,6,eo],[76.3,6]]),kf(T,[[74,-26],[75.1,-18,ss],[75.3,10,eo]])],hv:5*Math.sin(T*2),uh:[-3*spr(T-on,3,6)*(T>on?1:0),4*spr(T-on,3,6)*(T>on?1:0)],ml:[[74.7,.05],[75.62,.06]],og:{h:.12,st:'n'}});
 shtr(c,LAM[0]-20,LAM[1]-260,190,290,9,-Math.PI*.95,-Math.PI*.05,u(T,on,on+.3),11,4,'#ff9d2e');c.restore()}
// ---- 16в. «Только сделай все шаги из этого видео, а не один из них»: по всем — флажок; по одному — не достать
const ST=[330,452,.86],SP=(x,y)=>[ST[0]+x*ST[2],ST[1]+(y-300)*ST[2]],
 PUN=[[[596,914],[596,650],[770,590],[1000,590]],[[596,680],[1530,680]],[[1000,590],[1000,440],[1110,400],[1690,400]],[[1000,476],[1540,476],[1690,400]],[[1540,476],[1540,868]],[[1690,400],[1690,800]]];
function s16v(c,T){bel(c);const J=[[76.36,76.62],[76.86,77.14],[77.24,77.56]],P4=[[-260,1010,0],[-74+144,1012,.02],[SP(250,0)[0]+144,SP(0,862)[1],-.2],[SP(690,0)[0]+144,SP(0,640)[1],-.15]],T2=78.62,pad=ei(u(T,T2,T2+.32)),z=lerp(.98,1.03,u(T,76.3,79.9)),s=.4;let i=0,[x,y,r]=P4[0],sj=0;
 for(let j=0;j<3;j++){const p=u(T,...J[j]);if(p<=0)break;const A=P4[j],B=P4[j+1];x=lerp(A[0],B[0],p);y=lerp(A[1],B[1],p)-150*4*p*(1-p)*(1-.15*j);r=lerp(A[2],B[2],p)-.12*Math.cos(p*Math.PI)*(p<1?1:0);sj=p<1?0:T-J[j][1];i=j+1}
 const tr=J.reduce((a,q)=>a+(T>q[1]?spr(T-q[1],7,12)*6:0),0)+(T>T2+.3?spr(T-T2-.3,6,8)*12:0);c.save();kam(c,960,560+tr,z);ten(c,1030,1018,770,34,.32);
 const kus_=(X0,Y0,X1,Y1,dy)=>{c.save();c.translate(ST[0],ST[1]-300*ST[2]+dy);c.scale(ST[2],ST[2]);c.beginPath();c.rect(X0,Y0,X1-X0,Y1-Y0);c.clip();pic(c,'stupeni',0,0,1700,1134);c.restore()};
 if(!pad)kus_(-20,-40,1760,1140,0);else{
  if(pad<1)kus_(590,395,1760,900,pad*1100);
  // флажок остался там, где была верхняя ступень
  kus_(1290,-40,1760,391,0);kus_(1327,391,1380,424,0);kus_(-20,780,598,1140,0);kus_(598,803,1760,1140,0);
  c.save();c.translate(ST[0],ST[1]-300*ST[2]);c.scale(ST[2],ST[2]);c.save();put(c,[[590,806],[1690,800],[1560,866],[1440,916],[590,916]]);c.fillStyle='#fde4be';c.fill();c.clip();for(const [a,b,e] of [[620,830,900],[700,852,1240],[1010,836,1480],[640,880,860],[980,892,1380]])lin_(c,[[a,b],[(a+e)/2,b+3],[e,b-1]],2.6,'#eec894',a);c.restore();lin_(c,[[590,805],[1100,802],[1690,799]],7,TU,3);lin_(c,[[590,915],[1000,914],[1440,914]],6,TU,5);lin_(c,[[1440,914],[1560,862],[1690,799]],6,TU,7);
  c.setLineDash([26,20]);c.lineWidth=6;c.strokeStyle='#a9a2a6';c.lineJoin='round';for(const P of PUN){c.beginPath();P.forEach((q,k)=>k?c.lineTo(...q):c.moveTo(...q));c.stroke()}c.setLineDash([]);c.restore()}
 const F=SP(1337,20),vniz=T>T2;
 if(!vniz){if(i==1)ten(c,x-60,1012,150,18,.3);kot(c,'k_shag',{x,y,s,T,r,zr:[14,i>2?-6:-16],sy:sj>0?1-.03*spr(sj,3.2,8):1,sx:sj>0?1+.02*spr(sj,3.2,8):1,hv:-10*Math.cos(T*8),uh:[4*Math.sin(T*9),-4*Math.sin(T*9)],og:{h:.15,st:T>77.56?'g':'n'}})}
 else{const p=u(T,T2,T2+.34),L=[SP(330,0)[0],SP(0,868)[1]],d=T-T2-.34,tya=d>0?Math.max(0,Math.sin((T-79.0)*TAU*1.5))*(T>79?1:0):0;ten(c,L[0]+10,L[1]-2,260*p,22,.36*p);kot(c,'k_ruka',{x:lerp(P4[3][0],L[0],ss(p)),y:lerp(P4[3][1],L[1],ei(p))-40*tya,s:.4,T,r:-.03-.05*tya+.12*Math.sin(Math.PI*p),zr:[20,-44],hv:7*tya,uh:[-4*tya,4*tya],sy:d>0?1-.03*spr(d,3,8):1,ml:[[79.3,.05]],og:{h:.14,st:{n:1-u(T,79.1,79.6),z:u(T,79.1,79.6)}}})}
 J.forEach((q,j)=>pyl(c,T,q[1],P4[j+1][0]-140,P4[j+1][1],6,{r:15,v:110,w:70,d:.3,q:j}));if(vniz)pyl(c,T,T2+.28,1330,SP(0,870)[1],14,{r:30,v:300,w:240,d:.5,q:5});
 konf(c,T,77.6,F[0]+190,F[1]+30,30,{q:3,v:1200,sh:1.6,zh:1.0});c.restore()}
// ---- 17. «почему ты вообще залипаешь в телефоне?»: в зрачках бежит лента
const GL=[[582,586,186,186],[1180,653,186,186]],SW17=[80.3,80.96,81.5,82.0,82.44,82.8,83.12,83.4,83.66,83.9];
function s17(c,T){bel(c);const sh=ss(u(T,82.5,83.2)),q=ss(u(T,81.7,83.1)),m=naezd([890,610,1.2],[1172,640,2.5],q);c.save();kam(c,m[0],m[1],m[2]*(1+.03*u(T,79.93,84.3)),.02*Math.sin(T*1.3));pic(c,'kot_lico');
 for(let i=0;i<2;i++){const [x,y,a,b]=GL[i],px=x+(i?14:8),py=y+10,ra=lerp(80,118,sh),rb=lerp(108,140,sh);c.save();put(c,krP(x,y,a-10,60));c.clip();const g=c.createRadialGradient(x,y-30,30,x,y,a);g.addColorStop(0,'#d3ec62');g.addColorStop(.7,'#bfdc4c');g.addColorStop(1,'#98b733');put(c,krP(x,y,a,60));c.fillStyle=g;c.fill();
  for(let j=0;j<44;j++){const an=j/44*TAU+.05*hash(j),r0=ra+8+10*hash(j*3),r1=a-22-14*hash(j*7);lin_(c,[[px+Math.cos(an)*r0,py+Math.sin(an)*r0*1.12],[px+Math.cos(an)*r1,py+Math.sin(an)*r1]],2.4,'rgba(112,140,34,.5)',j)}
  c.beginPath();c.ellipse(px,py,ra,rb,0,0,TAU);c.fillStyle='#16110f';c.fill();c.save();c.clip();
  // отражение экрана: лента, чуть выгнутая, тусклее настоящей
  const s=lerp(.2,.275,sh);c.translate(px-6,py+4);c.rotate(i?.05:-.05);c.scale(s,s);svet(c,0,0,520,'150,195,255',.5);c.save();put(c,ugl(-203,-433,406,866,60));c.clip();c.translate(-203,-433);lenta(c,T,SW17,{i0:i*0+3,d:.22});c.fillStyle='rgba(16,14,22,.2)';c.fillRect(0,0,EW,EH);c.restore();c.restore();
  c.beginPath();c.ellipse(px+ra*.42,py-rb*.5,ra*.19,ra*.22,.3,0,TAU);c.fillStyle='#fff';c.fill();c.beginPath();c.ellipse(px-ra*.5,py+rb*.52,ra*.09,ra*.1,0,0,TAU);c.fillStyle='rgba(255,255,255,.8)';c.fill();c.restore()}
 c.restore();const v=c.createRadialGradient(W/2,H/2,520,W/2,H/2,1150);v.addColorStop(0,'rgba(120,170,255,0)');v.addColorStop(1,`rgba(90,140,235,${.16+.05*noise(T*6,2)})`);c.fillStyle=v;c.fillRect(0,0,W,H)}
const SLK=['bumaga','stena','komn','skam','kot_spina','obl1','obl2','kusty','lampa','ogon_n','ogon_z'];
const PL=[[66.91,'s15a',s15a,[...KT('z_015'),'ogon_n','uv_video']],[69.9,'s15b',s15b,['v_shema','v_birka','podushka','lapa_kota','kot_otdyh','bumaga','ogon_g','ogon_n']],[74.0,'s16b',s16b,[...X.SL,...SLK,'bumaga','stena','komn','lampa','v_shema',...KT('k_bar'),'ogon_n']],[76.3,'s16v',s16v,['stupeni','bumaga',...KT('k_shag'),...KT('k_ruka'),'ogon_n','ogon_z','ogon_g']],[79.93,'s17',s17,[...SLT,'kot_lico']]];
module.exports={PL};
