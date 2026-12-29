const O=require('./obsh');const {Z,K,KR,A2,I,PE,MO,MI,V1,V2,V3,S1,S2,VA,sm,gorb,okn,bk,po,plan,vk,put,nad,A,pan,cherta,dva,foto,kv,dom,SID,mir,L}=O;const {W,H,INK,PAPER,clamp,lerp,rnd,ln,g,bx,el,sh,li,pl,limb,snd}=Z;const {sin,cos,PI,abs,min,max,floor}=Math;
require('./obsh');
const UT=(c,x,y,k,T,o)=>g(c,x,y,k,()=>V3.utyug(c,0,0,1,T,o));
const mysl=(c,x,y,p,f,o={})=>{if(p<=0)return;const q=o.q??-1;g(c,x,y,p,()=>{sh(c,[[-300,-20],[-230,-150],[-60,-190],[120,-180],[270,-110],[310,20],[220,140],[40,180],[-150,160],[-280,90]],o.f||'#fff',13,3);f();});el(c,x+q*190,y+230*p,26*p,22*p,'#fff',10,2);el(c,x+q*250,y+290*p,15*p,13*p,'#fff',9,3)};
const OST=(c,T,o={})=>{S2.ulica_sneg(c,T,{svet:o.svet||'utro',neon:0,avt:o.avt??1,at:o.at||0});if(!o.bez){bx(c,520,300,30,710,'#5A6472',11,2);bx(c,420,220,230,170,'#4F7FA8',13,3);ln(c,'А',535,306,130,'#fff','center')}};
// реплика: пузырь по ширине текста; q -1 хвост влево вниз, 1 вправо
const fraza=(c,x,y,s,p,o={})=>{if(p<=0)return;const k=o.sz||80,q=o.q??-1;g(c,x,y,p*(1+.012*sin((o.T||0)*4)),()=>{const L_=s.split('|');c.font=`${k}px ${L.fam('Sh')}`;const w=max(...L_.map(t=>c.measureText(t).width))/2+k*.55,h=L_.length*k*.6+k*.4;pl(c,[[-w,-h],[w,-h-6],[w+6,h-4],[q*w*.2,h],[q*w*.72,h+90],[q*w*.55,h],[-w-4,h-2]].sort((a,b)=>0),o.f||'#FFF9EC',12,3);L_.forEach((t,i)=>ln(c,t,0,(i-(L_.length-1)/2)*k*1.15,k,o.col||INK,'center'))},o.r||0)};
module.exports={UT,mysl,OST,fraza};
