// Проба кодом: M11, 32,9–73,5 с. Режиссура — ../rezhissura.md
const DD='/home/user/library_M/dvizhok/';const Z=require(DD+'shapka.js');const {M,X,INK,PAPER,W,H,clamp,lerp,io,eo,snd,rnd,ln,Q,TX,bx,el,sh,li,pl,limb,g}=Z;
const K=require(DD+'kukla'),KR=require(DD+'krup'),A2=require(DD+'aktery'),I=require(DD+'igra2'),PE=require(DD+'perehody'),MO=require(DD+'montazh'),MI=require(DD+'mikro'),V1=require(DD+'veshi1'),V2=require(DD+'veshi2'),V3=require(DD+'veshi3'),S1=require(DD+'mesta1');
const N=require('./nov'),E=require('./mes');const {gz,sGitaroi,krz,sm,back,okn}=N;const {fig,lin}=K;
const {sin,cos,PI,max,min,abs,floor}=Math;const mi=MI.KAT?MI:MI;
const pl_=o=>Object.assign(X[X.length-1],o);
const sp=(T,S,o)=>I.spektakl(T,S,o);
const vL=(c,x,y,z,f)=>{c.save();c.translate(960,540);c.scale(z,z);c.translate(-x,-y);f();c.restore()};
const vKq=(c,k)=>{c.translate(960,540);c.scale(k.z,k.z);c.translate(-k.x,-k.y)};
const okno=(T,t,d)=>{const u=(T-t)/d;return u<0||u>1?0:sin(u*PI)};// горбик
const G0={x:0};
// ———————————————————————————————————————— 1. ПАЗЛ СВЕРХУ
const RX=370,RY=96,RW=1180,RH=RW*9/16;// картинка пазла 16:9
const YUZ=[[33.2,'идёт в телефоне к 1010',{d:3.95,yuz:0}],[37.02,'остановка с юзом'],[37.12,'лицо','interes'],[37.2,'смотрит',1720,560]];
const kamU=T=>lerp(0,520,sm((T-35.6)/2.1));// сдвиг улицы
const muzykant=(c,T,o={})=>{const u=abs(sin((T-36)*PI*1.9))*18;const s=sp(T,[],{x:1700,y:1004,h:720,flip:0,kto:'ryzhiy',zhizn:0,nachalo:{ot:'stoit',lean:-.1+.07*sin(T*6),gol:.1*sin(T*6+1),hy:-569+u*.6,lico:'svistit'}});
 g(c,1310,1004,1,()=>{V3.kolonka(c,0,0,1.15,T,{})});g(c,2010,1012,1,()=>{fig(c,[[-96,0],[-84,-62],[84,-62],[96,0]],'#3b3530',9,3);el(c,0,-62,86,20,'#5a4d3f',8,4);for(let i=0;i<5;i++)el(c,-46+i*24,-66-(i%2)*8,14,9,'#F2C84B',5,i+5,8)});
 sGitaroi(c,T,s,{kto:'ryzhiy',per:A2.PER.ryzhiy.per,cl:A2.PER.ryzhiy.cl,hat:A2.SHAP.beret,rot:-.3+.05*sin(T*6),tmp:14,git:{lico:'rad',ochki:1,tk:abs(sin(T*7)),col:'#D08A3A'}})};
const golubi=(c,T)=>{for(const[x,y,f,i]of[[1460,1036,0,0],[1545,1050,1,1],[2130,1040,1,2]])A2.golubok(c,x,y,.62,T,i==1?'klyuet':'stoit',{ph:i*.37,cvet:i,flip:f});};
const ulica2=(c,T,geroy=1)=>{const x=kamU(T);c.save();c.translate(-x,0);E.ulica(c,T);muzykant(c,T);golubi(c,T);
 if(geroy){const s=sp(T,YUZ,{x:420,y:1024,h:800,sid:2});I.nesi(c,T,s,{});}
 c.restore()};
let UL0;const ul0=()=>{if(UL0)return UL0;UL0=Z.createCanvas(W,H);const v=Z.TT.v;Z.TT.v=36.05;ulica2(UL0.getContext('2d'),36.05);Z.TT.v=v;return UL0};
const HX=905,HY=300,CW=RW/5.2,CH_=RH/3.3;// недостающая деталь — вокруг головы Сёмы
const zub=(c,x,y,w,h,s=1)=>{const k=min(w,h)*.13,P=[];const sd=(ax,ay,bx_,by,n)=>{const dx=bx_-ax,dy=by-ay,L=Math.hypot(dx,dy),nx=dy/L*n,ny=-dx/L*n;c.lineTo(ax+dx*.4,ay+dy*.4);c.bezierCurveTo(ax+dx*.34+nx*k*1.9,ay+dy*.34+ny*k*1.9,ax+dx*.66+nx*k*1.9,ay+dy*.66+ny*k*1.9,ax+dx*.6,ay+dy*.6);c.lineTo(bx_,by)};c.beginPath();c.moveTo(x-w/2,y-h/2);sd(x-w/2,y-h/2,x+w/2,y-h/2,1);sd(x+w/2,y-h/2,x+w/2,y+h/2,-1);sd(x+w/2,y+h/2,x-w/2,y+h/2,1);sd(x-w/2,y+h/2,x-w/2,y-h/2,-1);c.closePath()};
const pazlKart=(c,T,shov=1,dyr=1)=>{c.save();c.fillStyle='rgba(40,20,0,.28)';c.fillRect(RX+10,RY+16,RW,RH);c.drawImage(ul0(),RX,RY,RW,RH);c.beginPath();c.rect(RX,RY,RW,RH);c.save();c.clip();
 if(shov>0){c.globalAlpha=shov;const w=max(0,1-(T-35.21)/.5),gl=T>35.21?w:0;for(let i=-3;i<6;i++)for(let j=-2;j<4;j++){const x=HX+i*CW,y=HY+j*CH_;if((i+j)%2)continue;zub(c,x,y,CW,CH_);c.lineWidth=5;c.strokeStyle='rgba(30,20,10,.62)';c.stroke();if(gl>.02){const d=Math.hypot(x-HX,y-HY)/900;const q=okn(T,35.22+d*.5,35.4+d*.5,.1);if(q>.02){c.lineWidth=11;c.strokeStyle=`rgba(255,236,150,${.95*q})`;c.stroke()}}}c.globalAlpha=1}
 if(dyr){zub(c,HX,HY,CW,CH_);c.fillStyle='#8a6237';c.fill();c.lineWidth=8;c.strokeStyle=INK;c.stroke();c.save();c.clip();c.strokeStyle='rgba(0,0,0,.3)';c.lineWidth=26;zub(c,HX+4,HY+8,CW+14,CH_+14);c.stroke();c.restore()}c.restore();c.lineWidth=11;c.strokeStyle=INK;c.strokeRect(RX,RY,RW,RH);c.restore()};
const detal=(c,x,y,r,k)=>g(c,x,y,k,()=>{c.save();c.translate(8,14);zub(c,0,0,CW,CH_);c.fillStyle='rgba(30,15,0,.35)';c.fill();c.restore();c.save();zub(c,0,0,CW,CH_);c.clip();c.drawImage(ul0(),RX-HX,RY-HY,RW,RH);c.restore();zub(c,0,0,CW,CH_);c.lineWidth=9;c.lineJoin='round';c.strokeStyle=INK;c.stroke()},r);
const put=(T,A)=>{let i=0;while(i+1<A.length&&A[i+1][0]<=T)i++;const a=A[i],b=A[i+1];if(!b)return a.slice(1);const p=sm((T-a[0])/(b[0]-a[0]));return a.slice(1).map((v,j)=>lerp(v,b[j+1],p))};
const DP=[[32.6,1500,820,1.35,1.12],[33.05,1330,700,1.5,1.12],[33.42,HX+50,HY+26,1.57,1.06],[33.62,HX+60,HY+40,1.62,1.06],[33.72,HX+150,HY+150,1.2,1.12],[34.1,HX+230,HY+210,1.3,1.14],[34.5,HX+190,HY+150,0,1.14],[34.85,HX+30,HY+16,.05,1.06],[35.06,HX+14,HY+10,.03,1.04],[35.21,HX,HY,0,1]];
const KP=[[32.6,960,540,1],[33.0,960,540,1.02],[33.5,HX+100,HY+120,1.42],[34.2,HX+110,HY+150,1.5],[34.8,HX+30,HY+60,1.95],[35.26,HX+20,HY+50,2.05],[35.56,950,520,1.04],[36.6,950,505,1.1]];const kP=T=>{const[x,y,z]=put(T,KP);const u=H/2/z,v=W/2/z;return{x:clamp(x,v-160,W+160-v),y:clamp(y,u-100,H+100-u),z}};
Q(0,'cut',(c,T,a)=>{const kq=kP(T);c.save();vKq(c,kq);const sh_=T>35.21&&T<35.4?sin((T-35.21)*60)*7*(1-(T-35.21)/.19):0,[dx,dy,dr,dk]=put(T,DP);const vst=T>=35.21;
 snd('bumaga:list',33.44,-6);snd('uda:mal',33.66,-6);snd('hit',35.21,-1);snd('dzyn',35.24,-3);snd('uda:mal',35.62,-10);snd('uda:mal',35.8,-10);
 const pat=okno(T,35.48,.2)+okno(T,35.7,.2);c.save();c.translate(sh_,abs(sh_)*.5);
 MO.stolSverhu(c,T,{col:'#B98A56',kl:'lad',kr:vst?'lad':'shchip',l:vst?[HX-60-90*(1-okn(T,35.42,35.95,.12)),lerp(860,HY+190,okn(T,35.42,36.4,.14))-pat*-14]:[RX+90+12*sin(T*5),RY+RH-16],r:vst?[lerp(HX+110,1560,sm((T-35.3)/.25)),lerp(HY+130,900,sm((T-35.3)/.25))]:[dx+96,dy+124],vesh:(c,T)=>{
  // лампа, коробка, кружка, печенье, лишние детали
  const lg=c.createRadialGradient(960,430,120,960,430,1100);lg.addColorStop(0,'rgba(255,240,190,.42)');lg.addColorStop(1,'rgba(60,30,10,.34)');c.fillStyle=lg;c.fillRect(-400,-300,W+800,H+600);
  g(c,150,330,1,()=>{bx(c,-150,-190,300,380,'#4F7488',11,3);c.save();c.beginPath();c.rect(-124,-120,248,150);c.clip();c.drawImage(ul0(),-160,-120,320,180);c.restore();ln(c,'1000',0,-154,56,'#F2C84B','center');ln(c,'деталей',0,72,48,PAPER,'center');ln(c,'осталась 1',0,132,40,'#F2C84B','center')},-.08);
  g(c,1735,250,1,()=>{el(c,0,0,128,124,'#C9584A',13,5,18);el(c,0,0,98,94,'#5B2F22',9,6,18);sh(c,[[130,-34],[186,-30],[190,34],[130,38],[146,4]],'#C9584A',11,7);li(c,[[-40,-30],[-10,-44],[34,-30]],8,8,'#8a5442')});mi.m_par(c,1735,215,1.1,T,32,40,{});
  el(c,1690,560,74,70,'#D9A35A',10,9,14);for(const[a,b]of[[-24,-20],[20,-30],[26,18],[-10,24],[-40,12]])el(c,1690+a,560+b,10,9,'#5B3A2C',0,a+30,7);
  const hop=T>35.21?abs(sin((T-35.21)*PI*3))*26*max(0,1-(T-35.21)/.6):0;pazlKart(c,T,1,vst?0:1);
  [[1700,820,.5,'#8FB6C4'],[196,700,-.4,'#E09A3C'],[1600,980,1.9,'#A9574A'],[90,880,.9,'#7F9DB0']].forEach(([x,y,r,col],i)=>g(c,x,y-hop*(1+i%2*.5),.42,()=>{zub(c,0,0,CW,CH_);c.fillStyle=col;c.fill();c.lineWidth=18;c.strokeStyle=INK;c.stroke()},r+hop*.004));
  if(!vst)detal(c,dx+(T>33.44&&T<33.64?sin(T*90)*5:0),dy,dr,dk);
  if(vst)mi.m_iskry(c,HX,HY,2.1,T,35.21,35.95,{n:9})}});
 if(!vst&&T>33.5&&T<34)mi.m_udar(c,HX+20,HY+20,.5,T,33.6,34);c.restore();c.restore()});
