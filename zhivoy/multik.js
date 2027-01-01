'use strict';
// Телевизор с живым экраном: мультик про двух котов (картинка владельца, разобрана на слои — library/nabor/multik.py)
const {clamp,lerp,u,eo,ss,kf,put,pic,ugl}=require('./kot.js');
// экран телевизора 1068×624: белый кот прыгает с острова на остров, сосед прячется за травой. o.igra — то же как игра: сердечки и монеты, кот их собирает
const MU=[[-200,400],[170,394],[490,526],[800,358],[1290,330]],MUD=.52;
function multik(c,T,o={}){const N=MU.length-1,C=N*MUD+.1,q=((T-(o.t0||0))%C+C)%C,i=Math.min(N-1,Math.floor(q/MUD)),p=clamp((q-i*MUD)/(MUD-.07),0,1),[x0,y0]=MU[i],[x1,y1]=MU[i+1],gde=(i,p)=>[lerp(MU[i][0],MU[i+1][0],p),lerp(MU[i][1],MU[i+1][1],p)-4*(i==1?110:150)*p*(1-p)];
 pic(c,'sg_mu_fon',0,0,1068,624);c.save();put(c,[[0,0],[1068,0],[1068,346],[1000,348],[660,359],[0,359]]);c.clip();pic(c,'sg_mu_sosed',872,246+66*kf(q,[[0,0],[2*MUD-.1,0],[2*MUD+.12,1,eo],[3*MUD+.18,1],[3*MUD+.42,0,ss]]),181,105);c.restore();
 if(o.igra){for(let m=0;m<4;m++){const [X,Y]=m?gde(2,.2+m*.19):gde(1,.5),t=m?2*MUD+(.2+m*.19)*(MUD-.07):MUD*1.5-.03,v=u(q,t,t+.22);if(v>=1)continue;c.save();c.translate(X,Y-86-50*eo(v));c.globalAlpha*=1-v;c.scale(Math.abs(Math.cos(T*5+m*.5))*.85+.15,1);pic(c,'sg_mu_moneta',-36,-35,72,70);c.restore()}for(let m=0;m<3;m++)pic(c,'sg_mu_serdce',56+m*108,18,90,60)}
 const [x,y]=gde(i,p),r=Math.atan2((y1-y0)-4*(i==1?110:150)*(1-2*p),x1-x0)*.34;c.save();c.translate(x,y-92);c.rotate(p>=1?0:r);pic(c,'sg_mu_kot',-126,-93,252,185);c.restore()}
const SLM=['sg_tv','sg_mu_fon','sg_mu_kot','sg_mu_sosed','sg_mu_moneta','sg_mu_serdce'];
// телевизор на ножках: x — середина, y — низ, w — ширина; f(g) рисует экран 1068×624
function televizor(c,x,y,w,f){const k=w/1180;c.save();c.translate(x-w/2,y-818*k);c.scale(k,k);pic(c,'sg_tv',0,0,1180,818);put(c,ugl(63,58,1054,610,17));c.clip();c.translate(56,51);f(c);c.restore()}
module.exports={multik,televizor,SLM};
