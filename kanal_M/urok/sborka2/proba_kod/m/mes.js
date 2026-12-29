// Места пробы: улица, тоннель с эскалатором, стена полок, сцена, картинка-пазл
const D='/home/user/library_M/dvizhok/';const L=require(D+'lib'),R=require(D+'ris'),K=require(D+'kukla'),A2=require(D+'aktery'),I=require(D+'igra2'),PE=require(D+'perehody'),P=require(D+'pom'),V1=require(D+'veshi1'),V2=require(D+'veshi2'),V3=require(D+'veshi3'),MO=require(D+'montazh'),N=require('./nov');
const {clamp,lerp,rnd,W,H,createCanvas}=L,{sh,li,pl,el,bx,limb}=R,{fig,lin}=K,{ln}=P,{g,sm,eo,back,gz,krz}=N;const INK='#141414',{sin,cos,PI,max,min,abs,floor,ceil}=Math;
const oblako=(c,x,y,k)=>g(c,x,y,k,()=>sh(c,[[-120,30],[-140,-10],[-80,-40],[-30,-78],[40,-60],[90,-46],[140,-6],[120,30]],'#F4F1E4',8,3));
const okoshko=(c,x,y,w,h,s,on)=>{bx(c,x,y,w,h,on?'#F6D98A':'#8FB6C4',7,s);li(c,[[x+w/2,y],[x+w/2,y+h]],6,s+1);li(c,[[x,y+h*.45],[x+w,y+h*.45]],6,s+2);bx(c,x-10,y+h,w+20,16,'#EFE6D3',6,s+3)};
// УЛИЦА, ширина 3000, пол 1010. o.per — рисовать ли голубей у музыканта
const ulica=(c,T,o={})=>{c.fillStyle='#A9D6E2';c.fillRect(-400,-300,3900,1500);oblako(c,(300+T*9)%3400-100,150,1.2);oblako(c,(1700+T*6)%3400,90,.9);
 for(let i=0;i<16;i++){const x=-300+i*230,h=330+rnd(i)*230;c.fillStyle=i%2?'#93B4BC':'#86A9B3';c.fillRect(x,900-h,190,h);c.fillStyle='#B7D0D2';for(let a=0;a<3;a++)for(let b=0;b<4;b++)if(rnd(i*31+a*7+b)>.35)c.fillRect(x+24+a*52,900-h+34+b*70,28,36)}
 // дом с кофейней
 bx(c,-260,120,900,790,'#D8A06A',11,1);for(let i=0;i<4;i++)okoshko(c,-190+i*210,190,120,180,10+i,i==2);bx(c,-260,430,900,34,'#F0DDB8',9,5);bx(c,-190,560,330,350,'#5B3A2C',10,6);bx(c,-160,590,270,230,'#F3D68F',8,7);bx(c,240,540,220,370,'#3F6E62',10,8);bx(c,268,570,164,180,'#A9D6E2',7,9);el(c,420,800,12,12,'#F2C84B',5,9);
 for(let i=0;i<8;i++)pl(c,[[-220+i*50,486],[-170+i*50,486],[-178+i*52,566],[-232+i*52,566]],i%2?'#F4ECD8':'#C9503F',7,i+20);g(c,-20,700,.7,()=>V3.kofe_stak(c,0,60,1.4,T,{}));ln(c,'КОФЕ',350,506,64,'#5B3A2C','center');
 // арка и дерево
 bx(c,640,40,520,870,'#B9C3A0',11,2);for(let i=0;i<6;i++)okoshko(c,700+(i%3)*150,110+floor(i/3)*250,100,170,30+i,i==4);sh(c,[[770,910],[770,700],[830,610],[900,590],[970,610],[1030,700],[1030,910]],'#7F8A6A',10,4);bx(c,820,700,160,210,'#4C5A44',0,5);
 // кирпичная стена — за музыкантом
 bx(c,1160,170,1160,740,'#A9574A',11,3);c.save();c.beginPath();c.rect(1166,176,1148,728);c.clip();for(let r=0;r<14;r++)for(let i=0;i<9;i++)if(rnd(r*13+i)>.45){const x=1160+i*138+(r%2)*69,y=180+r*54;li(c,[[x,y],[x+120,y+1]],5,r*9+i,'#8C4338')}c.restore();
 for(const[x,y,t,q,r]of[[1290,330,'ДЖАЗ','#EFE6D3',-.05],[1450,360,'КОТ|ПРОПАЛ','#F2C84B',.04],[2110,320,'ТАНЦЫ','#A9C2C9',-.03]])g(c,x,y,1,()=>{bx(c,-62,-80,124,160,q,7,x);t.split('|').forEach((s,i)=>ln(c,s,0,-14+i*34,30,INK,'center'))},r);
 bx(c,2320,60,700,850,'#7F9DB0',11,4);for(let i=0;i<6;i++)okoshko(c,2390+(i%3)*200,130+floor(i/3)*250,110,170,50+i,i==1);bx(c,2400,640,500,270,'#F3D68F',9,60);
 // тротуар
 c.fillStyle='#B7AFA0';c.fillRect(-400,905,3900,260);li(c,[[-400,906],[3400,906]],10,61);for(let i=0;i<19;i++)li(c,[[-380+i*200,908],[-460+i*210,1100]],5,62+i,'#9D9587');li(c,[[-400,1000],[3400,1000]],5,90,'#9D9587');c.fillStyle='#6d6a66';c.fillRect(-400,1062,3900,300);bx(c,-400,1046,3900,22,'#D5CDBD',8,91);
 for(const[x,k]of[[720,1],[2480,1.15]])g(c,x,930,k,()=>{limb(c,[[0,0],[4,-190],[-6,-330]],34,'#7A5236',1);const w=sin(T*1.3+x)*8;sh(c,[[-160+w,-330],[-190+w,-450],[-90+w,-590],[30+w,-620],[150+w,-540],[180+w,-420],[120+w,-320],[0,-290]],'#E09A3C',11,2);sh(c,[[-90+w,-400],[-60+w,-520],[40+w,-540],[90+w,-450],[20+w,-370]],'#EDB65A',0,3)});
 V3.fonar_ul(c,1130,920,.86,T,{});V3.urna(c,560,940,.62,T,{})};
