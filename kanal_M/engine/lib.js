const {createCanvas,loadImage,GlobalFonts}=require('@napi-rs/canvas');const fs=require('fs');const path=require('path');
const W=1920,H=1080,D=path.join(__dirname,'..');
for(const [f,n] of [['comic-relief','Com'],['inter','Int'],['russo-one','Rus']])for(const s of ['cyrillic','latin'])GlobalFonts.registerFromPath(`${__dirname}/${f}-${s}.woff2`,n+(s=='latin'?'L':'C'));
for(const n of ['PixC','PixL'])GlobalFonts.registerFromPath(__dirname+'/ps.ttf',n);
const fam=n=>`${n}C, ${n}L`;
const words=JSON.parse(fs.readFileSync(D+'/words.json'));
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,p)=>a+(b-a)*p;
const io=p=>{p=clamp(p);return p<.5?8*p*p*p*p:1-Math.pow(-2*p+2,4)/2},eo=p=>1-Math.pow(1-clamp(p),3);
const back=p=>{p=clamp(p);const s=2.1;return 1+(s+1)*Math.pow(p-1,3)+s*Math.pow(p-1,2)};
const rnd=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const sfx=new Map();const snd=(k,t,g=0)=>{const q=k+t.toFixed(2);if(!sfx.has(q))sfx.set(q,{k,t:+t.toFixed(3),g})};
const img={};
async function load(){for(const d of ['pic','cut'])for(const f of fs.readdirSync(D+'/'+d))if(f.endsWith('.png')&&f[0]!='_')img[(d=='cut'?'c:':'')+f.slice(0,-4)]=await loadImage(D+'/'+d+'/'+f)}
const miss=new Set();const get=n=>{if(img[n])return img[n];miss.add(n);return null};
let bgC;function bg(c){if(!bgC){bgC=createCanvas(W,H);const b=bgC.getContext('2d');b.fillStyle='#F4E9CD';b.fillRect(0,0,W,H);const g=b.createRadialGradient(W/2,H/2,420,W/2,H/2,1180);g.addColorStop(0,'rgba(120,90,40,0)');g.addColorStop(.6,'rgba(120,90,40,.10)');g.addColorStop(1,'rgba(90,65,25,.36)');b.fillStyle=g;b.fillRect(0,0,W,H)}c.drawImage(bgC,0,0)}
// pop: 0 до момента at, затем выпрыгивает с перелётом
const pop=(T,at,d=.26,s='pop',g=0)=>{if(s)snd(s,at,g);return T<at?0:back((T-at)/d)};
function scene(c,n,T,t0,t1,o={}){const im=get(n);if(!im){c.fillStyle='#a88';c.fillRect(0,0,W,H);c.fillStyle='#000';c.font='60px IntC';c.fillText(n,80,120);return}
 const p=clamp((T-t0+.2)/(t1-t0+.4)),z=lerp(o.z0??1.03,o.z1??1.11,p),fx=o.fx??.5,fy=o.fy??.5;const s=Math.max(W/im.width,H/im.height)*z,w=im.width*s,h=im.height*s;
 let sh=0,sv=0;if(o.shake&&T>=o.shake&&T<o.shake+.4){const k=(1-(T-o.shake)/.4)*16;sh=Math.sin(T*95)*k;sv=Math.cos(T*81)*k}
 c.save();if(o.filter)c.filter=o.filter;c.drawImage(im,-(w-W)*fx+sh,-(h-H)*fy+sv,w,h);c.restore()}
function pose(c,n,x,y,h,T,o={}){const im=get('c:'+n);let k=o.at===undefined?1:pop(T,o.at,.28,o.s===undefined?'pop':o.s);if(!im||k<=0)return;
 const s=h/im.height,w=im.width*s,ph=rnd(x+h)*6;c.save();
 if(o.ground!==0){c.save();c.globalAlpha=.22*clamp(k);c.filter='blur(7px)';c.fillStyle='#3a2a10';c.beginPath();c.ellipse(x,y+2,w*.30,h*.022,0,0,7);c.fill();c.restore()}
 c.translate(x+(o.dx||0),y+(o.dy||0));if(o.flip)c.scale(-1,1);c.rotate((o.rot||0)+Math.sin(T*1.9+ph)*.007);const br=1+Math.sin(T*2.6+ph)*.006;c.scale(k,k*br);
 c.shadowColor='rgba(60,40,10,.30)';c.shadowBlur=12;c.shadowOffsetX=7;c.shadowOffsetY=9;c.globalAlpha=o.a??1;c.drawImage(im,-w/2,-h,w,h);c.restore()}