pl_({cam:0,fon:'noch'});
// нырок в картинку пазла
MO.PERM.nyrok={d:.8,do:.4,zv:[['whoosh',-.22,-2],['dzyn',.3,-10]],opis:'камера ныряет в картинку на столе, картинка оживает',f(c,A,B,p,T,o){const u=io(clamp(p*1.06)),q=kP(T),rx=(RX-q.x)*q.z+960,ry=(RY-q.y)*q.z+540,rw=RW*q.z,rh=RH*q.z,k=Math.exp(lerp(0,Math.log(W/rw),u)),cx=lerp(960,rx+rw/2,sm(u*1.3)),cy=lerp(540,ry+rh/2,sm(u*1.3));c.save();c.translate(960,540);c.scale(k,k);c.translate(-cx,-cy);c.drawImage(A,0,0);c.globalAlpha=sm((p-.32)/.4);c.drawImage(B,rx,ry,rw,rh);c.globalAlpha=1;c.restore()}};
// ———————————————————————————————————————— 2. УЛИЦА
Q(36.02,'nyrok',(c,T,a)=>{ulica2(c,T);const x=kamU(T);mi.m_listya(c,200,160,1,T,30,45,{w:1500,h:700,n:5});
 // ноты долетают раньше музыканта
 for(let i=0;i<5;i++){const u=(T-36.15-i*.26)/1.25;if(u<=0||u>=1)continue;const X_=lerp(1980,860-i*10,u),Y_=330+i*46+sin(u*7+i)*52;c.save();c.globalAlpha=min(1,(1-u)*5);g(c,X_,Y_,.9+.2*sin(T*9+i),()=>{limb(c,[[14,-6],[14,-92]],7,INK,i);sh(c,[[14,-92],[60,-74],[52,-46],[16,-60]],['#F2C84B','#C9503F','#F7F0DC'][i%3],7,i);el(c,0,0,20,15,['#F2C84B','#C9503F','#F7F0DC'][i%3],7,i+4,9,-.3)},.2*sin(T*5+i));c.restore()}
 snd('shagi:asfalt:n=6:dt=.42',35.2,-9);snd('skrip',37.04,-10)});
pl_({fon:'ulica',kam:[[36.02,960,540,1],[36.5,960,540,1,'lin'],[37.1,930,520,1.16,'myagko'],[37.6,900,500,1.2,'lin']],kamo:{mir:[0,0,W,H],tr:[[37.05,.5]]}});
// 2б. из-за плеча
Q(37.5,'prohozhiy',(c,T,a)=>{const z=1.36;vL(c,1660,560,z,()=>{E.ulica(c,T);mi.m_siyanie(c,1700,620,1.7,T,37.4,40,{r:330,col:'#F6D98A'});muzykant(c,T);golubi(c,T);
  // монетка в шляпу
  const u=(T-37.85)/.42;if(u>0&&u<1)el(c,lerp(2330,2012,u),lerp(560,930,u)-sin(u*PI)*230,17,17*abs(cos(u*14))+3,'#F2C84B',6,3,9);if(u>=1)mi.m_iskry(c,2010,900,.8,T,38.27,38.9,{n:4})});
 mi.m_noty(c,1050,380,1.7,T,37.2,40);snd('dzyn',38.27,-9);
 g(c,430+16*sin(T*1.5)-26*sm((T-37.5)/1),1010-20*okno(T,37.83,.3),1.18,()=>MO.zatylok(c,0,0,1,{uh:.28*okn(T,37.62,37.72,.06)+.2*okn(T,37.95,38.05,.06)+.1}))});
pl_({fon:'ulica'});
// 2в. глаза: в зрачках гитара, день темнеет
Q(38.46,'cut',(c,T,a)=>{const v=sm((T-38.95)/.3),F={...K.LICO.vlyub,vl:.04,vr:.04},zr=lerp(.75,1.62,back((T-38.62)/.3));vL(c,960,540+0,1+.06*(T-a),()=>KR.glaza(c,T,{...K.LICO.interes,vl:.05,vr:.05},{lx:.12*sin(T*2),ly:-.05,zr,mig:1,otr:(c,x,y)=>{const k=.62*lerp(.5,1,sm((T-38.55)/.35));c.save();c.beginPath();c.ellipse(x,y,150*zr*.8,215*zr*.8,0,0,7);c.clip();gz(c,x+5,y+66*k,k,-1.57+.1*sin(T*6),T,{lico:'rad',ochki:1,tk:abs(sin(T*7)),vib:1});c.restore()}}));
 c.save();c.globalCompositeOperation='multiply';c.globalAlpha=v*.8;c.fillStyle=T<39.1?'#F0A060':'#6f78b8';c.fillRect(0,0,W,H);c.restore();mi.m_iskry(c,960,330,2,T,38.7,39.6,{n:7});snd('serdce',38.62,-3);snd('serdce',38.98,-4)});
pl_({fon:'park'});
// ———————————————————————————————————————— 3. ЗАКАЗ
const knopka=T=>okn(T,39.8,39.93,.06);
MO.PERM.morg5={...MO.PERM.morg,d:.74,f(c,A,B,p,T,o){MO.PERM.morg.f(c,A,B,p,T,o);
 // под закрытыми веками гитара всё равно видна: две съезжаются в одну, и она уже на экране телефона
 const v=sm((p-.36)/.07)*(1-sm((p-.6)/.1));if(v>.01){const u=io(clamp((p-.40)/.18));for(const q of[-1,1]){const x=lerp(960+q*490,912,u),y=lerp(600,520,u);c.save();c.globalAlpha=v*.75;const g=c.createRadialGradient(x,y-60,20,x,y-60,330);g.addColorStop(0,'rgba(255,214,120,.8)');g.addColorStop(1,'rgba(255,214,120,0)');c.fillStyle=g;c.fillRect(x-340,y-400,680,680);c.restore();c.save();c.globalAlpha=v;gz(c,x,y+60,.62,-1.57+q*.16*(1-u),T,{lico:[[0,'rad']],lx:-q*(1-u)});c.restore()}}}};
Q(39.34,'morg5',(c,T,a)=>{KR.razmyt(c,'nochkv',t=>S1.kvart(t,39.4,{svet:'noch'}),12);c.fillStyle='rgba(10,14,34,.42)';c.fillRect(0,0,W,H);const gl=c.createRadialGradient(900,520,80,900,520,900);gl.addColorStop(0,'rgba(160,215,240,.55)');gl.addColorStop(1,'rgba(160,215,240,0)');c.fillStyle=gl;c.fillRect(0,0,W,H);
 const ok=T>39.9,kn=knopka(T),dr=ok&&T<40.05?sin(T*110)*6:0;PE.ruchka(c,560,770,{k:2.5,S:[60,1500],kist:'kul',z:-1});
 g(c,900+dr,540,1+.03*(T-a),()=>{c.beginPath();c.roundRect(-306,-506,612,1012,56);c.fillStyle='#23252c';c.fill();c.lineWidth=15;c.strokeStyle=INK;c.stroke();bx(c,-268,-440,536,880,'#F3F0E4',8,4);bx(c,-268,-440,536,74,'#C9503F',0,5);ln(c,'ВСЁ ДЛЯ ГРУППЫ',0,-402,44,PAPER,'center');
  bx(c,-232,-336,464,500,'#BFD8DC',8,6);el(c,0,-90,200+8*sin(T*4),200+8*sin(T*4),'#D8E8E4',0,6,18);const hp=ok?abs(sin((T-39.9)*11))*22:0;gz(c,0,30-hp,.66,-1.57+.05*sin(T*5),T,{lico:[[39,'obych'],[39.62,'hitro'],[39.92,'rad']],lx:ok?0:.5,tk:ok?.6:0});
  ln(c,ok?'твоя!':'как у того парня',0,204,48,INK,'center');g(c,0,320,1-.07*kn,()=>{bx(c,-226,-70,452,140,ok?'#5E9A5A':'#F2C84B',11,7);ln(c,ok?'ЗАКАЗАНО':'КУПИТЬ',0,4,ok?74:88,ok?PAPER:INK,'center')});
  if(ok)mi.m_krugi(c,0,320,1.5,T,39.9,40.5,{col:'#F2C84B'})});
 const px=lerp(1560,1010,sm((T-39.34)/.4)),py=lerp(1000,960,sm((T-39.34)/.4));PE.ruchka(c,px+(ok?220*sm((T-40.0)/.25):0),py-70*kn+46*okno(T,39.62,.16),{k:2.5,S:[1820,1500],kist:'ukaz',z:1,lok:40});
 if(ok)mi.m_konf(c,960,540,1,T,39.92,41,{w:1500,h:900,n:26});snd('pop',39.88,-1);snd('oplata',39.95,-3)});
