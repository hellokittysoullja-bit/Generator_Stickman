'use strict';
// Переходы между сценами. В ролике: PER: [[секунда склейки, вид, {…}], …]. Обе сцены живут, пока идёт переход.
// Общие поля: d — длина (по умолчанию у вида), do_ — доля длины до склейки (.55), zv — звук (пишется в zvuki.json).
//   tolchok  новая сцена выталкивает старую: kuda 'l','r','u','d'
//   naezd    влетаем в точку x,y старой сцены и оказываемся в новой
//   krug     новая открывается кругом из точки x,y
//   razrez   старую разрезают наискось, половины разъезжаются: ug — наклон
//   list     новая прилетает листом бумаги и ложится поверх: ot 'r','l','u','d'
//   stranica старая переворачивается, как лист блокнота
//   dveri    старая раскрывается двумя створками
//   klyaksa  чернильная клякса заливает старую, в ней проступает новая: x,y
//   klubok   клубок катится через кадр и разматывает новую сцену: kuda 'l','r'
//   lapa     лапа кота смахивает старую сцену: kuda 'l','r'
//   obryv    бумага рвётся сверху вниз: x — где
//   rasfokus сцена расплывается и собирается в новую
const E=require('./mir.js'),{createCanvas,W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,hash,noise,cx,lin_,put,pic,krP,TU,IMG}=E;
const DL={tolchok:.42,naezd:.44,krug:.46,razrez:.46,list:.5,stranica:.56,dveri:.46,klyaksa:.56,klubok:.6,lapa:.56,obryv:.56,rasfokus:.5},SLOI={klubok:['sg_klubok1'],lapa:['lapa_dl']};
const okno=p=>{const o=p[2]||{},d=o.d||DL[p[1]];if(!d)throw Error('нет перехода '+p[1]);const q=o.do_??.55;return[p[0]-d*q,p[0]+d*(1-q)]};
const A=createCanvas(W,H),B=createCanvas(W,H),V=createCanvas(W,H);
// смаз: среднее нескольких положений, резких двойных контуров нет
const smaz=(c,n,f)=>{for(let i=0;i<n;i++){c.save();c.globalAlpha=1/(i+1);f(i/(n-1||1)-.5);c.restore()}};
// край бумаги: неровная линия от a до b
const kray=(a,b,am,q,n=26)=>Array.from({length:n+1},(_,i)=>{const k=i/n,x=lerp(a[0],b[0],k),y=lerp(a[1],b[1],k),L=Math.hypot(b[0]-a[0],b[1]-a[1])||1,s=am*(noise(i*.9,q)+.5*noise(i*2.3,q+5));return[x-(b[1]-a[1])/L*s,y+(b[0]-a[0])/L*s]});
const ten=(c,r,a,f)=>{c.save();c.shadowColor=`rgba(60,40,34,${a})`;c.shadowBlur=r;c.shadowOffsetY=r*.35;f();c.restore()};
const vid={
 tolchok(c,k,o,dk){const e=io(k),v=Math.abs(io(clamp(k+dk))-e),q=o.kuda||'l',X=q=='l'?-1:q=='r'?1:0,Y=q=='u'?-1:q=='d'?1:0,n=Math.max(1,Math.min(7,Math.round(v*18)));smaz(c,n,j=>{const s=clamp(e+j*v*.6);c.drawImage(A,X*W*s,Y*H*s);c.drawImage(B,X*W*(s-1),Y*H*(s-1))});
  const p=X?(X<0?W*(1-e):W*e):(Y<0?H*(1-e):H*e);c.globalAlpha=1-v*4>0?1:.8;if(k>.02&&k<.98)lin_(c,X?[[p,-20],[p,H+20]]:[[-20,p],[W+20,p]],9,TU,3)},
 naezd(c,k,o,dk){const x=o.x??W/2,y=o.y??H/2,m=.52,vt=k>=m,q=vt?u(k,m,1):u(k,0,m),z=vt?1+.55*Math.pow(1-q,2.4):1+2.2*q*q*q,dz=vt?.5*(1-q):.62*q,n=dz>.05?6:1;c.fillStyle='#fff';c.fillRect(0,0,W,H);const X=vt?W/2:x,Y=vt?H/2:y;smaz(c,n,j=>{const s=z*(1+j*dz*.34);c.translate(X,Y);c.scale(s,s);c.translate(-X,-Y);c.drawImage(vt?B:A,0,0)})},
 krug(c,k,o){const x=o.x??W/2,y=o.y??H/2,R=Math.hypot(Math.max(x,W-x),Math.max(y,H-y))+30,r=R*(k<.24?.16*back(u(k,0,.24),1.6):lerp(.16,1,ei(u(k,.24,1))*.55+.45*ss(u(k,.24,1))));c.drawImage(A,0,0);const P=krP(x,y,1,64).map(([a,b],i)=>{const s=r*(1+.012*noise(i%64*.7,4));return[x+(a-x)*s,y+(b-y)*s]});c.save();put(c,P);c.clip();c.drawImage(B,0,0);c.restore();if(r>4)lin_(c,P,13,TU,2,true)},
 razrez(c,k,o){const g=o.ug??-.22,dx=H*g/1,p=u(k,0,.3),e=io(u(k,.26,1)),cx_=o.x??W/2,L=[[cx_-dx/2,-20],[cx_+dx/2,H+20]];c.drawImage(B,0,0);for(const s of [-1,1]){ten(c,34,.34*(1-e*.6),()=>{c.translate(s*W*.62*e,s*-40*e);c.save();const P=s<0?[[-60,-20],...L,[-60,H+20]]:[L[0],[W+60,-20],[W+60,H+20],L[1]];put(c,P);c.fillStyle='#fff';c.fill();c.restore();c.shadowColor='transparent';c.save();put(c,P);c.clip();c.drawImage(A,0,0);c.restore();if(p>0)lin_(c,L,10,TU,4,false,s<0?p:p)})}},
 list(c,k,o){const q=o.ot||'r',e=eo5(k),d=1-e,X=q=='r'?1:q=='l'?-1:0,Y=q=='d'?1:q=='u'?-1:0;c.drawImage(A,0,0);c.fillStyle=`rgba(40,30,34,${.22*e})`;c.fillRect(0,0,W,H);c.translate(W/2+X*W*1.15*d,H/2+Y*H*1.2*d);c.rotate((X||.6)*.16*d);const z=lerp(1.06,1,ss(k));c.scale(z,z);ten(c,70,.5,()=>{c.fillStyle='#fff';c.fillRect(-W/2,-H/2,W,H)});c.drawImage(B,-W/2,-H/2);if(k<.97)lin_(c,[[-W/2,-H/2],[W/2,-H/2],[W/2,H/2],[-W/2,H/2]],10,TU,3,true)},
 stranica(c,k,o){const e=ss(k),x=W*(1-e*1.25)+W*.02;c.drawImage(B,0,0);if(e>=1)return;const sh=c.createLinearGradient(x,0,x+260,0);sh.addColorStop(0,'rgba(50,36,34,.42)');sh.addColorStop(1,'rgba(50,36,34,0)');c.fillStyle=sh;c.fillRect(Math.max(0,x),0,W,H);
  // лист заворачивается: слева ещё лежит, правый край накручивается валиком
  const r=130*Math.sin(Math.PI*clamp(e*1.05)),L=kray([x,-10],[x-60*Math.sin(Math.PI*e),H+10],5,6);c.save();put(c,[[-20,-20],...L,[-20,H+20]]);c.clip();c.drawImage(A,0,0);c.restore();
  const K=[...L,[x-60*Math.sin(Math.PI*e)+r*1.5,H+10],[x+r*1.7,-10]];ten(c,40,.4,()=>{put(c,K);c.fillStyle='#fdfbf6';c.fill()});const g=c.createLinearGradient(x-20,0,x+r*1.7,0);g.addColorStop(0,'rgba(120,96,86,.34)');g.addColorStop(.4,'rgba(255,255,255,0)');g.addColorStop(1,'rgba(120,96,86,.30)');put(c,K);c.fillStyle=g;c.fill();lin_(c,K,8,TU,5,true)},
 dveri(c,k){const e=io(k);c.drawImage(B,0,0);for(const s of [-1,1]){const w=W/2*(1-e);if(w<4)continue;c.save();ten(c,40,.4,()=>{c.fillStyle='#fff';c.fillRect(s<0?0:W-w,0,w,H)});c.drawImage(A,s<0?0:W/2,0,W/2,H,s<0?0:W-w,0,w,H);c.fillStyle=`rgba(50,36,40,${.34*e})`;c.fillRect(s<0?0:W-w,0,w,H);const x=s<0?w:W-w;lin_(c,[[x,-10],[x,H+10]],10,TU,3);c.restore()}},
 klyaksa(c,k,o){const x=o.x??W/2,y=o.y??H/2,R=Math.hypot(Math.max(x,W-x),Math.max(y,H-y))*1.28,bl=(r,q)=>Array.from({length:97},(_,i)=>{const a=i/96*TAU,s=r*(1+.13*Math.sin(a*5+q)+.08*Math.sin(a*9-q*2)+.05*Math.sin(a*14+q));return[x+Math.cos(a)*s,y+Math.sin(a)*s]}),r1=R*eo(u(k,0,.62)),r2=R*ss(u(k,.3,1));c.drawImage(A,0,0);put(c,bl(r1,1));c.fillStyle=o.col||'#26222b';c.fill();for(let i=0;i<9;i++){const a=i*2.4,f=r1*(1.12+.2*hash(i)),s=(16+26*hash(i*3))*(1-u(k,.5,.8));if(s<2)continue;c.beginPath();c.arc(x+Math.cos(a)*f,y+Math.sin(a)*f,s,0,TAU);c.fill()}if(r2>2){c.save();put(c,bl(r2,2.2));c.clip();c.drawImage(B,0,0);c.restore()}},
 klubok(c,k,o){const s=o.kuda=='r'?1:-1,R=230,x=s>0?lerp(-R*1.3,W+R*1.3,ss(k)):lerp(W+R*1.3,-R*1.3,ss(k)),y=H*.62;c.drawImage(A,0,0);const L=kray([x-30*s,-20],[x+30*s,H+20],9,3);c.save();put(c,s>0?[[-20,-20],...L,[-20,H+20]]:[[W+20,-20],...L,[W+20,H+20]]);c.clip();c.drawImage(B,0,0);c.restore();lin_(c,L,9,TU,3);const P=[];for(let i=0;i<=40;i++){const q=i/40;P.push([x-s*q*W*1.1,y+R*.62+46*Math.sin(q*13)*Math.min(1,q*5)])}lin_(c,P,22,TU,4);lin_(c,P,13,'#ef7f86',4);c.save();c.translate(x,y);c.rotate(s*ss(k)*W/R*.9);const im=IMG.sg_klubok1,w=R*2;pic(c,'sg_klubok1',-w/2,-w*im.height/im.width/2,w,w*im.height/im.width);c.restore()},
 lapa(c,k,o){const s=o.kuda=='r'?1:-1,e=ss(u(k,.12,.94)),x=s>0?lerp(-260,W+420,e):lerp(W+260,-420,e);c.drawImage(A,0,0);const L=kray([x-s*70,-20],[x-s*150,H+20],14,5);c.save();put(c,s>0?[[-20,-20],...L,[-20,H+20]]:[[W+20,-20],...L,[W+20,H+20]]);c.clip();c.drawImage(B,0,0);c.restore();if(k>.1)lin_(c,L,9,TU,3);const im=IMG.lapa_dl,h=1150,w=h*im.width/im.height;c.save();c.translate(x,H*.40+120*Math.sin(Math.PI*e));c.rotate(s*lerp(-.32,.34,e));ten(c,44,.4,()=>pic(c,'lapa_dl',-w/2,-120,w,h));c.restore()},
 obryv(c,k,o){const x=o.x??W/2,p=ss(u(k,0,.42)),e=io(u(k,.3,1)),L=kray([x-70,-20],[x+90,H+20],24,o.q||7,44),n=Math.max(2,Math.ceil(L.length*p)),N=L.slice(0,n);c.drawImage(e>0?B:A,0,0);if(e<=0){lin_(c,N,16,'#fff',5);lin_(c,N,6,TU,5);return}for(const s of [-1,1]){c.save();c.translate(s*W*.6*e,120*e*e);c.rotate(s*.07*e);const P=s<0?[[-60,-20],...L,[-60,H+20]]:[[W+60,-20],...L,[W+60,H+20]];ten(c,46,.42,()=>{put(c,P.map(q=>q));c.fillStyle='#fff';c.fill()});c.save();put(c,P);c.clip();c.drawImage(A,0,0);c.restore();lin_(c,L.map(q=>[q[0]-s*7,q[1]]),17,'#fffdf8',6);lin_(c,L,5,TU,5);c.restore()}},
 rasfokus(c,k){const vt=k>=.5,q=vt?1-u(k,.5,1):u(k,0,.5),b=26*ss(q),im=vt?B:A,z=1+.05*ss(q);c.fillStyle='#fff';c.fillRect(0,0,W,H);c.translate(W/2,H/2);c.scale(z,z);c.translate(-W/2,-H/2);
  // размытие дёшево: уменьшить, растянуть
  if(b<1){c.drawImage(im,0,0);return}const g=cx(V),m=1/(1+b*.32);g.setTransform(1,0,0,1,0,0);g.imageSmoothingQuality='high';g.clearRect(0,0,W,H);g.drawImage(im,0,0,W*m,H*m);c.imageSmoothingQuality='high';c.filter=`blur(${(b*.55).toFixed(1)}px)`;c.drawImage(V,0,0,W*m,H*m,-6,-6,W+12,H+12);c.filter='none';if(q>.6){c.globalAlpha=(q-.6)*2.2;c.drawImage(vt?A:B,0,0,W,H);c.globalAlpha=1;c.filter=`blur(${(b*.55).toFixed(1)}px)`;c.globalAlpha=1-(q-.6)*1.25;c.drawImage(V,0,0,W*m,H*m,-6,-6,W+12,H+12);c.filter='none'}}};
function kadr(K,p,T,ris){const [a,b]=okno(p),k=u(T,a,b),o=p[2]||{};ris(A,false);ris(B,true);const c=cx(K);c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.filter='none';c.save();vid[p[1]](c,k,o,1/30/(b-a));c.restore()}
module.exports={okno,kadr,vidy:Object.keys(DL),SLOI,DL};
