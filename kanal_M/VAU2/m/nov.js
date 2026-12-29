// Новое для пробы: живая гитара, гончарный круг-искуситель, улица, эскалатор, гриф крупно, стеллаж начал, картинка-пазл.
const D='/home/user/library_M/dvizhok/';const L=require(D+'lib'),R=require(D+'ris'),K=require(D+'kukla'),KR=require(D+'krup'),A2=require(D+'aktery'),I=require(D+'igra2'),PE=require(D+'perehody'),P=require(D+'pom');
const {clamp,lerp,rnd,W,H,createCanvas,snd}=L,{sh,li,pl,el,bx,limb}=R,{fig,lin}=K,{ln,wob}=P;
const INK='#141414',{sin,cos,PI,max,min,abs,floor}=Math;
const g=(c,x,y,k,f,r=0)=>{c.save();c.translate(x,y);c.rotate(r);c.scale(k,abs(k));f();c.restore()};
const sm=p=>{p=clamp(p);return p*p*(3-2*p)},eo=p=>1-Math.pow(1-clamp(p),3),back=p=>{p=clamp(p);const s=1.9;return 1+(s+1)*Math.pow(p-1,3)+s*Math.pow(p-1,2)};
const okn=(t,a,b,d=.15)=>sm((t-a)/d)*(1-sm((t-b)/d));
// ЛИЦА ВЕЩЕЙ: vk верхнее веко 0…1, nk нижнее, br высота брови, al наклон (+ злая), z зрачок
const LV={obych:{vk:.22,nk:0,br:0,al:0,z:1,rt:'o'},rad:{vk:.02,nk:.28,br:-10,al:-.1,z:1.2,rt:'smeh'},vlyub:{vk:.12,nk:.12,br:-14,al:-.15,z:1.5,rt:'ulyb'},gord:{vk:.5,nk:.1,br:-10,al:0,z:1,rt:'ulyb'},strah:{vk:-.1,nk:0,br:-18,al:-.3,z:.55,rt:'krik'},rev:{vk:.36,nk:.2,br:8,al:.35,z:.85,rt:'vniz'},grust:{vk:.34,nk:0,br:-10,al:-.45,z:1.25,rt:'vniz'},son:{vk:1,nk:0,br:4,al:-.1,z:1,rt:'mal'},zakat:{vk:.4,nk:0,br:-6,al:0,z:1,rt:'vniz',ly:-1},lask:{vk:.42,nk:.2,br:-12,al:-.12,z:1.35,rt:'ulyb'},hitro:{vk:.45,nk:.25,br:-6,al:.12,z:1.1,rt:'krivo'},bol:{vk:.9,nk:.4,br:8,al:.4,z:.8,rt:'zuby'}};
const smes=(a,b,p)=>{const q={};for(const k in LV.obych)q[k]=typeof a[k]=='number'?lerp(a[k],b[k],p):p<.5?a[k]:b[k];q.ly=lerp(a.ly||0,b.ly||0,p);return q};
// лицо по времени: [[t,'имя'],…]
const lv=(T,A)=>{if(typeof A=='string')return LV[A];let i=0;while(i+1<A.length&&A[i+1][0]<=T)i++;return i?smes(LV[A[i-1][1]],LV[A[i][1]],clamp((T-A[i][0])/.14)):LV[A[0][1]]};
const oko=(c,x,y,r,F,lx,ly,s,m,T,bel='#F7F0DC',veko='#A96B2C')=>{const mg=F.vk<.95&&((T+s*.0)%2.9<.11)?1:0,v=max(F.vk,mg);el(c,x,y,r,r*1.12,bel,0,s,10);c.save();c.beginPath();c.ellipse(x,y,r,r*1.12,0,0,7);c.clip();c.fillStyle=INK;c.beginPath();c.ellipse(x+lx*r*.42,y+(ly+(F.ly||0))*r*.5,r*.36*F.z,r*.46*F.z,0,0,7);c.fill();c.fillStyle='#fff';c.beginPath();c.arc(x+lx*r*.42-r*.12*F.z,y+(ly+(F.ly||0))*r*.5-r*.18*F.z,r*.12*F.z,0,7);c.fill();
 if(F.nk>.02)pl(c,[[x-r*1.4,y+r*1.5],[x-r*1.4,y+r*(1.12-2.0*F.nk)],[x+r*1.4,y+r*(1.12-2.0*F.nk)],[x+r*1.4,y+r*1.5]],veko,5,s);
 if(v>-.05){const yy=y-r*1.12+r*2.24*clamp(v),t=F.al*r*m;pl(c,[[x-r*1.4,y-r*1.6],[x-r*1.4,yy-t],[x+r*1.4,yy+t],[x+r*1.4,y-r*1.6]],veko,5,s+3)}c.restore();
 c.beginPath();c.ellipse(x,y,r,r*1.12,0,0,7);c.lineWidth=7;c.strokeStyle=INK;c.stroke();const by=y-r*1.12-13+F.br,t=F.al*r*1.1*m;li(c,[[x-r*.9,by-t+4],[x,by-6],[x+r*.9,by+t+4]],10,s+5)};