// ТОННЕЛЬ: o.cam — где камера вдоль ленты (px), o.st — ход ленты 1, o.st2 — ход ленты 2, o.hs — высота ступени (78…130), o.sv 0…1 свет, o.sv2 свет второй ленты,
// o.pl(i) — что на плакате, o.g(c,X,Y) — герой на ступени; o.g2 — кто на второй ленте; o.z — отдаление
const ikon=(c,i,col)=>{if(i==0){limb(c,[[-30,50],[-30,-50]],10,col,1);limb(c,[[44,30],[44,-70]],10,col,2);limb(c,[[-30,-50],[44,-70]],14,col,3);el(c,-48,54,24,18,col,0,4,9);el(c,26,34,24,18,col,0,5,9)}
 else if(i==1)sh(c,[[0,-70],[18,-22],[68,-20],[30,12],[44,62],[0,34],[-44,62],[-30,12],[-68,-20],[-18,-22]],col,0,3);else if(i==2)sh(c,[[0,62],[-66,0],[-58,-50],[-18,-54],[0,-28],[18,-54],[58,-50],[66,0]],'#C9503F',0,3);else{for(const s of[-1,1])pl(c,[[0,s*0-0],[0,0],[0,0]],col,0,s);el(c,0,0,60,60,col,0,5,16);el(c,-20,-12,8,11,PAPER_,0,6,8);el(c,20,-12,8,11,PAPER_,0,7,8);li(c,[[-28,16],[0,34],[28,16]],9,8,PAPER_)}};const PAPER_='#F7F0DC';const SW=170;const eskXY=(o,d)=>{const u=(d-o.cam)/SW;return[900+u*SW,880-u*(o.hs||78)]};
