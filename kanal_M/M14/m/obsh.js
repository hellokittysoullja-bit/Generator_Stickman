// общее для М12
const DD='/home/user/library_M/dvizhok/';const Z=require(DD+'shapka.js');const K=require(DD+'kukla'),KR=require(DD+'krup'),A2=require(DD+'aktery'),I=require(DD+'igra2'),PE=require(DD+'perehody'),MO=require(DD+'montazh'),MI=require(DD+'mikro'),V1=require(DD+'veshi1'),V2=require(DD+'veshi2'),V3=require(DD+'veshi3'),S1=require(DD+'mesta1'),S2=require(DD+'mesta2'),VA=require(DD+'vau');
const L=require(DD+'lib');const {X,Q,W,H,INK,PAPER,clamp,lerp,rnd,ln,g,bx,el,sh,li,pl,limb,snd}=Z;
const sm=x=>{x=clamp(x);return x*x*(3-2*x)},gorb=(T,t,d)=>{const u=(T-t)/d;return u<0||u>1?0:Math.sin(u*Math.PI)},okn=(T,a,b,m=.12)=>sm((T-a)/m)*(1-sm((T-b)/m)),bk=(T,t,d=.35)=>{const u=clamp((T-t)/d);if(T<t)return 0;const s=1.7,v=u-1;return 1+v*v*((s+1)*v+s)};
const po=o=>Object.assign(X[X.length-1],o);
const plan=(t,tr,f,o={})=>{Q(t,tr,f);po({cam:0,fon:'komnata',...o})};
const vk=(c,x,y,z,f)=>{c.save();c.translate(960,540);c.scale(z,z);c.translate(-x,-y);f();c.restore()};
const put=(T,A)=>{let i=0;while(i+1<A.length&&A[i+1][0]<=T)i++;const a=A[i],b=A[i+1];if(!b||T<a[0])return a.slice(1);const p=sm((T-a[0])/(b[0]-a[0]));return a.slice(1).map((v,j)=>lerp(v,b[j+1],p))};
const nad=(c,s,x,y,k,T,t,o={})=>{const p=o.srazu?1:bk(T,t,.3);if(p<=0)return;if(o.t1&&T>o.t1)return;c.save();c.translate(x,y);c.scale(p,p);c.rotate(o.r||0);const f=`${k}px ${L.fam(o.f||'Sh')}`;c.font=f;c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';c.lineWidth=k*.2;c.strokeStyle=INK;c.strokeText(s,0,0);c.fillStyle=o.col||'#fff';c.fillText(s,0,0);c.restore()};
const A=(c,T,S,o)=>I.akt(c,T,S,{zhizn:1,...o});
A2.PER.pravdom={...A2.PER.pravyy};delete A2.PER.pravdom.ryuk;delete A2.PER.pravdom.nadT;
A2.PER.pravruk={...A2.PER.pravdom,cl:{...A2.PER.pravyy.cl,ho:'#5E86A0',hd:'#4F738A',je:'#454E60'}};
A2.PER.ryzhgen={...A2.PER.ryzhiy,cl:{...A2.PER.zhenih.cl,telo:A2.PER.ryzhiy.cl.telo}};
A2.PER.levust={...A2.PER.levyy,cl:{...A2.PER.levyy.cl,ho:'#8F8C88',hd:'#7C7975'}};
A2.PER.bosyoma={...A2.PER.syoma,cl:{golyi:1,shorty:1,je:'#C9584A',ob:'bos'},hat:A2.SHAP.akula};
A2.PER.akulyoma={...A2.PER.syoma,hat:A2.SHAP.akula};
const {sin,cos,PI,abs,max,min,floor}=Math;
// половина экрана с косым краем; граница живая
const pan=(c,x0,x1,nk,q,f)=>{if(x1<=x0)return;c.save();c.beginPath();c.moveTo(x0+nk,-10);c.lineTo(x1+nk,-10);c.lineTo(x1-nk,1090);c.lineTo(x0-nk,1090);c.closePath();c.clip();const m=(clamp(x0,0,W)+clamp(x1,0,W))/2;c.translate(m,540);c.scale(q[2],q[2]);c.translate(-q[0],-q[1]);f(c);c.restore()};
const cherta=(c,x,nk,w=14)=>{c.save();c.beginPath();c.moveTo(x+nk,-20);c.lineTo(x-nk,1100);c.lineWidth=w+14;c.strokeStyle=INK;c.stroke();c.lineWidth=w;c.strokeStyle='#FFF9EC';c.stroke();c.restore()};
const dva=(c,k,qL,qR,fL,fR,nk=34)=>{const x=k*W;pan(c,-200,x,nk,qL,fL);pan(c,x,W+200,nk,qR,fR);cherta(c,x,nk)};
// фото, которое левый так и не повесил: v 0 изнанка, 1 лицо
const foto=(c,x,y,k,T,o={})=>{const v=o.v||0,p=o.pyl||0,s=Math.max(.04,abs(cos(v*PI)));g(c,x,y,k,()=>{c.save();c.scale(s,1);if(v<.5){bx(c,-105,-170,210,165,'#A97B4C',11,3);bx(c,-86,-152,172,128,'#C39A68',5,4);li(c,[[-86,-152],[86,-24]],6,5,'#A97B4C');li(c,[[-50,-140],[0,-122],[50,-140]],4,6);g(c,28,-66,1,()=>{bx(c,-42,-28,84,56,'#F2D65C',4,8);ln(c,'повесить!',0,2,19,'#C4553F','center')},-.09);if(p>0){c.globalAlpha=min(1,p);sh(c,[[-108,-170],[-70,-184],[-20,-176],[40,-190],[108,-172],[104,-160],[-104,-160]],'#D9D4C9',5,9);if(p>.5)for(let i=0;i<3;i++)li(c,[[104-i*16,-168],[104,-150+i*18]],2.5,i,'#EDEBE4')}}
 else{bx(c,-105,-170,210,165,'#8A5F36',11,3);c.save();c.beginPath();c.rect(-88,-153,176,131);c.clip();c.fillStyle='#8FC3D6';c.fillRect(-90,-160,180,140);c.fillStyle='#8FA765';c.fillRect(-90,-60,180,50);A2.kto(c,'ryzhiy',40,108,300,30,{ot:'stoit',lico:'smeh'},{ten:0});A2.kto(c,'levyy',-38,118,300,30,{ot:'stoit',lico:'radost'},{ten:0});c.restore()}c.restore()},o.r||0)};
const kv=(c,T,st,god,svet,ger,o={})=>S1.kvart(c,T,{st,god,svet,geroi:(c,T)=>{if((st=='lev'||god==0)&&!o.bezfoto)foto(c,2045,1012,1,T,{pyl:god/3,r:.05});ger&&ger(c,T)}});
const dom=(c,T,p,o)=>{const[x,y,z]=S1.domkam(p);vk(c,x+(o.dx||0),y+(o.dy||0),z*(o.dz||1),()=>S1.dom5(c,T,{z,...o}))};
const SID=(x=1560,o={})=>({x,y:1010,h:760,nachalo:{ot:'sidit_rovno',hy:-385},...o});
// рой желаний вокруг точки
const ROY=[(c,k)=>g(c,0,90,k*.5,()=>V2.chehol(c,0,0,1,L.TT.v,{v:0})),(c,k)=>g(c,0,60,k*.75,()=>V2.banka(c,0,0,1,L.TT.v,{})),(c,k)=>g(c,0,40,k,()=>{el(c,0,-20,88,52,'#C58A4A',10,3);for(let i=-1;i<2;i++)li(c,[[i*44-14,-54],[i*44+14,-8]],8,i,'#F3E3C2')}),(c,k)=>g(c,0,40,k*.9,()=>{bx(c,-62,-74,124,104,'#7E8FB0',10,5);li(c,[[62,-54],[104,-40],[96,-2],[62,6]],13,3)}),(c,k)=>g(c,0,0,k*.9,()=>{['#4C8A54','#F3EEE2','#C9584A'].forEach((q,i)=>{c.fillStyle=q;c.fillRect(-84+i*56,-56,57,112)});bx(c,-84,-56,168,112,'rgba(0,0,0,0)',10,4);ln(c,'ciao',0,4,56,INK,'center')}),(c,k)=>g(c,0,70,k*.62,()=>V2.kraski(c,0,0,1,L.TT.v,{v:1}))];
const roy=(c,x,y,rx,ry,T,t0,n=6,k=1,o={})=>{for(let i=0;i<n;i++){const p=bk(T,t0+i*(o.sh??.22),.35);if(p<=0)continue;const a=i/n*6.283+T*(o.w??.35);g(c,x+cos(a)*rx,y+sin(a)*ry,p,()=>ROY[i%6](c,k),sin(T*2+i)*.12)}};
const mir=(w=W)=>({mir:[0,0,w,H]});
module.exports={ROY,roy,L,DD,Z,K,KR,A2,I,PE,MO,MI,V1,V2,V3,S1,S2,VA,L,sm,gorb,okn,bk,po,plan,vk,put,nad,A,pan,cherta,dva,foto,kv,dom,SID,mir};