// рот вещи
const rotV=(c,x,y,r,F,T,tk=0)=>{const q=F.rt,M='#3a1c14';if(q=='ulyb'||q=='krivo'){el(c,x,y,r,r,'#3a2a1c',7,4,12);li(c,[[x-r*.62,y-r*.05+(q=='krivo'?r*.2:0)],[x,y+r*.42],[x+r*.62,y-r*.15]],8,41,'#F2C9A0')}
 else if(q=='smeh'||tk>.1){const o=tk>.1?.6+tk*.5:1;c.save();el(c,x,y,r*1.12,r*(.85+.3*o),M,8,4,12);c.beginPath();c.ellipse(x,y,r*1.08,r*(.8+.3*o),0,0,7);c.clip();el(c,x,y+r*.75,r*.62,r*.44,'#D8695A',0,42);c.fillStyle='#F7F0DC';c.fillRect(x-r*.7,y-r*1.3,r*1.4,r*.62);c.restore()}
 else if(q=='krik'){el(c,x,y,r*.95,r*1.3,M,8,4,12);el(c,x,y+r*.7,r*.5,r*.4,'#D8695A',0,42)}
 else if(q=='vniz'){el(c,x,y,r,r,'#3a2a1c',7,4,12);li(c,[[x-r*.6,y+r*.32],[x,y-r*.12],[x+r*.6,y+r*.32]],8,41,'#F2C9A0')}
 else if(q=='zuby'){el(c,x,y,r*1.1,r*.8,'#F7F0DC',8,4,12);li(c,[[x-r,y],[x+r,y]],6,43);for(const i of[-.5,0,.5])li(c,[[x+i*r,y-r*.7],[x+i*r,y+r*.7]],5,44+i*9)}
 else if(q=='mal')el(c,x,y,r*.62,r*.62*(1+.18*sin(T*2)),'#3a2a1c',7,4,12);else el(c,x,y,r,r,'#3a2a1c',7,4,12)};
