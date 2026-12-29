// node render.js frames out.png t...   |  node render.js seg out.mp4 f0 f1  |  node render.js sfx
const L=require('./lib'),{X,END,corner}=require(process.env.MD+'/story.js');const {createCanvas,W,H,clamp,io,eo}=L;const {spawn}=require('child_process');const fs=require('fs');
const FPS=30,TD={L:.4,R:.4,U:.4,D:.4,zoom:.34,white:.34,iris:.34,page:.55,chas:.6,shvab:.62,skvoz:.6,pult:.36,cut:0};
const A=createCanvas(W,H),B=createCanvas(W,H),O=createCanvas(W,H),M=createCanvas(W,H),O2=createCanvas(W,H);const PH=createCanvas(W*2,H),QH=createCanvas(W*2,H),PV=createCanvas(W,H*2),QV=createCanvas(W,H*2);const cv=c=>c.getContext('2d');
const SM=createCanvas(W/4,H/4),SN=createCanvas(W/4,H/4);
const RL=cv(A),NG={addColorStop(){}},NO=()=>{},PX=new Proxy({},{get:(_,k)=>k=='measureText'?s=>RL.measureText(s):/^create/.test(k)?()=>NG:typeof RL[k]=='function'?NO:RL[k],set:(_,k,v)=>{if(k=='font')RL.font=v;return true}});
function draw(cn,i,T){L.TT.v=T;const c=cv(cn);c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.filter='none';c.fillStyle='#7E8570';c.fillRect(0,0,W,H);c.save();const x=X[i],e=(X[i+1]||{t:END}).t,p=clamp((T-x.t)/Math.max(1.2,e-x.t));if(x.cam!==0){const z=i%3==2?1.034-.03*p:1.002+.032*p;c.translate(W/2,H/2);c.scale(z,z);c.translate(-W/2,-H/2)}x.f(c,T);c.restore()}
// смаз вдоль движения: усреднение сдвинутых копий
function smear(dst,src,dx,dy,n){const c=cv(dst);c.setTransform(1,0,0,1,0,0);for(let k=0;k<n;k++){c.globalAlpha=1/(k+1);const q=(k/(n-1)-.5);c.drawImage(src,dx*q,dy*q)}c.globalAlpha=1}
function zblur(c,src,z,amt){let P=src,Q=M;const N=O2;let a=amt/2;const dr=(g,im,s)=>g.drawImage(im,W/2-W*s/2,H/2-H*s/2,W*s,H*s);let f=1;
 for(let q=0;q<6&&a>.0006;q++){const g=cv(Q);g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;dr(g,P,f);g.globalAlpha=.5;dr(g,P,f*(1+a));g.globalAlpha=1;const old=P;P=Q;Q=old===src?O2:old;a/=2}
 c.globalAlpha=1;dr(c,P,z)}
