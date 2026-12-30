'use strict';
// 0:02–0:14. «Дай мне шесть минут» … «и только из-за телефона»
const M=require('./mir.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,kam,naezd,zt,ogon,lin_,ugl,put,txt,pic,kot,hop,bel,svet,ten,shtr,nadst,R,TU,X,EW,EH,lenta,tel,SLT,komnata,skam,lapa,SID,cifer,budil,konf,derzh}=M;
// ---- 2. «Дай мне ровно шесть минут!» Кот вбегает с будильником, на циферблате — шесть минут, звонок
function s2(c,T){bel(c);const b=u(T,1.9,2.4),x=lerp(-560,800,1-Math.pow(1-b,1.7)),sk=Math.abs(Math.sin(b*Math.PI*2.5))*(b<1?1:0),d=T-2.4,zz=T-3.12,h=hop(T,3.12,26),p=ss(u(T,2.5,2.86)),cam=naezd([960,540,1],[905,356,1.8],p),z=cam[2]*(1+.03*u(T,2.86,4.08)),tr=zz>0&&zz<.62?Math.sin(zz*TAU*11)*4*(1-zz/.62):0;
 c.save();kam(c,cam[0]+tr,cam[1],z);const y=1018-sk*92+(b>=1?h.y:0),r=b<1?.07*Math.sin(b*TAU*2.5):-.03*spr(d,2.6,6);ten(c,x+20,1022,330*(1-.35*sk),30,.34*(1-.5*sk));
 const zv=u(zz,0,.04)*(1-u(zz,.5,.66)),sek=.1*eo(u(T,2.5,3.04));
 kot(c,'k_chasy0',{x,y,s:.46,T,r,sy:h.sy,sx:h.sx,hv:b<1?-10:9*spr(d,2,4),uh:[5*spr(zz,4,4)*(zz>0?1:0),-5*spr(zz,4,4)*(zz>0?1:0)],og:{h:.15,st:'n'},pod:g=>{g.save();g.translate(1240+306,766);budil(g,T,0,0,1,0,{zv,cf:{sek,mn:sek,cs:'#ff7f6e',nad:q=>{const k=back(u(T,2.8,3.0),2);if(k>0){q.save();q.translate(8,92);q.scale(k,k);q.font='74px Ruka800';q.textAlign='center';q.fillStyle='#e2433f';q.fillText('6 мин',0,0);q.restore()}}}});g.restore()}});
 // звонок: дрожащие дуги у чашек
 if(zz>0)for(const [t0,q] of [[0,1],[.2,5]]){shtr(c,960,120,40,120,5,Math.PI*.92,Math.PI*1.5,u(zz,t0,t0+.24),8,q);shtr(c,1200,120,40,120,5,-Math.PI*.5,.12,u(zz,t0,t0+.24),8,q+3)}c.restore()}
// ---- 3. «…и ты перестанешь залипать»: лапа прилипла к экрану, тянет — и отлипает
const P3=[2250,1010],A3=-.4,N3=[.52,.854],OP=[[-148,-66],[-66,-150],[44,-154],[140,-76],[-10,-120]];
// тянучка от экрана к лапе: у концов толстая, посередине тонкая; k — уже лопнула
function tyan(c,A,B,w,k,q){if(k>=1)return;const e=k>0?ei(k):0,P=[lerp(A[0],B[0],e),lerp(A[1],B[1],e)],dx=B[0]-P[0],dy=B[1]-P[1],L=Math.hypot(dx,dy),pr=Math.hypot(B[0]-A[0],B[1]-A[1]);if(pr<6)return;
 // приклеена: лепёшка на стекле и жгут к лапе; отлипла — круглая капля летит за лапой
 const nx=L>1?-dy/L:0,ny=L>1?dx/L:0,ton=clamp(1.1-pr/330,.26,1),a=[],b=[],n=18,v=k>0?Math.sin(k*9+q)*9*(1-k):0;for(let i=0;i<=n;i++){const t=i/n,h=w*(k>0?lerp(.62,1.05,t)*(1-.5*Math.sin(Math.PI*t)):lerp(1.02,ton,Math.pow(Math.sin(Math.PI*Math.min(1,t*1.02)),.5))),m=v*Math.sin(Math.PI*t);a.push([P[0]+dx*t+nx*(h+m),P[1]+dy*t+ny*(h+m)]);b.push([P[0]+dx*t-nx*(h-m),P[1]+dy*t-ny*(h-m)])}
 const kap=()=>{c.beginPath();if(k>0)c.arc(P[0],P[1],w*.86,0,TAU);else c.ellipse(P[0],P[1]+w*.1,w*1.42,w*1.04,0,0,TAU)},zh=()=>put(c,a.concat(b.slice().reverse()));
 c.lineJoin='round';c.strokeStyle=TU;c.lineWidth=12;if(L>8){zh();c.stroke()}kap();c.stroke();c.fillStyle='#ff9db4';if(L>8){zh();c.fill()}kap();c.fill();
 if(L>40)lin_(c,a.slice(3,n-2).map((p,i)=>[lerp(p[0],b[i+3][0],.3),lerp(p[1],b[i+3][1],.3)]),4.5,'#ffd7e0',q);c.save();c.translate(P[0]-w*(k>0?.3:.62),P[1]-w*(k>0?.34:.34));c.rotate(-.5);c.beginPath();c.ellipse(0,0,w*.3,w*.15,0,0,TAU);c.fillStyle='#fff';c.globalAlpha=.85;c.fill();c.restore()}
function s3(c,T){bel(c);const rv=kf(T,[[4.08,0],[4.3,0],[4.44,58,eo],[4.6,0,ei],[4.74,0],[4.9,104,eo],[5.06,0,ei],[5.12,0],[5.4,250,eo],[5.62,300],[5.78,345],[5.9,1100,ei]]),SN=[5.5,5.58,5.66,5.73,5.79],d=T-5.8,dr=(rv>4&&T<5.8)?Math.sin(T*TAU*12)*2.2*clamp(rv/200):0,z=lerp(1.0,1.08,u(T,4.08,5.8)),tr=spr(d,6,8)*12*(d>0?1:0);
 // потом лапа возвращается и отодвигает погасший телефон
 const uh=T>6.3?kf(T,[[6.3,0],[6.86,1,x=>x*x*(3-2*x)]]):0,gas=.97*u(T,6.1,6.2),x=P3[0]-uh*1500+rv*.05*(T<5.8?1:0),y=P3[1]+uh*330+rv*.06*(T<5.8?1:0),r=.03-uh*.5+dr*.002;
 c.save();kam(c,2290,1030,z,.004*dr);c.translate(tr,tr*.6);pic(c,'stol_sverhu');tel(c,x,y,1.06,r,g=>lenta(g,T,[],{i0:2}),{ten:1,gas,vys:.15*uh});
 const Q=[P3[0]+74,P3[1]+150],L=[Q[0]+N3[0]*rv+dr,Q[1]+N3[1]*rv];
 if(T<6.12)OP.forEach((o,i)=>{const a=A3,ox=o[0]*Math.cos(a)-o[1]*Math.sin(a),oy=o[0]*Math.sin(a)+o[1]*Math.cos(a),k=u(T,SN[i],SN[i]+.16);tyan(c,[Q[0]+ox,Q[1]+oy],[L[0]+ox*.94,L[1]+oy*.94+8],27-i%2*5,k,i)});
 if(T<5.92)lapa(c,L[0],L[1],A3+.03*Math.sin(T*3),T>5.8?u(T,5.8,5.9):.1*clamp(rv/100),{fl:1,s:1.02});
 if(T>6.02){const q=kf(T,[[6.02,[P3[0]+900,P3[1]+980,1]],[6.28,[P3[0]+262,P3[1]+190,.1],eo],[6.34,[P3[0]+250,P3[1]+186,0]],[6.86,[P3[0]-560,P3[1]+330,0],x=>x*x*(3-2*x)],[7.12,[P3[0]-240,P3[1]+900,.8],ei]]);lapa(c,q[0],q[1],-.72,q[2],{fl:1,s:1.02})}c.restore()}
// ---- 4а. «Недавно я доделал…»: кнопка «Сдать» на экране ноутбука
const OW=[504,372],KB=[OW[0]+304,OW[1]+300];
function sdat(g,T,t0){const zh=T>=t0&&T<t0+.13,go=T>=t0+.13;if(!go){pic(g,'d_sdat0',OW[0],OW[1],960,490);pic(g,zh?'d_kn_sdat1':'d_kn_sdat0',KB[0],KB[1],300,120)}else{const k=u(T,t0+.13,t0+.3),s=k<1?lerp(.86,1,back(k,2.4)):1;g.save();g.translate(OW[0]+480,OW[1]+245);g.scale(s,s);pic(g,'d_sdat1',-480,-245,960,490);g.restore()}}
function s4a(c,T){bel(c);const t0=7.85,k=ss(u(T,7.12,7.8)),d=T-t0,z=lerp(1.12,1.42,k)*(1+.03*spr(d,5,9)*(d>0?1:0)),kx=kf(T,[[7.12,[1480,1010]],[7.68,[KB[0]+196,KB[1]+66],io],[8.0,[KB[0]+196,KB[1]+66]],[8.25,[KB[0]+260,KB[1]+130],ss]]);c.save();kam(c,lerp(960,985,k),lerp(660,628,k),z);X.ekr(c,T,{nad:g=>sdat(g,T,t0),kur:[kx[0],kx[1]+(d>0&&d<.13?5:0)]});pic(c,'nb_pered',-220,-130,2360,1760);M.ramka(c,KB[0]+150,KB[1]+60,300,112,30,u(d,0,.15),'#2fa84f',12);c.restore()}
// ---- 4б. «…большой проект»: подпрыгнул на скамейке, огонёк золотой, бумажки
function s4b(c,T){bel(c);const t0=8.3,pr=u(T,t0,t0+.42),y=-150*4*pr*(1-pr),d=T-t0-.42,h=d>0?hop(T,t0+.42,16):{y:0,sy:1,sx:1},z=lerp(.74,.79,u(T,8.25,9.4)),Q=1420;c.save();kam(c,1560,950+spr(d,6,9)*9*(d>0?1:0),z);komnata(c,g=>X.ekr(g,T,{nad:q=>sdat(q,T,0)}));svet(c,Q+380,820,820,'255,206,110',.16);skam(c,Q,{sid:y<-40?0:1});
 konf(c,T,8.28,Q-520,1180,26,{q:3,v:2100,sh:1.0,r:36});konf(c,T,8.34,Q+560,1180,26,{q:9,v:2100,sh:1.0,r:36});
 konf(c,T,8.36,Q,900,20,{q:21,v:2000,sh:2.4,r:36});
 kot(c,'kot_otdyh',{x:Q-10,y:SID+58+y+h.y,s:.95,T,sy:h.sy,sx:h.sx,r:.05*Math.sin(pr*Math.PI)*(pr<1?1:0)+.012*Math.sin(T*5),hv:-12*pr*(1-pr)*4+7*spr(d,2,3)*(d>0?1:0),uh:[-5*Math.sin(pr*Math.PI),5*Math.sin(pr*Math.PI)],og:{h:.16*(1+.25*spr(T-t0,2.2,3)),st:'g'}});
c.restore()}
// ---- 4в. «Но завалил две недели работы»: четырнадцать дней слетают по одному, кот не видит
const T4=Array.from({length:14},(_,i)=>10.06+i*.115-(i*i)*.0016),K4=[70,-20,1.34];
const PO=i=>i%3==1?[1500+hash(i*4.7+2)*330,948+hash(i*2.9)*40,(hash(i*8.3)-.5)*2.2]:[470+(i*.618%1)*560,968+hash(i*2.9)*84,(hash(i*8.3)-.5)*2.2];
function listok(c,n,x,y,r,s,sy){c.save();c.translate(x,y);c.scale(1,sy);c.rotate(r);c.scale(s,s);pic(c,'d_l'+n,-160,-185,320,370);c.restore()}
function s4c(c,T){bel(c);const z=1+.03*u(T,9.4,11.95),rv=T4.reduce((s,t)=>s+(T>t?spr(T-t,6,16):0),0);c.save();kam(c,960,540,z);const [kx,ky,ks]=K4,cx_=kx+206*ks,cy_=ky+(118+185-8)*ks;
 c.save();c.translate(kx+206*ks,ky+30*ks);c.rotate(.012*rv);c.translate(-kx-206*ks,-ky-30*ks);pic(c,'d_kal',kx,ky,420*ks,520*ks);
 for(let i=13;i>=0;i--)if(T<T4[i]&&(i==0||T>=T4[Math.max(0,i-2)]))listok(c,i+1,cx_,cy_,0,ks,1);pic(c,'d_skoba',kx,ky+64*ks,420*ks,120*ks);c.restore();
 const Q=1210,Y=1000,let_=i=>{const p=u(T,T4[i],T4[i]+.78),F=PO(i),e=1-Math.pow(1-p,1.5);return[lerp(cx_,F[0],e),lerp(cy_,F[1],p*p)-240*Math.sin(Math.PI*Math.pow(p,.8))*(1-p*.4),lerp(0,F[2]+(i%2?5:-5),e),lerp(ks,.6,1-Math.pow(1-p,3)),p<.86?lerp(1,.75+.25*Math.cos(p*11+i),Math.min(1,p*5)):lerp(.6,.42,u(p,.86,1)),p]};
 // сначала упавшие за котом, потом кот, потом те, что перед ним
 const V=[];for(let i=0;i<14;i++)if(T>=T4[i])V.push([i,let_(i)]);for(const [i,q] of V)if(i%3==1||PO(i)[1]<Y&&q[5]>=1)listok(c,i+1,q[0],q[1],q[2],q[3],q[4]);
 ten(c,Q-30,Y+6,560,34,.34);const vz=ss(u(T,11.5,11.62)),d0=T-9.44;kot(c,'k_zaval',{x:Q,y:Y,s:.7,T,sy:1-.02*spr(d0,3,7),r:.006*Math.sin(T*2),zr:[lerp(5*Math.sin(T*7),-26,vz),lerp(3*Math.cos(T*5),-34,vz)],hv:-4+8*spr(T-11.5,2.4,4)*(T>11.5?1:0),uh:[T>11.5?5*spr(T-11.5,4,5):0,T>11.5?-5*spr(T-11.5,4,5):0],ml:[[9.8,.06],[11.46,.05]],og:{h:lerp(.15,.09,u(T,10.06,11.6)),st:{n:1-u(T,10.4,11.4),z:u(T,10.4,11.4)},dy:10}});
 for(const [i,q] of V)if(i%3!=1&&PO(i)[1]>=Y&&q[5]>=1)listok(c,i+1,q[0],q[1],q[2],q[3],q[4]);for(const [i,q] of V)if(i%3!=1&&q[5]<1)listok(c,i+1,q[0],q[1],q[2],q[3],q[4]);c.restore()}
// ---- 4г. «…и только из-за телефона»: телефон в лапах, лента летит
const SW4=[12.2,12.62,12.98,13.3];
function s4d(c,T){bel(c);const z=lerp(1.0,1.1,ss(u(T,11.95,13.67))),d=SW4.reduce((s,t)=>s+(T>t?spr(T-t,4,9):0),0);c.save();c.translate(960,540);c.scale(.95,.95);c.translate(-1597,-592);c.globalAlpha=1;komnata(c,g=>{g.fillStyle='#eef3fb';g.fillRect(-20,-20,1960,1340)},{n:'komn_bk'});c.restore();c.fillStyle='rgba(255,252,246,.42)';c.fillRect(0,0,W,H);
 c.save();kam(c,960,560,z,.006*Math.sin(T*1.4));const y=500+4*Math.sin(T*2.1)+3*d,r=-.03+.008*Math.sin(T*1.9);svet(c,960,y,820,'170,210,255',.25);tel(c,960,y,1.24,r,g=>lenta(g,T,SW4,{i0:5,d:.24}),{ten:1,vys:.6});derzh(c,960,y,1.24,r,{kto:['lp_l']});
 // вторая лапа листает снизу вверх
 let q=[1290,1130,1];SW4.forEach((t,i)=>{const n=SW4[i+1]||99;if(T>=t-.2&&T<n-.2)q=kf(T,[[t-.2,[1290,1130,1]],[t-.04,[1110,900,.2],eo],[t,[1100,870,0]],[t+.15,[1080,560,0],eo],[t+.3,[1290,820,1],ss],[t+.42,[1290,1130,1],ss]])});lapa(c,q[0],q[1],-.3,q[2]*.8,{fl:1,s:.98});c.restore()}
const PL=[[1.96,'s2',s2,['k_chasy0','v_bud','d_cif','ogon_n']],[4.08,'s3',s3,[...SLT,'stol_sverhu','lapa_kota']],[7.12,'s4a',s4a,[...X.SL,'d_sdat0','d_sdat1','d_kn_sdat0','d_kn_sdat1']],
 [8.25,'s4b',s4b,[...X.SL,'d_sdat0','d_sdat1','d_kn_sdat0','d_kn_sdat1','stena','komn','skam','kot_otdyh','ogon_g','ogon_n']],[9.4,'s4c',s4c,['k_zaval','k_zaval_bz','zr_k_zaval','zv_k_zaval','ogon_n','ogon_z','d_kal','d_skoba',...Array.from({length:14},(_,i)=>'d_l'+(i+1))]],[11.95,'s4d',s4d,[...SLT,'stena','komn_bk','nb_pered','lp_l','lp_r','lapa_kota']]];
module.exports={PL,sdat,tyan};