function icon(c,n,x,y,s,T,at,o={}){const k=pop(T,at,.26,o.s===undefined?'pop':o.s)*(o.k||1);if(k<=0)return;const im=get('c:'+n);c.save();c.translate(x,y);c.rotate((o.rot||0)+Math.sin(T*1.6+x)*.012);c.scale(k,k);
 if(o.circle){c.save();c.shadowColor='rgba(60,40,10,.35)';c.shadowBlur=14;c.shadowOffsetY=8;c.fillStyle=o.circle;c.beginPath();c.arc(0,0,s*.62,0,7);c.fill();c.restore();c.lineWidth=9;c.strokeStyle='#121212';c.stroke()}
 else{c.shadowColor='rgba(60,40,10,.35)';c.shadowBlur=12;c.shadowOffsetX=6;c.shadowOffsetY=9}
 if(im){const q=(o.circle?.82:1)*s/Math.max(im.width,im.height);c.globalAlpha=o.a??1;c.drawImage(im,-im.width*q/2,-im.height*q/2,im.width*q,im.height*q)}
 c.shadowColor='transparent';if(o.x!==undefined&&T>=o.x){snd('hit',o.x,-4);const p=eo((T-o.x)/.18);c.lineCap='round';for(const [lw,col] of [[34,'#121212'],[20,'#FF4B33']]){c.lineWidth=lw;c.strokeStyle=col;const r=s*.5;c.beginPath();c.moveTo(-r,-r);c.lineTo(-r+2*r*clamp(p*2),-r+2*r*clamp(p*2));if(p>.5){c.moveTo(r,-r);c.lineTo(r-2*r*(p*2-1),-r+2*r*(p*2-1))}c.stroke()}}
 c.restore()}
// надпись: белая жирная, чёрная обводка, буквы чуть вразнобой
function text(c,str,x,y,size,T,at,o={}){const k=o.k!==undefined?o.k:pop(T,at,.24,o.s===undefined?'pop':o.s,-3);if(k<=0)return;const L=str.split('\n');c.save();c.translate(x,y);c.rotate(o.rot??(-.018+Math.sin(T*1.1+x)*.004));const sl=1+clamp((T-at)/6)*.05;c.scale(k*sl,k*sl);c.font=`${size}px ${fam('Com')}`;c.textBaseline='middle';c.lineJoin='round';const X=.84,sp=size*.012;
 const g=[];L.forEach((l,li)=>{const ch=[...l],m=ch.map(a=>c.measureText(a).width*X+sp),tw=m.reduce((a,b)=>a+b,0);let px=-tw/2;ch.forEach((a,i)=>{const r=i+li*17+str.length*3;const u=(px+m[i]/2)/(tw||1);g.push([a,px+m[i]/2,(li-(L.length-1)/2)*size*1.02+(rnd(r)-.5)*size*.07-Math.cos(u*3)*size*.05,(rnd(r+9)-.5)*.11,1+(rnd(r+4)-.5)*.10]);px+=m[i]})});
 const each=f=>{for(const [a,gx,gy,ro,sc] of g){if(a==' ')continue;c.save();c.translate(gx,gy);c.rotate(ro);c.scale(X*sc,sc*1.06);const w=c.measureText(a).width;f(a,-w/2);c.restore()}};
 c.save();c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=size*.10;c.shadowOffsetX=size*.05;c.shadowOffsetY=size*.09;c.strokeStyle='#0f0f0f';c.lineWidth=size*.36;each((a,q)=>c.strokeText(a,q,0));c.restore();
 c.strokeStyle='#0f0f0f';c.lineWidth=size*.36;each((a,q)=>c.strokeText(a,q,0));const col=o.color||'#fff';c.strokeStyle=col;c.lineWidth=size*.075;c.fillStyle=col;each((a,q)=>{if(a!='Ф')c.strokeText(a,q,0);c.fillText(a,q,0)});c.restore()}
function rr(c,x,y,w,h,r,fill,lw=8,st='#121212',sh=1){c.save();if(sh){c.shadowColor='rgba(60,40,10,.35)';c.shadowBlur=16;c.shadowOffsetX=6;c.shadowOffsetY=10}c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=fill;c.fill();c.restore();if(lw){c.beginPath();c.roundRect(x,y,w,h,r);c.lineWidth=lw;c.strokeStyle=st;c.stroke()}}
function box(c,x,y,k,f){if(k<=0)return;c.save();c.translate(x,y);c.scale(k,k);f();c.restore()}
const DN=['ПН','ВТ','СР','ЧТ','ПТ','СБ','ВС'];
// ряд дней: st(i,T) -> [цвет, момент]
function week(c,x,y,s,T,at,st){for(let i=0;i<7;i++){const k=pop(T,at+i*.05,.24,i%3?null:'pop',-6);const cx=x+(i-3)*s*1.22;const q=st?st(i):null;let col='#fff',kk=k;if(q&&T>=q[1]){col=q[0];kk=k*(1+.18*Math.max(0,1-(T-q[1])/.22));snd(q[2]||'tick',q[1],-4)}
 box(c,cx,y,kk,()=>{if(col!='#fff'){c.save();c.shadowColor=col;c.shadowBlur=34;c.fillStyle=col;c.fillRect(-s*.45,-s*.45,s*.9,s*.9);c.restore()}rr(c,-s/2,-s/2,s,s,s*.17,col);text(c,q&&q[3]&&T>=q[1]?q[3]:DN[i],0,2,s*.4,T,0,{k:1,rot:0})})}}