pl_({fon:'noch'});
// 3б. изнутри коробки: смотрим глазами гитары
Q(40.36,'cherez',(c,T,a)=>{const ot=.5+.5*back((T-40.46)/.15);MO.izKrai(c,'korobka',T,clamp(ot,.02,1.03),()=>{c.fillStyle='#E8C98A';c.fillRect(0,0,W,H);for(let i=0;i<9;i++){c.fillStyle='#E0BD78';c.fillRect(400+i*140,0,60,H)}bx(c,440,150,250,300,'#A9D6E2',12,3);li(c,[[565,150],[565,450]],9,4);li(c,[[440,300],[690,300]],9,5);bx(c,1290,170,170,220,'#C9503F',11,5);bx(c,1316,196,118,168,'#F4EEDF',6,6);const s=sp(T,[[40.78,'лицо','vostorg'],[41.02,'лицо','smeh']],{nachalo:'stoit',lico:'shok'});s.q.sh=.05*sin(T*20);I.litso(c,960+10*sin(T*7),lerp(690,575,back((T-40.44)/.2))+12*abs(sin(T*9)),300,T,s.q,{});
  for(const q of[-1,1])for(let i=0;i<4;i++)limb(c,[[960+q*470+i*34*q,930],[960+q*470+i*34*q,838+10*sin(T*9+i)]],38,'#36363A',i+q*5)});
 // картон: гофра по срезу, ребро складки, надписи, скотч, пузырчатая плёнка
 const X0=960-lerp(30,560,min(1,ot)),X1=1920-X0;c.save();c.globalAlpha=.8;for(let i=0;i<26;i++){li(c,[[i*78-10,6],[i*78+20,34],[i*78+58,6]],8,i,'#C99A62')}c.restore();c.fillStyle='#D9B27C';c.fillRect(-20,-14,W+40,22);c.lineWidth=9;c.strokeStyle=INK;c.strokeRect(-20,-30,W+40,74);
 g(c,X0*.42,560,1,()=>{c.save();c.transform(.72,.20,0,1,0,0);ln(c,'ВЕРХ',0,0,120,'#3a2413','center');for(const q of[-1,1])pl(c,[[q*80,-250],[q*80-60,-180],[q*80-24,-180],[q*80-24,-90],[q*80+24,-90],[q*80+24,-180],[q*80+60,-180]],'#3a2413',0,q+3);c.restore()});
 g(c,1920-X0*.42,560,1,()=>{c.save();c.transform(.72,-.20,0,1,0,0);bx(c,-130,-130,260,210,'#C9503F',9,7);ln(c,'НЕ',0,-70,84,PAPER,'center');ln(c,'БРОСАТЬ',0,24,56,PAPER,'center');c.restore()});
 // разрезанный скотч свисает двумя хвостами
 for(const q of[-1,1]){const w=sin(T*13+q)*16;pl(c,[[960+q*14,44],[960+q*110,44],[960+q*(118)+w,300+q*18],[960+q*86+w,276+q*18],[960+q*60+w,306+q*18],[960+q*30+w,280+q*18]],'rgba(240,222,176,.92)',9,q+9)}
 for(let r_=0;r_<2;r_++)for(let i=0;i<20;i++)el(c,-20+i*104+(r_%2)*52,960+r_*84,48,40,'#CFE4E8',7,i+r_*31,12);for(let i=0;i<20;i++)li(c,[[-40+i*104,946],[-24+i*104,934]],6,i,'#fff');
 // пенопласт фонтаном
 for(let i=0;i<14;i++){const u=clamp((T-40.46-rnd(i)*.06)/.75),x=rnd(i*3)*W,y=930+rnd(i*5)*130-sin(u*PI)*(260+rnd(i)*430);el(c,x+(x-960)*.25*u,y,30,22,'#F7F1E0',8,i,8,u*5+i)}
 snd('rvet',40.42,-3);snd('uda:mal',40.5,-6)});
X[X.length-1].po={a:[1500,1180],b:[300,-160],f:(c,T,u)=>g(c,0,0,1.55,()=>{bx(c,-170,-140,340,280,'#B98A56',12,3);bx(c,-30,-140,60,280,'#E8D3A0',6,4);bx(c,-140,30,130,80,PAPER,6,5);li(c,[[-120,60],[-30,58]],6,6);li(c,[[-120,84],[-60,84]],6,7);gz(c,84,60,.2,-1.57,T,{lico:'rad'})},u*2.2-1.1)};pl_({cam:0,fon:'komnata'});
// ———————————————————————————————————————— 4. ПЕРВАЯ НЕДЕЛЯ
const DN=[[41.2,'ПН'],[42.09,'ВТ'],[42.31,'СР'],[42.52,'ЧТ'],[42.74,'ПТ'],[42.96,'СБ'],[43.18,'ВС']];
const sdv=(c,x,f)=>{c.save();c.translate(x,0);f();c.restore()};
const MEST=[(c,T)=>sdv(c,-560,()=>S1.kvart(c,T,{svet:'den',god:0})),(c,T)=>sdv(c,-200,()=>S1.kuhnya30(c,T,{svet:'utro',den:1})),(c,T)=>S1.vannaya(c,T,{svet:'den',dush:0}),(c,T)=>sdv(c,-190,()=>S1.avtobus(c,T,{svet:'den',ost:'ДОМОЙ'})),(c,T)=>sdv(c,-140,()=>S1.balkon(c,T,{svet:'noch',zaval:0})),(c,T)=>sdv(c,-700,()=>{E.ulica(c,T)}),(c,T)=>sdv(c,-560,()=>S1.kvart(c,T,{svet:'noch',god:0}))];
const NAR=[{},{hat:A2.SHAP.kolpak},{hat:A2.SHAP.pena},{hat:A2.SHAP.naushniki},{hat:A2.SHAP.shapka_vyaz},{hat:A2.SHAP.kepka},{hat:A2.SHAP.beret}];
const den=T=>{let i=0;while(i+1<DN.length&&DN[i+1][0]<=T)i++;return i};
Q(41.2,'cut',(c,T,a)=>{const i=den(T),t=T-DN[i][0],b=back(t/.16),dl=i?1:0;const tl=i?1:1+.13*sm((T-41.42)/.09)*Math.exp(-max(0,T-41.55)*3.4)+.05*sm((T-41.42)/.5);c.save();c.translate(980,600);c.scale(tl,tl);c.translate(-980,-600);MEST[i](c,T);
 const ud=i?sin(T*22):(T<41.4?-1:lerp(-1,1,eo((T-41.4)/.14))*Math.exp(-(T-41.4)*.6)*cos((T-41.4)*8*clamp((T-41.62)*3)));
 const pr=(1-b)*-70,hp=abs(sin((T-41.2)*PI*2.3))*24*dl,lc=['vostorg','smeh','vkusno','smeh','mechta','vostorg','pobeda'][i];const s=sp(T,i?[]:[[41.42,'лицо','shok'],[41.62,'лицо','vostorg'],[41.66,'огонёк вспыхнул']],{x:930,y:1030-hp,h:880,zhizn:0,lico:i?lc:'sosred',nachalo:{ot:'stoit',lean:i?[0,-.1,-.24,.1,-.16,-.05,-.3][i]+.1*sin(T*14):.04-.16*sm((T-41.42)/.15),gol:i?.14*sin(T*14+1):0,hy:-569+26*abs(sin(T*14))*dl}});
 sGitaroi(c,T,s,{...NAR[i],ud,w:i?1:clamp((T-41.4)*4),rot:[-.3,-.3,-.62,-.18,-.5,-.34,-.75][i]+.08*sin(T*14)*dl-(i?0:.12*sm((T-41.42)/.12)),lad:.3+.5*rnd(i+floor(T*7)),git:{lico:i?[[0,'rad']]:[[0,'vlyub'],[41.42,'rad']],tk:i?abs(sin(T*11)):okn(T,41.42,42,.08),vib:i?1:sm((T-41.4)*8)}});
 mi.m_noty(c,1500,560,1.8,T,41.42,43.5);if(i)mi.m_skorost&&0;
 if(!i)for(let j=0;j<3;j++){const z=(T-41.42-j*.11)/.5;if(z>0&&z<1){c.save();c.globalAlpha=1-z;c.lineWidth=26*(1-z)+5;c.strokeStyle=['#FFF3C4','#F2C84B','#F58A2C'][j];c.beginPath();c.ellipse(1010,600,120+z*900,100+z*760,0,0,7);c.stroke();c.restore()}}
 c.restore();
 // листок с днём
 const kr=b,pu=(T-(DN[i][0]))/.13;g(c,250,250,1.05,()=>{bx(c,-150,-170,300,340,PAPER,12,3);bx(c,-150,-170,300,76,'#C9503F',11,4);for(const q of[-80,80])limb(c,[[q,-200],[q,-140]],15,'#8C9296',q);ln(c,DN[i][1],0,50,170*lerp(1.35,1,clamp(t/.12)),INK,'center')},.03*sin(T*3));
 if(i&&pu<1)g(c,250-pu*520,250+pu*pu*300,1.05,()=>{bx(c,-150,-94,300,264,PAPER,12,3);ln(c,DN[i-1][1],0,50,170,'#8C8A82','center')},-pu*1.6);
 DN.forEach((q,j)=>{if(j)snd('bumaga:list',q[0],-9)})});
pl_({cam:0,fon:'komnata'});
// 4б. концерт в голове: со спины
const IM=[[43.72,'КОГТИ','#F2C84B'],[44.3,'7 ЖИЗНЕЙ','#8FC3DA'],[44.8,'ХВОСТ ТРУБОЙ','#F08A5A']];
Q(43.45,'krugT',(c,T,a)=>{const j=T>44.8?1:.45;const x=lerp(960,930,1);vL(c,960,540,1.02+.03*(T-a),()=>{E.zal(c,T,j);let k=-1;IM.forEach((q,i)=>{if(T>=q[0])k=i});
  bx(c,330,26,1260,236,'#15122a',14,3);for(let i=0;i<26;i++)for(const y of[46,242]){c.fillStyle=(i+floor(T*8))%2?'#F2C84B':'#7a5a2a';c.beginPath();c.arc(364+i*48,y,8,0,7);c.fill()}
  if(k>=0){const q=IM[k],b=back((T-q[0])/.2);c.save();c.translate(960,146);c.scale(1,b);c.shadowColor=q[2];c.shadowBlur=36;ln(c,q[1],0,6,k==2?136:150,q[2],'center');c.restore()}else ln(c,'?',960,150,150,'#5a4d7a','center');
  c.fillStyle='#2a1d18';c.fillRect(-60,960,W+120,300);li(c,[[-60,960],[1980,960]],13,5);for(let i=0;i<12;i++)li(c,[[960+(i-6)*150,964],[960+(i-6)*230,1140]],5,i,'#4a3428');
  g(c,120,1010,1,()=>V3.kolonka(c,0,0,2.0,T,{}));g(c,1810,1010,1,()=>V3.kolonka(c,0,0,2.0,T+.2,{}));
  g(c,1290,1040,1,()=>V3.mikrofon?limb(c,[[0,0],[0,-520]],12,'#3b3b42',3):0);el(c,1290,470,34,42,'#8C9296',10,4);
  c.save();c.globalCompositeOperation='lighter';c.globalAlpha=.2+.06*sin(T*7);c.fillStyle='#FFE2A0';c.beginPath();c.moveTo(880,250);c.lineTo(1000,250);c.lineTo(1280,1080);c.lineTo(600,1080);c.fill();c.restore();
  const s=sp(T,[[43.7,'лицо','mechta'],[44.62,'хвост трубой',{dlya:.8}]],{x:940,y:1046,h:690,zhizn:0,nachalo:{ot:'stoit',lean:-.05+.05*sin(T*9),gol:.08*sin(T*9),nL:[-90,0,0],nR:[120,0,0]}});const vv=sm((T-44.72)/.16);s.q.rR=[lerp(s.q.rR[0],420,vv),lerp(s.q.rR[1],-1190-50*abs(sin(T*9)),vv)];s.q.kR='kul';s.q.lR=1;
  const A0=[s.q.hx||0,s.q.hy];I.nesi(c,T,s,{sp:1,pod:(c,T,A)=>{const m=A.at(-10,-140);gz(c,m[0],m[1],1.3,PI+.42,T,{plain:1,vib:1})}});});
 mi.m_konf(c,960,540,1.1,T,44.82,46.6,{w:1800,h:1000,n:44});IM.forEach(q=>snd('uda:mal',q[0],-6));});
