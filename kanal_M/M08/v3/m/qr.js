const O=require('./obsh');const {Z,K,KR,A2,I,PE,MO,MI,V1,V2,V3,S1,S2,VA,sm,gorb,okn,bk,po,plan,vk,put,nad,A,pan,cherta,dva,foto,kv,dom,SID,mir}=O;const {W,H,INK,PAPER,clamp,lerp,rnd,ln,g,bx,el,sh,li,pl,limb,snd}=Z;const {sin,cos,PI,abs,min,max,floor}=Math;
const L=O.L||require(O.DD+'lib');
const qrK=(c,x,y,k,T,t)=>{const p=bk(T,t,.35);if(p>0)g(c,x,y,p*k,()=>{c.fillStyle='rgba(0,0,0,.25)';c.fillRect(-222,-262,470,560);bx(c,-240,-280,480,560,'#fff',13,3);const q=L.get('qr');if(q)c.drawImage(q,-200,-250,400,400);ln(c,'@RU_ADHD',0,206,74,INK,'center')},-.02)};
module.exports={qrK};
