'use strict';
// 4:07–4:47. Телефон закатан в полотенце, шкаф, шлагбаум, «Ван сек», вторая пауза, Гейдельберг и каждый третий
const M=require('./mir.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,GLAZ,kam,naezd,zt,ogon,dym,zvezda,lin_,ugl,put,akv,pic,kot,hop,bel,svet,ten,shtr,nadst,R,TU,X,EW,EH,lenta,rolik,tel,SLT,SLD,znachok,domoy,lapa,nad,krP,konf,iskat,ramka,serd,POR,strel}=M;
const {pyl}=require('./sceny_4.js'),{bukvy}=require('./sceny_7.js'),{galka,golova}=require('./sceny_11.js');
const KT=n=>[n,n+'_bz','zr_'+n,'zv_'+n].filter(iskat);
const tpod=(c,P,a=.4)=>{c.save();c.globalCompositeOperation='multiply';c.filter=`blur(${9*zt(c)}px)`;put(c,P);c.fillStyle=`rgba(116,86,70,${a})`;c.fill();c.restore()};
// ---- 43а. «Перед работой телефон заворачивается в полотенце»: вид сверху, полотенце одно и то же
const PX=2040,PS=.9,PW=840*PS,PH=1300*PS,YT=262,SGB=1052,OTV=380,TX=2186,TY=884,TS=.70;
const Q1=[249.30,249.58],Q2=[249.72,250.02];
const flat=(c,y0,y1)=>{c.save();c.beginPath();c.rect(PX-PW,y0,PW*2,y1-y0);c.clip();pic(c,'p_flat',PX-PW/2-20*PS,YT-20*PS,880*PS,1340*PS);c.restore()};
function s43a(c,T){bel(c);const pd=u(T,247.28,247.56),d0=T-247.56,tf=u(T,248.26,248.5),dt=T-248.5,ot=io(u(T,248.84,249.16)),p1=io(u(T,...Q1)),p2=io(u(T,...Q2)),up=ei(u(T,250.3,250.56)),kr=T>249.16;
 const yr=lerp(lerp(SGB-OTV/2,664,p1),452,p2),r=165+13*p1+12*p2,cy=lerp(lerp(1076,900,ss(u(T,249.2,249.65))),800,ss(u(T,249.7,250.1))),cz=lerp(.86,.95,ss(u(T,248.6,250.2)));
 c.save();kam(c,2060,cy+(d0>0?spr(d0,8,12)*5:0)+(dt>0?spr(dt,8,12)*7:0),cz);pic(c,'stol_sverhu',0,0,3344,1882);
 // полотенце падает и расправляется
 if(pd<1){const e=pd*pd,s=lerp(1.5,1,e);c.save();c.translate(PX,YT+PH/2);c.rotate((1-e)*-.18);c.globalAlpha=Math.min(1,pd*5);c.scale(s,s);c.shadowColor='rgba(74,44,32,.35)';c.shadowBlur=60*(1-e)*zt(c);c.shadowOffsetY=60*(1-e)*zt(c);pic(c,'p_flat',-PW/2-20*PS,-PH/2-20*PS,880*PS,1340*PS);c.restore()}
 else if(!kr){flat(c,0,ot>0?SGB:1900)}else flat(c,0,yr);
 if(d0>0&&d0<.5)pyl(c,T,247.56,PX,YT+PH-60,10,{r:30,v:420,w:620});
 // телефон: лежит поперёк, нижний край торчит наружу
 const kon=(cs,zad,al)=>{c.save();c.translate(TX,kr?yr:TY);c.scale(1,cs);c.beginPath();c.rect(PX+PW/2-TX-2,-400,500,800);c.clip();if(zad){c.rotate(-Math.PI/2);pic(c,'tel_zad',-321*TS*.71,-588*TS*.775,642*TS*.71,1176*TS*.775)}else tel(c,0,0,TS,-Math.PI/2,g=>ek(g,T),{ten:0});c.restore()};
 const ek=(g,T)=>{lenta(g,T,Math.max(0,(T-248.4)*1.1),{i0:5,d:1});const k=1-u(T,250.02,250.16);if(k<1){g.save();g.globalAlpha=1-k;g.fillStyle='#17161c';g.fillRect(0,0,EW,EH);g.restore()}};
 if(tf>0&&!kr){const e=tf*tf,s=lerp(1.55,1,e);c.save();c.translate(lerp(TX+420,TX,eo(tf)),lerp(TY-260,TY,e));tel(c,0,0,TS*s,-Math.PI/2+(1-e)*.5,g=>ek(g,T),{ten:1,vys:.2+(1-e)*2});c.restore();if(dt>0)shtr(c,TX,TY,250,350,10,0,TAU,u(dt,0,.22),13,7)}
 // нижний край накрывает телефон
 if(ot>0&&!kr){const cs=Math.cos(ot*Math.PI),ph=Math.sin(ot*Math.PI);if(cs>=0){c.save();c.translate(0,SGB);c.scale(1+.03*ph,cs);c.translate(0,-SGB);flat(c,SGB,1900);c.restore()}else{const h=-cs;c.save();c.shadowColor='rgba(90,30,46,.45)';c.shadowBlur=(8+40*ph)*zt(c);c.shadowOffsetY=(8+20*ph)*zt(c);c.translate(PX,SGB);c.scale(1+.04*ph,h);c.save();c.beginPath();c.rect(-PW,-OTV-30,PW*2,OTV+30);c.clip();c.scale(1,-1);pic(c,'p_flat',-PW/2-20*PS,OTV-1320*PS,880*PS,1340*PS);c.restore();c.fillStyle='rgba(255,255,255,.16)';c.fillRect(-PW/2+4,-OTV+4,PW-8,OTV-8);c.restore();c.save();c.restore()}}
 // валик катится
 if(kr){const f=(p1+p2)*Math.PI,cs=Math.cos(f),zad=cs<0;tpod(c,[[PX-PW/2+6,yr+r-20],[PX+PW/2-6,yr+r-20],[PX+PW/2-16,yr+r+30],[PX-PW/2+16,yr+r+30]],.5);const lt=up;c.save();c.translate(0,-lt*1100);const z=1+lt*.35;c.translate(PX,yr);c.scale(z,z);c.translate(-PX,-yr);if(Math.abs(cs)>.1)kon(Math.max(.14,Math.abs(cs)),zad);else kon(.14,zad);
  const sq=1+.05*Math.sin(Math.PI*p1)*(p1<1?1:0)+.05*Math.sin(Math.PI*p2)*(p2<1?1:0);c.save();c.translate(PX,yr);c.scale(PS,r/170*sq);pic(c,'p_roll',-442,-192,884,384);
  // складка бежит по валику — видно, что он крутится
  c.save();put(c,ugl(-416,-168,832,336,40));c.clip();for(let i=0;i<4;i++){const a=((f*1.15+i*Math.PI/2)%TAU+TAU)%TAU;if(a<Math.PI){const y=168*Math.cos(a);c.globalAlpha=.55*Math.sin(a)*(p2<1?1:.4);lin_(c,[[-414,y],[-150,y+5],[120,y-3],[414,y+3]],6,'#a8405f',i)}}c.restore();c.restore();c.restore()}
 // лапы: расправляют, кладут телефон, накрывают, катят, хлопают
 const yo=T<248.84?1420:T<249.16?SGB+OTV*Math.cos(ot*Math.PI)+30:yr+r-8;let L,P_;
 if(T<248.2){const q=ss(u(T,247.6,247.86)),w=ss(u(T,247.86,248.16));L=[PX-120-w*150,lerp(1900,1330,q),.0];P_=[PX+120+w*150,lerp(1900,1330,q),.0]}
 else if(T<248.84){const q=ss(u(T,248.2,248.34)),b=eo(u(T,248.54,248.8));L=[PX-270+b*20,lerp(1330,1450,q)-b*30,.2*(1-b)];P_=[PX+270-b*20,lerp(1330,1450,q)-b*30,.2*(1-b)]}
 else if(T<250.1){const st=(p1>0&&p1<1)||(p2>0&&p2<1)?0:.0;L=[PX-232,yo+20,.12*Math.sin(ot*Math.PI)+st];P_=[PX+232,yo+20,.12*Math.sin(ot*Math.PI)+st]}
 else{const b=Math.abs(Math.sin(u(T,250.1,250.3)*Math.PI*2));L=[PX-210,yo-30-60*b,.3*b];P_=[PX+210,yo-30-60*b,.3*b]}
 const hy=clamp(Math.max(L[1],P_[1])+(T<247.86?420:360),1290,1660);
 lapa(c,L[0],L[1]+up*500,.04,L[2]);lapa(c,P_[0],P_[1]+up*500,-.04,P_[2],{fl:1});golova(c,PX,hy+up*380,.05*Math.sin(T*3)*(1-u(T,248.8,249))+.03*Math.sin(p1*Math.PI)-.03*Math.sin(p2*Math.PI));
 for(const t of [250.15,250.25])shtr(c,PX,yr-20,150,250,6,-2.7,-.45,u(T,t,t+.2),13,4);c.restore()}
// ---- 43б. «…уходит подальше: работаешь в спальне, значит, телефон в коридоре»: картинка владельца, камера идёт по квартире
function s43b(c,T){bel(c);const A=[2180,700,1.06],B=[846,1000,1.14],C=[1340,1010,.80],D=[2290,560,1.42],q1=io(u(T,251.5,252.36)),q2=io(u(T,253.24,254.06)),q3=io(u(T,254.3,254.8));let m=naezd([2190,720,1.0],A,ss(u(T,250.5,251.5)));if(q1>0)m=naezd(A,B,q1);if(q1>=1)m=[B[0]+14*(T-252.36),B[1],B[2]*(1+.02*(T-252.36))];if(q2>0)m=naezd([B[0]+12,B[1],B[2]*1.018],C,q2);if(q3>0)m=naezd(C,D,q3);if(q1>0&&q1<1)m[2]*=1-.14*Math.sin(Math.PI*q1);const d=T-250.78;c.save();kam(c,m[0],m[1]+(d>0?spr(d,8,12)*5:0),m[2]);
 const pt=T<250.78?-9+9*ei(u(T,250.5,250.78)):1.6*spr(d,3,5);kot(c,'z_043',{x:1536+pt,y:2048,s:1,T,dyh:0,mig:0,hv:5*Math.sin(T*2.2)+(d>0?5*spr(d,2,4):0),uh:[d>0?4*spr(d,3,4):0,d>0?-4*spr(d,3,4):0],og:{h:.12,st:'n'}});
 dym(c,318,930,120,T*1.2,.6,3);if(d>0)shtr(c,2420,470,320,430,9,-2.9,-.2,u(d,0,.25),12,5);c.restore()}
// ---- 43в. «глубоко в шкафу»: изнутри
function s43v(c,T){const t0=254.8,l=255.22,d=T-l,z=.595*(1+.03*u(T,t0,256.2));bel(c);c.save();kam(c,1680,945+spr(d,6,9)*10*(d>0?1:0),z);pic(c,'shk3_ram');c.save();c.beginPath();c.rect(1370,572,604,410);c.clip();c.translate(1369,571);c.scale(606/1920,606/1920);X.ekr(c,T,{chas:'1120'});c.restore();
 const Y=T<255.02?lerp(980,-130,eo(u(T,t0-.06,255.02))):T<l?lerp(-130,0,Math.pow(u(T,255.02,l),2)):0,Yb=T<255.02?lerp(980,-214,eo(u(T,t0-.06,255.02))):T<l?lerp(-214,0,Math.pow(u(T,255.02,l),2)):0,uh=ss(u(T,255.55,255.8)),Q=1663,pol=()=>{c.save();c.beginPath();c.rect(400,128,2560,1504);c.clip()},sv=()=>pic(c,'p_rulon',1660-630*1.02,1846+Yb-524*1.02,1320*1.02,600*1.02);
 pol();kot(c,'shk_kot',{x:Q,y:1618+Y+uh*26,s:.93,T,sy:d>0?1-.012*spr(d,3.6,7):1,uh:[d>0?5*spr(d,4,6):0,d>0?-5*spr(d,4,6):0],ml:[[255.48,.05]],og:{h:.205,st:'n'}});if(T<255.02)sv();c.restore();
 if(d>0){shtr(c,1660,1800,690,850,5,Math.PI*.95,Math.PI*1.12,u(d,0,.24),18,2);shtr(c,1660,1800,690,850,5,-.38,.16,u(d,0,.24),18,6)}
 const k=io(u(T,255.6,255.98));if(k>0){const a=94*(1-k)*R,L=1288,q=1/(1+L*Math.sin(a)/4850),xs=1680-(1285-L*Math.cos(a))*q,V=[1082-957*q,1082+553*q],t=.06+.3*k;c.save();c.beginPath();c.rect(400,122,2560,1510);c.clip();stvorka(c,404,xs,[125,1635],V,{im:'dver_vn',t});stvorka(c,2956,3360-xs,[125,1635],V,{im:'dver_vn',t});c.restore();c.save();put(c,[[380,650],[395,700],[420,850],[449,1000],[452,1130],[470,1300],[462,1332],[380,1350]]);c.clip();pic(c,'shk3_ram');c.restore()}
 if(T>=255.02){ten(c,1640,1838,640,40,.45*(1+Yb/214));sv()}
 c.restore();const f=u(T,255.82,256.02);if(f>0){c.fillStyle=`rgba(36,24,20,${f*.95})`;c.fillRect(0,0,W,H)}}
function stvorka(c,x0,x1,h0,h1,o={}){const zer=x1<x0,D=Math.abs(x1-x0);if(D<2)return;const im=IMG[o.im],kos=Math.abs((h1[1]-h0[1])-(h1[0]-h0[0])),n=Math.min(700,Math.max(8,Math.ceil(D/10),Math.ceil(kos*zt(c)*1.4))),w=im.width/n;c.save();c.imageSmoothingQuality='high';c.translate(x0,0);if(zer)c.scale(-1,1);for(let i=0;i<n;i++){const a=i/n,b=(i+1)/n,t=lerp(h0[0],h1[0],a),t2=lerp(h0[0],h1[0],b),d=lerp(h0[1],h1[1],a),d2=lerp(h0[1],h1[1],b);c.save();c.transform(1,(t2-t)/(D/n),0,1,D*a,t);c.drawImage(im,i*w,0,w,im.height,-.5,0,D/n+1.2,(d+d2)/2-(t+t2)/2);c.restore()}if(o.t>0){put(c,[[0,h0[0]],[D,h1[0]],[D,h1[1]],[0,h0[1]]]);c.globalCompositeOperation='multiply';c.fillStyle='#6a4a3c';c.globalAlpha*=o.t;c.fill()}c.restore()}
// ---- 44. «Шаг второй: барьер на те моменты, когда телефон всё-таки в руке»: картинка владельца со шлагбаумом
const B44=257.46;
function s44(c,T){bel(c);const d=T-B44,m=naezd([1500,1055,.555],[1540,1045,.585],ss(u(T,256.9,258.2))),m2=naezd(m,[1560,1035,.612],ss(u(T,258.9,260.4))),nz=ss(u(T,259.05,259.3))*(1-ss(u(T,259.62,259.8)))+ss(u(T,260.05,260.24));c.save();kam(c,m2[0],m2[1]+(d>0?spr(d,8,11)*14:0),m2[2]);
 ten(c,1560,1896,1420,56,.20);
 // телефон в рост кота, лента живая; барьер упал — лента замерла и поблёкла
 const zm=ss(u(T,B44,B44+.2)),pp=(Math.min(T,B44)-256)*1.15;tel(c,1875,985,2.10,0,g=>{lenta(g,Math.min(T,B44+.05),pp-Math.floor(pp)<.35?Math.floor(pp)+io((pp%1)/.35):Math.floor(pp)+1,{i0:1,d:1});if(zm>0){g.fillStyle='rgba(30,34,60,'+(.42*zm)+')';g.fillRect(0,0,EW,EH)}},{ten:1});
 // кот тянется, получает по лапе, пробует ещё раз
 const h=d>0?hop(T,B44,44):{y:0,sy:1,sx:1},ot=d>0?-74*Math.exp(-d*3.2)*Math.cos(d*7)*(d<1.2?1:0):0,x=865+58*ss(u(T,256.6,257.3))*(d<0?1:0)+ot+38*nz;
 kot(c,'k_bar',{x,y:1905+h.y,s:1,sy:h.sy,sx:h.sx,r:.02*nz-(d>0?.03*spr(d,2.4,5):0),T,zr:[d>0?kf(T,[[B44,8],[B44+.1,34,eo],[258.6,34],[258.8,-18,eo],[259.0,16,eo]]):12,d>0?kf(T,[[B44,0],[B44+.1,24,eo],[258.6,24],[258.8,2,eo],[259.0,8,eo]]):-10],hv:6*Math.sin(T*(d<0?6:2.4)),uh:[d>0?-8*spr(d,3,4):0,d>0?8*spr(d,3,4):0],ml:[[256.7,.05],[258.7,.05],[259.9,.06]],og:{h:d>0?.12:.17,st:'n'}});
 // шлагбаум
 const a=d<0?-1.36*(1-Math.pow(u(T,257.2,B44),2.2))-(T<257.2?.012*Math.sin(T*9):0):-.06*Math.abs(Math.sin(d*17))*Math.exp(-d*6)+(nz>0?.012*Math.sin(T*50)*nz:0);
 c.save();c.translate(2550,1255);c.rotate(-a);pic(c,'shl_ruka',1499-2550,1177-1255);c.restore();pic(c,'shl_tumba',2391,1079);c.save();c.beginPath();c.arc(2550,1255,72,0,TAU);c.clip();c.translate(2550,1255);c.rotate(-a);pic(c,'shl_ruka',1499-2550,1177-1255);c.restore();
 if(d>0){shtr(c,1520,1260,110,250,8,-2.4,-.7,u(d,0,.24),19,4);shtr(c,1520,1290,110,250,8,.7,2.4,u(d,0,.24),19,6)}for(const t of [259.3,260.24])if(T>t)shtr(c,1500,1262,90,170,6,-2.6,-.5,u(T,t,t+.2),14,2);
 // «Шаг 2» с карточки
 if(T>256.18){const t2=256.5,p=u(T,t2-.2,t2),d2=T-t2,y=lerp(-520,316,p*p),sq=d2>0?spr(d2,5,8)*.12:0;bukvy(c,'Шаг',398,396,230,T,256.2,{dt:.045,ob:40});if(p>0){c.save();c.translate(872,y+(d2>0?-50*Math.abs(Math.sin(u(d2,0,.3)*Math.PI)):0));c.rotate(d2>0?.05*sprs(d2,2,4):-.2);c.scale(1.2*(1+sq),1.2*(1-sq));pic(c,'v_kr2',-160,-165,320,330);c.restore()}if(d2>0)shtr(c,872,316,205,300,9,0,TAU,u(d2,0,.26),15,5)}
 c.restore()}
// ---- 45. «Ван сек»: экран дыхания вместо ленты
// волна дыхания: k — уровень 0…1, tx — надпись, n — секунды
function vansek(g,T,k,tx,n,o={}){const b=g.createLinearGradient(0,0,0,EH);b.addColorStop(0,'#1d2a5e');b.addColorStop(1,'#2f3f86');g.fillStyle=b;g.fillRect(0,0,EW,EH);for(let i=0;i<16;i++){g.fillStyle='rgba(255,255,255,'+(.25+.25*Math.sin(T*2+i))+')';g.beginPath();g.arc((i*97)%EW,(i*151)%EH,1.6+i%3,0,TAU);g.fill()}
 const y0=EH*(1-k*1.06);for(const [dy,am,fz,cl] of [[-26,15,1.9,'#4fb6f0'],[0,18,2.5,'#6fd0ff'],[26,13,3.1,'#98e2ff']]){g.beginPath();g.moveTo(0,EH+4);for(let x=0;x<=EW;x+=14)g.lineTo(x,y0+dy+am*Math.sin(x/62+T*fz+dy));g.lineTo(EW,EH+4);g.closePath();g.fillStyle=cl;g.fill();if(dy==-26){g.lineWidth=6;g.strokeStyle=TU;g.stroke()}}
 for(let i=0;i<7;i++){const p=(T*.35+i*.143)%1,y=lerp(EH,y0+40,p);g.beginPath();g.arc(50+i*52+8*Math.sin(T*3+i),y,5+i%3*3,0,TAU);g.lineWidth=4;g.strokeStyle='rgba(255,255,255,.8)';if(y>y0+50)g.stroke()}
 if(o.nm)nad(g,'Ван сек',203,130,62,{al:'center',ob:15});if(tx)nad(g,tx,203,300,o.tz||86,{al:'center',ob:o.tz?15:20});if(n!=null){const z=1+.12*Math.exp(-(T-(o.tn||0))*8);g.save();g.translate(203,500);g.scale(z,z);nad(g,String(n),0,0,190,{al:'center',ob:32});g.restore();nad(g,'секунд',203,580,54,{al:'center',ob:14})}
 // ползунок 15–40
 if(o.pz!=null){const x=lerp(74,332,o.pz);lin_(g,[[62,690],[344,690]],22,TU,2);lin_(g,[[62,690],[344,690]],11,'#fff',2);lin_(g,[[62,690],[x,690]],11,'#ffb03a',2);g.beginPath();g.arc(x,690,27,0,TAU);g.fillStyle='#ffb03a';g.fill();g.lineWidth=7;g.strokeStyle=TU;g.stroke();nad(g,'15',66,765,46,{al:'center',ob:12});nad(g,'40',340,765,46,{al:'center',ob:12})}}
// список приложений: чужих имён нет, видно только то, что выбрал
function spisok(g,T,vyb){const b=g.createLinearGradient(0,0,0,EH);b.addColorStop(0,'#eef4ff');b.addColorStop(1,'#dbe6fb');g.fillStyle=b;g.fillRect(0,0,EW,EH);g.fillStyle=TU;g.font='54px Ruka800';g.textAlign='center';g.fillText('Пауза',203,120);const sm=-170*io(u(T,261.5,262.2))-0;g.save();g.beginPath();g.rect(0,150,EW,EH);g.clip();g.translate(0,sm);
 for(let i=0;i<7;i++){const y=230+i*150,me=i==3,k=me?vyb:0;g.save();g.translate(203,y);g.scale(1+.05*k,1+.05*k);put(g,ugl(-180,-62,360,124,28));g.fillStyle=k>0?'#fff1c9':'#fff';g.fill();lin_(g,ugl(-180,-62,360,124,28),k>0?7:5,k>0?'#ff8a3c':TU,i,true);put(g,ugl(-162,-42,84,84,22));const cl=['#ffb1c1','#b9e3a6','#ffd98a','#2f3f86','#c9b6ff','#9fd8ff','#ffc39f'][i];g.fillStyle=cl;g.fill();if(me){g.save();g.clip();g.beginPath();g.moveTo(-170,50);for(let x=-170;x<=-70;x+=8)g.lineTo(x,2+7*Math.sin(x/12+T*4));g.lineTo(-70,50);g.fillStyle='#6fd0ff';g.fill();g.restore()}else{g.beginPath();g.arc(-120,0,20,0,TAU);g.fillStyle='rgba(255,255,255,.75)';g.fill()}lin_(g,ugl(-162,-42,84,84,22),5,TU,i+3,true);if(me){g.font='48px Ruka800';g.textAlign='left';g.fillStyle=TU;g.fillText('Ван сек',-56,16)}else{g.fillStyle='#d5dced';for(const [yy,w] of [[-20,150+i*9],[14,100]]){g.beginPath();g.roundRect(-56,yy-8,w,18,9);g.fill()}}g.restore()}g.restore()}
const V45=263.5,OT=265.2;
function s45(c,T){bel(c);const q=ss(u(T,262.9,263.5))*(1-ss(u(T,264.3,264.7))),m=naezd([1010,560,1],[1210,560,1.16],q),m2=naezd(m,[1080,555,1.05],ss(u(T,265.3,266.6))),d=T-V45,d2=T-OT;c.save();kam(c,m2[0],m2[1]+(d>0?spr(d,8,12)*3:0),m2[2]);
 const vd=T<266.2?eo(u(T,265.42,265.9))*.3:lerp(.3,1,ss(u(T,266.2,267.5)))*(1-.55*ss(u(T,268.1,269.05))),gr=T>265.5?Math.max(0,vd-.3)/.7:0;
 // кот дышит вместе с экраном
 const ud=T<262.9;ten(c,520,1024,350,28,.4);kot(c,'kot_tel2',{x:520,y:1020,s:.80,T,dyh:.25+gr*.9,sy:1+.022*gr,sx:1+.012*gr,hv:4*Math.sin(T*2.1),uh:[d2>0?5*spr(d2,3,5):0,d2>0?-5*spr(d2,3,5):0],ml:[[262.2,.05],[264.8,.05],[266.9,.25]],og:{h:.13+.03*gr,st:'n'}});
 const pin=T>265.42;tel(c,1330,560,1.02,.03+.008*Math.sin(T*1.8),g=>{if(T<264.42)spisok(g,T,T>V45?back(u(T,V45,V45+.18),2):0);else if(!pin){domoy(g,T,{});const n=back(u(T,OT,OT+.12),2);if(d2>0&&d2<.22){g.fillStyle='rgba(0,0,0,'+(.5*n)+')';g.fillRect(0,0,EW,EH)}}
  else{const n=T<266.92?null:T<267.7?15:Math.round(lerp(15,40,io(u(T,267.72,268.0))));const pz=T>266.9?T<267.72?0:io(u(T,267.72,268.0)):null;vansek(g,T,vd,T<266.24?null:T<268.1?'вдох':'выдох',n,{nm:1,pz,tn:T<267.72?266.92:268.0})}},{ten:1});
 // лапа жмёт
 const kp=kf(T,[[262.7,0],[263.3,.86,eo],[V45,1,ei],[V45+.14,.84,eo],[263.95,0,ei],[264.6,0],[265.0,.86,eo],[OT,1,ei],[OT+.14,.84,eo],[265.6,0,ei]]);if(kp>0){const tt=T<264.4,bx=tt?1330:1330+(IKX-203)*.93,by=tt?560+(230+3*150-170-433)*.93:560+(IKY-433)*.93;lapa(c,bx+20+(1-kp)*210,by+46+(1-kp)*760,-.13-(1-kp)*.25,.14,{s:.62});for(const t of [V45,OT])shtr(c,bx,by,120,200,8,-2.9,-.2,u(T,t,t+.22),11,5)}
 if(T>263.4&&T<264.5){const e=1-ei(u(T,264.25,264.45));c.save();c.globalAlpha=e;bukvy(c,'«Ван сек»',1330,-10+0,10,T,300,{});c.restore()}
 c.restore()}
// ---- 45б. «оно просит подышать от пятнадцати до сорока секунд»: кот закрыл глаза и дышит вместе с экраном
function s45b(c,T){bel(c);const vz=ss(u(T,266.24,267.5)),vy=ss(u(T,268.08,269.05)),gr=vz*(1-.85*vy),z=1.03+.05*u(T,265.9,269.05),kx=1335,ky=1020,S=.56*(1+.05*gr);c.save();kam(c,960,556,z);
 const vd=lerp(.3,1,gr);tel(c,560,560,1.14*(1+.012*gr),-.025+.006*Math.sin(T*1.8),g=>{const n=T<266.92?null:T<267.7?15:Math.round(lerp(15,40,io(u(T,267.72,268.0)))),pz=T>266.9?T<267.72?0:io(u(T,267.72,268.0)):null;vansek(g,T,vd,T<266.24?null:T<268.08?'вдох':'выдох',n,{nm:1,pz,tn:T<267.72?266.92:268.0})},{ten:1});
 ten(c,kx+20,1026,430,30,.36);kot(c,'k_dysh',{x:kx,y:ky,s:S,T,dyh:0,r:.008*Math.sin(T*1.4),hv:4*Math.sin(T*1.6),uh:[5*gr,-5*gr],og:{h:lerp(.12,.19,gr),st:'n'}});
 const nos=[kx+(640-680)*S-10,ky+(560-1690)*S+34];for(let i=0;i<6;i++){const al=Math.PI-.52+i*.2,ku=u(T,266.24+i*.05,267.0+i*.05),kd=u(T,268.1+i*.03,268.86+i*.03);const st=(r0,r1,q,w)=>{c.save();c.globalAlpha=q;const P=[];for(let j=0;j<=8;j++){const r=lerp(r0,r1,j/8);P.push([nos[0]+Math.cos(al)*r,nos[1]+Math.sin(al)*r+Math.sin(j*1.2+i*2+T*5)*8])}lin_(c,P,w,'#8fc4ea',i);c.restore()};if(ku>0&&ku<1)st(lerp(590,330,ku),lerp(470,290,ku),Math.sin(Math.PI*ku)*.95,8);if(kd>0&&kd<1)st(lerp(290,480,kd),lerp(310,620,eo(kd)),Math.sin(Math.PI*kd)*.95,8)}
 c.restore()}
let IKX=203,IKY=433;{const f=M.ikM(12)||[203,433];IKX=f[0];IKY=f[1]}
// ---- 46. «Через пять минут в ленте можно включить ещё одну паузу»
const P46=272.1;
function s46(c,T){bel(c);const d=T-P46,t5=u(T,269.5,271.95),m=naezd([960,545,1],[960,545,1.05],ss(u(T,269.05,272.0)));c.save();kam(c,m[0],m[1]+(d>0?spr(d,8,12)*7:0),m[2]);
 // пять минут вокруг телефона: деления гаснут
 c.save();c.translate(1090,545);for(let i=0;i<60;i++){const a=-Math.PI/2+i/60*TAU,on=i/60>=t5,b=i%12==0,L=b?58:34;c.save();c.rotate(a);c.beginPath();c.roundRect(508-(b?14:0),-(b?10:6),L,b?20:12,8);c.fillStyle=on?(b?'#ff6a4d':'#ffb03a'):'#ece4de';c.fill();if(on){c.lineWidth=4.5;c.strokeStyle=TU;c.stroke()}c.restore()}c.restore();
 const ls=(T-269)*1.35,pp=d>0?Math.floor((P46-269)*1.35)+1:Math.floor(ls)+io(clamp((ls%1)/.4)),vd=d>0?eo(u(T,P46,P46+.42)):0;
 tel(c,1090,545,1.0,.012*Math.sin(T*2),g=>{lenta(g,T,pp,{i0:6,d:1});if(vd>0){g.save();g.beginPath();g.rect(0,0,EW,EH);g.clip();g.translate(0,-EH*(1-vd));vansek(g,T,.62+.1*Math.sin(T*3),'ещё пауза',null,{nm:1,tz:66});g.restore()}},{ten:1});
 const mi=5*(1-t5);if(T>269.4){const k=back(u(T,269.44,269.62),2);c.save();c.translate(306,262);c.scale(k,k);nad(c,d>0?'0:00':Math.floor(mi)+':'+String(Math.floor(mi%1*60)).padStart(2,'0'),0,0,170,{al:'center',ob:36,col:d>-.2?'#ff6a4d':'#fff'});c.restore();if(d<0)nad(c,'5 минут',306,362,80,{al:'center',ob:20})}
 // лапа листает
 const f=(ls%1),sw=d>0?0:clamp(f/.4),yb=d>0?lerp(760,980,eo(u(d,0,.25))):f<.4?lerp(860,520,io(sw)):lerp(520,860,ss(u(f,.4,.95))),vv=d>0?.5*spr(d,2,4)+.25:f<.4?0:.45*Math.sin(Math.PI*u(f,.4,.95));lapa(c,1250+(d>0?60*eo(u(d,0,.25)):0),yb+60,-.2,Math.max(0,vv),{s:.74});
 if(d>0)shtr(c,960,545,590,700,16,0,TAU,u(d,0,.26),16,4);c.restore()}
// ---- 47. Гейдельберг, 2023: закрыл каждый третий, а за шесть недель тянутся на треть реже
function s47a(c,T){bel(c);const d=T-277.5,m=naezd([960,540,1],[1000,540,1.05],u(T,272.75,278.3));c.save();kam(c,m[0],m[1]+(d>0?spr(d,8,12)*6:0),m[2]);
 // учёная слева смотрит на телефон в руке у зрителя; замок вырастает справа на своём слове
 const p=back(u(T,277.42,277.66),1.5),ox=lerp(-560,0,eo(u(T,272.72,273.1)));const h=hop(T,273.1,16);
 if(T<277.4){const pk=back(u(T,273.2,273.42),1.6),uh=ei(u(T,277.1,277.38));if(pk>0){c.save();c.translate(1330+uh*980,560+(1-pk)*500-uh*60);c.rotate(.05+.012*Math.sin(T*1.8)+uh*.35);const g=T>274.3?1:0;tel(c,0,0,.98,0,g_=>vansek(g_,T,.45+.4*Math.sin((T-273)*1.9),Math.cos((T-273)*1.9)>0?'вдох':'выдох',null,{nm:1}),{ten:1});c.restore()}}
 if(p>0){c.save();c.translate(1290,560);c.scale(p*1.06,p*1.06);pic(c,'v_zamok',-430,-400,860,760);c.restore();shtr(c,1290,520,480,610,14,0,TAU,u(d,0,.28),16,5)}
 if(T>274.4){const q=io(u(T,277.16,277.5));bukvy(c,'2023',lerp(880,1716,q),lerp(300,1010,q)-90*Math.sin(Math.PI*q),lerp(150,120,q),T,274.62,{dt:.09,ob:26,col:'#e2433f'})}if(d>0)bukvy(c,'Гейдельберг',1130,1010,116,T,277.62,{dt:.03,ob:26});
 c.save();c.translate(380+ox,1400+h.y);c.rotate(.012*Math.sin(T*1.5));c.scale(.74,.74);pic(c,'uf_n',-440,-1870);const g=kf(T,[[272.7,[0,0]],[273.3,[0,0]],[273.42,[4,20],eo],[274.4,[4,20]],[274.55,[-4,-6],eo],[276.3,[4,20],eo],[277.5,[2,6],eo]]);[[466,413,54,56,511,403,24,38],[664,376,41,53,686,378,22,37]].forEach(([ex,ey,rx,ry,px,py,a,b])=>{c.save();c.translate(-440,-1870);c.beginPath();c.ellipse(ex,ey,rx-4,ry-4,0,0,TAU);c.clip();c.fillStyle='#fdf6ee';c.beginPath();c.ellipse(px,py,a+5,b+5,0,0,TAU);c.fill();c.beginPath();c.ellipse(px+g[0]*.8-3,py+g[1],a,b,0,0,TAU);c.fillStyle='#231c1d';c.fill();c.beginPath();c.arc(px+g[0]*.8-9,py+g[1]-14,5,0,TAU);c.fillStyle='#fff';c.fill();c.restore()});c.restore();c.restore()}
const Z3=[2,4,6],K3=281.8;
function s47b(c,T){bel(c);const d=T-K3,z=lerp(1,1.04,u(T,278.3,283));c.save();kam(c,960,540+(d>0?spr(d,8,12)*7:0),z);for(let i=0;i<9;i++){const x=184+i*194,y=500+(i%2?26:-26),k=back(u(T,278.36+i*.05,278.6+i*.05),1.5);if(k<=0)continue;const tr=Z3.includes(i)||0,zak=i%3==2,p=u(T,280.5+i*.03,280.86+i*.03),dz=T-(K3+Math.floor(i/3)*.13),of=zak&&dz>0?ei(u(dz,0,.3)):0,ex=zak&&dz>.02;c.save();c.translate(x,y+(1-k)*700+of*90);c.rotate((hash(i*3.3)-.5)*.07+of*.12);c.scale(k,k);
  tel(c,0,0,.425*(1-.08*of),0,g=>{const st=280.5+i*.03;if(ex){g.fillStyle='#1b1a22';g.fillRect(0,0,EW,EH);return}lenta(g,T,Math.floor((T-278+i*.37)*1.1)+io(clamp((((T-278+i*.37)*1.1)%1)/.35)),{i0:i,d:1});if(p>0&&T<282.05){g.save();g.beginPath();g.rect(0,0,EW,EH);g.clip();const o=T>281.75&&!zak?ei(u(T,281.8,282.05)):0;g.translate(0,-EH*(1-eo(p))-EH*o);vansek(g,T+i,.55+.1*Math.sin(T*3+i),'пауза',null,{});g.restore()}},{ten:1});
  if(zak&&dz>.02){const e=back(u(dz,.02,.2),2);c.save();c.scale(e,e);lin_(c,[[-62,-62],[62,62]],38,TU,2);lin_(c,[[62,-62],[-62,62]],38,TU,3);lin_(c,[[-62,-62],[62,62]],22,'#ff5a4e',2);lin_(c,[[62,-62],[-62,62]],22,'#ff5a4e',3);c.restore();shtr(c,0,0,150,215,8,0,TAU,u(dz,0,.22),11,i)}c.restore()}
 bukvy(c,'каждый третий',960,955,140,T,279.2,{dt:.04,ob:0,col:'#e2433f'});c.restore()}
// лапы тянутся к телефону со всех сторон; недели идут, каждая третья лапа отстала
const LP=[-90,-13,18,47,76,104,133,162,193].map(a=>a*R),OTST=[1,4,7];
function s47c(c,T){bel(c);const nd=clamp(Math.floor((T-283.24)/.36)+1,0,6)*(T>283.24?1:0),d=T-286.0,z=lerp(1.0,1.06,u(T,282.9,287));c.save();kam(c,960,540+(d>0?spr(d,8,12)*7:0),z);
 svet(c,960,540,560,'255,214,110',.3);
 // лапы под телефоном не прячутся: подушечки у самого края
 LP.forEach((a,i)=>{const oi=OTST.indexOf(i),ot=oi>=0?eo(u(T,285.98+oi*.1,286.36+oi*.1)):0,tk=Math.max(0,Math.sin(T*TAU*1.25+i*2.1)),r0=lerp(286,1180,ot)+ (1-tk)*46+lerp(700,0,eo(u(T,282.92+i*.03,283.26+i*.03))),x=960+Math.cos(a)*r0*1.12,y=540+Math.sin(a)*r0*.98;lapa(c,x+Math.cos(a)*430,y+Math.sin(a)*430,a+Math.PI/2+Math.PI,.12*(1-tk),{s:.5,fl:i%2});lapa(c,x,y,a+Math.PI/2+Math.PI,.12*(1-tk),{s:.5,fl:i%2});if(ot==0&&tk>.93)shtr(c,x-Math.cos(a)*30,y-Math.sin(a)*30,40,80,4,a+Math.PI-.7,a+Math.PI+.7,.5,8,i)});
 tel(c,960,540,.56,.02*Math.sin(T*9)*(1-u(T,285.9,286.3)),g=>lenta(g,T,Math.floor((T-282)*1.3)+io(clamp((((T-282)*1.3)%1)/.35)),{i0:2,d:1}),{ten:1});
 // шесть недель
 for(let i=0;i<6;i++){const on=i<nd,k=u(T,283.24+i*.36,283.38+i*.36),x=1400+(i%3)*128,y=112+Math.floor(i/3)*128;c.save();c.translate(x,y);c.scale(1+.25*Math.sin(Math.PI*k),1+.25*Math.sin(Math.PI*k));put(c,ugl(-56,-56,112,112,20));c.fillStyle=on?'#6fd36f':'#f3ede8';c.fill();lin_(c,ugl(-56,-56,112,112,20),6,on?TU:'#cbbfb6',i,true);if(on)galka(c,0,4,1.3,k,'#fff');c.restore()}
 if(T>283.2){const k=back(u(T,283.22,283.42),2);c.save();c.translate(1528,378);c.scale(k,k);nad(c,'6 недель',0,0,98,{al:'center',ob:26});c.restore()}if(d>-.04){const k=back(u(d,-.04,.16),2);c.save();c.translate(430,200);c.scale(k,k);c.rotate(-.05);nad(c,'на треть',0,0,150,{al:'center',ob:34});nad(c,'реже',0,140,150,{al:'center',ob:34});c.restore()}c.restore()}
const PL=[[247.18,'s43a',s43a,[...SLT,'stol_sverhu','p_flat','p_roll','lapa_kota','golova_kota','tel_zad']],[250.5,'s43b',s43b,['z_043',...KT('z_043'),'ogon_n']],[254.8,'s43v',s43v,[...X.SL,'shk3_ram',...KT('shk_kot'),'p_rulon','dver_vn','ogon_n']],[256.1,'s44',s44,[...SLT,...KT('k_bar'),'shl_ruka','shl_tumba','v_kr2','ogon_n']],[260.88,'s45',s45,[...SLT,...SLD,...KT('kot_tel2'),'lapa_kota','ogon_n']],[265.9,'s45b',s45b,[...SLT,...KT('k_dysh'),'ogon_n']],[269.05,'s46',s46,[...SLT,'lapa_kota']],[272.72,'s47a',s47a,[...SLT,'uf_n','v_zamok']],[278.3,'s47b',s47b,SLT],[282.9,'s47c',s47c,[...SLT,'lapa_kota']]];
module.exports={PL,vansek,stvorka,tpod};
