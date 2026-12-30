'use strict';
// Третья проба. Кот — жёсткий рисунок: едет, наклоняется, подпрыгивает целиком. Гнутся только хвост, кончики ушей и пламя;
// зрачки и лапа с кружкой — отдельные детали. Каждый кадр рисуется один раз: никаких двойных контуров от смаза.
const fs=require('fs'),E=require('../dvig.js');Object.assign(E.POZ,require('../v2/pozy.js'));
const {GlobalFonts,loadImage}=require('/home/user/library_M/dvizhok/node_modules/@napi-rs/canvas');
const {createCanvas,W,H,TAU,clamp,lerp,u,ss,eo,ei,io,back,spr,sprs,hash,noise,kf,IMG,POZ,cx,zt,base,gnut,smes,migk,veki,pre,ogon,dym,lin_,put}=E,R=Math.PI/180,PAD=44,D=__dirname;
for(const n of [400,600,800])GlobalFonts.registerFromPath(D+'/shrift/Ruka'+n+'.ttf','Ruka'+n);
const GDE=['v3/sloi','v2/sloi','sloi','x2'].map(p=>D+'/../'+p).concat(D+'/../../../library/predmety');
async function load(n){if(IMG[n])return;const f=GDE.map(p=>p+'/'+n+'.png').find(p=>fs.existsSync(p));if(!f)throw Error('нет слоя '+n);IMG[n]=await loadImage(f)}
// уменьшенные копии рисунка: мелкие ступени тоже нужны — экран на 3840 точек в комнате виден строчкой в 420
const MIP={};function mip(n,s){const im=IMG[n];if(!im)throw Error('не загружен '+n);let k=1;for(const l of [.75,.5,.36,.25,.18,.125])if(l>=s*.98)k=l;if(k==1)return im;const q=n+'@'+k;if(!MIP[q]){let src=im,g=1;while(g>k){g=Math.max(k,g*.62);const c=createCanvas(Math.max(1,Math.round(im.width*g)),Math.max(1,Math.round(im.height*g))),x=cx(c);x.imageSmoothingQuality='high';x.drawImage(src,0,0,c.width,c.height);src=c}MIP[q]=src}return MIP[q]}
function pic(c,n,x=0,y=0,w,h,a){const im=IMG[n];w=w??im.width;h=h??im.height;const m=mip(n,Math.abs(w)/im.width*zt(c));c.save();if(a!=null)c.globalAlpha*=a;c.imageSmoothingQuality='high';c.drawImage(m,x,y,w,h);c.restore()}
// часть слоя: sx,sy,sw,sh — в его точках
function kus(c,n,sx,sy,sw,sh,x,y,w,h){const im=IMG[n],m=mip(n,w/sw*zt(c)),k=m.width/im.width;c.imageSmoothingQuality='high';c.drawImage(m,sx*k,sy*k,sw*k,sh*k,x,y,w,h)}
const GLAZ=JSON.parse(fs.readFileSync(D+'/sloi/zrachki.json'));
const psev=(n,ot,P={})=>{POZ[n]={...POZ[ot],...P}};psev('led_telo','kot_led',{glaza:null});
// кот: x,y — опора; s — масштаб; r — наклон целиком; zr — сдвиг зрачков [x,y] или по глазам [[x,y],[x,y]]; hv, uh — добавки хвосту и ушам в градусах; og — огонёк
function kot(c,n,o){const P=POZ[n],T=o.T,q=P.q||.4,nm=o.zr?n+'_bz':n,im=IMG[nm];if(!im)throw Error('нет позы '+nm);const z=zt(c)*o.s,k=[.25,.36,.5,.75,1].find(l=>l>=z*.92)||1,B=base(nm,k),K=[];
 if(P.hv)K.push({k:'hv',p:P.hv.p,L:P.hv.L,c:P.hv.c,r:P.hv.r,m:.55,a:((o.hv||0)+(o.hvz??.85)*(2.6*Math.sin(T*1.9+q*9)+1.4*noise(T*.9,q*7+1)))*R*(P.hv.z||1)});
 (P.ushi||[]).forEach((e,i)=>{const f=2.2+hash(q*31+i)*2.2,p0=(T+hash(q*17+i*3)*f)%f,tw=p0<.26?Math.sin(p0/.26*TAU)*(1-p0/.26)*4:0;K.push({k:'rot',p:e.p,c:e.c,r:e.r,m:.4,a:clamp(((o.uh&&o.uh[i])||0)+tw,-5,5)*R})});
 let S=B.S;const m=P.glaza&&o.ml?migk(T,o.ml):0;
 if(o.zr||m>.02){const t=createCanvas(B.w,B.h),x=cx(t);x.drawImage(B.c,0,0);x.scale(k,k);x.translate(PAD,PAD);x.imageSmoothingQuality='high';if(o.zr)GLAZ[n].forEach((e,i)=>{const d=Array.isArray(o.zr[0])?o.zr[i]:o.zr;x.save();x.beginPath();x.ellipse(e[0],e[1],e[2]+1,e[3]+1,e[4],0,TAU);x.clip();x.drawImage(IMG['zr_'+n],d[0],d[1]);x.restore()});if(m>.02)veki(x,n,P,m);S=pre(x.getImageData(0,0,B.w,B.h).data)}
 const G=gnut(B,S,K,k),dy=1+(o.dyh??1)*.0042*Math.sin(T*2.4+q*6);c.save();if(o.a!=null)c.globalAlpha*=o.a;c.translate(o.x,o.y);if(o.r)c.rotate(o.r);c.scale(o.s*(o.fl?-1:1)*(o.sx||1)*dy,o.s*(o.sy||1)*dy);c.translate(-P.ax,-P.ay);if(o.pod)o.pod(c);c.imageSmoothingQuality='high';c.drawImage(G,-PAD,-PAD,B.w/k,B.h/k);
 if(o.og&&P.hv){const p=P.hv.o,d=smes(K,p[0],p[1]);ogon(c,p[0]+d[0]+(P.hv.ox||0),p[1]+d[1]+(o.og.dy??14),o.og.h*im.height,T,o.og.st||'n',{q:q*9,...o.og})}if(o.nad)o.nad(c);c.restore()}
