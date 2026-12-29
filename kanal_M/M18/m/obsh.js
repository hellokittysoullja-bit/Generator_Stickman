// ОБЩЕЕ М18 «Почему ты не можешь жить без фонового шума»: формат как у Дани — один кремовый лист, герой играет; комнаты и целые картинки — из библиотеки
const DD='/home/user/library_M/dvizhok/';const J=require(DD+'igraem.js');const Z=J.Z,L=J.L;
const A2=require(DD+'aktery'),I=require(DD+'igra2'),MI=require(DD+'mikro'),MO=require(DD+'montazh'),K=J.K,KR=J.KR,FO=require(DD+'foto.js');
const V1=require(DD+'veshi1.js'),V2=require(DD+'veshi2.js'),V3=require(DD+'veshi3.js'),KV=require(DD+'kv.js');
const {X,W,H,INK,PAPER,Y,G,R,RT,clamp,lerp,rnd,ln,g,bx,el,sh,li,pl,limb,snd}=Z;const {sin,cos,PI,abs,min,max,floor,ceil}=Math;
const {sm,bk,list,svet,geroy,makush,stena,stol,stul,kreslo,vk,lampa,nout}=J;const ris=FO.ris,strel=FO.strel,rr=FO.rr;
const okn=(T,a,b,m=.12)=>sm((T-a)/m)*(1-sm((T-b)/m)),gorb=(T,t,d)=>{const u=(T-t)/d;return u<0||u>1?0:sin(u*PI)},ud=(T,t,n=9,z=7)=>T<t?0:sin((T-t)*n*4)*Math.exp(-(T-t)*z);
// план: f(c,T,начало)
const P=(t,tr,f,o={})=>{X.push({t,tr,f:(c,T)=>f(c,T,t),cam:0,fon:'komnata',...o,kamo:{mir:[-18,-10,1938,1090],...(o.kamo||{})}})};
// картинка целиком с камерой (как в М19)
const F=(t,tr,n,kam,o={})=>{if(!Array.isArray(kam[0])){const[a,b,z,a2,b2,z2]=kam;kam=[[t,a,b,z],[t+(o.d||9),a2,b2,z2,'lin']]}const{na,...q}=o;X.push({t,tr,f:(c,T)=>{ris(c,n);na&&na(c,T,t)},cam:0,fon:'komnata',kam,kamo:{mir:[0,0,1920,1080]},...q})};
const put=(T,A)=>{let i=0;while(i+1<A.length&&A[i+1][0]<=T)i++;const a=A[i],b=A[i+1];if(!b||T<a[0])return a.slice(1);const p=sm((T-a[0])/(b[0]-a[0]));return a.slice(1).map((v,j)=>lerp(v,b[j+1],p))};
const nad=(c,s,x,y,k,T,t,o={})=>{if(o.t1&&T>o.t1)return;J.nad(c,s,x,y,k,T,t,o)};
const NA=A2.SHAP.naushniki;                                     // наушники на голову: {hat:NA}
const syoma=(c,T,S,o={},sv)=>geroy(c,T,S,o,sv);
const mama=(c,T,S,o={},sv)=>geroy(c,T,S,{kto:'mama',...o},sv),ofi=(c,T,S,o={},sv)=>geroy(c,T,S,{kto:'zhenih',...o},sv),ryzh=(c,T,S,o={},sv)=>geroy(c,T,S,{kto:'ryzhiy',...o},sv),boss=(c,T,S,o={},sv)=>geroy(c,T,S,{kto:'nachalnik',...o},sv);
const BRAT={cl:{ho:'#B4564A',hd:'#93402F',je:'#3E4A5C'},hat:A2.SHAP.shapka_vyaz};
const vz=(t,x,y)=>[t,'смотрит',x,y];
const SID={ot:'sidit_rovno',hy:-385};
const PISH={...SID,lean:.3,gol:.24,gx:10,rR:[330,-650],lR:1,kR:'kul',rL:[236,-640],lL:1,kL:'rest',lico:'sosred'};
// сидит и печатает: лапы на столе перед ним
const PECH={...SID,lean:.16,gol:.08,rR:[330,-640],lR:1,kR:'rest',rL:[250,-630],lL:1,kL:'rest',lico:'sosred'};
const pech=(t,d,X_=300,Y_=-640)=>[t,'печатает',X_,Y_,{d}];
const ruchka=c=>{K.lin(c,[[-26,60],[46,-108]],30,1);K.lin(c,[[-22,52],[44,-104]],14,1,'#E8B94A');K.lin(c,[[-26,60],[-34,78]],10,2)};
const strelka=(c,A,B,o={})=>{const a=Math.atan2(B[1]-A[1],B[0]-A[0]),m=[(A[0]+B[0])/2+(o.gn||0)*sin(a),(A[1]+B[1])/2-(o.gn||0)*cos(a)];const a2=Math.atan2(B[1]-m[1],B[0]-m[0]);for(const[w,q]of[[o.w||30,INK],[(o.w||30)*.5,o.col||'#F2C84B']]){c.lineWidth=w;c.strokeStyle=q;c.lineCap=c.lineJoin='round';c.beginPath();c.moveTo(...A);c.quadraticCurveTo(...m,...B);c.stroke();c.beginPath();c.moveTo(B[0]+cos(a2+2.5)*56,B[1]+sin(a2+2.5)*56);c.lineTo(...B);c.lineTo(B[0]+cos(a2-2.5)*56,B[1]+sin(a2-2.5)*56);c.stroke()}};
const luchi=(c,x,y,T,n,r0,r1,col,a=.5)=>{c.save();c.globalAlpha=a;c.fillStyle=col;c.translate(x,y);c.rotate(T*.25);for(let i=0;i<n;i++){c.rotate(2*PI/n);c.beginPath();c.moveTo(-r0*.12,-r0);c.lineTo(r0*.12,-r0);c.lineTo(r1*.13,-r1);c.lineTo(-r1*.13,-r1);c.fill()}c.restore()};
const SIL=Z.createCanvas(W,H);const siluet=(c,f,col,a=1)=>{const q=SIL.getContext('2d'),m=c.getTransform();q.setTransform(1,0,0,1,0,0);q.globalCompositeOperation='source-over';q.globalAlpha=1;q.clearRect(0,0,W,H);q.setTransform(m.a,m.b,m.c,m.d,m.e,m.f);f(q);q.setTransform(1,0,0,1,0,0);q.globalAlpha=1;q.globalCompositeOperation='source-in';q.fillStyle=col;q.fillRect(0,0,W,H);q.globalCompositeOperation='source-over';c.save();c.setTransform(1,0,0,1,0,0);c.globalAlpha=a;c.drawImage(SIL,0,0);c.restore()};
// призрак: фигура полупрозрачная и холодная (мысль, которая пришла в комнату)
const PR=Z.createCanvas(W,H);const prizrak=(c,f,a=.8,col='rgba(96,120,190,.42)')=>{const q=PR.getContext('2d'),m=c.getTransform();q.setTransform(1,0,0,1,0,0);q.globalCompositeOperation='source-over';q.globalAlpha=1;q.clearRect(0,0,W,H);q.setTransform(m.a,m.b,m.c,m.d,m.e,m.f);f(q);q.setTransform(1,0,0,1,0,0);q.globalAlpha=1;q.globalCompositeOperation='source-atop';q.fillStyle=col;q.fillRect(0,0,W,H);q.globalCompositeOperation='source-over';c.save();c.setTransform(1,0,0,1,0,0);c.globalAlpha=a;c.drawImage(PR,0,0);c.restore()};
const lapa=(c,A,B,o={})=>{const w=o.w||74,a=Math.atan2(B[1]-A[1],B[0]-A[0]),M1=[lerp(A[0],B[0],.72),lerp(A[1],B[1],.72)];for(const[q,cc]of[[w+22,INK],[w-4,o.meh||'#3B383B']])li(c,[M1,B],q,1,cc);g(c,B[0],B[1],1,()=>{el(c,w*.2,0,w*.72,w*.62,o.meh||'#3B383B',11,2,12);for(const q of[-.3,.02,.34])li(c,[[w*.5,q*w],[w*.86,q*w*1.05]],8,3)},a);for(const[q,cc]of[[w+34,INK],[w+10,o.ruk||'#A6A29E']])li(c,[A,M1],q,4,cc);g(c,M1[0],M1[1],1,()=>bx(c,-14,-(w+44)/2,34,w+44,o.man||'#918D89',10,5),a)};
const tma=(c,a,col='#0B1024')=>{if(a<=0)return;c.save();c.globalAlpha=a;c.fillStyle=col;c.fillRect(-900,-900,W+1800,H+1800);c.restore()};
const zhir=(c,s,x,y,k,col=INK,o={})=>{c.save();c.translate(x,y);c.rotate(o.r||0);c.font=`${k}px ${o.f||'OnB'}`;c.textAlign=o.al||'center';c.textBaseline='middle';if(o.ob){c.lineJoin='round';c.lineWidth=k*o.ob;c.strokeStyle=o.obc||INK;c.strokeText(s,0,0)}c.fillStyle=col;c.fillText(s,0,0);c.restore()};
// танец: позы по кругу
const TA=[{ot:'vboki',lean:.14,gol:-.1,lico:'radost'},{ot:'vboki',lean:-.12,gol:.12,lico:'vostorg'},{ot:'ruki_vverh',lico:'vostorg'},{ot:'ruki_vverh',lean:-.14,lico:'radost'}];
const tan=(t0,n=14,st=.3,f=0)=>[...Array(n)].map((_,i)=>[t0+i*st,'поза',TA[(i+f)%4],{d:st*.6}]);
// створка: падает сверху, внутри своя сцена; X — середина, w — ширина; f рисует мир, (fx,fy,fz) — куда смотрит
const stvorka=(c,T,t,x,w,fx,fy,fz,f,o={})=>{const p=bk(T,t,.34);if(p<=0)return;const h=o.h||988,y=lerp(-1150,o.y??46,p);snd('uda:niz',t+.17,-4);c.save();c.translate(x,y+h/2);c.rotate((o.r||0)+ud(T,t+.2,6,9)*.02);c.translate(-w/2,-h/2);rr(c,14,18,w,h,30);c.fillStyle='rgba(60,40,20,.3)';c.fill();rr(c,0,0,w,h,30);c.save();c.clip();c.translate(w/2,h/2);c.scale(fz,fz);c.translate(-fx,-fy);f();c.restore();rr(c,0,0,w,h,30);c.lineWidth=26;c.strokeStyle='#FFFDF4';c.stroke();rr(c,-13,-13,w+26,h+26,40);c.lineWidth=10;c.strokeStyle=INK;c.stroke();c.restore()};
// карточка с номером и картинкой
const karta=(c,x,y,k,n,f,r=0,o={})=>g(c,x,y,k,()=>{rr(c,-128,-170,270,360,26);c.fillStyle='rgba(60,40,20,.28)';c.fill();rr(c,-140,-186,280,372,26);c.fillStyle=o.col||'#FFFDF4';c.fill();c.lineWidth=14;c.strokeStyle=INK;c.stroke();rr(c,-120,-166,240,332,16);c.lineWidth=6;c.strokeStyle=o.kr||'#E8B94A';c.stroke();f&&f(c);el(c,-104,-150,46,46,o.kr||'#E8B94A',10,3,12);zhir(c,String(n),-104,-147,56,'#fff',{ob:.2})},r);
// рабочее место: стул, герой, стол перед ним (как в М20)
const stolP=(c,x,y,w,k,F,o={})=>{bx(c,x,y,w,30*k,'#C9985A',11*Math.sqrt(k),2);bx(c,x+16*k,y+30*k,w-32*k,150*k,'#A87440',10*Math.sqrt(k),3);for(const q of [x+24*k,x+w-50*k])bx(c,q,y+180*k,26*k,F-y-180*k,'#5E5A58',9*Math.sqrt(k),4)};
const mesto=(c,T,S,x,y,h,o={})=>{const k=h/800,ro=((A2.PER[(o.g||{}).kto]||{}).rost)||1;S=S.map(e=>e[1]==='печатает'?[e[0],e[1],x+e[2]*h/1430,y+e[3]*h/1430,e[4]]:e);stul(c,x-5*k,y,.95*k);const s=geroy(c,T,S,{x,y,h:h/ro,nachalo:o.nach||PISH,ten:0,...(o.g||{})},o.sv);stolP(c,x+128*k,y-358*k,(o.w||420)*k,k,y);if(o.list!==0)pl(c,[[x+190*k,y-372*k],[x+400*k,y-380*k],[x+420*k,y-362*k],[x+205*k,y-356*k]],'#FFFDF4',7,5);return s};
const SPIT={...SID,lean:.86,gol:.34,gx:10,rL:[230,-520],rR:[470,-560],lL:1,lR:1,kL:'rest',kR:'rest',lico:'hrapit'};
const B=require('./veshi18.js');
Object.assign(globalThis,{DD,J,Z,L,K,KR,A2,I,MI,MO,V1,V2,V3,KV,FO,X,W,H,INK,PAPER,Y,G,R,RT,clamp,lerp,rnd,ln,g,bx,el,sh,li,pl,limb,snd,sin,cos,PI,abs,min,max,floor,ceil,sm,bk,list,svet,geroy,makush,stena,stol,stul,kreslo,vk,lampa,nout,ris,strel,rr,okn,gorb,ud,P,F,put,nad,NA,syoma,mama,ofi,ryzh,boss,BRAT,vz,SID,PISH,PECH,pech,ruchka,strelka,luchi,siluet,prizrak,lapa,tma,zhir,stolP,mesto,SPIT,TA,tan,stvorka,karta,B});
module.exports={X,Z};