function board(c,n,str,T,t0){snd('board',t0,0);const lt=T-t0;const p=lt<.02?0:eo(lt/.35);const ro=(1-p)*.11+Math.sin(lt*9)*.012*Math.exp(-lt*3);c.save();c.translate(W/2,H/2-(1-p)*900);c.rotate(ro);rr(c,-800,-440,1600,880,10,'#A5642F',8,'#5b3213');rr(c,-762,-402,1524,804,4,'#275A40',5,'#173a28',0);
 c.fillStyle='rgba(255,255,255,.035)';for(let i=0;i<9;i++){c.save();c.translate((rnd(i)-.5)*1300,(rnd(i+20)-.5)*650);c.rotate(-.35);c.fillRect(-200,-16,400,32);c.restore()}
 c.fillStyle='#E6EFE4';c.textAlign='center';c.textBaseline='middle';const L=[n+'-е',...str.split('\n')];const all=L.join('').length;let left=Math.floor(clamp((lt-.32)/Math.min(1.1,all*.05))*all);snd('type',t0+.32,-4);c.font=`106px ${fam('Pix')}`;L.forEach((l,i)=>{const w=c.measureText(l).width;const s=l.slice(0,Math.max(0,left));left-=l.length;c.textAlign='left';c.fillText(s,-w/2,(i-(L.length-1)/2)*165)});c.restore()}
function battery(c,x,y,T,at,v){const k=pop(T,at);box(c,x,y,k,()=>{rr(c,-250,-125,500,250,44,'#fff',12);rr(c,254,-52,34,104,14,'#fff',12,'#121212',0);const q=clamp(v);const col=q>.5?'#2FAE54':q>.2?'#F7B731':'#FF4B33';if(q>.02){c.fillStyle=col;c.beginPath();c.roundRect(-222,-97,444*q,194,26);c.fill()}})}
function bar(c,x,y,w,label,T,at,v,col='#2FAE54'){const k=pop(T,at);box(c,x,y,k,()=>{text(c,label,0,-88,74,T,0,{k:1});rr(c,-w/2,-34,w,68,34,'#fff',10);if(v>.02){c.fillStyle=col;c.beginPath();c.roundRect(-w/2+10,-24,(w-20)*clamp(v),48,24);c.fill()}})}
function puff(c,x,y,T,at,s=300){const p=(T-at)/.45;if(p<0||p>1)return;snd('puff',at,-3);const im=get('c:i3_3');if(!im)return;for(let i=0;i<9;i++){const a=i/9*6.28,r=s*.55*eo(p),z=s*.34*(1-p*.5);c.save();c.globalAlpha=1-p*p;c.translate(x+Math.cos(a)*r,y+Math.sin(a)*r*.8);c.rotate(a);c.drawImage(im,-z/2,-z/2,z,z*im.height/im.width);c.restore()}}
// подписи к «веб-камере»: группы по 1–3 слова
const caps=(()=>{const g=[];let a=null;const txt=fs.readFileSync(D+'/M01_voice.txt','utf8');let pos=0;words.forEach((w,i)=>{const at=txt.indexOf(w[0],pos);const sep=txt.slice(pos,at);pos=at+w[0].length;const brk=/[.,:?!\n]/.test(sep);if(!a||brk||(a.s+' '+w[0]).length>15||a.n>=3){a={s:w[0],t:w[1],e:w[2],n:1};g.push(a)}else{a.s+=' '+w[0];a.e=w[2];a.n++}});for(let i=0;i<g.length-1;i++)g[i].e=Math.min(g[i+1].t,g[i].e+.5);return g})();
function cap(c,T){const a=caps.find(q=>T>=q.t-.03&&T<q.e);if(a){const k=.7+.3*back((T-a.t+.03)/.16);text(c,a.s.toUpperCase(),W/2,950,92,T,a.t,{k,rot:0})}}
function cam(c,T,t0,seq){let cur=seq[0];for(const s of seq)if(T>=s[1])cur=s;const im=cur[0];const i=seq.indexOf(cur),e=(seq[i+1]||[0,cur[1]+4])[1];const z=(i%2?1.07:1.0);scene(c,im,T,cur[1],e,{z0:z,z1:z+.04,fx:.5+Math.sin(T*.9)*.06,fy:.02+Math.sin(T*1.3)*.02});cap(c,T)}
module.exports={createCanvas,W,H,D,words,clamp,lerp,io,eo,back,rnd,sfx,snd,load,get,miss,bg,pop,scene,pose,icon,text,rr,box,week,board,battery,bar,puff,cam,cap,fam,DN};