const eskal=(c,T,o)=>{const hs=o.hs||78,z=o.z||1,sv=o.sv??1,n=ceil(1500/z/SW)+3,k0=floor(o.cam/SW),nak=hs/SW;
 const xl=960-1300/z,xr=960+1300/z,yt=540-900/z,yb=540+900/z;c.fillStyle='#C9A66B';c.fillRect(xl,yt,xr-xl,yb-yt);
 // арки тоннеля и полоса
 for(let i=-n;i<=n;i++){const d=(floor(o.cam/420)+i)*420,[x,y]=eskXY(o,d);c.fillStyle='#B8925A';pl(c,[[x-34,yt],[x+34,yt],[x+34,y],[x-34,y]],'#B58D55',7,(i+60)%7)}
 const L2=(a,b,off,lw,col)=>{const A=eskXY(o,o.cam-1500/z),B=eskXY(o,o.cam+1500/z);li(c,[[A[0],A[1]+off],[(A[0]+B[0])/2,(A[1]+B[1])/2+off],[B[0],B[1]+off]],lw,a,col)};
 // плакаты
 for(let i=-n;i<=n;i++){const m=floor(o.cam/520)+i,d=m*520+120,[x,y]=eskXY(o,d);if(x<xl-200||x>xr+200)continue;const q=o.pl?o.pl(m):null;if(q)g(c,x,y-640,1,()=>{bx(c,-140,-120,280,240,q.f||'#EFE6D3',10,(m%5)+20);bx(c,-122,-102,244,204,q.b||'#F7F0DC',0,3);ikon(c,q.i||0,q.c||INK)},-.02)}

 // лампы
 for(let i=-n;i<=n;i++){const d=(floor(o.cam/620)+i)*620+330,[x,y]=eskXY(o,d);const on=sv*(o.mig?(.5+.5*Math.sign(sin(T*41+i)*sin(T*17))):1);if(on>.1){c.save();c.globalAlpha=.32*on;c.fillStyle='#FFE9A8';c.beginPath();c.arc(x,y-890,190,0,7);c.fill();c.restore()}el(c,x,y-890,74,74,on>.3?'#FFF0B8':'#8d8468',10,7,14);el(c,x,y-890,46,46,on>.3?'#FFFBE4':'#7c745c',0,8,14)}
 const lenta=(off,st,sc,col,col2,sw)=>{const A=[],h=hs,w=SW;const f=((st%w)+w)%w;let top=[];for(let i=-n;i<=n;i++){const x=900+i*w+f-((o.cam%w)+w)%w,y=880-((x-900)/w)*h+off;top.push([x-w/2,y+h],[x-w/2,y],[x+w/2,y])}
  c.beginPath();c.moveTo(top[0][0],yb+400);top.forEach(p=>c.lineTo(p[0],p[1]));c.lineTo(top[top.length-1][0],yb+400);c.closePath();c.fillStyle=col;c.fill();c.lineWidth=10;c.lineJoin='round';c.strokeStyle=INK;c.stroke();
  for(let i=1;i<top.length;i+=3){const[x,y]=top[i];c.fillStyle=col2;c.fillRect(x+5,y+5,w-10,15);c.strokeStyle='rgba(20,20,20,.55)';c.lineWidth=4;c.beginPath();for(let j=1;j<6;j++){c.moveTo(x+j*w/6,y+26);c.lineTo(x+j*w/6,y+h+hs*.5)}c.stroke()}};
 // вторая лента
 const o2=-330;if((o.sv2||0)>0){c.save();c.globalAlpha=.55*o.sv2;const A=eskXY(o,o.cam-1500/z),B=eskXY(o,o.cam+1500/z);c.fillStyle='#FFF0B0';c.beginPath();c.moveTo(A[0],A[1]+o2-520);c.lineTo(B[0],B[1]+o2-520);c.lineTo(B[0],B[1]+o2+80);c.lineTo(A[0],A[1]+o2+80);c.fill();c.restore()}
 lenta(o2,o.st2||0,1,o.sv2>.5?'#7FA0AC':'#6d7a7c',o.sv2>.5?'#F2C84B':'#8b8f86');if(o.g2)o.g2(c,d=>{const[x,y]=eskXY(o,d);return[x,y+o2]});
 {const A=eskXY(o,o.cam-1500/z),B=eskXY(o,o.cam+1500/z);for(const[of,wd,q]of[[o2+hs*.2+76,150,'#A8703E'],[o2+hs*.2-4,34,'#2b2b30']]){pl(c,[[A[0],A[1]+of],[B[0],B[1]+of],[B[0],B[1]+of+wd],[A[0],A[1]+of+wd]],q,9,of&7)}
  for(let i=-n;i<=n;i++){const d=(floor(o.cam/420)+i)*420+200,[x,y]=eskXY(o,d);el(c,x,y+o2+hs*.2+150,18,18,'#F2C84B',6,i&7)}}
 lenta(0,o.st||0,1,'#59636B','#C9B24B');
 // таблички под лентой: здесь их ничто не закрывает
 for(let i=-n;i<=n;i++){const m=floor(o.cam/560)+i,d=m*560+300,[x,y]=eskXY(o,d);if(x<xl-200||x>xr+200)continue;const q=o.pn?o.pn(m):null;if(q)g(c,x,y+hs*.5+235,1,()=>{bx(c,-170,-108,340,216,'#EFE6D3',11,(((m%5)+5)%5)+40);bx(c,-150,-88,300,176,q.b,0,3);q.s.split('|').forEach((s,j,A)=>ln(c,s,0,(j-(A.length-1)/2)*70+4,s.length>6?58:70,q.c||INK,'center'))},-.02)}
 if(sv<1){c.save();c.globalAlpha=(1-sv)*.42;c.fillStyle='#1a2038';c.fillRect(xl,yt,xr-xl,yb-yt);c.restore()}
 if(o.g)o.g(c)};