pl_({po:{x:1005,y:592},fon:'noch'});
// ———————————————————————————————————————— 5. ВТОРАЯ НЕДЕЛЯ
const PALC=T=>.5+.5*sin(T*9);
MO.PERM.shnur6={...MO.PERM.shnurok,f(c,A,B,p,T,o){const p2=p<.32?p/.32*.26:p<.6?.26+(p-.32)/.28*.42:.68+(p-.6)/.4*.32;MO.PERM.shnurok.f(c,A,B,p2,T,o);
 if(p2>=.26&&p2<.68){const fl=(k,col,dy)=>{const w=sin(T*19)*10;sh(c,[[690,430+dy],[690-62*k,380+dy],[690-44*k,310+dy],[690-8*k+w,250+dy+(1-k)*110],[690+20*k,310+dy],[690+60*k,350+dy],[690+46*k,412+dy]],col,k>.8?9:0,3)};const g=c.createRadialGradient(690,350,20,690,350,430);g.addColorStop(0,'rgba(255,170,70,.55)');g.addColorStop(1,'rgba(255,170,70,0)');c.fillStyle=g;c.fillRect(200,-100,980,980);fl(1,'#F58A2C',0);fl(.55,'#FFD25A',0);
  for(const x of[868,1012]){el(c,x,420,58,62,'#C4D233',9,x&7,20);el(c,x+10,424,30,40,INK,0,3,14);el(c,x-2,404,10,12,'#fff',0,4,8)}}},d:.6,zv:[['lampochka',-.16,0],['lampochka',.1,0]]};
Q(45.56,'shnur6',(c,T,a)=>{const sl=eo((T-46.42)/.14),tr=T>46.56&&T<46.8?sin(T*80)*9*(1-(T-46.56)/.24):0;c.save();c.translate(0,tr);sdv(c,-640,()=>S1.kvart(c,T,{svet:'den',god:1}));c.fillStyle='rgba(60,70,92,.34)';c.fillRect(0,0,W,H);
 const S=[[45.7,'лицо','gord'],[46.2,'лицо','interes'],[46.5,'вздрогнул'],[46.62,'смотрит',1500,560],[46.7,'лицо','uzhas']];const s=sp(T,S,{x:760,y:1024,h:860,nachalo:'sidit_rovno',lico:'gord'});
 // табуретка
 g(c,690,1024,1,()=>{for(const q of[-86,86])limb(c,[[q*.8,-200],[q,0]],22,'#6B4A28',q);bx(c,-130,-216,260,36,'#A8703E',11,3)});
 sGitaroi(c,T,s,{rot:-.3,w:T<46.5?.35:0,tmp:7,lad:.3,git:{lico:[[0,'gord'],[46.5,'strah'],[46.95,'rev']],lx:.7,porv:T>46.93}});
 // пюпитр и книга аккордов
 const pr=T>46.56?18:0;g(c,1460,1030,1,()=>{for(const q of[-1,0,1])limb(c,[[0,-120],[q*130,0]],16,'#3b3f48',q+4);limb(c,[[0,-100],[0,-430+pr]],18,'#3b3f48',5);pl(c,[[-210,-470+pr],[210,-470+pr],[190,-430+pr],[-190,-430+pr]],'#3b3f48',11,6);
  pl(c,[[-150,-480+pr],[150,-480+pr],[140,-690+pr],[-140,-690+pr]],PAPER,10,7);for(let i=0;i<4;i++)li(c,[[-110,-650+i*44+pr],[110,-650+i*44+pr]],4,8+i,'#8C8A82');el(c,-60,-606+pr,14,11,INK,0,3);el(c,20,-566+pr,14,11,INK,0,4);
  if(T>46.36)g(c,0,-476+pr-(1-sl)*760,1,()=>{bx(c,-200,-330,400,330,'#7A2E2E',14,9);bx(c,-186,-318,40,306,'#EFE6D3',7,10);ln(c,'АККОРДЫ',26,-220,66,'#F2C84B','center');ln(c,'том 1 из 9',26,-130,48,PAPER,'center')},.03)});
 mi.m_pyl(c,1460,640,1.8,T,46.56,47.2,{});if(T>46.4)g(c,1690,1030,1,()=>V3.metronom(c,0,0,1.7,T,{}));else g(c,1690,1030,1,()=>V3.metronom(c,0,0,1.7,T,{}));
 c.restore();snd('stamp',46.55,-1);snd('tick',45.9,-10);snd('tick',46.3,-10)});
pl_({fon:'komnata',po:{x:1765},kam:[[45.5,820,620,1.18],[46.35,850,610,1.22,'lin'],[46.6,1010,560,1.05,'zamah'],[47.1,1000,560,1.08,'lin']],kamo:{mir:[0,0,W,H]}});
// 5б. гриф крупно: четыре пальца, пять точек, пятую жмёт хвост
const TCH=[[430,330,0],[720,460,.08],[1010,300,.16],[1290,590,.24],[1610,400,.62]];
Q(47.08,'cut',(c,T,a)=>{const dr=T>47.3?sin(T*46)*3.4:0;c.fillStyle='#3a2b3e';c.fillRect(0,0,W,H);const q=c.createRadialGradient(960,300,100,960,460,1100);q.addColorStop(0,'rgba(250,210,140,.5)');q.addColorStop(1,'rgba(20,10,30,.2)');c.fillStyle=q;c.fillRect(0,0,W,H);
 vL(c,960,540,1.02+.05*(T-a),()=>{c.save();c.translate(960,440);c.rotate(-.045);c.translate(-960,-440);bx(c,-200,170,2400,540,'#6B4A28',16,3);bx(c,-200,170,2400,34,'#8A6340',0,4);bx(c,-200,676,2400,34,'#4e341a',0,5);for(let i=0;i<6;i++){const x=110+i*330;bx(c,x,172,24,536,'#D5CDBD',8,i+7)}el(c,1175,440,26,26,'#EFE6D3',0,8);el(c,515,440,26,26,'#EFE6D3',0,9);
  TCH.forEach(([x,y,d],i)=>{const n=T>47.2+d+.12,k=back((T-47.12-i*.03)/.16);if(!n)g(c,x,y,k*(1+.06*sin(T*12+i)),()=>{el(c,0,0,62,62,i==4?'#C9503F':'#F2C84B',11,i+20,14);ln(c,String(i+1),0,5,80,INK,'center')})});
  for(let i=0;i<6;i++){const y=238+i*82,nn=T>47.98?1:0;c.strokeStyle=INK;for(const[lw,col]of[[15-i,INK],[8-i*.6,'#E4DCC4']]){c.lineWidth=lw;c.strokeStyle=col;c.beginPath();c.moveTo(-220,y);for(let x=-200;x<=2200;x+=50)c.lineTo(x,y+(nn?sin(x*.012)*sin(T*80+i)*13:0));c.stroke()}}
  // лапа снизу: ладонь и четыре пальца
  const pa=[760+dr,1120];const kor=[[560,980],[700,960],[840,960],[980,980]];TCH.slice(0,4).forEach(([x,y,d],i)=>{const u=back((T-47.2-d)/.16),K0=kor[i],X_=lerp(K0[0]+40,x,clamp(u,0,1.08)),Y_=lerp(K0[1]-40,y+20,clamp(u,0,1.08))+(i%2?dr:-dr);limb(c,[[K0[0],K0[1]+90],[(K0[0]+X_)/2+(X_-K0[0])*.12,(K0[1]+Y_)/2+60],[X_,Y_]],112,'#36363A',i+30);el(c,X_,Y_-4,62,56,'#36363A',13,i+40,12);el(c,X_,Y_+2,34,30,'#D9786A',0,i+50,10)});
  sh(c,[[430,1300],[450,1060],[540,980],[760,950],[980,980],[1080,1070],[1110,1300]],'#36363A',17,60);
  // хвост с огоньком
  const hv=sm((T-47.62)/.24),hx=lerp(2150,1610,hv)+dr,hy=lerp(1000,430,hv);limb(c,[[2300,1200],[2080,960],[1830,820+30*sin(T*8)],[hx+30,hy+110],[hx,hy]],78,'#36363A',70);g(c,hx,hy-10,2.1,()=>{fig(c,[[0,34],[-34,8],[-26,-34],[-4,-86+8*sin(T*13),1],[10,-44],[30,-52,1],[36,6]],'#F58A2C',7,3);fig(c,[[0,26],[-14,4],[2,-34,1],[16,6]],'#FBD25A',0,4)},.12*sin(T*9));c.restore();
  for(let i=0;i<3;i++){const u=((T-47.3)*1.6+i/3)%1;if(T>47.3)g(c,640+i*180,900-u*130,1.1,()=>sh(c,[[0,-34],[18,4],[0,22],[-18,4]],'#8FC3DA',7,i),0)}});
 if(T>47.98)mi.m_udar(c,1500,200,1.6,T,47.98,48.5);snd('skrip',47.24,-6);snd('skrip',47.5,-7);snd('svist',47.66,-9);});