// ЖИВАЯ ГИТАРА: x,y — розетка; r — поворот (0 — гриф вправо, −1.57 — стоит грифом вверх). o: lico (имя или [[t,имя]]), lx,ly, vib 0…1, ochki, porv — порвана струна, tk, pyl
const DEKA=[[-210,0],[-190,-110],[-90,-135],[-20,-92],[50,-104],[118,-60],[128,0],[118,60],[50,104],[-20,92],[-90,135],[-190,110]];
const gz=(c,x,y,k,r,T,o={})=>g(c,x,y,k,()=>{const F=lv(T,o.lico||'obych'),vb=o.vib??0,col=o.col||'#D08A3A';
 bx(c,90,-20,330,40,'#6B4A28',9,1);for(let i=0;i<6;i++)wob(c,140+i*44,-18,140+i*44,18,4,'#d9c9a2',i,1);for(const q of[184,272,360]){c.fillStyle='#EFE6D3';c.beginPath();c.arc(q-22,0,5,0,7);c.fill()}
 sh(c,[[410,-34],[500,-30],[506,30],[410,34]],'#8A6A3C',9,2);for(let i=0;i<3;i++)for(const s of[-1,1])el(c,430+i*26,s*42,9,9,'#B9BDBC',5,i+s+5,7);
 sh(c,DEKA,col,11,3,3);c.save();c.globalAlpha=.35;sh(c,DEKA.map(([a,b])=>[a*.84-6,b*.82]),'#E8B469',0,13);c.restore();li(c,[[-178,-70],[-120,-112],[-60,-100]],8,14,'#F6D9A4');
 if(o.kot!==0)g(c,-160,62,.32,()=>{fig(c,[[-40,-10],[-46,-60,1],[-14,-38],[14,-38],[46,-60,1],[40,-10],[0,30]],'#8A4A22',0,15)},1.57);
 bx(c,-158,-44,22,88,'#5a3a1e',7,5);const u=[sin(r)*-1,-cos(r)],p=[-u[1],u[0]];// вверх мира в осях гитары
 const Rz=44;if(!o.plain){c.save();const ug=Math.atan2(p[1],p[0]);c.rotate(ug);rotV(c,0,0,Rz,F,T,o.tk||0);const ex=o.ex||50,ey=-(o.ey||82);for(const s of[-1,1])oko(c,s*ex,ey+(abs(s)-1),33,F,o.lx??.1,o.ly??0,70+s*3,-s,T);
  if(o.ochki)for(const s of[-1,1]){sh(c,[[s*ex-44,ey-28],[s*ex+44,ey-28],[s*ex+36,ey+26],[s*ex-32,ey+28]],'#22242C',8,90+s);li(c,[[s*ex-22,ey-12],[s*ex-6,ey+10]],6,92,'#6d7a92')}if(o.ochki)li(c,[[-14,ey-14],[14,ey-14]],9,95);c.restore()}else el(c,0,0,Rz,Rz,'#3a2a1c',8,4,12);
 for(let i=0;i<4;i++){const q=-12+i*8;if(o.porv&&i==0)continue;c.strokeStyle=o.plain?'#EFE6D3':'rgba(239,230,211,.9)';c.lineWidth=3;c.beginPath();c.moveTo(-146,q);c.quadraticCurveTo(140,q+sin(T*66+i*2)*7*vb,430,q);c.stroke()}
 if(o.porv){const t=T;li(c,[[430,-12],[470,-70+sin(t*9)*8],[430,-120],[480,-150+sin(t*7)*10]],4,33,'#EFE6D3');li(c,[[-146,-12],[-180,-60+sin(t*8)*6],[-150,-96],[-196,-120]],4,34,'#EFE6D3')}
 if(o.pyl){c.save();c.globalAlpha=.5*o.pyl;sh(c,DEKA.map(([a,b])=>[a*.96,b*.96-2]),'#CFC6B4',0,51);c.restore()}
},r);
// СЁМА С ГИТАРОЙ: s — от spektakl; o.w 0…1 играет, o.lad — где лапа на грифе (доля), o.br — удар по струнам фаза
const sGitaroi=(c,T,s,o={})=>{const q=s.q,w=o.w??1,rt=o.rot??-.3,k=o.k||1.22,cl={ho:'#A6A29E',hd:'#918D89',je:'#454E60',...(o.cl||{})};
 const ud=o.ud??sin(T*(o.tmp||13)),sn=sin(q.lean||0),cs=cos(q.lean||0),br=sin((T+(o.ph||0))*2.5)*5,at=(a,b)=>[(q.hx||0)+a*cs-b*sn,q.hy+br*.4+a*sn+b*cs];
 const m=at(o.gx??124,o.gy??-76),gr=(x,y)=>[m[0]+(x*cos(rt)-y*sin(rt))*k,m[1]+(x*sin(rt)+y*cos(rt))*k],a=gr(-118,-30+ud*62*w),b=gr(lerp(190,350,o.lad??.4),30);
 const zL=o.zL??1;q.rL=o.rL||[a[0]-10,a[1]-4];q.rR=o.rR||[b[0]-10,b[1]+18];if(!o.rL){q.kL='kul';q.lL=zL}if(!o.rR){q.kR='kul';q.lR=-1}q.fr=0;
 return I.nesi(c,T,s,{...o,posle:(c,T,A)=>{const S=A.at(-90,-330);if(o.rem!==0)li(c,[S,[m[0]-110,m[1]-200],gr(-190,-40)],20,7,'#7A2E2E');
  gz(c,m[0],m[1],k,rt,T,{vib:w,...o.git});const dr=()=>{if(!o.rR)g(c,A.WR[0],A.WR[1],1,()=>K.kist(c,'kul',1),-.7);K.ruka(c,A.SL,q.rL,q.lL,q.kL,o.vL||null,cl,T,o.wL||0)};if(o.per)K.kak(o.per,dr);else dr();if(o.posle2)o.posle2(c,T,A,m)}})};