// СТЕНА ПОЛОК: ячейка 420×430, низ вещи на полке
const VE=[['КРАСКИ','9 ДНЕЙ',(c,T)=>V2.kraski(c,0,0,.95,T,{})],['СКЕЙТ','1 РАЗ',(c,T)=>V3.skeit(c,0,0,1.25,T,{})],['КОНЬ','4 ХОДА',(c,T)=>V3.shah_kon(c,0,0,1.5,T,{})],['БЕГ','ДО УГЛА',(c,T)=>V3.begdor(c,-30,0,.72,T,{})],['МИКРОСКОП','ВЕЧЕР',(c,T)=>V3.mikroskop(c,0,0,1.2,T,{})],['СИНТЕЗАТОР','2 ДНЯ',(c,T)=>V3.sintez(c,0,0,.95,T,{})],['ФОТО','37 КАДРОВ',(c,T)=>V3.foto_ap(c,0,0,1.4,T,{})],['БАБОЧКИ','ИЮНЬ',(c,T)=>V1.sachok(c,0,0,.66,T,{v:0})],['БАРАБАН','СОСЕДИ|ПРОТИВ',(c,T)=>V3.baraban_d(c,0,0,1.3,T,{})],['ГИРЯ','ПРИНЁС',(c,T)=>V3.girya(c,0,0,1.25,T,{})],['КОВРИК','1 УРОК',(c,T)=>V2.kovrik(c,0,0,1.2,T,{v:0})],['ТЕСТО','СБЕЖАЛО',(c,T)=>V1.testo(c,20,0,.82,T,{v:.9})],['ПЛАСТИНКИ','3 ШТУКИ',(c,T)=>V3.proigryv(c,0,0,1.05,T,{})],['КУБИК','2 СТОРОНЫ',(c,T)=>V3.kub_rub(c,0,0,1.8,T,{})]];
const YA=430,YH=450;
const yacheyka=(c,i,x,y,T,o={})=>{const[im,b,f]=VE[((i%VE.length)+VE.length)%VE.length];c.save();c.translate(x,y);c.save();c.translate(0,-14);f(c,T+i*.7);c.restore();
 const kv=sin(T*1.6+i)*.05;if(!o.bez)g(c,118,4,o.mb||1,()=>{li(c,[[0,-6],[0,26]],4,i);bx(c,-84,26,168,b.includes('|')?84:58,'#F3EBD6',7,i%7+3);b.split('|').forEach((s,j)=>ln(c,s,0,57+j*30,s.length>8?27:33,INK,'center'))},kv);if(o.pyl!==0){c.save();c.globalAlpha=.5;c.fillStyle='#CFC6B4';for(let q=0;q<7;q++){c.beginPath();c.arc(-130+q*38+rnd(i+q)*20,-18-rnd(i*3+q)*8,4+rnd(q+i)*5,0,7);c.fill()}c.restore()}c.restore()};