pl_({cam:0,kam:0,fon:'komnata'});
// 5в. болят: дует, суёт в кружку
Q(48.12,'cut',(c,T,a)=>{KR.razmyt(c,'kv5',t=>sdv(t,-900,()=>S1.kvart(t,48.2,{svet:'den',god:1})),10);const u=sm((T-48.62)/.14),dol=T>48.7;const s=sp(T,[[48.12,'лицо','plach'],[48.3,'лицо','nadutsya'],[48.58,'лицо','zazhmur'],[48.86,'лицо','oblegch']],{nachalo:'stoit',lico:'obzheg'});s.q.gol=.12*(1-u)+(T<48.6?.05*sin(T*22):0);
 const zz=1+.09*eo((T-a)/.9);vL(c,1010,540,zz,()=>{I.litso(c,1180,520+20*u,330,T,s.q,{});
  // кружка
  g(c,560,1010,1.9,()=>{li(c,[[96,-120],[166,-112],[160,-20],[98,-14]],26,3,INK);li(c,[[96,-120],[166,-112],[160,-20],[98,-14]],12,3,'#6E93A8');bx(c,-106,-160,212,300,'#6E93A8',13,4);el(c,0,-160,106,24,'#BFE0EA',10,5,16);ln(c,'лёд',0,-20,72,PAPER,'center')});
  const py=lerp(560+14*sin(T*26),842,u),px=lerp(690,560,u),kr=PALC(T);c.save();if(dol){c.beginPath();c.rect(-200,-200,2400,908);c.clip()}
  limb(c,[[-160,560],[180,lerp(700,380,u)],[px-30,py-lerp(-210,240,u)],[px,py+lerp(80,-90,u)]],150,'#A6A29E',8);const w=u<.5?1:-1;sh(c,[[px-120,py+90*w],[px-136,py-20*w],[px-70,py-70*w],[px+70,py-70*w],[px+136,py-10*w],[px+110,py+90*w],[px,py+130*w]],'#36363A',15,9);
  for(let i=0;i<4;i++){const x=px-102+i*68,y=py-(150+(i==1||i==2?24:0))*w;limb(c,[[x,py-40*w],[x,y]],58,'#36363A',i+10);const k=1+.22*kr*(1-u);el(c,x,y-12*w,34*k,40*k,i%2?'#E2604A':'#EA7A5E',11,i+20,12);if(i==1||i==3){g(c,x,y+34*w,1,()=>{bx(c,-34,-15,68,30,'#E8C98A',7,i);el(c,0,0,8,8,'#B98A56',0,i+3,6)},.2)}
   if(kr>.4&&u<.2)for(const q of[-1,0,1])li(c,[[x+q*26,y-66],[x+q*36,y-92]],7,i*3+q,'#C9503F')}c.restore();
  if(dol){el(c,560,706,190,30,'#BFE0EA',10,7,18)}
  if(T>48.3&&T<48.6)for(let i=0;i<4;i++){const f=((T-48.3)*3+i*.25)%1;c.save();c.globalAlpha=1-f;li(c,[[lerp(1050,840,f),lerp(690,520,f)+i*18-30],[lerp(990,760,f),lerp(660,470,f)+i*26-40]],12,i,PAPER);c.restore()}});
  if(dol)for(let i=0;i<9;i++){const u=(T-48.71-i*.03)/.75;if(u>0&&u<1){c.save();c.globalAlpha=.85*(1-u);el(c,560+(rnd(i)-.5)*300*(.5+u),690-u*(260+rnd(i*3)*260),50+80*u,44+70*u,PAPER,0,i,10);c.restore()}}
 if(dol){mi.m_par(c,540,640,3.4,T,48.72,51,{});mi.m_kapli(c,560,640,2,T,48.7,49.1,{n:6,per:.4})}
 c.save();c.globalAlpha=(T<48.6?.06+.06*PALC(T):0);c.fillStyle='#D03020';c.fillRect(0,0,W,H);c.restore();snd('voda:kapli',48.7,-6);snd('puff',48.74,0);snd('vzdoh:vyd',48.92,-9)});
pl_({cam:0,fon:'komnata'});
// ———————————————————————————————————————— 6. СЛУЧАЙНО
const kaplya=T=>clamp((T-49.8)/.22);
Q(49.28,'hvost',(c,T,a)=>{const on=T>50.06;sdv(c,-260,()=>S1.kuhnya30(c,T,{svet:'vecher',den:1}));
 const S=[[49.3,'лицо','ustal'],[50.12,'заметил',{}],[50.14,'смотрит',1240,800],[50.3,'лицо','interes']];const s=sp(T,S,{x:640,y:1090,h:900,nachalo:{ot:'sidit_rovno',lean:.16,gol:.12},lico:'ustal'});
 const uk=okn(T,49.62,50.1,.12);// лапа из кружки, трясёт
 s.q.rR=[lerp(330,470,uk),lerp(-640,-880,uk)+(uk>.6?sin(T*52)*30:0)];s.q.kR=uk>.3?'otkr':'kul';s.q.lR=1;s.q.rL=[60,-560];s.q.kL='rest';I.nesi(c,T,s,{});
 // гитара рядом, на стуле
 g(c,1610,900,1,()=>gz(c,0,-40,.98,-1.42+.02*sin(T*3),T,{lico:[[0,'vlyub'],[50.2,'obych'],[50.42,'rev']],lx:-1,ly:on?.3:-.1,porv:1}));
 bx(c,-60,842,2060,60,'#B98A56',14,3);bx(c,-60,902,2060,260,'#8a6237',12,4);li(c,[[60,872],[700,868],[1500,874]],6,5,'#9C7143');
 g(c,1010,842,1.25,()=>{li(c,[[58,-96],[104,-92],[100,-30],[58,-26]],20,3,INK);li(c,[[58,-96],[104,-92],[100,-30],[58,-26]],9,3,'#6E93A8');bx(c,-66,-128,132,128,'#6E93A8',10,4);el(c,0,-128,66,15,'#BFE0EA',8,5)});if(uk<.4)mi.m_par(c,1010,690,1.2,T,49,51,{});
 // телефон лежит на столе
 if(on){const q=c.createLinearGradient(0,836,0,300);q.addColorStop(0,'rgba(255,214,140,.75)');q.addColorStop(1,'rgba(255,214,140,0)');c.fillStyle=q;c.beginPath();c.moveTo(1190,834);c.lineTo(1430,834);c.lineTo(1620,300);c.lineTo(1000,300);c.fill()}
 pl(c,[[1170,840],[1200,800],[1420,800],[1450,840]],'#23252c',11,6);pl(c,[[1196,833],[1216,808],[1404,808],[1424,833]],on?'#FBD98A':'#5a6472',5,7);pl(c,[[1296,813],[1296,829],[1330,821]],on?'#C9503F':'#E4DCC4',0,8);
 const k=kaplya(T);if(k>0&&k<1){const x=lerp(1060,1310,k),y=lerp(430,808,k*k)-60*sin(k*PI);g(c,x,y,1.25,()=>{sh(c,[[0,-36],[20,6],[0,26],[-20,6]],'#8FC3DA',8,3);li(c,[[-6,4],[-4,12]],5,4,'#fff')},-.5+k*.5)}
 if(k>=1){mi.m_krugi(c,1310,816,.6,T,50.02,50.7,{col:'#8FC3DA'});mi.m_iskry(c,1310,700,1.3,T,50.08,50.9,{n:6})}
 snd('voda:kapli',49.7,-10);snd('plesk:mal',50.02,-3);snd('pop',50.07,-4);snd('svist',50.1,-10)});
pl_({fon:'komnata',po:{n:1},kam:[[49.2,860,600,1.12],[49.75,900,610,1.16,'lin'],[50.06,1110,690,1.5,'zamah'],[50.6,1130,680,1.6,'lin']],kamo:{mir:[0,0,W,H]}});
// 6б. видео
Q(50.6,'cut',(c,T,a)=>{KR.razmyt(c,'kuh6',t=>sdv(t,-260,()=>S1.kuhnya30(t,50.6,{svet:'vecher',den:1})),12);c.fillStyle='rgba(24,16,30,.4)';c.fillRect(0,0,W,H);const v=.12+.88*sm((T-51.24)/.62),z=1+.10*sm((T-a)/1.3);
 vL(c,960,520,z,()=>{c.beginPath();c.roundRect(300,50,1320,784,54);c.fillStyle='#23252c';c.fill();c.lineWidth=16;c.strokeStyle=INK;c.stroke();c.save();c.beginPath();c.rect(346,98,1230,690);c.clip();const q=c.createRadialGradient(960,430,60,960,470,760);q.addColorStop(0,'#FCE3A6');q.addColorStop(1,'#C98652');c.fillStyle=q;c.fillRect(340,90,1240,700);for(let i=4;i>0;i--)el(c,960,470,150*i+20*sin(T*3+i),128*i+16*sin(T*3+i),['#FFF3CC','#FBDDA0','#F2C684','#E0A868'][i-1],0,i,20);krz(c,960,800,1.36,T,{v,lico:[[0,'lask'],[51.7,'hitro']],lx:.1,ly:.1,ten:0});
  for(const n of[-1,1]){const y=640-300*v+20*sin(T*9+n);sh(c,[[960+n*lerp(150,215,v),y],[960+n*300,y-40],[960+n*520,y+10],[960+n*520,y+100],[960+n*290,y+76]],'#D9D2C4',13,5+n);for(let i=0;i<3;i++)limb(c,[[960+n*270,y-22+i*34],[960+n*lerp(140,205,v),y-14+i*30]],30,'#D9D2C4',i+n*4)}
  for(let i=0;i<6;i++){const u=((T*.9+i/6)%1);g(c,960+(i-2.5)*210,740-u*560,.9*(1-u*.4),()=>el(c,0,0,9,9,'#FFF6D0',0,i,7))}
  bx(c,372,734,1180,16,'rgba(40,20,10,.55)',0,4);c.fillStyle='#C9503F';c.fillRect(372,734,1180*(.04+.2*(T-50.6)),16);el(c,372+1180*(.04+.2*(T-50.6)),742,18,18,'#C9503F',6,3,9);const sr=1+.25*okno(T,51.5,.25);g(c,1490,190,sr,()=>{sh(c,[[0,46],[-52,0],[-46,-44],[-12,-46],[0,-24],[12,-46],[46,-44],[52,0]],'#E2604A',9,3)});ln(c,floor(2+(T-50.6)*3)+' млн',1490,272,44,INK,'center');c.restore()});
 // гитара лезет в кадр, лапа задвигает
 const up=back((T-51.02)/.2)*(1-sm((T-51.46)/.14));if(up>.01)gz(c,250,1300-420*up,1.25,-1.44+.05*sin(T*9),T,{lico:[[0,'rev'],[51.42,'strah']],lx:.7,ly:-.2});
 const lp=okn(T,51.32,51.68,.12);if(lp>.02)PE.ruchka(c,lerp(100,300,lp),lerp(1200,lerp(760,1060,sm((T-51.46)/.14)),lp),{k:2.3,S:[120,1500],kist:'lad',z:1});
 g(c,1360+12*sin(T*2),1130+8*sin(T*3)-40*sm((T-51.2)/.5),.96,()=>MO.zatylok(c,0,0,1,{uh:.12+.2*okn(T,51.3,51.42,.06)}));
 snd('holod:1.4',50.7,-10);snd('plesk:mal',51.0,-12);snd('dzyn',51.5,-9)});