// ГОНЧАРНЫЙ КРУГ-ИСКУСИТЕЛЬ: v 0…1 — горшок вырос из комка; lico; vr — скорость
const krz=(c,x,y,k,T,o={})=>g(c,x,y,k,()=>{const v=o.v??1,F=lv(T,o.lico||'lask'),w=(o.vr??1)*T*9,b=sin(T*(o.ritm||5))*12*(o.kach??1),hh=lerp(110,262,v);
 if(o.ten!==0){c.fillStyle='rgba(0,0,0,.2)';c.beginPath();c.ellipse(0,0,230,24,0,0,7);c.fill()}
 pl(c,[[-150,0],[-120,-180],[120,-180],[150,0]],'#5F7F8E',10,1);pl(c,[[-104,-24],[-86,-150],[86,-150],[104,-24]],'#7FA0AC',0,2);el(c,0,-86,34,34,'#F2C84B',8,3);li(c,[[0,-86],[0,-108]],6,4);
 el(c,0,-205,230,48,'#C9CDCB',11,3,16);c.save();c.beginPath();c.ellipse(0,-205,222,42,0,0,7);c.clip();for(let i=0;i<3;i++){const a=w+i*2.094;li(c,[[cos(a)*60,-205+sin(a)*12],[cos(a+.5)*140,-205+sin(a+.5)*26],[cos(a+.8)*215,-205+sin(a+.8)*40]],8,i,'#8b9296')}c.restore();
 const y=-208,sh1=lerp(.55,1,v),B=[[-78,y],[-128*sh1-20*(1-v),y-hh*.36],[-84+b*.5,y-hh*.7],[-104+b,y-hh],[104+b,y-hh],[84+b*.5,y-hh*.7],[128*sh1+20*(1-v),y-hh*.36],[78,y]];sh(c,B,'#C4714E',12,5,3);
 for(let i=1;i<4;i++){const yy=y-hh*(.16+i*.17)+((T*40+i*13)%14);li(c,[[-70+b*.3,yy],[0+b*.3,yy+12],[70+b*.3,yy]],5,i+50,'#A85A3C')}li(c,[[-86,y-hh*.42],[-74,y-hh*.24]],9,59,'#E3A07F');
 el(c,b,y-hh,104,22,'#8E4A32',10,6,12);if(v>.45){const e=y-hh*.52,kk=clamp((v-.45)/.35);g(c,b*.45,e,kk,()=>{for(const s of[-1,1]){oko(c,s*40,-14,27,F,o.lx??-.4,o.ly??0,80+s*3,-s,T,'#F7F0DC','#A85A3C');li(c,[[s*66,-34],[s*84,-46]],6,96);li(c,[[s*68,-24],[s*88,-28]],6,97)}
  c.fillStyle='rgba(226,96,84,.4)';for(const s of[-1,1]){c.beginPath();c.ellipse(s*72,18,16,9,0,0,7);c.fill()}if(F.rt=='smeh'||(o.tk||0)>.1)rotV(c,0,42,20,F,T,o.tk||0);else li(c,[[-24,30],[0,44],[26,28]],8,98)})}
},o.r||0);
module.exports={g,sm,eo,back,okn,LV,lv,oko,gz,sGitaroi,krz,DEKA};