const polka=(c,x0,x1,y,s=1)=>{bx(c,x0,y-14,x1-x0,34,'#A8703E',10,s);li(c,[[x0+20,y+4],[(x0+x1)/2,y+6],[x1-20,y+3]],4,s+1,'#8A5A30')};
const stenaFon=(c,x0,y0,x1,y1)=>{c.fillStyle='#8C6A86';c.fillRect(x0,y0,x1-x0,y1-y0);c.fillStyle='#836079';for(let x=floor(x0/120)*120;x<x1;x+=120)c.fillRect(x,y0,46,y1-y0)};
// ряд живых вещей: только видимые между xa и xb
const ryad=(c,T,y,xa,xb,s=0)=>{polka(c,xa-200,xb+200,y+14,s+1);for(let i=floor(xa/YA)-1;i<=ceil(xb/YA)+1;i++)yacheyka(c,i+s*5,i*YA+YA/2,y,T,{mb:.72,bez:s==1&&[3,4,5,6].includes(i)})};
// вся стена одним листом (для отъезда): считается один раз
let STN;const stena=()=>{if(STN)return STN;STN=createCanvas(VE.length*YA/2,YH*8/2);const t=STN.getContext('2d');t.scale(.5,.5);const v=L.TT.v;L.TT.v=1;stenaFon(t,0,0,VE.length*YA,YH*8);for(let r=0;r<8;r++){polka(t,-20,VE.length*YA+20,(r+1)*YH-46,r+2);for(let i=0;i<VE.length;i++)yacheyka(t,i+r*5,i*YA+YA/2,(r+1)*YH-60,1)}L.TT.v=v;return STN};
// КОНЦЕРТ со сцены: толпа лицом к нам
const zal=(c,T,sila)=>{const q=c.createLinearGradient(0,0,0,H);q.addColorStop(0,'#1B1735');q.addColorStop(1,'#3a2452');c.fillStyle=q;c.fillRect(-100,-100,W+200,H+200);
 for(let i=0;i<6;i++){const x=160+i*330,a=sin(T*1.6+i*1.4)*.4;c.save();c.translate(x,-30);c.rotate(a);const z=c.createLinearGradient(0,0,0,1000);z.addColorStop(0,['rgba(255,215,110,.62)','rgba(240,110,120,.55)','rgba(110,200,240,.5)'][i%3]);z.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=z;c.beginPath();c.moveTo(-26,0);c.lineTo(26,0);c.lineTo(210,1000);c.lineTo(-210,1000);c.fill();c.restore()}
 for(let r=0;r<4;r++){const n=17-r*2,s=.55+r*.22,y=560+r*92;for(let i=0;i<n;i++){const x=(i+.5+(r%2)*.4)*W/n+rnd(i+r*9)*30-10,j=abs(sin(T*(6.2+rnd(i*3+r)*.6)+i*1.9+r))*34*sila;const col=['#2B2546','#241F3C','#1D1932','#161327'][r];g(c,x,y-j,s,()=>{fig(c,[[-86,300],[-92,150],[-50,84],[50,84],[92,150],[86,300]],col,8,i);fig(c,[[-70,40],[-74,-30],[-62,-110,1],[-24,-62],[24,-62],[62,-110,1],[74,-30],[70,40],[0,80]],col,8,i+3);for(const e of[-1,1]){c.fillStyle=(sin(T*1.3+i*7+r*3)>.96)?col:'#F2D36B';c.beginPath();c.ellipse(e*28,-4,13,16,0,0,7);c.fill();c.fillStyle='#111';c.beginPath();c.ellipse(e*28,-2,5,11,0,0,7);c.fill()}
   if((i*7+r*5)%4==0){const w=sin(T*5+i)*.22;limb(c,[[70,120],[104,0],[104+w*90,-150]],34,col,i);g(c,104+w*90,-176,1,()=>{fig(c,[[0,10],[-16,-10],[0,-52,1],[16,-10]],'#F6A33C',5,9)})}})}}};
module.exports={ulica,eskal,eskXY,SW,VE,yacheyka,polka,stenaFon,ryad,stena,YA,YH,zal};