pl_({cam:0,fon:'komnata'});
// 6в. глаза: круг в зрачках
Q(51.95,'cut',(c,T,a)=>{const zr=lerp(.8,1.75,back((T-52.02)/.3));vL(c,960,540,1+.12*sm((T-a)/.9),()=>KR.glaza(c,T,{...K.LICO.interes,vl:-.0,vr:-.0},{lx:.05*sin(T*9),ly:0,zr,mig:1,otr:(c,x,y,rx)=>{const r=205*min(1.1,zr*.66);g(c,x,y,1,()=>{el(c,0,0,r,r,'#C9CDCB',12,3,20);for(let i=0;i<4;i++){const P=[];for(let j=0;j<8;j++){const q=T*11+i*1.571+j*.42,R_=r*(.1+j*.12);P.push([cos(q)*R_,sin(q)*R_])}li(c,P,13,i,i%2?'#C4714E':'#7d858a')}el(c,0,0,r*.24,r*.24,'#C4714E',9,5,12)})}}));
 mi.m_iskry(c,960,280,2.2,T,52.1,53,{n:7});snd('svist:tonko',52,-10)});
pl_({cam:0,fon:'komnata'});
// ———————————————————————————————————————— 7. ЭСКАЛАТОР ВВЕРХ
const camE=T=>{const t=T-52.4;return t<=0?0:t*430+max(0,T-55.35)**2*900};
const PLK=['1-Й|АККОРД','ВАУ!','1-Я|ПЕСНЯ','САМ!','СОСЕД|ХЛОПАЛ'];
const RYB=['#EFE6D3','#F2C84B','#A9C2C9','#D98A6A'];
Q(52.72,'forma',(c,T,a)=>{const cm=camE(T),b=T>55.44,ry=b?sin(T*60)*5:0;c.save();c.translate(ry,ry*.6);const s=sp(T,[[52.7,'лицо','udiv'],[53.3,'лицо','vostorg'],[54.27,'лицо','smeh'],[55.47,'лицо','shok'],[55.7,'лицо','vostorg']],{x:900,y:880,h:600,zhizn:0,nachalo:{ot:'stoit',lean:b?-.3*sm((T-55.44)/.14):-.06+.06*sin(T*8),gol:b?.1:.07*sin(T*8+1),nL:[-50,0,0],nR:[b?110:40,0,0],hy:-569+16*abs(sin(T*8)),uho:b?-.3:0}});
 E.eskal(c,T,{cam:cm,st:0,st2:0,sv:1,pl:m=>({i:((m%4)+4)%4,b:RYB[((m%4)+4)%4]}),pn:m=>({s:PLK[((m%5)+5)%5],b:RYB[(((m+2)%4)+4)%4]}),g:c=>{ const NG=[[53.98,(c,k)=>V3.kubok(c,0,60,k*1.5,T,{}),1330,330],[54.3,(c,k)=>g(c,0,0,k*1.3,()=>{sh(c,[[0,-60],[16,-20],[58,-18],[26,10],[38,52],[0,28],[-38,52],[-26,10],[-58,-18],[-16,-20]],'#F2C84B',9,3)}),560,250],[54.76,(c,k)=>g(c,0,0,k*1.25,()=>{for(const q of[-1,1])pl(c,[[q*8,-10],[q*40,-90],[q*70,-80],[q*30,10]],'#C9503F',8,q);el(c,0,30,48,48,'#F2C84B',10,5,14);ln(c,'1',0,34,60,INK,'center')}),1500,520],[55.1,(c,k)=>V3.kubok(c,0,60,k*1.9,T,{}),700,180]];
 NG.forEach(([t,f,x,y],i)=>{const u=(T-t)/.24;if(u<=0)return;const v=b?sm((T-55.44)/.3):0;g(c,lerp(x+560,x,back(u))-v*2100,lerp(y-420,y,back(u))+v*520+10*sin(T*5+i),1,()=>f(c,1),.12*sin(T*4+i));mi.m_iskry(c,x,y,1.2,T,t+.1,t+.8,{n:4});snd(i%2?'dzyn':'uroven',t,-9)});
  sGitaroi(c,T,s,{tmp:b?22:14,rot:-.3+.05*sin(T*8),git:{lico:'rad',tk:abs(sin(T*9)),lx:.4}})}});
 if(b){c.save();c.translate(960,540);c.rotate(-.43);for(let i=0;i<16;i++){const y=(rnd(i)-.5)*1500,x=(1-((T*2.6+rnd(i*3))%1))*3000-1500;c.globalAlpha=.75;c.lineWidth=7+rnd(i)*8;c.strokeStyle='#FFF6DC';c.lineCap='round';c.beginPath();c.moveTo(x,y);c.lineTo(x+260+rnd(i)*240,y);c.stroke()}c.restore()}c.restore();snd('whoosh',55.45,-4)});
pl_({po:{a:[500,560,250],b:[900+(620*Math.ceil((camE(53)-330)/620)+330-camE(53))/170*170,880-890-0+340,120]},fon:'metro',kam:[[52.5,960,560,1.34],[53.2,960,570,1.24,'lin'],[55.4,960,540,1.06,'myagko'],[55.6,980,540,1.0,'zamah'],[56.4,980,540,1.0,'lin']],kamo:{mir:[0,0,W,H]}});
// 7б. вчера: снимок «день 0»
MO.PERM.snimok={...MO.PERM.polaroid,d:.72,zv:[['foto',-.2,0],['bumaga:list',.26,-3]]};
Q(56.3,'snimok',(c,T,a)=>{const dx=5*sin(T*7)+3*sin(T*17),dy=4*sin(T*8+1),i=T<57.24?0:T<57.94?1:2,t0=[56.3,57.24,57.94][i],b=back((T-t0)/.17);c.save();c.translate(dx,dy);sdv(c,-560,()=>S1.kvart(c,T,{svet:'utro',god:0}));
 const x=960,y=1030+(1-b)*40;
 if(i==0){const f=okn(T,56.8,57.12,.08);const s=sp(T,[[56.3,'лицо','gord'],[56.76,'лицо','nadutsya'],[57.13,'лицо','ne_ponyal']],{x:x-120,y,h:880,zhizn:0,nachalo:{ot:'stoit',lean:-.12*f}});s.q.rL=[270,-1010];s.q.rR=[390,-1050];s.q.kL=s.q.kR='kul';I.nesi(c,T,s,{posle:(c,T,A)=>{const m=A.at(640,-592);gz(c,m[0]+10,m[1]-20*f,1.05*(1+.06*f*sin(T*60)),PI-.3+.05*f*sin(T*24),T,{lico:[[0,'strah'],[56.8,'bol'],[57.13,'zakat']],lx:-.6});K.ruka(c,A.SR,[390,-1050],1,'kul',null,{ho:'#A6A29E',hd:'#918D89'},T,0);K.ruka(c,A.SL,[270,-1010],1,'kul',null,{ho:'#A6A29E',hd:'#918D89'},T,0)}});if(f>.3)for(let q=0;q<4;q++)li(c,[[1400+q*14,190+q*56],[1500+q*16+24*sin(T*30),150+q*62]],11,q,PAPER);snd('puff',56.82,-2);}
 if(i==1){const u=sin(T*12);const s=sp(T,[[57.24,'лицо','sosred'],[57.55,'лицо','gord']],{x:x-60,y,h:880,zhizn:0,nachalo:{ot:'stoit',lean:.05*u,gol:-.12}});s.q.rR=[430+90*u,-900-60*u];s.q.kR='kul';s.q.rL=[210,-760];s.q.kL='kul';I.nesi(c,T,s,{posle:(c,T,A)=>{const m=A.at(250,-300);gz(c,m[0],m[1],1.02,-.12,T,{lico:[[0,'bol'],[57.5,'zakat']],vib:1,lx:-.3});const w=[470+90*u,-900-60*u];g(c,w[0]-60,w[1]+90,1,()=>{li(c,[[-250,170],[190,-150]],18,3,'#8A5F36');li(c,[[-256,186],[186,-128]],6,4,PAPER)},.05*u);K.ruka(c,A.SR,[w[0],w[1]],1,'kul',null,{ho:'#A6A29E',hd:'#918D89'},T,0);K.ruka(c,A.SL,[140,-700],1,'kul',null,{ho:'#A6A29E',hd:'#918D89'},T,0)}});snd('skrip',57.32,-6);snd('skrip',57.6,-6)}
 if(i==2){const f=T<58.02?1:0,w=sin(T*15)*.09*(1-sm((T-58.3)/.3));const s=sp(T,[[58.02,'пожал плечами']],{x,y,h:880,zhizn:0,nachalo:{ot:'stoit',lean:w}});I.nesi(c,T,s,{posle:(c,T,A)=>{gz(c,(s.q.hx||0)+20+w*300,-1010-(1-b)*200,1.36,-1.57+w,T,{lico:[[0,'strah'],[58.2,'zakat']],lx:.2});for(const q of[-1,1])if(T>57.9)0}});if(T>57.95)mi.m_zvezdy(c,x+10,y-900,1.8,T,58.0,60,{n:5});snd('uda',58.0,-1);}
 c.restore();
 // выцвело, белая рамка, подпись
 c.save();c.globalCompositeOperation='multiply';c.fillStyle='#F2D3A0';c.fillRect(0,0,W,H);c.restore();c.save();c.globalAlpha=.16;c.fillStyle='#FFF4DC';c.fillRect(0,0,W,H);c.restore();const vg=c.createRadialGradient(960,500,420,960,500,1150);vg.addColorStop(0,'rgba(60,30,10,0)');vg.addColorStop(1,'rgba(60,30,10,.5)');c.fillStyle=vg;c.fillRect(0,0,W,H);c.fillStyle='#F7F3E8';c.fillRect(0,0,W,40);c.fillRect(0,0,44,H);c.fillRect(W-44,0,44,H);c.fillRect(0,H-104,W,104);c.lineWidth=8;c.strokeStyle='rgba(20,20,20,.75)';c.strokeRect(44,40,W-88,H-144);
 g(c,960,H-52,1,()=>ln(c,'день 0',0,4,92,'#3a3a44','center'),-.02);snd('foto',57.22,-9);snd('foto',57.92,-9)});
