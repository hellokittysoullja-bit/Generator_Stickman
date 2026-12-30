'use strict';
// 1:47–2:06. Скука в каждом моменте, чем её забить, советы отваливаются, бокс с телефоном — а дело в туче
const M=require('./mir.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,GLAZ,kam,naezd,zt,ogon,dym,zvezda,lin_,ugl,put,akv,pic,kot,hop,bel,svet,ten,shtr,nadst,R,TU,X,EW,EH,lenta,rolik,tel,SLT,lapa,nad,krP,konf,iskat,ramka,createCanvas,cx}=M;
const {pyl,naEkr}=require('./sceny_4.js'),{okno5,kartochka}=require('./sceny_6.js');
const KT=n=>[n,n+'_bz','zr_'+n,'zv_'+n].filter(iskat);
// слово пишется буква за буквой, от руки
function bukvy(c,s,x,y,z,T,t0,o={}){if(T<t0)return;c.save();c.translate(x,y);if(o.r)c.rotate(o.r);c.font=`${z}px ${o.f||'Ruka800'}`;c.lineJoin='round';const w=c.measureText(s).width;let X_=o.al=='l'?0:-w/2;for(let i=0;i<s.length;i++){const k=u(T,t0+i*(o.dt||.035),t0+i*(o.dt||.035)+.1),ww=c.measureText(s[i]).width;if(k>0){c.save();c.translate(X_+ww/2,0);const q=k<1?lerp(.55,1,back(k,2)):1;c.rotate((hash(i*3.3+s.length)-.5)*.06);c.scale(q,q);c.globalAlpha*=clamp(k*3);if(o.ob!==0){c.lineWidth=o.ob||z*.2;c.strokeStyle='#fff';c.strokeText(s[i],-ww/2,0)}c.fillStyle=o.col||TU;c.fillText(s[i],-ww/2,0);c.restore()}X_+=ww}c.restore();return w}
// туча скуки с картинки владельца: vk — веки (0 открыты, .5 как на картинке), gl — взгляд, rot: 'n' уголки вниз, 'u' ухмылка, 'o' ой
function tucha(c,T,x,y,s,o={}){c.save();c.translate(x,y);if(o.r)c.rotate(o.r);c.scale(s*(o.sx||1),s*(o.sy||1));if(o.a!=null)c.globalAlpha*=o.a;c.translate(-240,-150);pic(c,'v_tucha',0,0,480,300);
 const f=(T+(o.q||0)*1.7)%3.4,mg=f<.16?Math.sin(f/.16*Math.PI):0,vk=lerp(o.vk??.46,1,mg),[gx,gy]=o.gl||[9,-7],E1=[[186,166],[292,166]],r=34;
 for(const [ex,ey] of E1){const ly=ey-r+2*r*vk;if(vk<.97){c.save();c.beginPath();c.rect(ex-r-8,ly,2*r+16,3*r);c.clip();put(c,krP(ex,ey,r));c.fillStyle='#fff';c.fill();c.save();c.clip();c.beginPath();c.arc(ex+gx,ey+gy*(1-vk)+vk*4,13.5,0,TAU);c.fillStyle=TU;c.fill();c.restore();lin_(c,krP(ex,ey,r),6,TU,ex);c.restore()}lin_(c,[[ex-46,ly-3],[ex-40,ly],[ex,ly+1],[ex+40,ly],[ex+46,ly-7]],7,TU,ex+2)}
 const mx=242,my=236;if(o.rot=='o'){c.beginPath();c.ellipse(mx,my-4,11,14,0,0,TAU);c.fillStyle='#4a3438';c.fill();lin_(c,Array.from({length:20},(_,i)=>[mx+11*Math.cos(i/19*TAU),my-4+14*Math.sin(i/19*TAU)]),4.6,TU,3)}else if(o.rot=='u')lin_(c,[[mx-26,my-8],[mx-6,my+3],[mx+18,my-3],[mx+32,my-17]],6.5,TU,4);else lin_(c,[[mx-19,my+4],[mx-10,my-6],[mx,my-9],[mx+10,my-6],[mx+19,my+4]],6.5,TU,4);c.restore()}
// ---- 22. «Это самые обычные моменты, но в каждом есть скука»: четыре мелочи дня, из-за каждой выглядывает туча
const K22=[[262,'#cfe5ff',107.48],[728,'#ffe0c4',107.74],[1194,'#d5f2d2',107.9],[1660,'#e8dcff',108.06]],V22=[109.96,110.1,110.24,110.38];
function s22(c,T){bel(c);const sl=ei(u(T,110.8,111.0)),z=lerp(1,1.03,u(T,107.45,110.8)),d=T-111.0;c.save();kam(c,960,540,z);
 K22.forEach(([x,col,t],i)=>{const k=u(T,t,t+.24);if(k<=0)return;const e=back(k,1.6),b=T-V22[i],pr=b>0?spr(b,3,7)*.02:0;c.save();c.translate(x,540+(1-e)*700);c.rotate((i%2?.018:-.02)+(1-k)*.25+pr);const w=430,h=690;{const zz=zt(c);c.save();c.shadowColor='rgba(74,44,32,.3)';c.shadowBlur=20*zz;c.shadowOffsetX=8*zz;c.shadowOffsetY=14*zz;put(c,ugl(-w/2,-h/2,w,h,38));c.fillStyle='#fff';c.fill();c.restore()}c.save();put(c,ugl(-w/2+15,-h/2+15,w-30,h-30,27));c.clip();c.fillStyle=col;c.fillRect(-w/2,-h/2,w,h);c.fillStyle='rgba(255,255,255,.4)';c.fillRect(-w/2,h/2-190,w,190);
  // туча вылезает из-за предмета
  const v=b>0?back(u(b,0,.26),1.5):0,zl=sl;const tu=(yy,s_)=>{if(v>0&&zl==0)tucha(c,T,0,lerp(yy+300,yy,v),s_,{q:i,vk:.5,gl:[9,-6],r:.03*Math.sin(T*2+i)})};
  if(i==0){tu(-150,.74);okno5(c,T,0,30,.425,0,{pr:.3+.03*(T-107),sek:Math.max(20,24-Math.floor((T-107.5)/1)),t0:0})}
  if(i==1){tu(-215,.72);c.save();c.translate(-92,h/2+66);c.scale(.43,.43);c.rotate(.012*Math.sin(T*1.6));pic(c,'l_muzh',-283,-1304);c.restore();c.save();c.translate(100,h/2+40);c.scale(.40,.40);c.rotate(-.012*Math.sin(T*1.9));pic(c,'l_zhen',-240,-1142);c.restore()}
  if(i==2){tu(-196,.74);const dr=Math.sin(T*TAU*13)*1.6;c.save();c.translate(0,h/2-62);akv(c,[[-150,-46],[150,-46],[164,10],[-164,10]],'#8d93a6',.9);lin_(c,[[-150,-46],[150,-46],[164,10],[-164,10],[-150,-46]],6,TU,2);for(const q of [-90,-30,30,90]){const y0=-46,hh=30+10*Math.sin(T*22+q);put(c,[[q-11,y0],[q-5,y0-hh*.6],[q,y0-hh],[q+6,y0-hh*.55],[q+11,y0]]);c.fillStyle='#4aa8ff';c.fill();c.lineWidth=3;c.strokeStyle='#2466b8';c.stroke()}c.save();c.translate(dr,-64+Math.abs(dr)*.7);c.scale(.8,.8);pic(c,'chainik',-207,-407);c.restore();c.restore();dym(c,122,40,170,T*1.6,.9,3)}
  if(i==3){tu(-190,.74);const dr=Math.sin(T*TAU*9)*2.4;c.save();c.translate(dr,h/2-40);c.rotate(dr*.003);ten(c,0,2,190,20,.4);c.scale(.64,.64);pic(c,'stiralka',-292,-668);c.save();c.translate(IMG.stiralka.width*.5-292,-668+668*.565);for(let j=0;j<5;j++){const a=T*7+j*1.26;c.save();c.globalAlpha=.75;c.rotate(a);c.beginPath();c.ellipse(52,0,24,15,.5,0,TAU);c.fillStyle=['#ff9ecb','#ffc14d','#7fbcff','#ffffff','#9ddc8a'][j];c.fill();c.lineWidth=5;c.strokeStyle=TU;c.stroke();c.restore()}c.restore();c.restore()}
  c.restore();lin_(c,ugl(-w/2,-h/2,w,h,38),6.5,TU,i+3,true);c.restore();shtr(c,x,250,150,215,6,-2.8,-.3,u(T,V22[i],V22[i]+.22),9,i+4)});
 // все тучи слились в одну
 if(sl>0){if(sl<1)for(let i=0;i<4;i++)tucha(c,T,lerp(K22[i][0],960,sl),lerp(370,500,sl),lerp(.74,1.1,sl),{q:i});else{c.save();c.globalAlpha=.72*eo(u(d,0,.12));c.fillStyle='#fff';c.fillRect(-100,-100,2200,1300);c.restore();const b=spr(d,2.6,6);tucha(c,T,960,470,1.95*(1+.09*b),{sx:1+.05*b,sy:1-.06*b,vk:.5,gl:[lerp(-9,9,ss(u(T,111.3,111.5))),-6]});bukvy(c,'скука',966,930,190,T,110.98,{dt:.03})}}
 c.restore()}
// ---- 23. «…эту скуку хочется чем-то забить. Телефон забивает её быстрее всего»: коробка с норками
const KB=[270,430,1.53],NOR=[[180,206],[450,206],[720,206],[290,104],[610,104]],NP=i=>[KB[0]+NOR[i][0]*KB[2],KB[1]+NOR[i][1]*KB[2]];
// норка, вылезла, спряталась или прихлопнули (b)
const TT=[[1,112.05,113.9,0],[0,113.55,114.36,0],[4,114.5,114.86,0],[2,115.0,116.33,1],[0,115.3,116.6,1],[4,115.45,116.84,1],[1,115.6,117.05,1],[3,115.75,117.26,1]],UD=[[2,116.33],[0,116.6],[4,116.84],[1,117.05],[3,117.26]];
function s23(c,T){bel(c);const z=lerp(1,1.05,u(T,111.75,118.3)),tr=UD.reduce((a,q)=>a+(T>q[1]?spr(T-q[1],8,13)*11:0),0);c.save();kam(c,960,560+tr,z);ten(c,960,1090,820,40,.34);
 const GDE_=[[111.75,1],[112.7,1],[113.6,0],[114.5,4],[115.06,2],[115.8,2],[116.3,2],[116.5,0],[116.76,4],[117.0,1],[117.2,3],[117.5,1]],gi=GDE_.filter(q=>T>=q[0]),gk=eo(u(T,gi[gi.length-1][0],gi[gi.length-1][0]+.12)),gz=i=>{const [x,y]=NP(i);return[clamp((x-960)/17,-28,28),lerp(6,17,u(y,560,760))]},ga=gz((gi[gi.length-2]||gi[0])[1]),gb=gz(gi[gi.length-1][1]),up=T>115.66&&T<116.2?1:0;
 kot(c,'kot_kosit',{x:950,y:NP(3)[1]-52-tr*.6,s:.47,T,zr:[lerp(ga[0],gb[0],gk)+up*16,lerp(ga[1],gb[1],gk)-up*24],hv:5*Math.sin(T*2.4)+tr*.8,uh:[-tr*.4,tr*.4],ml:[[112.66,.05],[114.44,.05],[115.72,.06],[117.9,.05]],og:{h:.14,st:'n'}});
 pic(c,'v_korob',KB[0],KB[1],900*KB[2],470*KB[2]);
 const vylez=i=>TT.filter(q=>q[0]==i).forEach(([n,a,b,hl],j)=>{const k=back(u(T,a,a+.2),1.7)*(1-(hl?ei(u(T,b,b+.07)):ei(u(T,b,b+.1))));if(k<=0||T<a)return;const [x,y]=NP(n),zad=n>2,s=zad?.5:.68,sq=hl&&T>b-.03?.7:1;c.save();c.beginPath();c.rect(x-300,-200,600,y+200);c.ellipse(x,y,(zad?82:100)*KB[2]-6,(zad?25:33)*KB[2]-4,0,0,TAU);c.clip();const sm=n==1&&T<113.9;tucha(c,T,x,y+lerp(190,-86,k)*s/.68,s,{q:n,sy:sq,vk:hl&&T>b-.24?.05:sm&&T>112.8?.3:.46,gl:sm?[lerp(9,-9,ss(u(T,112.7,112.9))*(1-ss(u(T,113.3,113.5)))),-5]:hl&&T>b-.24?[0,-14]:[T<115?-9:9,-6],rot:hl&&T>b-.24?'o':n==4&&T<115?'u':'n',r:.04*Math.sin(T*3+n)});c.restore()});
 vylez(3);vylez(4);
 // чем только не бьют: ведёрко и мяч — мимо
 const mim=(n,t,tn,s,r0)=>{const p=u(T,t-.3,t);if(p<=0)return;const [x,y]=NP(tn),d=T-t,e=p*p,vb=d>0?u(d,0,.62):0,X_=x+(tn?1:-1)*vb*620,Y_=(d>0?y-70-520*vb*(1-vb)*1.6+vb*vb*620:lerp(-260,y-70,e));if(vb>=1)return;shtr(c,x,y-50,120,200,7,-2.9,-.25,u(d,0,.2),11,tn+2);c.save();c.translate(X_,Y_);c.rotate(r0*(1-e)+(d>0?(tn?1:-1)*d*8:0));const im=IMG[n],w=im.width*s,h=im.height*s;pic(c,n,-w/2,-h/2,w,h);c.restore()};
 for(const i of [0,1,2])vylez(i);mim('popkorn',114.38,0,1.25,-.5);mim('myach',114.88,4,1.2,.7);
 for(const [n,t] of UD){const [x,y]=NP(n);shtr(c,x,y-20,190,310,10,-Math.PI*1.05,.05*Math.PI,u(T,t,t+.2),14,n+3,n%2?'#e2433f':TU)}
 // телефон-колотушка в лапе
 if(T>115.66){let q=[1460,300,.5];const PT=[[115.66,[1500,-420,.6]],[115.95,[1330,250,.42],eo]];UD.forEach(([n,t],i)=>{const [x,y]=NP(n);PT.push([t-.07,[x+130,y-330,.42],ss],[t,[x+14,y-150,.04],ei],[t+.05,[x+14,y-146,.04]])});PT.push([117.62,[1010,560,-.05],back],[118.4,[1010,560,-.03]]);q=kf(T,PT);const f=UD.some(([,t])=>T>t-.02&&T<t+.12);c.save();c.translate(q[0],q[1]);c.rotate(q[2]);tel(c,0,-40,.62,0,g=>lenta(g,T,UD.map(e=>e[1]+.02),{i0:3,d:.12}),{ten:1,vys:f?.05:.7});c.restore();}
 c.restore()}
// ---- 24а. «методы, которые советуют в интернете, не работают»: наклейки лепят на телефон — и все отваливаются
const N24=[['v_sov1',-250,-170,-.12,119.1],['v_sov2',255,-60,.1,119.62],['v_sov3',-215,110,.08,120.1],['v_sov4',215,240,-.09,120.62]];
function s24a(c,T){bel(c);const t0=122.28,z=lerp(1,1.06,ss(u(T,118.35,121.2))),x=1230,y=545,s=1.06,dr=T>121.7&&T<t0+.1?Math.sin(T*TAU*17)*u(T,121.7,t0)*.022:0,sb=T>t0?.05*spr(T-t0,3,6):0,ud=N24.reduce((a,q)=>a+(T>q[4]?spr(T-q[4],6,12)*.012:0),0);c.save();kam(c,960,540,z);
 tel(c,x,y,s,.015+dr+sb+ud,g=>lenta(g,T,[119.9,121.3,122.4,122.72],{i0:7}),{ten:1,vys:.5});
 N24.forEach(([n,dx,dy,r,t],i)=>{const k=u(T,t-.16,t);if(k<=0)return;const f=T-(t0+.05*i),im=IMG[n],w=im.width/2*1.12,h=im.height/2*1.12,e=1-k*k,X_=x+dx+(dx<0?-1:1)*(f>0?f*160:0),Y_=y+dy-e*60+(f>0?-150*f+1700*f*f:0),R_=r+dr*1.6+(f>0?(i%2?1:-1)*f*2.6:0)+(k>=1?.02*spr(T-t,4,9):0);if(Y_>1500)return;const ug=T>121.2&&f<0?.06*u(T,121.2+i*.1,122.2):0;c.save();c.translate(X_,Y_);c.rotate(R_+ug);c.scale(1+e*.7,1+e*.7);c.globalAlpha=clamp(k*3);pic(c,n,-w/2,-h/2,w,h);c.restore();shtr(c,x+dx,y+dy,w*.52,w*.72,8,0,TAU*.9,u(T,t,t+.18),8,i+2)});
 // кот лепит, потом разводит лапами
 const p2=122.42,h=hop(T,p2,26);ten(c,430,1012,330,28,.34);if(T<p2)kot(c,'kot_dumaet',{x:410,y:1006,s:.62,T,r:.01*Math.sin(T*2),zr:[lerp(8,26,ss(u(T,118.6,118.9))),4-8*Math.sin(T*1.3)],hv:4*Math.sin(T*2),uh:[0,3*ud*60],ml:[[119.12,.05],[120.64,.05],[121.6,.06]],og:{h:.12,st:'n'}});else kot(c,'k_ruki',{x:520,y:1008+h.y,s:.55,T,sy:h.sy,sx:h.sx,hv:5*Math.sin(T*3),uh:[5*spr(T-p2,3,5),-5*spr(T-p2,3,5)],og:{h:.12,st:'z'}});c.restore()}
// ---- 24б. «Они воюют с телефоном, а дело в скуке»: бьёт телефон на верёвке, камера уходит к туче
const U24=[123.36,123.84,124.3];
// бьющая лапа: плечо уходит за шерсть груди и не ложится на вторую перчатку
function boksr(g,v){g.save();g.beginPath();g.rect(-200,-200,3200,3200);g.ellipse(925,1000,186,194,0,0,TAU);g.clip('evenodd');g.translate(1213+130*v-26,566-20*v);g.translate(70,440);g.rotate(-.05*v+.03);g.translate(-70,-440);pic(g,'boks_ruka2',-260,0);g.restore()}
function s24b(c,T){bel(c);const q=ss(u(T,124.62,125.06)),TU_=[352,238],m=naezd([980,556,1],[606,470,1.37],q);let kac=0;for(const t of U24)if(T>t)kac+=.34*spr(T-t,1.1,1.5);kac=clamp(kac,-.36,.46);const z=1+.03*u(T,122.9,124.6);c.save();const tr=U24.reduce((a,t)=>a+(T>t?spr(T-t,7,11)*9:0),0);kam(c,m[0]+tr*(1-q),m[1],m[2]*z);
 // телефон вместо груши
 c.save();c.translate(1560,-120);c.rotate(-kac);lin_(c,[[0,0],[2,160],[0,330]],13,TU,2);lin_(c,[[0,0],[2,160],[0,330]],7,'#e8b26a',2);tel(c,0,330+448*.8,.8,0,g=>lenta(g,T,U24,{i0:5}),{ten:0});c.restore();
 const bl=t=>{const d=T-t;return d<-.2||d>.3?0:d<-.07?-.5*ss(u(d,-.2,-.07)):d<0?lerp(-.5,1,u(d,-.07,0)):1-ss(u(d,.05,.3))},v=U24.reduce((a,t)=>a+bl(t),0),X_=800+v*46,Y_=1010;ten(c,820,1016,420,30,.36);
 for(const t of U24)shtr(c,1335,560,96,216,9,-1.5,1.5,u(T,t,t+.22),15,t*7|0,'#ff8a2b');
 kot(c,'k_boks',{x:X_,y:Y_,s:.5,T,r:.05*v-.01,zr:[-78*q,-34*q],hv:10*Math.sin(T*8)*(1-q)+3*Math.sin(T*2.4)*q,uh:[-3*v,3*v],og:{h:.13,st:'n'},nad:g=>{boksr(g,v)}});
 const uh=T>124.9;tucha(c,T,TU_[0],TU_[1]+6*Math.sin(T*2),.92*(1+.04*(uh?spr(T-124.92,3,6):0)),{q:2,vk:uh?.36:.5,gl:uh?[lerp(9,-1,ss(u(T,124.9,125.1))),-3]:[11,2],rot:uh?'u':'n'});
 if(T>125.36)bukvy(c,'скука',TU_[0]-14,TU_[1]+224,88,T,125.38,{dt:.03});c.restore()}
const PL=[[107.56,'s22',s22,['bumaga',...X.SL,'l_muzh','l_zhen','chainik','stiralka','v_tucha','ogon_n']],[111.75,'s23',s23,[...SLT,'v_korob','v_tucha','popkorn','myach','ogon_n',...KT('kot_kosit')]],[118.35,'s24a',s24a,[...SLT,...KT('kot_dumaet'),'k_ruki','v_sov1','v_sov2','v_sov3','v_sov4','ogon_n','ogon_z']],[122.9,'s24b',s24b,[...SLT,...KT('k_boks'),'boks_ruka2','v_tucha','ogon_n']]];
module.exports={boksr,PL,tucha,bukvy};
