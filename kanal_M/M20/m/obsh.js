// ОБЩЕЕ М20: кладём всё нужное сценам в глобальные имена — p1…p8 пишутся без шапок
const DD='/home/user/library_M/dvizhok/';const J=require(DD+'igraem.js');const Z=J.Z,L=J.L;
const A2=require(DD+'aktery'),I=require(DD+'igra2'),MI=require(DD+'mikro'),MO=require(DD+'montazh'),K=J.K,KR=J.KR;
const V=require('./veshi20.js'),M=require('./mesta20.js'),P_=require('./lyudi.js');
const {X,Q,W,H,INK,PAPER,Y,G,R,RT,clamp,lerp,rnd,ln,g,bx,el,sh,li,pl,limb,snd}=Z;const {sin,cos,PI,abs,min,max,floor}=Math;
const {sm,bk,list,svet,geroy,makush,stena,stol,stul,kreslo,vk}=J;
const okn=(T,a,b,m=.12)=>sm((T-a)/m)*(1-sm((T-b)/m)),gorb=(T,t,d)=>{const u=(T-t)/d;return u<0||u>1?0:sin(u*PI)};
// план: f(c,T,начало)
const P=(t,tr,f,o={})=>{X.push({t,tr,f:(c,T)=>f(c,T,t),cam:0,fon:'komnata',...o})};
const put=(T,A)=>{let i=0;while(i+1<A.length&&A[i+1][0]<=T)i++;const a=A[i],b=A[i+1];if(!b||T<a[0])return a.slice(1);const p=sm((T-a[0])/(b[0]-a[0]));return a.slice(1).map((v,j)=>lerp(v,b[j+1],p))};
// надпись белая с обводкой; t1 — до какого времени
const nad=(c,s,x,y,k,T,t,o={})=>{if(o.t1&&T>o.t1)return;J.nad(c,s,x,y,k,T,t,o)};
const syoma=(c,T,S,o={},sv)=>geroy(c,T,S,o,sv);
const {ba,ded,uch,prep,st,sekund,BL}=P_;const mal=P_.syoma;
const vz=(t,x,y)=>[t,'смотрит',x,y];
const SID={ot:'sidit_rovno',hy:-385};
const PISH={...SID,lean:.3,gol:.24,gx:10,rR:[330,-650],lR:1,kR:'kul',rL:[236,-640],lL:1,kL:'rest',lico:'sosred'};
const ruchka=c=>{K.lin(c,[[-26,60],[46,-108]],30,1);K.lin(c,[[-22,52],[44,-104]],14,1,'#E8B94A');K.lin(c,[[-26,60],[-34,78]],10,2)};
// лапа пишет строку за строкой у точки X,Yq
const pisat=(t,X,Yq,d=20,w=110)=>[t,'тянет лапу',q=>[X+((q*.95)%1)*w+sin(q*31)*6,Yq+cos(q*27)*5],{d}];
const sekV=(c,T,o)=>(c2)=>sekund(c2,o.x??14,o.y??-118,o.k??.86,T,o);
// секундомер в лапе бабушки, циферблатом к зрителю над кулаком
const chasy=o=>(c,T)=>sekund(c,o.x??20,o.y??-128,o.k??.9,T,typeof o.v=='function'?{...o,v:o.v(T)}:o);
const stolP=(c,x,y,w,k,F,o={})=>{bx(c,x,y,w,30*k,'#C9985A',11*Math.sqrt(k),2);bx(c,x+16*k,y+30*k,w-32*k,150*k,'#A87440',10*Math.sqrt(k),3);for(const q of[x+24*k,x+w-50*k])bx(c,q,y+180*k,26*k,F-y-180*k,'#5E5A58',9*Math.sqrt(k),4)};
const mesto=(c,T,who,S,x,y,h,o={})=>{const k=h/800;stul(c,x-5*k,y,.95*k);const s=who(c,T,S,{x,y,h,nachalo:o.nach||PISH,ten:0},o.sv);stolP(c,x+128*k,y-358*k,(o.w||420)*k,k,y);if(o.list!==0)pl(c,[[x+190*k,y-372*k],[x+400*k,y-380*k],[x+420*k,y-362*k],[x+205*k,y-356*k]],'#FFFDF4',7,5);return s};
// подпрыгнул, но хвост не ёршиком
const PRYG={d:1,k:[[.0,.05,'r',{uho:.35}],[.02,.08,'m',{sq:.1,hy:46,gy:20,rL:[-160,-480,'otkr',0,-1],rR:[200,-480,'otkr',0,1]}],[.1,.13,'t',{sq:-.09,hy:0,gy:-20,rL:[-320,-1130,'otkr',.3,-1],rR:[350,-1130,'otkr',-.3,1],nL:[-120,10,.5],nR:[110,20,-.3],uho:-.3}],[.43,.06,'m',{sq:.1,hy:40,nL:[-40,0,0],nR:[40,0,0],gy:22}],[.56,.2,'r',{sq:0,hy:16,gy:0,rL:[60,-800,'kul',0,1],rR:[170,-790,'kul',0,1],lean:-.05}]]};
// высокий табурет с подушкой: верх сиденья на h выше пола y
const taburet=(c,x,y,h,w=150,col='#C9584A')=>{for(const q of[-1,1])for(const[l,cc]of[[28,INK],[14,'#A9743F']])li(c,[[x+q*w*.36,y-h+60],[x+q*w*.52,y]],l,3+q,cc);for(const[l,cc]of[[22,INK],[10,'#A9743F']])li(c,[[x-w*.44,y-h*.36],[x+w*.44,y-h*.36]],l,5,cc);bx(c,x-w*.56,y-h+44,w*1.12,28,'#C08A4E',10,5);sh(c,[[x-w*.58,y-h+48],[x-w*.66,y-h+22],[x-w*.5,y-h],[x+w*.5,y-h],[x+w*.66,y-h+22],[x+w*.58,y-h+48]],col,10,6)};
// ребёнок v лет сидит у стола с верхом ty: на табурете, лапы на столе; up — насколько выше обычного
const za=(c,T,v,S,o={})=>{const k=760*PEOPLE.PO[v][0]/800,seat=o.ty+109*k-(o.up??70),x=o.x;if(o.tab!==0)taburet(c,x-2*k,1010,1010-seat,190*k+40,o.pod);return mal(c,T,v,S,{nachalo:SID,ten:0,...o,x,y:seat+249*k},o.sv)};
// лапа крупно: рукав от A, кисть у B
const lapa=(c,A,B,o={})=>{const w=o.w||74,a=Math.atan2(B[1]-A[1],B[0]-A[0]),M1=[lerp(A[0],B[0],.72),lerp(A[1],B[1],.72)];for(const[q,cc]of[[w+22,INK],[w-4,o.meh||'#3B383B']])li(c,[M1,B],q,1,cc);g(c,B[0],B[1],1,()=>{el(c,w*.2,0,w*.72,w*.62,o.meh||'#3B383B',11,2,12);for(const q of[-.3,.02,.34])li(c,[[w*.5,q*w],[w*.86,q*w*1.05]],8,3)},a);for(const[q,cc]of[[w+34,INK],[w+10,o.ruk||'#8F8C88']])li(c,[A,M1],q,4,cc);g(c,M1[0],M1[1],1,()=>bx(c,-14,-(w+44)/2,34,w+44,o.man||'#7E7B78',10,5),a)};
// силуэт одним цветом: тень на стене, фигура в темноте
const SIL=Z.createCanvas(W,H);const siluet=(c,f,col,a=1)=>{const q=SIL.getContext('2d'),m=c.getTransform();q.setTransform(1,0,0,1,0,0);q.globalCompositeOperation='source-over';q.globalAlpha=1;q.clearRect(0,0,W,H);q.setTransform(m.a,m.b,m.c,m.d,m.e,m.f);f(q);q.setTransform(1,0,0,1,0,0);q.globalAlpha=1;q.globalCompositeOperation='source-in';q.fillStyle=col;q.fillRect(0,0,W,H);q.globalCompositeOperation='source-over';c.save();c.setTransform(1,0,0,1,0,0);c.globalAlpha=a;c.drawImage(SIL,0,0);c.restore()};
// бег на месте: ноги мелькают; x и поворот задаёт сцена
const begS=(t,n,lico='radost')=>[...Array(n)].map((_,i)=>[t+i*.075,'поза',i%2?{ot:'bezhit',nL:[190,-60,-.2],nR:[-170,-70,.7],lico}:{ot:'bezhit',lico},{d:.055}]);
const strelka=(c,A,B,o={})=>{const a=Math.atan2(B[1]-A[1],B[0]-A[0]),m=[(A[0]+B[0])/2+(o.gn||0)*sin(a),(A[1]+B[1])/2-(o.gn||0)*cos(a)];const a2=Math.atan2(B[1]-m[1],B[0]-m[0]);for(const[w,q]of[[o.w||30,INK],[(o.w||30)*.5,o.col||'#F2C84B']]){c.lineWidth=w;c.strokeStyle=q;c.lineCap=c.lineJoin='round';c.beginPath();c.moveTo(...A);c.quadraticCurveTo(...m,...B);c.stroke();c.beginPath();c.moveTo(B[0]+cos(a2+2.5)*56,B[1]+sin(a2+2.5)*56);c.lineTo(...B);c.lineTo(B[0]+cos(a2-2.5)*56,B[1]+sin(a2-2.5)*56);c.stroke()}};
const luchi=(c,x,y,T,n,r0,r1,col,a=.5)=>{c.save();c.globalAlpha=a;c.fillStyle=col;c.translate(x,y);c.rotate(T*.25);for(let i=0;i<n;i++){c.rotate(2*PI/n);c.beginPath();c.moveTo(-r0*.12,-r0);c.lineTo(r0*.12,-r0);c.lineTo(r1*.13,-r1);c.lineTo(-r1*.13,-r1);c.fill()}c.restore()};
Object.assign(globalThis,{DD,J,Z,L,K,KR,A2,I,MI,MO,V,M,X,Q,W,H,INK,PAPER,Y,G,R,RT,clamp,lerp,rnd,ln,g,bx,el,sh,li,pl,limb,snd,sin,cos,PI,abs,min,max,floor,sm,bk,list,svet,geroy,makush,stena,stol,stul,kreslo,vk,okn,gorb,P,put,nad,syoma,mal,ba,ded,uch,prep,st,sekund,BL,vz,SID,PISH,ruchka,pisat,chasy,stolP,mesto,strelka,luchi,PRYG,siluet,begS,taburet,za,lapa,PEOPLE:P_});
module.exports={X,Z};