// подскок при смене позы: целиком, почти без сжатия
const hop=(T,t0,h=24)=>({y:-h*Math.max(0,sprs(T-t0,1.8,7)),sy:1-.02*spr(T-t0,3.2,8),sx:1+.012*spr(T-t0,3.2,8)});
const bel=c=>{c.fillStyle='#fff';c.fillRect(0,0,W,H)};
const svet=(c,x,y,r,col,a)=>{if(a<=0)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(.55,`rgba(${col},${a*.38})`);g.addColorStop(1,`rgba(${col},0)`);c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2)};
// тень под предметом: тёплая, без синевы
const ten=(c,x,y,rx,ry,a=.3)=>{c.save();c.globalCompositeOperation='multiply';c.translate(x,y);c.scale(1,ry/rx);const g=c.createRadialGradient(0,0,rx*.2,0,0,rx);g.addColorStop(0,`rgba(112,98,96,${a})`);g.addColorStop(.7,`rgba(130,116,112,${a*.6})`);g.addColorStop(1,'rgba(150,138,134,0)');c.fillStyle=g;c.fillRect(-rx,-rx,rx*2,rx*2);c.restore()};
const shtr=(c,x,y,r0,r1,n,a0,a1,k,w=8,q=1,col='#1d1716')=>{if(k<=0||k>=1)return;const e=eo(k);for(let i=0;i<n;i++){const a=lerp(a0,a1,n>1?i/(n-1):.5),L=(r1-r0)*(.75+.5*hash(i+q)),s=r0+L*Math.max(0,e*1.25-.35),f=r0+L*e;if(f-s<2)continue;lin_(c,[[x+Math.cos(a)*s,y+Math.sin(a)*s],[x+Math.cos(a)*f,y+Math.sin(a)*f]],w*(1-k*.5),col,i+q)}};
// рисунок с мягкой тенью на столе (вид сверху); vys — насколько поднят над столом
function nadst(c,n,x,y,r,s,o={}){const im=IMG[n],w=o.w??im.width,h=o.h??im.height,v=o.vys||0,z=zt(c);c.save();c.shadowColor=`rgba(74,44,32,${(o.a??.34)*(1-.35*v)})`;c.shadowBlur=(12+34*v)*z;c.shadowOffsetX=(8+34*v)*z;c.shadowOffsetY=(14+70*v)*z;c.translate(x,y);c.rotate(r);c.scale(s*(o.fl?-1:1),s);pic(c,n,-(o.px??w/2),-(o.py??h/2),w,h);if(o.nad){c.shadowColor='transparent';o.nad(c)}c.restore()}
// пометка карандашом пишется сама: k 0 … 1
const POM3=JSON.parse(fs.readFileSync(D+'/sloi/pometki.json')),PK={};
function pom3(c,n,x,y,s,k,col=[36,30,30]){if(k<=0)return;const I=POM3[n],f=k*I.n;let P=PK[n];if(!P){const t=createCanvas(I.w,I.h),g=cx(t);g.drawImage(IMG['pom_'+n],0,0);P=PK[n]={d:g.getImageData(0,0,I.w,I.h).data,o:createCanvas(I.w,I.h)}}const g=cx(P.o),id=g.createImageData(I.w,I.h),d=id.data;for(let i=0;i<d.length;i+=4){const a=P.d[i+3];if(!a)continue;const v=clamp((f-P.d[i])/1.6);if(v<=0)continue;d[i]=col[0];d[i+1]=col[1];d[i+2]=col[2];d[i+3]=a*v}g.putImageData(id,0,0);c.imageSmoothingQuality='high';c.drawImage(P.o,x,y,I.w*s,I.h*s)}
module.exports={...E,GLAZ,psev,pom3,load,pic,kus,kot,hop,bel,svet,ten,shtr,nadst,mip,R};