function frame(T){let i=0;while(i+1<X.length&&X[i+1].t<=T)i++;
 // переход сидит вокруг склейки: 40% до, 60% после
 let j=-1;for(const q of [i,i+1]){const x=X[q];if(!x||q==0||!TD[x.tr])continue;const d=TD[x.tr];if(T>=x.t-d*.4&&T<x.t+d*.6){j=q;break}}
 const c=cv(O);c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;
 if(j<0){draw(O,i,T);if(i==0&&T<.2){c.globalAlpha=1-T/.2;c.fillStyle='#fff';c.fillRect(0,0,W,H);c.globalAlpha=1}}
 else{const x=X[j],d=TD[x.tr],p=clamp((T-x.t+d*.4)/d),k=x.tr;
  if('LRUD'.includes(k)){const e=io(p),v=(io(p+.5/FPS/d)-io(p-.5/FPS/d))*.95;const s={L:[-1,0],R:[1,0],U:[0,-1],D:[0,1]}[k];draw(A,j-1,T);draw(B,j,T);const hz=k=='L'||k=='R';let P=hz?PH:PV,Q=hz?QH:QV;const g=cv(P);const fwd=k=='L'||k=='U';const o1=fwd?0:1,o2=fwd?1:0;g.globalAlpha=1;g.drawImage(A,hz?W*o1:0,hz?0:H*o1);g.drawImage(B,hz?W*o2:0,hz?0:H*o2);
   let d0=v*(hz?W:H)/2;for(let q=0;q<7&&d0>.6;q++){d0/=1;const h=cv(Q),dd=d0/2;h.globalAlpha=1;h.drawImage(P,hz?-dd:0,hz?0:-dd);h.globalAlpha=.5;h.drawImage(P,hz?dd:0,hz?0:dd);h.globalAlpha=1;[P,Q]=[Q,P];d0/=2}
   const off=fwd?-e:e-1;c.drawImage(P,hz?off*W:0,hz?0:off*H)}
  else if(k=='page'||k=='chas'||k=='shvab'||k=='skvoz'||k=='pult')L.TRN(k,c,A,B,p,()=>{draw(A,j-1,T);draw(B,j,T)},T,x);
  else if(k=='iris'){draw(A,j-1,T);draw(B,j,T);const m=cv(M);const r=eo(p)*1150+8;c.drawImage(A,0,0);m.setTransform(1,0,0,1,0,0);m.globalCompositeOperation='source-over';m.clearRect(0,0,W,H);const g=m.createRadialGradient(W/2,H/2,Math.max(0,r-70),W/2,H/2,r);g.addColorStop(0,'#000');g.addColorStop(1,'rgba(0,0,0,0)');m.fillStyle=g;m.fillRect(0,0,W,H);m.globalCompositeOperation='source-in';m.drawImage(B,0,0);m.globalCompositeOperation='source-over';c.drawImage(M,0,0)}
  else{const h=.42,fl=k=='white';if(p<h){const u=p/h;draw(A,j-1,T);zblur(c,A,1+u*u*.55,.03+.22*u,12);c.globalAlpha=(fl?1:.55)*Math.pow(u,2.2);c.fillStyle='#fff';c.fillRect(0,0,W,H)}else{const u=(p-h)/(1-h);draw(B,j,T);const z=1-(1-eo(u))*.14;zblur(c,B,1.0+(1-eo(u))*.22,.10*(1-eo(u))+.0001,8);c.globalAlpha=(fl?1:.62)*Math.pow(1-u,1.6);c.fillStyle='#fff';c.fillRect(0,0,W,H)}c.globalAlpha=1}}
 if(corner){c.save();corner(c,T);c.restore()}
 return O}
(async()=>{await L.load();const [,,cmd,out,...a]=process.argv;
 if(cmd=='frames'){const n=a.length,cols=Math.min(4,n),tw=480,th=270;const G=createCanvas(cols*tw,Math.ceil(n/cols)*th),g=G.getContext('2d');a.forEach((t,i)=>{g.drawImage(frame(+t),(i%cols)*tw,Math.floor(i/cols)*th,tw-4,th-4);g.fillStyle='#e00';g.font='20px IntL';g.fillText(t,(i%cols)*tw+6,Math.floor(i/cols)*th+260)});fs.writeFileSync(out,G.toBuffer('image/png'));if(L.miss.size)console.log('нет картинок:',[...L.miss].join(' '))}
 else if(cmd=='full'){fs.writeFileSync(out,frame(+a[0]).toBuffer('image/png'))}
 else if(cmd=='seg'){const f0=+a[0],f1=+a[1];const ff=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',`${W}x${H}`,'-r',''+FPS,'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','medium','-crf','16','-threads','2',out],{stdio:['pipe','inherit','inherit']});const t0=Date.now();
  for(let f=f0;f<f1;f++){const im=frame(f/FPS).data();if(!ff.stdin.write(Buffer.from(im)))await new Promise(r=>ff.stdin.once('drain',r));if((f-f0)%300==299)console.log(out.split('/').pop(),f-f0+1,((Date.now()-t0)/(f-f0+1)).toFixed(0)+' мс/кадр')}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log('ok',out)}
 else if(cmd=='sfx'){for(let i=0;i<X.length;i++){const e=(X[i+1]||{t:END}).t;const c=PX;for(let q=X[i].t;q<e-.02;q+=.07){L.TT.v=q;c.setTransform(1,0,0,1,0,0);X[i].f(c,q)}X[i].f(c,e-.02)}const s=[...L.sfx.values()];X.forEach((x,i)=>{if(i&&x.tr!='cut')s.push({k:'tr_'+({L:'push',R:'push',U:'push',D:'push'}[x.tr]||x.tr),t:x.t,g:0})});s.sort((a,b)=>a.t-b.t);fs.writeFileSync(out,JSON.stringify(s));const n={};s.forEach(q=>n[q.k]=(n[q.k]||0)+1);console.log(n)}
})();