pl_({cam:0,po:{s:''},fon:'komnata'});
// ———————————————————————————————————————— 8. ПОТОМ
const SH=[59.36,59.86,60.34,60.78,61.18,61.5];// шаги на ступень
const camS=T=>{let v=0;SH.forEach(t=>v+=170*sm((T-t)/.26));return 4000+v};
const hsT=T=>lerp(78,128,sm((T-58.98)/.3));
Q(58.8,'rvan',(c,T,a)=>{const st=max(0,58.96-T)*300,ry=T>58.96&&T<59.3?sin(T*85)*15*(1-(T-58.96)/.34):0,z=lerp(1,.6,io((T-60.55)/.85)),mig=T>58.96&&T<59.5,sv=T<58.96?1:T<59.5?.7:.28;c.save();c.translate(960,540+ry);c.scale(z,z);c.translate(-960,-540);
 let ph=0;SH.forEach(t=>{ph+=clamp((T-t)/.26)});const sg=okno(T,SH.find(t=>T<t+.26&&T>=t)||99,.26);
 const S=[[58.98,'вздрогнул'],[59.4,'лицо','sosred'],[60.4,'лицо','ustal'],[61.2,'лицо','grust']];const s=sp(T,S,{x:900,y:880-46*sg,h:560,zhizn:0,nachalo:{ot:'stoit',lean:T<59.2?0:.3+.12*sg,gol:T<59.2?0:.1,nL:[-60*(1-sg),0,0],nR:[40+90*sg,-110*sg,-.2*sg]}});if(T>59.25){s.q.rL=[-96,-560-40*sg];s.q.kL='kul';s.q.lL=1;s.q.rR=[250+60*sg,-560];s.q.lR=1}
 E.eskal(c,T,{cam:camS(T),hs:hsT(T),st:-st,sv,mig,z,pl:m=>({i:0,b:'#CFCABB',c:'#5a5650'}),pn:m=>({s:'ЕЩЁ|РАЗ',b:'#CFCABB',c:'#5a5650'}),g:c=>{
   // гитара едет сзади, грифом в лапе, бьётся о ступени
   const pa=clamp((T-59.0)/.24),p2=pa*pa;if(T>59)gz(c,lerp(960,690,pa),lerp(800,960,p2)-(pa<1?70*sin(pa*PI):30*sg),.72,lerp(-.3,-1.02,pa)+.16*sg,T,{lico:pa<1?'strah':sg>.05?'bol':'grust',lx:.6,porv:1});
   if(T<=59){sGitaroi(c,T,s,{git:{lico:[[0,'rad'],[58.95,'strah']],lx:.4}});return}
   {const g=c.createRadialGradient(860,600,40,860,600,480);g.addColorStop(0,'rgba(255,206,120,.85)');g.addColorStop(.55,'rgba(255,190,100,.38)');g.addColorStop(1,'rgba(255,180,90,0)');c.fillStyle=g;c.fillRect(370,110,980,980)}I.nesi(c,T,s,{})}});
 if(T<59.25)0;mi.m_kapli(c,1060,330,1.2,T,59.6,60.6,{n:2,per:.5});c.restore();
 snd('uda',58.97,0);snd('lampochka:perg',59.05,-4);SH.forEach((t,i)=>{snd('uda:mal',t+.22,-5-i*.6);});snd('vzdoh',61.3,-6)});
pl_({cam:0,fon:'metro'});
// 8б. и тут появляется что-нибудь ещё
const krX=T=>-1180+(T-62.9)*1130+0;// вдоль второй ленты, от камеры
Q(61.66,'cut',(c,T,a)=>{const on=sm((T-63.02)/.16),cm=5020;
 const PR=T>64.18,pu=clamp((T-64.22)/.32);const S=[[61.7,'лицо','ustal'],[63.06,'разворот'],[63.1,'смотрит',250,520],[63.6,'разворот'],[63.1,'лицо','shok'],[63.4,'лицо','vlyub'],[63.62,'смотрит',560,300],[63.9,'смотрит',900,200],[63.95,'лицо','vostorg']];
 E.eskal(c,T,{z:.72,cam:cm,hs:128,st:0,st2:(T-62.9)*900,sv:lerp(.3,.62,on),sv2:on,mig:0,pl:m=>({i:0,b:'#CFCABB',c:'#5a5650'}),pn:m=>({s:'ЕЩЁ|РАЗ',b:'#CFCABB',c:'#5a5650'}),
  g2:(c,xy)=>{if(T<62.95)return;const A=[[0,c=>krz(c,0,0,1.0,T,{lico:[[0,'lask'],[63.55,'hitro']],lx:-.5,ly:.4,ten:0})],[-430,c=>V3.sintez(c,0,0,.8,T,{})],[-800,c=>V3.foto_ap(c,0,0,1.1,T,{})],[-1130,c=>V1.sachok(c,0,0,.7,T,{v:0})],[-1430,c=>V3.skeit(c,0,0,1,T,{})],[-1760,c=>V3.mikroskop(c,0,0,1,T,{})]];const p0=cm-900+(T-62.95)*lerp(1500,620,sm((T-62.95)/.7))-(T>63.5?0:0);A.forEach(([d,f],i)=>{const[x,y]=xy(p0+d);if(x>-400&&x<2300)g(c,x,y-abs(sin(T*9+i))*14,1,()=>f(c))})},
  g:c=>{gz(c,lerp(690,680,pu),965,.72,-1.35+(PR?.12*sin(T*20)*max(0,1-(T-64.2)/.5):0),T,{lico:[[0,'grust'],[63.3,'obych'],[63.55,'rev'],[64.2,'strah'],[64.6,'grust']],lx:PR?.8:T>63.3?.4:.7,ly:T>63.3?-.8:0,porv:1});
   if(!PR){const s=sp(T,S,{x:870,y:880,h:560,sid:1,nachalo:T>63.62?{ot:'stoit',lean:-.05}:{ot:'sidit_rovno',lean:T>63.1?-.12:.24-.14*okn(T,61.9,62.15,.2)+.06*sm((T-62.3)/.3),gol:T>63.1?-.1:.2-.2*okn(T,61.9,62.15,.2)+.08*sm((T-62.3)/.3)}});if(T<63.05){s.q.rL=[120,-520];s.q.rR=[250,-430]}if(T>63.7){const w=sm((T-63.7)/.3);s.q.rR=[lerp(200,330,w),lerp(-500,-1250,w)];s.q.kR='otkr';s.q.rL=[lerp(-100,180,w),lerp(-450,-1240,w)];s.q.kL='otkr';s.q.lL=1;s.q.lR=1}if(T<63.04)s.q.F={...s.q.F,lx:.2,ly:.5};s.q.uho=T>63.05&&T<63.3?-.4:s.q.uho;I.nesi(c,T,s,{})}
   else{const x=lerp(870,1130,pu)+max(0,T-64.54)*560,y=880-(1-(2*pu-1)**2)*330-pu*(330+128*1.5)-max(0,T-64.54)*560*.753;const s=sp(T,[],{x,y,h:560,zhizn:0,lico:'vostorg',nachalo:pu<1?'pryzhok':'ruki_vverh'});I.nesi(c,T,s,{});if(pu>=1)mi.m_pyl(c,1130,560,1,T,64.54,65,{})}}});
 if(on>0){mi.m_noty(c,300,360,1.4,T,63.3,66);mi.m_iskry(c,1000,300,2.4,T,63.1,64.8,{n:8})}
 snd('vzdoh:vyd',61.95,-8);snd('lampochka',63.03,-2);snd('dzyn',63.1,-4);snd('whoosh',64.22,-6);snd('uda:mal',64.55,-5)});
pl_({fon:'metro',kam:[[61.6,900,720,1.1],[62.3,860,700,1.3,'myagko'],[63.0,860,690,1.36,'lin'],[63.35,960,560,1.0,'zamah'],[64.05,960,470,1.0,'lin'],[64.36,1040,250,1.0,'myagko'],[65.2,1200,120,1.04,'lin']],kamo:{mir:[-300,-420,2300,1190]}});
// ———————————————————————————————————————— 9. ТЯНЕТ СИЛЬНЕЕ
const tabl=(c,x,y,s,T,t,col)=>{const k=back((T-t)/.2);if(k>0)g(c,x,y,k,()=>{c.font='58px '+Z.fam('Sh');const w=c.measureText(s).width/2+34;bx(c,-w,-46,2*w,92,col,10,3);ln(c,s,0,4,58,INK,'center');li(c,[[0,46],[0,78]],8,4)},.02*sin(T*3))};
Q(64.84,'stolb',(c,T,a)=>{const n=sm((T-66.8)/.25),si=sm((T-67.2)/.5)*(1+.5*sm((T-67.9)/.2)),ot=T>68.12,kr=0;const Wx=1690;c.save();c.translate(960,540);c.rotate(-.035*si+.004*sin(T*50)*si);{const zz=1+.05*si+.09*sm((T-64.9)/1.6)*(1-sm((T-66.78)/.2));c.translate(-230*(zz-1),0);c.scale(zz,zz)}c.translate(-960,-540);
 sdv(c,-1130,()=>S1.kvart(c,T,{svet:'vecher',god:1}));c.save();c.beginPath();c.rect(1660,-200,600,1500);c.clip();c.translate(3324,0);c.scale(-1,1);sdv(c,-1130,()=>S1.kvart(c,T,{svet:'vecher',god:1}));c.restore();
 if(n>0){const q=c.createRadialGradient(Wx,640,60,Wx,640,1300);q.addColorStop(0,`rgba(255,226,140,${.85*n})`);q.addColorStop(1,'rgba(255,190,90,0)');c.fillStyle=q;c.fillRect(-100,-100,W+200,H+200);for(let i=0;i<3;i++){const z=((T-66.86)*.9+i/3)%1;if(T>66.86+i*.2){c.save();c.globalAlpha=.8*(1-z);el(c,Wx,640,220+z*620,200+z*520,'rgba(0,0,0,0)',0,i,20);c.lineWidth=16*(1-z)+4;c.strokeStyle='#FFF3C4';c.stroke();c.restore()}}krz(c,Wx+(1-back((T-66.84)/.26))*560,1010,1.24,T,{lico:[[0,'lask'],[67.25,'rad'],[67.7,'hitro']],lx:-.9,ten:1,kach:1.6,tk:okn(T,67.25,67.6)*.6})}
 // друг с чаем: шевельнулись только усы
 const mx=T=>lerp(1980,-80,clamp((T-65.35)/1.35)),my=T=>330+90*sin((T-65.3)*5.2);const s2=sp(T,[[64.9,'держит','kruzhka'],[66.9,'смотрит',1500,600],[67.5,'смотрит',560,500],[67.55,'лицо','ne_ponyal'],[68.3,'смотрит',1700,500],[68.3,'лицо','udiv']],{x:430,y:1010,h:760,kto:'kollega',nachalo:{ot:'sidit_rovno',lean:.02*si}});I.nesi(c,T,s2,{});
 if(n>0&&!ot)for(let i=0;i<4;i++){const u=((T*3+i/4)%1);li(c,[[620+u*70,500+i*34],[668+u*70,496+i*34]],7,i,PAPER)}
 // Сёма: сначала сидит с гитарой, потом его уносит
 const u=sm((T-67.2)/.26);const gx=940,gy=800;
 if(!ot){if(u<.02){const s=sp(T,[[64.9,'лицо','ustal'],[65.42,'лицо','interes'],...[0,1,2,3,4,5,6].map(i=>[65.45+i*.19,'смотрит',mx(65.5+i*.19),my(65.5+i*.19)]),[66.86,'заметил'],[66.9,'смотрит',Wx,560],[66.95,'лицо','vlyub']],{x:960,y:1010,h:800,nachalo:'sidit_rovno',sid:3});sGitaroi(c,T,s,{w:.3,tmp:5,rot:-.24+.06*sm((T-67)/.2),git:{lico:[[0,'grust'],[65.4,'obych'],[66.95,'rev']],lx:T>66.9?1:0,porv:1}})}
  else{const v=sin(T*34)*10,X_=lerp(960,1310,u)+50*sm((T-67.85)/.27)+v*.4,Y_=lerp(690,655,u)+v;
   gz(c,455+9*sin(T*30)+40*sm((T-67.85)/.27),892,1.0,-.43+.02*sin(T*40),T,{lico:[[0,'strah'],[67.75,'bol']],lx:1,porv:1});
   A2.kot(c,X_+0,Y_+ (569/1430*800),800,T,{ot:'stoit',hy:-569,tilt:-1.5+.05*sin(T*30),nc:1,hl:1,gol:.3,gx:10,nL:[-50+30*sin(T*27),-30,-.1],nR:[70-30*sin(T*27),-10,.1],rL:[-40,-1290],rR:[70,-1300],lL:1,lR:-1,kL:'kul',kR:'kul',lico:T<67.8?'krichit':'uzhas',uho:-.35},{})}
  }else{const p=(T-68.12);const X_=1360+p*p*5200+p*900,Y_=655-p*420;if(X_<2400)A2.kot(c,X_,Y_+318,800,T,{ot:'stoit',tilt:-1.5-p*9,nc:1,hl:1,gol:.2,nL:[-80,-60,0],nR:[90,-20,0],rL:[-300,-1100],rR:[340,-1050],kL:'otkr',kR:'otkr',lico:'krichit',uho:-.3},{});const f=clamp(p/.22);gz(c,lerp(495,700,f),lerp(890,905,f)-150*sin(f*PI),.98,lerp(-.43,.1,f*f),T,{lico:[[0,'strah'],[68.4,'grust']],lx:1,porv:1});if(f>=1)mi.m_pyl(c,740,1010,1.2,T,68.34,69,{});}
 if(T>65.3&&T<66.8)V2.muha(c,mx(T),my(T),1.9,T,{});if(T<67.3){c.save();c.globalAlpha=.8;mi.m_par(c,610,690,.8,T,64,69,{});c.restore()}
 if(si>0.05)for(let i=0;i<12;i++){const z=((T*2.4+rnd(i))%1),y=160+rnd(i*5)*760;c.save();c.globalAlpha=.7*si/1.5;c.lineWidth=8;c.lineCap='round';c.strokeStyle='#FFF2C8';c.beginPath();c.moveTo(z*W,y);c.lineTo(z*W+120+rnd(i)*160,lerp(y,620,.12));c.stroke();c.restore()}
 if(si>.1){for(let i=0;i<4;i++){const z=((T*1.3+i*.27)%1);g(c,lerp(200,1500,z*z),lerp(880-i*160,640,z),.8*(1-z*.6),()=>bx(c,-40,-52,80,104,PAPER,7,i),z*9)}}
 c.restore();tabl(c,470,225,'кот без СДВГ',T,65.5,'#A9C2C9');if(T<67.3)tabl(c,1080,205,'кот с СДВГ',T,65.72,'#F2C84B');snd('pop',65.5,-5);snd('pop',65.72,-4);snd('dzyn',66.86,-4);snd('vibro',65.6,-19);snd('svist:niz',67.2,-6);snd('svist:niz',67.72,-13);snd('skrip',67.35,-6);snd('pop',68.12,-9);});
