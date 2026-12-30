'use strict';
// 3:23–4:01. Неделя злит, шаг первый, телефона нет рядом, исследование в Техасе и трое учеников
const M=require('./mir.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,GLAZ,kam,naezd,zt,ogon,dym,zvezda,lin_,ugl,put,akv,pic,kot,hop,bel,svet,ten,shtr,nadst,R,TU,X,EW,EH,lenta,rolik,tel,SLT,SLD,znachok,lapa,nad,krP,konf,iskat,ramka,serd,POR,strel}=M;
const {pyl}=require('./sceny_4.js'),{bukvy}=require('./sceny_7.js'),{vopros,chert}=require('./sceny_8.js');
const KT=n=>[n,n+'_bz','zr_'+n,'zv_'+n].filter(iskat);
const golova=(c,x,y,r)=>nadst(c,'golova_kota',x,y+800,r,.9,{px:585,py:40+800/.9,vys:.5,a:.36});
// экран паузы: вместо ленты — вопрос, лента просвечивает в конце отсчёта
function pauza(g,T,k){const b=g.createLinearGradient(0,0,0,EH);b.addColorStop(0,'#7cc4ff');b.addColorStop(1,'#4d86f0');g.fillStyle=b;g.fillRect(0,0,EW,EH);g.save();g.translate(203,120);g.scale(1.25,1.25);znachok(g,12,{bez:1});g.restore();g.save();g.translate(203,430);for(let i=0;i<15;i++){const a=-Math.PI/2+i/15*TAU,on=i/15<k;g.save();g.rotate(a);g.beginPath();g.roundRect(112,-13,44,26,13);g.fillStyle=on?'#ffb03a':'rgba(255,255,255,.35)';g.fill();if(on){g.lineWidth=5;g.strokeStyle=TU;g.stroke()}g.restore()}nad(g,String(Math.max(0,Math.ceil(15*k-.001))),0,44,124,{al:'center',ob:20});g.restore();nad(g,'подожди',203,700,62,{al:'center',ob:15})}
// ---- 37. «Через неделю меня начало раздражать само желание открыть ленту, потому что сначала придётся ждать»
const D37=i=>203.5+i*.19,G37=[204.98,206.62,208.86];
function s37(c,T){bel(c);const zl=ss(u(T,204.8,205.2)),d=T-G37[0],d2=T-206.6,d3=T-208.86,m=naezd([960,560,1],[950,600,1.10],ss(u(T,204.9,205.4))),m2=naezd(m,[940,600,1.16],ss(u(T,208.5,209.0)));c.save();kam(c,m2[0],m2[1]+(d>0?spr(d,8,12)*7:0)+(d3>0?spr(d3,8,12)*5:0),m2[2]);
 // телефон крупно: каждый день одно и то же — вопрос и отсчёт
 const tz=T>206.3?ss(u(T,206.3,206.6)):0,k=T<204.86?((T-203.5)%.19)/.19:0,Q=T<204.86?1-k*.5:T<206.57?.5-.25*u(T,204.9,206.5):T<208.8?1:1-.12*u(T,208.95,209.6),sh=d>0&&d<1.5?Math.sin(T*46)*3.2*(1-u(d,.5,1.5)):0;
 tel(c,1420+sh,610,.93,.05+.01*Math.sin(T*1.7),g=>{if(T>206.62&&T<208.74){lenta(g,T,(T-206.62)*.0,{i0:3,d:2});}else pauza(g,T,Q);if(T>206.62&&T<206.8){g.fillStyle='rgba(255,255,255,'+(1-u(T,206.62,206.8))+')';g.fillRect(0,0,EW,EH)}if(T>208.62&&T<208.86){const e=u(T,208.62,208.86);g.save();g.translate(0,-EH*(1-e*e));pauza(g,T,1);g.restore()}},{ten:1});
 for(const t of [204.9,208.86])shtr(c,1420,610,470,590,12,0,TAU,u(T,t,t+.26),t%7,5);
 // неделя: день за днём падают листки, на каждом — песочные часы
 const uv=ei(u(T,205.0,205.35));if(uv<1){c.save();c.translate(0,-uv*420);
 for(let i=0;i<7;i++){const t=D37(i),e=u(T,t-.06,t+.1);if(e<=0)continue;const q=back(e,1.8),x=150+i*150,y=142+8*Math.sin(i*2.1);c.save();c.translate(x,y);c.rotate((hash(i*7.7)-.5)*.12);c.scale(q*1.28,q*1.28);c.save();c.shadowColor='rgba(74,44,32,.3)';c.shadowBlur=9;c.shadowOffsetY=6;put(c,ugl(-52,-62,104,124,14));c.fillStyle='#fffdf8';c.fill();c.restore();c.save();put(c,ugl(-52,-62,104,124,14));c.clip();c.fillStyle=i>4?'#ff7a72':'#6fb2ff';c.fillRect(-52,-62,104,38);c.restore();lin_(c,ugl(-52,-62,104,124,14),5,TU,i,true);c.font='30px Ruka800';c.textAlign='center';c.fillStyle='#fff';c.fillText(['пн','вт','ср','чт','пт','сб','вс'][i],0,-33);const pk=back(u(T,t+.03,t+.15),2);if(pk>0){c.save();c.translate(0,20);c.scale(pk*.115,pk*.115);pic(c,'v_ped',-157,-272);c.restore()}c.restore()}c.restore()}
 // кот: с каждым днём мрачнее, потом из ушей пар
 const h=hop(T,G37[0],26),tr=d>0&&d<1.5?Math.sin(T*52)*2.6*(1-u(d,.4,1.5)):0;ten(c,560,1016,330,28,.42);
 kot(c,'kot_tel1',{x:560+tr,y:1012+h.y,s:.76,sy:h.sy,sx:h.sx,T,zr:null,hv:(zl?7:3)*Math.sin(T*(zl?9:2.2)),uh:[-7*zl-3*sprs(d,3,5),7*zl+3*sprs(d,3,5)],ml:[[204.2,.05],[206.2,.05],[207.7,.05],[209.05,.045],[209.2,.045]],og:{h:lerp(.13,.24,zl)+.05*(d3>0?spr(d3,3,3):0),st:'n'}});
 if(d>.02)for(const q of [0,1])for(let i=0;i<5;i++){const t0=205.0+i*.17+(i>2?3.55:0),e=u(T,t0,t0+.75);if(e<=0||e>=1)continue;const x=(q?700:352)+(q?1:-1)*(20+e*230),y=400-e*150-20*Math.sin(e*7+i);c.save();c.globalAlpha=Math.min(1,e*8)*(1-e*e);for(const [ax,ay,r] of [[0,0,1],[q?-34:34,14,.7],[q?20:-20,-24,.62]]){c.beginPath();c.arc(x+ax*(1+e),y+ay*(1+e),(24+46*e)*r,0,TAU);c.lineWidth=11;c.strokeStyle='#8f94a6';c.stroke()}for(const [ax,ay,r] of [[0,0,1],[q?-34:34,14,.7],[q?20:-20,-24,.62]]){c.beginPath();c.arc(x+ax*(1+e),y+ay*(1+e),(24+46*e)*r,0,TAU);c.fillStyle='#eef1f7';c.fill()}c.restore()}
 c.restore()}
// ---- 38. «Шаг первый, с него я начинаю каждый рабочий день»: утро, кофе, конверт с обещанием
const KON=[[2184,1806],[2395,1618],[2942,1642],[2834,1848]];
function chasy4(c,T,x,y,s,h,sek){c.save();c.translate(x,y);c.scale(s,s);pic(c,'d_nast',-230,-230,460,460);const C=[0,0];if(sek>0){c.save();c.globalAlpha=.8;c.beginPath();c.moveTo(-5,-8);const a0=-Math.PI/2+9/12*TAU;c.arc(-5,-8,150,a0,a0+sek/12*TAU);c.closePath();c.fillStyle='#ffb03a';c.fill();c.lineWidth=5;c.strokeStyle='#d9772a';c.stroke();c.restore()}
 const st=(a,l,w,col)=>{c.save();c.translate(-5,-8);c.rotate(a);c.beginPath();c.roundRect(-w/2,-l,w,l+22,w/2);c.fillStyle=col;c.fill();c.restore()};st(h/12*TAU,88,15,TU);st(h%1*TAU,136,10,TU);c.beginPath();c.arc(-5,-8,13,0,TAU);c.fillStyle='#e2433f';c.fill();c.lineWidth=4;c.strokeStyle=TU;c.stroke();c.restore()}
function s38(c,T){bel(c);const A=[1690,930,.60],B=[2560,1540,1.60],C=[1672,936,.578],q=io(u(T,213.2,213.86)),q2=io(u(T,214.7,215.36)),m=q2>0?naezd(B,C,q2):q>0?naezd(naezd(A,[1690,940,.63],ss(u(T,209.6,213.2))),B,q):naezd(A,[1690,940,.63],ss(u(T,209.6,213.2)));const d=T-210.2;c.save();kam(c,m[0],m[1]+(d>0?spr(d,8,12)*9:0),m[2]);
 const ut=1-ss(u(T,215.3,216.4));svet(c,-100,200,1900,'255,214,120',.42*ut);
 const h4=4*io(u(T,215.42,216.5)),hh=T<215.42?lerp(8.95,9,u(T,209.6,211))+(T>211?(T-211)/90:0):9+h4;
 const zg=T<213.0?[lerp(0,46,ss(u(T,210.15,210.4)))*(1-ss(u(T,211.6,211.9))),lerp(0,-46,ss(u(T,210.15,210.4)))*(1-ss(u(T,211.6,211.9)))]:T<215.2?[lerp(0,70,ss(u(T,213.1,213.4))),lerp(0,46,ss(u(T,213.1,213.4)))]:[lerp(70,-74,ss(u(T,215.3,215.5))),lerp(46,34,ss(u(T,215.3,215.5)))];
 kot(c,'z_kof',{x:1672,y:1882,s:1,T,dyh:0,mig:0,zr:[zg[0]*.7,zg[1]*.7],hv:4*Math.sin(T*1.9),uh:[d>0?-5*spr(d,3,4):0,d>0?5*spr(d,3,4):0],ml:[[210.9,.06],[212.6,.12],[215.32,.05],[216.7,.06]],og:{h:.14,st:'n'}});
 dym(c,1650,1180,190,T*1.2,.55,3);
 // кружок «1» с карточки
 if(T>210.02&&T<213.9){const p=u(T,210.02,210.2),y=lerp(-420,486,p*p),sq=d>0?spr(d,5,8)*.12:0;c.save();c.translate(864,y+(d>0?-60*Math.abs(Math.sin(u(d,0,.3)*Math.PI)):0));c.rotate(d>0?.05*sprs(d,2,4):-.2);c.scale(1.0*(1+sq),1.0*(1-sq));pic(c,'v_kr1',-160,-165,320,330);c.restore();bukvy(c,'Шаг',446,556,200,T,209.84,{dt:.05,ob:40})}
 if(d>0)shtr(c,864,486,178,262,10,0,TAU,u(d,0,.26),13,5);
 // настенные часы: четыре часа подряд
 const pk=T>214.5?1:0;if(pk){chasy4(c,T,2790,430,1.55,hh,h4);if(h4>3.99){const e=back(u(T,216.5,216.7),2);c.save();c.translate(516,560);c.scale(e,e);nad(c,'4 часа',0,0,208,{al:'center',ob:40});c.restore();shtr(c,2790,430,390,490,12,0,TAU,u(T,216.5,216.76),14,9)}}
 // конверт: «в конце»
  // слово — на чистой стене между боком и хвостом, а конверт отвечает штрихами на столе
 if(T>213.4){
  const w=T<214.5?.03*Math.sin(T*30)*u(T,213.94,214.1)*(1-u(T,214.3,214.6)):0;c.save();c.translate(2486,1418);c.rotate(-.03+w);bukvy(c,'в конце',0,0,80,T,213.5,{dt:.045,ob:0,col:'#e2433f'});c.restore();if(T<214.9){c.save();c.translate(2568,1738);c.scale(1,.42);shtr(c,0,0,372,440,16,0,TAU,u(T,213.56,213.86),12,21);c.restore()}}
 c.restore()}
// ---- 39–40. «Что будет, если телефона просто нет рядом? Согласись, тогда и тянуться не к чему»: стол сверху
const N39=221.74,F39=[1980,900];
function s39(c,T){bel(c);const d=T-N39,m=naezd([1900,1128,.72],[1960,1200,.85],ss(u(T,217.3,221.6))),m2=naezd(m,[1960,1220,.90],ss(u(T,221.9,224)));c.save();kam(c,m2[0],m2[1]+(d>0?spr(d,8,11)*8:0),m2[2]);pic(c,'stol_sverhu',0,0,3344,1882);
 // телефон светится и зовёт
 const zv=T>219.3&&d<0?Math.sin(T*34)*2.6*(((T-219.3)%.8)<.42?1:0):0;
 if(d<.0){svet(c,F39[0],F39[1],620,'150,205,255',.35+.12*Math.sin(T*4));tel(c,F39[0]+zv,F39[1],.78,.06,g=>lenta(g,T,Math.floor((T-217)*.9)+io(((T-217)*.9)%1),{i0:2,d:1}),{ten:1,vys:.2});
  [[12,218.9,-330,-210],[13,219.4,330,-150],[15,219.95,-310,130],[14,220.4,340,190]].forEach(([n,t,dx,dy],i)=>{const e=back(u(T,t,t+.2),1.8);if(e<=0)return;const uh=ei(u(T,N39-.05,N39));c.save();c.translate(F39[0]+dx*(1-uh),F39[1]+dy*(1-uh)+7*Math.sin(T*3+i));c.rotate((i%2?.1:-.12)+.05*Math.sin(T*5+i));c.scale(1.55*e*(1-uh*.8),1.55*e*(1-uh*.8));znachok(c,n,{});c.restore()})}
 else{pyl(c,T,N39,F39[0],F39[1],16,{r:46,v:420,w:420});const a=1-ss(u(T,223.9,224.9));if(a>0){c.save();c.globalAlpha=a;c.translate(...F39);c.rotate(.06);c.setLineDash([26,20]);c.lineDashOffset=-T*30;put(c,ugl(-176,-352,352,704,60));c.lineWidth=9;c.strokeStyle='#a9743c';c.stroke();c.restore()}shtr(c,...F39,260,430,14,0,TAU,u(d,0,.24),15,3)}
 // лапы: тянутся, потом хлопают по пустому месту
 const L1=kf(T,[[217.3,[1700,2140,.2]],[218.7,[1700,1800,.0],ss],[219.4,[1700,1800,0]],[220.7,[1755,1560,.1],ss],[221.6,[1800,1420,.25],ss],[221.78,[1790,1450,.5],eo],[222.7,[1780,1560,.2],ss],[223.3,[1780,1560,.2]],[223.62,[1880,1240,.55],eo],[223.78,[1890,1215,0],ei],[223.95,[1900,1200,.5],eo],[224.12,[1930,1165,0],ei],[224.36,[2030,1160,.5],eo],[224.52,[2040,1150,0],ei],[224.95,[1800,1500,.3],io],[225.4,[1740,1720,0],ss]]),L2=kf(T,[[217.3,[2280,2160,.2]],[218.9,[2270,1810,0],ss],[221.5,[2230,1720,0],ss],[221.78,[2260,1780,.4],eo],[222.6,[2270,1810,0],ss],[225.4,[2260,1790,0]]]);
 lapa(c,L1[0],L1[1],-.02+(L1[0]-1700)*.0006,L1[2]);lapa(c,L2[0],L2[1],-.08,L2[2],{fl:1});for(const t of [223.78,224.12,224.52]){const [x,y]=t<224?[1890,1170]:t<224.3?[1930,1120]:[2040,1105];shtr(c,x,y,120,190,7,-2.8,-.3,u(T,t,t+.2),11,3)}
 golova(c,1990,1590,kf(T,[[217.3,0],[219.0,.05],[220.5,-.05],[221.74,-.02],[221.9,.09,eo],[222.7,-.04,ss],[224.1,-.07,ss],[225.3,.02,ss]])+.008*Math.sin(T*2.2));c.restore()}
// ---- 41–42. Техас, почти восемьсот человек, трое учеников
const TR=[[2060,0,'u_1'],[4060,1,'u_2'],[6060,2,'u_3']],GL={u_1:[[416,338,20,22],[534,366,20,19]],u_2:[[398,420,20,22],[515,428,20,24]],u_3:[[393,434,20,20],[507,455,20,20]]};
// живой ученик: карандаш пишет, глаза следят (gx, gy — сдвиг зрачков)
const BEL_={u_1:[[425,313,42,43],[553,350,36,39]],u_2:[[386,398,34,43],[532,411,39,43]],u_3:[[384,413,36,40],[526,443,35,34]]};
function uchenik(c,n,x,y,s,T,o={}){c.save();c.translate(x,y);c.scale(s,s);pic(c,'uf_'+n[2],0,0);if(n=='u_3')lin_(c,[[1268,28],[1268,470],[1267,933]],5,TU,3);const g=o.gl||[0,0];if(g[0]||g[1])BEL_[n].forEach(([ex,ey,rx,ry],i)=>{const [px,py,a,b]=GL[n][i];c.save();c.beginPath();c.ellipse(ex,ey,rx-3.5,ry-3.5,0,0,TAU);c.clip();c.fillStyle='#fdf6ee';c.beginPath();c.ellipse(px,py,a+3.5,b+3.5,0,0,TAU);c.fill();c.beginPath();c.ellipse(px+g[0],py+g[1],a,b,.1,0,TAU);c.fillStyle='#2b2324';c.fill();c.beginPath();c.arc(px+g[0]+5,py+g[1]-9,4,0,TAU);c.fillStyle='#fff';c.fill();c.restore()});c.restore()}
const galka=(c,x,y,s,k,col='#35b55f')=>{if(k<=0)return;lin_(c,[[x-22*s,y],[x-5*s,y+18*s],[x+26*s,y-24*s]],13*s,TU,3,false,k);lin_(c,[[x-22*s,y],[x-5*s,y+18*s],[x+26*s,y-24*s]],7.5*s,col,3,false,k)};
// зрачки учёной — отдельные слои, ездят внутри белка: g = [вбок, вниз], каждый от -1 до 1
function glUch(c,g){[['zru_l',493.7,429.9,54.2,52.6,26.4,39],['zru_r',670.2,384,39.2,47.4,22.2,37.4]].forEach(([n,ex,ey,rx,ry,a,b])=>{const im=IMG[n];c.save();c.translate(-440,-1870);c.beginPath();c.ellipse(ex,ey,rx,ry,0,0,TAU);c.clip();c.drawImage(im,ex+g[0]*(rx-a+3)-im.width/2,ey+g[1]*(ry-b+7)-im.height/2);c.restore()})}
function s41a(c,T){bel(c);const d=T-227.2,m=naezd([960,540,1],[990,540,1.05],u(T,226.8,230.3)),d2=T-228.6;c.save();kam(c,m[0],m[1]+(d>0?spr(d,8,12)*6:0),m[2]);
 const p=back(u(T,227.06,227.28),1.6);if(p>0){c.save();c.translate(620,470);c.scale(p*1.12,p*1.12);c.rotate(-.03+.012*Math.sin(T*1.7));pic(c,'v_tehas',-385,-370,770,740);c.restore();shtr(c,620,470,470,590,12,0,TAU,u(d,0,.26),14,5)}
 bukvy(c,'Техас',500,1000,140,T,227.3,{dt:.05,ob:26});bukvy(c,'2017',960,1000,140,T,228.6,{dt:.09,ob:26,col:'#e2433f'});
 const h=hop(T,225.3,20),ox=lerp(560,-600,eo(u(T,225.15,225.6)))+600*io(u(T,226.9,227.24));c.save();c.translate(1330+ox,0);ten(c,220,1290,300,20,.2);c.save();c.translate(230,1400+h.y);c.rotate(.012*Math.sin(T*1.5));c.scale(.74,.74);pic(c,'uf_n',-440,-1870);
 // взгляд учёной: на планшет, на карту, на зрителя
 const g=kf(T,[[225.2,[.95,0]],[226.0,[.95,0]],[226.12,[.3,.9],eo],[226.95,[.3,.9]],[227.1,[-1,-.15],eo],[229.6,[-1,-.15]],[229.75,[0,.05],eo]]);glUch(c,g);c.restore();c.restore();c.restore()}
// мир исследования: ряды парт до горизонта, впереди трое
const RYD=[];{let q=7;for(let r=0;r<8;r++){const n=13+r*2,s=.84-.085*r;for(let i=0;i<n;i++){q=(q*37+11)%101;RYD.push([4560+(i-(n-1)/2)*(640-54*r)+(r%2?130:0),1520-r*330+r*r*13,s,(q+i*3)%8,r])}}}
function s41b(c,T){bel(c);const A=[4560,330,.322],B=TR.map(([x,i])=>[x+[700,790,1010][i],1310,.80]),o1=io(u(T,232.02,232.62)),o2=io(u(T,234.62,235.16)),o3=io(u(T,236.0,236.56)),sd=u(T,230.0,232.0);let m=[A[0],A[1]+40*(1-sd),A[2]*(1+.045*sd)];if(o1>0)m=naezd(m,B[0],o1);if(o2>0)m=[lerp(B[0][0],B[1][0],o2),1310,.80*(1-.16*Math.sin(Math.PI*o2))];if(o3>0)m=[lerp(B[1][0],B[2][0],o3),1310,.80*(1-.16*Math.sin(Math.PI*o3))];const rz=[[232.62,234.62],[235.16,236.0],[236.56,238.2]].find(q=>T>=q[0]&&T<q[1]);if(rz)m[2]*=1+.03*(T-rz[0]);else if(T>=234.62&&T<235.16)m[2]*=1+.06*(1-o2);else if(T>=236.0&&T<236.56)m[2]*=1+.0252*(1-o3);
 c.save();kam(c,...m);
 const al=T<232.7?1-ss(u(m[2],.36,.66)):0;if(al>0)for(const [x,y,s,n,r] of [...RYD].reverse()){const t=230.0+.13*r+hash(x*.01+r)*.35-.1,k=back(u(T,t,t+.2),1.5);if(k<=0)continue;const im=IMG['um_'+n],w=im.width/.42*s,h=im.height/.42*s;c.save();c.globalAlpha=al;c.translate(x,y);c.scale(k,k);c.drawImage(im,-w/2,-h,w,h);c.restore()}
 TR.forEach(([x,i,n],j)=>{const y=n=='u_1'?720:640,pd=j==0?233.5:j==1?235.52:237.2,k=T-pd;c.save();uchenik(c,n,x,y,1,T,{gl:j==0&&T>233.0&&T<234.6?[24*ss(u(T,233.2,233.4)),6]:null});c.restore();
  // где лежит телефон
  const P=j==0?[x+725,y+722,150,96]:j==1?[x+945,y+1010,150,165]:[x+1024,y+585,150,96];if(k>0&&m[2]>.5){svet(c,P[0],P[1],260,'255,206,90',.5*(1-.4*u(k,.6,1.4))+.08*Math.sin(T*6));lin_(c,Array.from({length:40},(_,q)=>[P[0]+P[2]*Math.cos(-2+q/36*TAU),P[1]+P[3]*Math.sin(-2+q/36*TAU)]),15,TU,5,false,u(k,0,.32));lin_(c,Array.from({length:40},(_,q)=>[P[0]+P[2]*Math.cos(-2+q/36*TAU),P[1]+P[3]*Math.sin(-2+q/36*TAU)]),9,'#ff5a4e',5,false,u(k,0,.32));const o={dt:.035,ob:26,col:'#e2433f'},uh=j==0?1-u(T,234.6,234.78):j==1?1-u(T,235.98,236.16):1;c.globalAlpha=uh;if(uh<=0);else if(j<2)bukvy(c,['на столе','в сумке'][j],[x+1280,x+1362][j],[y+750,y+840][j],150,T,pd-.05,o);else{bukvy(c,'в другой',x+1662,y+520,140,T,236.8,o);bukvy(c,'комнате',x+1662,y+670,140,T,237.15,o)}c.globalAlpha=1}});
 c.restore();
 if(o1<1){const k=back(u(T,230.78,231.0),1.6),q=1-ei(u(T,232.0,232.24));if(k>0&&q>0){c.save();c.globalAlpha=q;c.translate(960,150);c.scale(k,k);const n=Math.round(lerp(120,800,eo(u(T,230.7,231.5))));nad(c,'почти '+(n>780?800:n),0,60,190,{al:'center',ob:40});c.restore()}}}
// ---- 42а. Лучше всех справился тот, у кого телефон в другой комнате
const OC=[4,6,11],TR2=[[60,0,'u_1'],[1330,1,'u_2'],[2800,2,'u_3']];
function s42a(c,T){bel(c);const K=242.98,d=T-K,m=naezd([1930,905,.434],[1935,900,.444],u(T,238.1,242.2)),m2=naezd(m,[2880,1040,.575*(1+.02*u(T,243,243.8))],io(u(T,242.3,242.98)));c.save();kam(c,m2[0],m2[1]+(d>0?spr(d,8,12)*12:0),m2[2]);
 bukvy(c,'внимание',1240,60,230,T,239.56,{dt:.04,ob:0});bukvy(c,'память',2680,60,230,T,240.24,{dt:.05,ob:0});if(T>240.0){const k=back(u(T,240.0,240.2),2);c.save();c.translate(2058,-10);c.scale(k,k);nad(c,'+',0,40,200,{al:'center',ob:0,col:'#e2433f'});c.restore()}
 TR2.forEach(([x,i,n],j)=>{const y=n=='u_1'?720:640,wn=j==2&&d>0,h=wn?hop(T,K+.02,46):{y:0};c.save();uchenik(c,n,x,y+h.y,1,T,{gl:wn?[14*ss(u(d,.1,.25)),-26*ss(u(d,.1,.25))]:j<2&&d>.35?[24*ss(u(d,.35,.5)),-8*ss(u(d,.35,.5))]:[3*Math.sin(T*3+j*2),0]});c.restore();
  // стопка галочек растёт: больше всего у того, чей телефон за дверью
  for(let q=0;q<OC[j];q++){const t=238.95+q*(j==2?.165:j==1?.27:.4)+.07*j,k=u(T,t,t+.13);if(k<=0)continue;const X_=x+[-168,-92,-122][j],Y_=1916-q*138+(wn?h.y*.5:0);c.save();c.translate(X_,Y_);c.scale(back(k,1.6),back(k,1.6));c.rotate((hash(q*3+j)-.5)*.09);c.save();c.shadowColor='rgba(74,44,32,.3)';c.shadowBlur=8;c.shadowOffsetY=5;put(c,ugl(-112,-63,224,126,20));c.fillStyle=['#a9c8ff','#ffb0bf','#a8e6a0'][j];c.fill();c.restore();lin_(c,ugl(-112,-63,224,126,20),7,TU,q,true);galka(c,0,4,1.95,k);c.restore()}});
 if(d>-.3){const p=u(T,K-.26,K),X_=3270,Y_=lerp(-900,398,p*p)+(d>0?-70*Math.abs(Math.sin(u(d,0,.34)*Math.PI)):0);svet(c,X_,Y_+60,620,'255,214,90',.5*u(d,0,.2));c.save();c.translate(X_,Y_);c.rotate(d>0?.05*sprs(d,2.4,4):.1);c.scale(.96,.96);pic(c,'kubok',-195,-203,390,406);c.restore();konf(c,T,K,X_,420,34,{v:1500,sh:1.6});shtr(c,X_,Y_,260,390,14,0,TAU,u(d,0,.28),16,4)}
 c.restore()}
// ---- 42б. «Даже выключенный телефон на столе мешал»
function s42b(c,T){bel(c);const [x,y]=[0,0],d=T-245.86,gt=ss(u(T,244.3,244.5))*(1-ss(u(T,244.95,245.1)))+ss(u(T,245.42,245.56)),m=naezd([505,428,1.27],[545,404,1.35],ss(u(T,244.0,245.9)));c.save();kam(c,m[0],m[1]+(d>0?spr(d,8,12)*4:0),m[2]);
 uchenik(c,'u_1',x,y,1,T,{gl:[24*gt,3*gt]});lin_(c,[[450,738],[474,762],[522,704]],8,'#35b55f',4,false,u(T,243.86,244.06));const F=[728,734];
 // телефон лежит экраном вниз и молчит, но от него тянется дымка желаний
 const dr=T>244.3?Math.sin(T*40)*1.2*gt:0;svet(c,F[0],F[1]-20,230,'160,120,255',.34*u(T,244.2,244.7)+.1*Math.sin(T*5));
 for(let i=0;i<6;i++){const t0=244.24+i*.29,k=u(T,t0,t0+1.25);if(k<=0||k>=1)continue;const kx=F[0]+lerp(0,10,k)+30*Math.sin(k*7+i),ky=F[1]-40-k*230;c.save();c.globalAlpha=Math.min(1,k*5)*(1-ei(k));c.translate(kx+dr,ky);c.rotate(.2*Math.sin(k*6+i));c.scale(.44+.3*k,.44+.3*k);if(i%3==0)znachok(c,12,{});else if(i%3==1)serd(c,0,0,2.2,1,'#ff4d6d');else znachok(c,13,{});c.restore()}
 // нить от зрачков к телефону и сорванная галочка
 if(gt>0){c.save();c.beginPath();c.rect(-2000,-2000,6000,6000);c.ellipse(508,342,150,128,0,0,TAU);c.clip('evenodd');c.setLineDash([12,12]);c.lineDashOffset=-T*60;c.lineWidth=5;c.strokeStyle='#8a5cff';c.globalAlpha=gt;for(const q of [[440,344],[558,369]]){c.beginPath();c.moveTo(q[0]+14,q[1]+8);c.quadraticCurveTo(q[0]+190,q[1]+90,F[0]-16,F[1]-28);c.stroke()}c.restore()}
 if(d>-.06){const k=u(d,0,.24);lin_(c,[[424,768],[540,712]],13,TU,7,false,k);lin_(c,[[424,768],[540,712]],7.5,'#e2433f',7,false,k)}
 c.restore()}
const PL=[[203.25,'s37',s37,[...SLT,...SLD,...KT('kot_tel1'),'v_ped','ogon_n']],[209.62,'s38',s38,[...KT('z_kof'),'v_kr1','d_nast','ogon_n']],[217.28,'s39',s39,[...SLT,...SLD,'stol_sverhu','lapa_kota','golova_kota']],[225.22,'s41a',s41a,['uf_n','zru_l','zru_r','v_tehas']],[230.0,'s41b',s41b,['uf_1','uf_2','uf_3',...Array.from({length:8},(_,i)=>'um_'+i)]],[238.08,'s42a',s42a,['uf_1','uf_2','uf_3','kubok']],[243.78,'s42b',s42b,['uf_1',...SLT,...SLD]]];
module.exports={glUch,PL,uchenik,galka,golova,chasy4,pauza};
