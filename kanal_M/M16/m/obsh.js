// общее для М16
const DD='/home/user/library_M/dvizhok/';const Z=require(DD+'shapka.js');const K=require(DD+'kukla'),KR=require(DD+'krup'),A2=require(DD+'aktery'),I=require(DD+'igra2'),PE=require(DD+'perehody'),MO=require(DD+'montazh'),MI=require(DD+'mikro'),V1=require(DD+'veshi1'),V2=require(DD+'veshi2'),V3=require(DD+'veshi3'),S1=require(DD+'mesta1'),S2=require(DD+'mesta2'),VA=require(DD+'vau');
const L=require(DD+'lib');const {X,Q,W,H,INK,PAPER,clamp,lerp,rnd,ln,g,bx,el,sh,li,pl,limb,snd}=Z;const {pun,PU}=require('./tolpa');
const sm=x=>{x=clamp(x);return x*x*(3-2*x)},gorb=(T,t,d)=>{const u=(T-t)/d;return u<0||u>1?0:Math.sin(u*Math.PI)},okn=(T,a,b,m=.12)=>sm((T-a)/m)*(1-sm((T-b)/m)),bk=(T,t,d=.35)=>{const u=clamp((T-t)/d);if(T<t)return 0;const s=1.7,v=u-1;return 1+v*v*((s+1)*v+s)};
const po=o=>Object.assign(X[X.length-1],o);
const plan=(t,tr,f,o={})=>{Q(t,tr,f);po({cam:0,fon:'komnata',...o})};
const vk=(c,x,y,z,f)=>{c.save();c.translate(960,540);c.scale(z,z);c.translate(-x,-y);f();c.restore()};
const put=(T,A)=>{let i=0;while(i+1<A.length&&A[i+1][0]<=T)i++;const a=A[i],b=A[i+1];if(!b||T<a[0])return a.slice(1);const p=sm((T-a[0])/(b[0]-a[0]));return a.slice(1).map((v,j)=>lerp(v,b[j+1],p))};
const nad=(c,s,x,y,k,T,t,o={})=>{const p=o.srazu?1:bk(T,t,.3);if(p<=0)return;if(o.t1&&T>o.t1)return;c.save();c.translate(x,y);c.scale(p,p);c.rotate(o.r||0);const f=`${k}px ${L.fam(o.f||'Sh')}`;c.font=f;c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';c.lineWidth=k*.2;c.strokeStyle=INK;c.strokeText(s,0,0);c.fillStyle=o.col||'#fff';c.fillText(s,0,0);c.restore()};
const A=(c,T,S,o)=>I.akt(c,T,S,{zhizn:1,...o});
// отряд: сколько пунктов, шеренгой с шагом, каждый в своей фазе
const otryad=(c,T,x,y,h,n,sh_,o={})=>{for(let j=n-1;j>=0;j--){const i=(o.ids||[...Array(14).keys()])[j];pun(c,i,x-j*sh_,y+((j*7)%3-1)*14,h,T,{f:o.f==null?null:o.f+j*.23,...(o.odin?o.odin(i,j):{})})}};
module.exports={DD,Z,K,KR,A2,I,PE,MO,MI,V1,V2,V3,S1,S2,VA,L,pun,PU,sm,gorb,okn,bk,po,plan,vk,put,nad,A,otryad};