pl_({cam:0,fon:'komnata'});
// ———————————————————————————————————————— 10. ПОЛКА НАЧАЛ
const YA=E.YA,YH=E.YH;
Q(68.8,'hlyst',(c,T,a)=>{const u=sm((T-68.4)/2.45),z=lerp(1,.335,io((T-70.72)/.62)),x=lerp(700,3010,u),y=lerp(YH*3-330,YH*4,io((T-70.72)/.62));c.fillStyle='#836079';c.fillRect(0,0,W,H);c.save();c.translate(960,540);c.scale(z,z);c.translate(-x,-y);const xa=x-960/z,xb=x+960/z;
 if(z<.62){c.drawImage(E.stena(),0,0,E.VE.length*YA,YH*8)}else{E.stenaFon(c,xa-20,y-560/z,xb+20,y+560/z);for(let r=0;r<8;r++){const yy=(r+1)*YH-60;if(yy>y-560/z&&yy<y+980/z)E.ryad(c,T,yy,xa,xb,r)}}
 const glav=()=>{if(z<.62)return;const lx=x-430;for(const i of[3,4,5,6]){const e=E.VE[(i+5)%14],tx=i*YA+YA/2,f=clamp((tx-lx-330)/110)*clamp((z-.66)/.24);if(f<.02||tx<xa-200||tx>xb+200)continue;g(c,tx,YH*2-60+24,1,()=>{c.scale(1,f);for(const q of[-1,1])li(c,[[q*120,-8],[q*120,24]],5,q+3);const L_=e[1].split('|'),h=L_.length>1?136:92;bx(c,-176,16,352,h,i%2?'#F2C84B':'#F7F0DC',9,i+2);L_.forEach((t,j)=>ln(c,t,0,64+j*56,L_.length>1?52:64,INK,'center'))},sin(T*2.2+i)*.03)}};
 // библиотечная лестница на колёсах, Сёма едет на ней
 const lx=x-430*lerp(1,.0,io((T-70.72)/.62)),ly=YH*3+190,vz=sin(T*9)*.012;g(c,lx,ly,1,()=>{for(const q of[-1,1]){limb(c,[[q*130,2060],[q*112,-1500]],30,'#C08F45',q+2)}for(let i=-13;i<9;i++)limb(c,[[-124,-120-i*160],[124,-120-i*160]],24,'#C08F45',i+8);
  const S=[[69.2,'смотрит',lx+700,YH*3-300],[69.89,'лицо','ne_ponyal'],[70.55,'лицо','shok'],[70.8,'лицо','uzhas']];const s=sp(T,S.map(e=>e[1]=='смотрит'?[e[0],'лицо','interes']:e),{x:10,y:-120,h:800,zhizn:0,nachalo:{ot:'stoit',lean:.1,gol:T>70.6?-.16:.1*sin(T*3)}});s.q.rL=[-190,-1010];s.q.kL='kul';s.q.F={...s.q.F,lx:T>70.6?lerp(-1,1,(sin(T*9)+1)/2):.9,ly:T>70.6?-.7:.1*sin(T*4)};s.q.rR=T>69.0&&T<70.6?[420,-900+60*sin(T*8)]:[260,-1080];s.q.kR=T<70.6?'ukaz':'otkr';I.nesi(c,T,s,{})},vz);
 glav();
 c.restore();
 snd('skrip',69.0,-14);snd('skrip',70.74,-8);snd('whoosh',70.76,-6)});
pl_({cam:0,po:{r:'R'},fon:'komnata'});
// ———————————————————————————————————————— 11. БРОСАТЬ НОРМАЛЬНО
MO.PERM.ten7={...MO.PERM.tenn,d:.68,zv:[['whoosh',-.2,-8]]};
Q(71.74,'ten7',(c,T,a)=>{const z=1.0+.06*sm((T-a)/2);const od=sm((T-72.62)/.3),gx=lerp(1130,1450,od),prosn=T>72.3,kb=(T-72.86)/.26;vL(c,1000,560,z,()=>{E.stenaFon(c,-200,-200,W+300,H+300);E.polka(c,-200,W+300,914,3);E.polka(c,-200,W+300,164,4);E.yacheyka(c,1,1740-0,150,T);E.yacheyka(c,6,420,150,T);E.yacheyka(c,12,1080,150,T);
  const q=c.createRadialGradient(1200,620,80,1200,620,900);q.addColorStop(0,'rgba(255,226,160,.55)');q.addColorStop(1,'rgba(40,20,50,.25)');c.fillStyle=q;c.fillRect(-200,-200,W+500,H+500);
  g(c,1810,900,1,()=>{V2.kraski(c,0,0,.95,T,{})});
  if(kb>0){const h=kb<1?-(1-kb*kb)*560:-okno(T,73.12,.2)*24;g(c,1090+(kb<1?0:0),900+h,1.02,()=>krz(c,0,0,1,T,{lico:[[0,'strah'],[73.12,'rad'],[73.35,'lask']],lx:.6,vr:.3,kach:.6,ten:kb>=1?1:0}));if(kb>=1)mi.m_pyl(c,1090,905,1.3,T,73.12,73.7,{})}
  // гитара
  const dy=okno(T,72.34,.22)*-24;gz(c,gx+(od>0&&od<1?0:0),700+dy+(prosn?0:4*sin(T*2.2)),1.12,-1.57+.1*(prosn?0:1)*1+.07*okno(T,72.62,.34)+(kb>=1?-.05*sm((T-73.12)/.15):0),T,{lico:[[0,'son'],[72.3,'obych'],[72.46,'vlyub'],[72.62,'rad'],[73.0,'gord'],[73.3,'vlyub']],lx:T>72.6?-.9:-.75,ly:T<72.6?-.35:.05,porv:0});
  if(!prosn)for(let i=0;i<3;i++){const u=((T*.6+i/3)%1);c.save();c.globalAlpha=1-u;ln(c,'z',gx+130+u*90,470-u*170,60+u*46,PAPER,'center');c.restore()}
  g(c,gx,930,1,()=>{bx(c,-120,4,240,72,'#F3EBD6',9,3);ln(c,'2 НЕДЕЛИ',0,44,42,INK,'center')},.02*sin(T*2));
  if(T>73.12)mi.m_serdce(c,1290,430,1.4,T,73.14,75,{});if(T>72.4&&T<73)mi.m_iskry(c,gx,520,1.4,T,72.42,73,{n:5});
  // Сёма у полки, гладит
  const gl=okn(T,71.7,72.62,.16);const s=sp(T,[[71.6,'лицо','vinovat'],[72.42,'лицо','udiv'],[72.7,'лицо','oblegch'],[72.98,'лицо','radost']],{x:560,y:1420,h:1180,sid:2,nachalo:{ot:'stoit',lean:.12-.08*od,gol:.12*(1-od)}});s.q.rR=[lerp(s.q.rR[0],520,gl),lerp(s.q.rR[1],-800,gl)+22*sin(T*9)*gl];if(gl>.25){s.q.kR='otkr';s.q.lR=-1}s.q.F={...s.q.F,lx:.85,ly:.05};I.nesi(c,T,s,{})});
 snd('puff',71.9,-13);snd('skrip',72.66,-10);snd('uda:mal',73.12,-3);snd('dzyn',73.2,-8)});
pl_({cam:0,fon:'komnata'});
Q(74.4,'cut',(c,T)=>{c.fillStyle=PAPER;c.fillRect(0,0,W,H)});
module.exports={X,END:M.END};
