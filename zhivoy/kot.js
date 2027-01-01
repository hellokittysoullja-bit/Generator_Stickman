'use strict';
// Кот — жёсткий рисунок: едет, наклоняется, подпрыгивает целиком. Гнутся только хвост, кончики ушей и пламя;
// зрачки и лапа с кружкой — отдельные детали. Каждый кадр рисуется один раз: никаких двойных контуров от смаза.
const E=require('./osnova.js'),{GlobalFonts}=require('./holst.js'),{GLAZ,NABOR,load,kesh}=require('./sloy.js');
// пока рисуется размытая сцена позади ведущего, кот из неё уходит: FL.bezk 0…1 — насколько он уже растаял
const FL={bezk:0},prozr=n=>FL.bezk>0&&(!NABOR[n]||NABOR[n].p=='koty')?1-FL.bezk:1;
const {createCanvas,W,H,TAU,clamp,lerp,u,ss,eo,ei,io,back,spr,sprs,hash,noise,kf,IMG,POZ,cx,zt,base,gnut,smes,migk,veki,pravka,ogon,dym,lin_,put}=E,R=Math.PI/180,PAD=44;
for(const n of [400,600,800])GlobalFonts.registerFromPath(__dirname+'/shrift/Ruka'+n+'.ttf','Ruka'+n);
// уменьшенные копии рисунка: мелкие ступени тоже нужны — экран на 3840 точек в комнате виден строчкой в 420
const MIP=kesh({});function mip(n,s){const im=IMG[n];if(!im)throw Error('не загружен '+n);let k=1;for(const l of [.75,.5,.36,.25,.18,.125])if(l>=s*.98)k=l;if(k==1)return im;const q=n+'@'+k;if(!MIP[q]){let src=im,g=1;while(g>k){g=Math.max(k,g*.62);const c=createCanvas(Math.max(1,Math.round(im.width*g)),Math.max(1,Math.round(im.height*g))),x=cx(c);x.imageSmoothingQuality='high';x.drawImage(src,0,0,c.width,c.height);src=c}MIP[q]=src}return MIP[q]}
function pic(c,n,x=0,y=0,w,h,a){const im=IMG[n];if(!im)throw Error(`слой «${n}» не загружен: добавь его в sloi этой сцены (или проверь имя в library/nabor/opis.json)`);w=w??im.width;h=h??im.height;const m=mip(n,Math.abs(w)/im.width*zt(c));c.save();if(a!=null)c.globalAlpha*=a;if(E.UCH.SR&&c.canvas===E.UCH.K&&c.globalAlpha>.6){const t=c.getTransform();E.UCH.SR.push([n,t.a*w/im.width,t.b*w/im.width,t.c*h/im.height,t.d*h/im.height,t.a*x+t.c*y+t.e,t.b*x+t.d*y+t.f])}c.imageSmoothingQuality='high';c.drawImage(m,x,y,w,h);c.restore()}
// часть слоя: sx,sy,sw,sh — в его точках
function kus(c,n,sx,sy,sw,sh,x,y,w,h){const im=IMG[n],m=mip(n,w/sw*zt(c)),k=m.width/im.width;c.imageSmoothingQuality='high';c.drawImage(m,sx*k,sy*k,sw*k,sh*k,x,y,w,h)}
const psev=(n,ot,P={})=>{POZ[n]={...POZ[ot],...P}};
// ведущий (kot_ved) собран из тела и жёсткой головы на шее: gr — наклон головы в радианах. Остальные позы — один рисунок.
// учёт для проверки: когда UCH.KT — список, сюда пишется, на сколько точек кот, его хвост, уши и пламя вышли за край кадра (proverka.py).
// В картинке целиком (kartiny) кот — только часть слоя: там считаются тёмные клетки хвоста и ушей; ночная картинка тёмная вся, её не судим
const KL={};function kletki(n,nm,P){if(KL[nm])return KL[nm];const im=IMG[nm],q=128/im.width,b=createCanvas(128,Math.round(im.height*q)),x=cx(b);x.imageSmoothingQuality='high';x.drawImage(im,0,0,b.width,b.height);const d=x.getImageData(0,0,b.width,b.height).data,L=[],kart=NABOR[n]&&NABOR[n].p=='kartiny',
  O=[...(P.hv?[[P.hv.c,P.hv.r]]:[]),...(P.ushi||[]).map(e=>[e.c,e.r])],vn=(X,Y)=>O.some(([c,r])=>((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2<1.1),sv=i=>d[i]*.3+d[i+1]*.59+d[i+2]*.11;let t=0;for(let i=0;i<128;i++)if(sv(i*4)<110&&d[i*4+3]>200)t++;
  for(let j=0;j<b.height;j++)for(let i=0;i<128;i++){const k=(j*128+i)*4,X=(i+.5)/q,Y=(j+.5)/q;if(d[k+3]>110&&(!kart||t<80&&sv(k)<95&&vn(X,Y)))L.push([X,Y])}return KL[nm]=L}
function uchk(c,n,nm,P,og){const m=c.getTransform(),e=(x,y)=>[m.a*x+m.c*y+m.e,m.b*x+m.d*y+m.f],X=[],Y=[],L=kletki(n,nm,P);let v=0;if(!L.length)return;for(const [a,b] of L){const [x,y]=e(a,b);X.push(x);Y.push(y);if(x<0||x>W||y<0)v++}const min=A=>A.reduce((a,b)=>Math.min(a,b),1e9),max=A=>-min(A.map(q=>-q)),r={n,lev:-min(X),prav:max(X)-W,verh:-min(Y),niz:max(Y)-H,rost:max(Y)-min(Y),dolya:+(v/L.length).toFixed(3)};if(og){const [x,y]=e(og[0],og[1]),h=og[2]*Math.hypot(m.a,m.b);r.og=Math.max(h*.28-x,x+h*.28-W,h-y)}E.UCH.KT.push(r)}
// кот: x,y — опора; s — масштаб; r — наклон целиком; zr — сдвиг зрачков [x,y] или по глазам [[x,y],[x,y]]; hv, uh — добавки хвосту и ушам в градусах; og — огонёк
function kot(c,n,o){const P=POZ[n],T=o.T,q=P.q||.4,pr_=prozr(n);if(pr_<=0)return;if(pr_<1)o={...o,a:(o.a??1)*pr_};if(P.telo)kot(c,P.telo,{...o,zr:null,ml:null,nad:null});const nm=o.zr?n+'_bz':n,im=IMG[nm];if(!im)throw Error('нет позы '+nm);const z=zt(c)*o.s,k=[.25,.36,.5,.75,1].find(l=>l>=z*.92)||1,B=base(nm,k),K=[];
 if(P.hv)K.push({k:'hv',p:P.hv.p,L:P.hv.L,c:P.hv.c,r:P.hv.r,m:.55,a:((o.hv||0)+(o.hvz??.85)*(2.6*Math.sin(T*1.9+q*9)+1.4*noise(T*.9,q*7+1)))*R*(P.hv.z||1)});
 (P.ushi||[]).forEach((e,i)=>{const f=2.2+hash(q*31+i)*2.2,p0=(T+hash(q*17+i*3)*f)%f,tw=p0<.26?Math.sin(p0/.26*TAU)*(1-p0/.26)*4:0;K.push({k:'rot',p:e.p,c:e.c,r:e.r,m:.4,a:clamp(((o.uh&&o.uh[i])||0)+tw,-(P.um||5),P.um||5)*R})});
 const m=P.glaza&&o.ml?migk(T,o.ml):0;let pr=null;
 if(o.zr||m>.02)pr=pravka(B,k,[...(o.zr?GLAZ[n]:[]),...(m>.02?P.glaza:[])],x=>{if(o.zr)GLAZ[n].forEach((e,i)=>{const d=Array.isArray(o.zr[0])?o.zr[i]:o.zr;x.save();x.beginPath();x.ellipse(e[0],e[1],e[2]+1,e[3]+1,e[4],0,TAU);x.clip();x.drawImage(IMG['zr_'+n],d[0],d[1]);x.restore()});if(m>.02)veki(x,n,P,m)});
 const G=gnut(B,B.S,K,k,pr),dy=1+(o.dyh??1)*.0042*Math.sin(T*2.4+q*6);c.save();if(o.a!=null)c.globalAlpha*=o.a;c.translate(o.x,o.y);if(o.r)c.rotate(o.r);c.scale(o.s*(o.fl?-1:1)*(o.sx||1)*dy,o.s*(o.sy||1)*dy);if(o.gr&&P.sheya){c.translate(P.sheya[0]-P.ax,P.sheya[1]-P.ay);c.rotate(o.gr);c.translate(-P.sheya[0],-P.sheya[1])}else c.translate(-P.ax,-P.ay);if(o.pod&&!P.telo)o.pod(c);if(E.UCH.SR&&c.canvas===E.UCH.K&&c.globalAlpha>.6){const t=c.getTransform();E.UCH.SR.push([nm,t.a,t.b,t.c,t.d,t.e,t.f])}if(E.UCH.KT&&c.canvas===E.UCH.K&&(o.a??1)>.5)uchk(c,n,nm,P,o.og&&P.hv?[P.hv.o[0]+(P.hv.ox||0),P.hv.o[1]+14,(P.ogh||o.og.h)*im.height]:null);c.imageSmoothingQuality='high';c.drawImage(G,-PAD,-PAD,B.w/k,B.h/k);
 if(o.og&&P.hv){const p=P.hv.o,d=smes(K,p[0],p[1]);ogon(c,p[0]+d[0]+(P.hv.ox||0),p[1]+d[1]+(P.ogdy??o.og.dy??14),(P.ogh||o.og.h)*im.height,T,o.og.st||'n',{q:q*9,sloy:P.plamya,...o.og})}if(o.nad)o.nad(c);c.restore()}
// подскок при смене позы: целиком, почти без сжатия
const hop=(T,t0,h=24)=>({y:-h*Math.max(0,sprs(T-t0,1.8,7)),sy:1-.02*spr(T-t0,3.2,8),sx:1+.012*spr(T-t0,3.2,8)});
const bel=c=>{c.fillStyle='#fff';c.fillRect(0,0,W,H)};
const svet=(c,x,y,r,col,a)=>{if(a<=0)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(.55,`rgba(${col},${a*.38})`);g.addColorStop(1,`rgba(${col},0)`);c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2)};
// тень под предметом: тёплая, без синевы
const ten=(c,x,y,rx,ry,a=.3)=>{c.save();c.globalCompositeOperation='multiply';c.translate(x,y);c.scale(1,ry/rx);const g=c.createRadialGradient(0,0,rx*.2,0,0,rx);g.addColorStop(0,`rgba(112,98,96,${a})`);g.addColorStop(.7,`rgba(130,116,112,${a*.6})`);g.addColorStop(1,'rgba(150,138,134,0)');c.fillStyle=g;c.fillRect(-rx,-rx,rx*2,rx*2);c.restore()};
// штрихи удара: уходят целыми чёрточками — короче четверти длины не бывают и гаснут прозрачностью, поэтому точек-мусора после удара нет
const shtr=(c,x,y,r0,r1,n,a0,a1,k_,w=8,q=1,col='#1d1716')=>{const k=k_/.85;if(k<=0||k>=1)return;const e=eo(k),w_=w*(1-.35*k);c.save();c.globalAlpha*=Math.min(1,(1-k)*3.2);for(let i=0;i<n;i++){const a=lerp(a0,a1,n>1?i/(n-1):.5),L=(r1-r0)*(.75+.5*hash(i+q)),s=r0+L*Math.max(0,e*1.1-.35),f=r0+L*e;if(f-s<6)continue;lin_(c,[[x+Math.cos(a)*s,y+Math.sin(a)*s],[x+Math.cos(a)*f,y+Math.sin(a)*f]],w_,col,i+q)}c.restore()};
// рисунок с мягкой тенью на столе (вид сверху); vys — насколько поднят над столом
function nadst(c,n,x,y,r,s,o={}){const im=IMG[n],w=o.w??im.width,h=o.h??im.height,v=o.vys||0,z=zt(c);c.save();c.shadowColor=`rgba(74,44,32,${(o.a??.34)*(1-.35*v)})`;c.shadowBlur=(12+34*v)*z;c.shadowOffsetX=(8+34*v)*z;c.shadowOffsetY=(14+70*v)*z;c.translate(x,y);c.rotate(r);c.scale(s*(o.fl?-1:1),s);pic(c,n,-(o.px??w/2),-(o.py??h/2),w,h);if(o.nad){c.shadowColor='transparent';o.nad(c)}c.restore()}
module.exports={...E,FL,GLAZ,psev,load,pic,kus,kot,hop,bel,svet,ten,shtr,nadst,mip,R};
