// ОБЩЕЕ М19: формат «психология людей» — картинки целиком, камера, слова голоса
const DD='/home/user/library_M/dvizhok/';const J=require(DD+'igraem.js');const Z=J.Z,L=J.L;
const MI=require(DD+'mikro'),FO=require(DD+'foto.js'),PE=require(DD+'perehody');
const {X,W,H,INK,clamp,lerp,rnd,ln,g,bx,el,sh,li,pl,snd}=Z;const {sin,cos,PI,abs,min,max,floor}=Math;
const {sm,bk,nad}=J;const {ris,seg7,strel,plashka}=FO;
const put=(T,A)=>{let i=0;while(i+1<A.length&&A[i+1][0]<=T)i++;const a=A[i],b=A[i+1];if(!b||T<a[0])return a.slice(1);const p=sm((T-a[0])/(b[0]-a[0]));return a.slice(1).map((v,j)=>lerp(v,b[j+1],p))};
// живой свет: мерцание лампы, огня, экрана; col 'r,g,b'
const ogon=(c,T,x,y,r,o={})=>{const n=.5+.5*sin(T*(o.v||7.3)+x)*sin(T*(o.v||7.3)*1.7+1.3),a=(o.a??.16)*(.55+.45*n);const q=c.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,`rgba(${o.col||'255,190,90'},${a})`);q.addColorStop(1,`rgba(${o.col||'255,190,90'},0)`);c.save();c.globalCompositeOperation='screen';c.fillStyle=q;c.fillRect(x-r,y-r,2*r,2*r);c.restore()};
// погасить место: темнота с мягким краем
const tma=(c,x,y,r,a,col='10,12,38')=>{const q=c.createRadialGradient(x,y,r*.25,x,y,r);q.addColorStop(0,`rgba(${col},${a})`);q.addColorStop(1,`rgba(${col},0)`);c.save();c.globalCompositeOperation='multiply';c.fillStyle='#fff';c.globalCompositeOperation='source-over';c.fillStyle=q;c.fillRect(x-r,y-r,2*r,2*r);c.restore()};
const veil=(c,a,col='#070918')=>{if(a<=0)return;c.save();c.globalAlpha=a;c.fillStyle=col;c.fillRect(-400,-400,W+800,H+800);c.restore()};
// надпись жирным Onest (в кадре картинки или на экране)
const zhir=(c,s,x,y,k,T,t,o={})=>{const p=o.srazu?1:bk(T,t,o.d||.26);if(p<=0||(o.t1&&T>o.t1))return;c.save();c.translate(x,y);c.rotate(o.r||0);c.scale(p,p);c.font=`${k}px OnB`;c.textAlign=o.al||'center';c.textBaseline='middle';c.lineJoin='round';if(o.ob!==0){c.lineWidth=k*(o.ob||.23);c.strokeStyle=o.ocol||INK;c.strokeText(s,0,0)}c.fillStyle=o.col||'#fff';c.fillText(s,0,0);c.restore()};
// пыль/искры/снег лёгким слоем: n точек, vx,vy — скорость, box [x0,y0,x1,y1]
const roy=(c,T,n,b,o={})=>{const w=b[2]-b[0],h=b[3]-b[1];c.save();c.fillStyle=o.col||'#FFE3A6';for(let i=0;i<n;i++){const u=((T*(o.v||.12)*(.6+rnd(i+7)*.8)+rnd(i))%1),x=b[0]+((rnd(i+31)+(o.vx||0)*u)%1+1)%1*w+sin(T*1.3+i*2)*(o.k??14),y=o.vniz?b[1]+u*h:b[3]-u*h;c.globalAlpha=(o.a??.7)*sin(u*PI);c.beginPath();c.arc(x,y,(o.r||3.4)*(.6+rnd(i+3)*.9),0,7);c.fill()}c.restore()};
const zzz=(c,x,y,k,T,t0,t1)=>{if(T<t0||T>t1)return;for(let i=0;i<3;i++){const u=((T-t0)*.55+i/3)%1;c.save();c.globalAlpha=sin(u*PI);zhir(c,'z',x+u*90+sin(u*7+i)*14,y-u*130,k*(40+u*46),T,0,{srazu:1,col:'#DCE4FF',r:.15*sin(u*6)});c.restore()}};
// план-картинка. kam: [x0,y0,z0,x1,y1,z1] — ровно ползёт весь план; или [[t,x,y,z,вид],…]
const F=(t,tr,n,kam,o={})=>{const q={t,tr,cam:0,fon:'komnata',...o,n19:n,f:(c,T)=>{ris(c,n);if(o.na)o.na(c,T,t)}};const mir=o.mir||[0,0,1920,1080];q.kamo={mir,...(o.kamo||{})};if(Array.isArray(kam[0]))q.kam=kam;else q.k6=kam;X.push(q);return q};
const F2=(t,tr,f,kam,o={})=>{const q={t,tr,cam:0,fon:'komnata',...o,f:(c,T)=>f(c,T,t)};if(kam){if(Array.isArray(kam[0]))q.kam=kam;else q.k6=kam;q.kamo={mir:[0,0,1920,1080],...(o.kamo||{})}}X.push(q);return q};
const dopisat=END=>X.forEach((x,i)=>{if(x.k6){const e=(X[i+1]?X[i+1].t:END)+.35,k=x.k6;x.kam=[[x.t-.3,k[0],k[1],k[2]],[e,k[3],k[4],k[5],'lin']]}});
const golova=(c,x,y,r,o={})=>{el(c,x,y,r,r,o.col||'#FFFDF6',5,o.s||1,16);if(o.spit){for(const q of[-1,1]){c.beginPath();c.arc(x+q*r*.38,y-r*.02,r*.2,.15,PI-.15);c.lineWidth=4.5;c.lineCap='round';c.strokeStyle=INK;c.stroke()}}else for(const q of[-1,1]){el(c,x+q*r*.36,y-r*.06,r*.3,r*.33,'#fff',3.4,q+2,12);el(c,x+q*r*.36+(o.lx||0)*r*.12,y-r*.02,r*.12,r*.14,INK,0,q,8)}};
Object.assign(globalThis,{golova,DD,J,Z,L,MI,FO,X,W,H,INK,clamp,lerp,rnd,ln,g,bx,el,sh,li,pl,snd,sin,cos,PI,abs,min,max,floor,sm,bk,nad,ris,seg7,strel,plashka,put,ogon,tma,veil,zhir,roy,zzz,F,F2});
module.exports={X,Z,dopisat};
