'use strict';
// 2:26–2:39 и 3:07–3:23. За работой та же рука, «нет» и двадцать секунд, мозг жмёт кнопку, дело прямо перед тобой
const M=require('./mir.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,GLAZ,kam,naezd,zt,ogon,dym,zvezda,lin_,ugl,put,akv,pic,kot,hop,bel,svet,ten,shtr,nadst,R,TU,X,EW,EH,lenta,rolik,tel,SLT,SLD,znachok,lapa,nad,krP,konf,iskat,ramka,serd,POR}=M;
const {pyl}=require('./sceny_4.js'),{okno5,kartochka}=require('./sceny_6.js'),{bukvy}=require('./sceny_7.js'),{ruka,vopros,chert}=require('./sceny_8.js');
const KT=n=>[n,n+'_bz','zr_'+n,'zv_'+n].filter(iskat);
// ---- 29. «За работой то же самое»: телефон выезжает из-под стола, та же рука забирает его прямо из лапы
const G29=151.52,FC=[1092,1226],FS=.784,NK=.44,FA=NK-.262;
function s29(c,T){bel(c);const d=T-G29,m=T<149.36?naezd([1545,1015,.63],[1360,900,.80],ss(u(T,148.55,149.35))):naezd([1360,900,.80],[1440,860,.86],ss(u(T,150.4,151.5))),tr=d>0?spr(d,8,10)*6:0;c.save();kam(c,m[0],m[1]+tr,m[2]);
 const vy=eo(u(T,148.72,149.12)),d1=T-149.1,sv=ss(u(T,149.3,149.6))*(d<0?1:0),gl=ss(u(T,148.5,148.72)),cl=ss(u(T,150.55,150.8)),h=d>0?hop(T,G29+.02,26):{y:0,sy:1,sx:1};
 const kk=eo(u(T,G29,G29+.62)),TP=[lerp(FC[0],2360,kk),lerp(FC[1],210,kk)-150*Math.sin(Math.PI*kk)];
 // взгляд: ноутбук → вниз на телефон → рука → вслед телефону
 const zx=d>0?lerp(-30,26,kk):lerp(lerp(0,-58,gl),16,cl*.6),zy=d>0?lerp(30,-52,kk):lerp(lerp(4,52,gl),6,cl*.6);
 if(d>0)shtr(c,FC[0]+40,FC[1]-60,150,290,8,-2.7,.3,u(d,0,.26),13,5);
 kot(c,'z_nbt',{x:1535,y:2048,s:1,T,dyh:0,mig:0,zr:[zx,zy],hv:d>0?9*spr(d,2,3)+4*Math.sin(T*3):4*Math.sin(T*1.8),uh:[(d1>0?3*spr(d1,3,5):0)+(d>0?-6*spr(d,3,4):0),d>0?6*spr(d,3,4):0],ml:[[146.9,.05],[150.0,.06],[152.35,.05]],og:{h:.15,st:'n'}});
 if(sv>0)svet(c,1190,1010,330,'150,205,255',.22*sv);
 // окно «Сохраняю файл» над ноутбуком
 const p=back(u(T,147.5,147.68),1.8);if(p>0){c.save();c.translate(2150,430+(1-p)*120);c.scale(.94*Math.max(.02,p),.94*Math.max(.02,p));okno5(c,T,0,0,1,.012*Math.sin(T*2),{pr:u(T,147.7,170)*.95+.04,sek:20,t0:Math.min(T,147.7)});c.restore()}
 // телефон в лапе: из-под стола
 if(vy>0&&d<0){const s=236/642,l=330*(1-vy),nk=lerp(.13,NK,ss(u(T,149.05,149.5))),dr=.012*Math.sin(T*9)*(1-u(T,149.2,149.6));c.save();c.beginPath();c.rect(600,600,1100,799);c.clip();c.translate(FC[0]-20*(1-u(T,149.05,149.5))-Math.sin(.13)*l,FC[1]+13*(1-u(T,149.05,149.5))+Math.cos(.13)*l);c.rotate(nk+dr);c.scale(s,s);pic(c,'tel_zad',-321,-588);c.restore();pic(c,'nbt_lapa',854,1189)}
 if(T>150.42&&d<.75){const e=eo(u(T,150.5,G29-.04));if(d<0){const P=[lerp(3300,FC[0],e),lerp(1500,FC[1],e)];ruka(c,T,P[0],P[1],FS,FA,{pust:1})}else{ruka(c,T,TP[0]+ei(u(d,.4,.75))*1500,TP[1]-ei(u(d,.4,.75))*300,lerp(FS,.95,kk),lerp(FA,-.3,kk));if(d<.12)pic(c,'nbt_lapa',854,1189)}}
 c.restore()}
// ---- 30. «Почти наверняка ты скажешь себе „нет“, подождёшь двадцать секунд и вернёшься к делу»
const N30=155.24;
function voprosN(g,T){const b=g.createLinearGradient(0,0,0,EH);b.addColorStop(0,'#7cc4ff');b.addColorStop(1,'#4d86f0');g.fillStyle=b;g.fillRect(0,0,EW,EH);for(let i=0;i<9;i++){g.fillStyle='rgba(255,255,255,.09)';g.beginPath();g.arc((i*137)%EW,(i*211+T*14)%EH,30+i*7,0,TAU);g.fill()}g.save();g.translate(203,150);g.scale(1.6,1.6);znachok(g,12,{bez:1});g.restore();for(const [s,y,q,cl] of [['Тебе правда',404,50,'#fff'],['туда надо?',474,54,'#ffe04a']])nad(g,s,203,y,q,{al:'center',ob:16,col:cl});
 const n=T>N30,k=n?1-.09*Math.max(0,1-(T-N30)*7):1;for(const [t,y,c1,on] of [['Да',594,'#e8edf6',0],['Нет',724,n?'#41c96a':'#ffffff',1]]){g.save();g.translate(203,y);if(on)g.scale(k,k);g.beginPath();g.roundRect(-150,-52,300,104,40);g.fillStyle=c1;g.globalAlpha=on||!n?1:.6;g.fill();g.lineWidth=7;g.strokeStyle=TU;g.stroke();g.font='62px Ruka800';g.textAlign='center';g.fillStyle=on&&n?'#fff':TU;g.fillText(t,0,22);g.restore()}}
function s30(c,T){bel(c);const d=T-N30,uh_=ei(u(T,155.62,156.0)),m=T<157.5?naezd([960,610,1.5],[985,610,1.86],ss(u(T,155.6,156.3))):naezd([985,610,1.86],[985,712,1.86],ss(u(T,157.66,158.1))),ZK=157.2;c.save();kam(c,m[0],m[1]+(d>0?spr(d,8,14)*3:0),m[2]*(1+.02*u(T,156.3,158.7)));
 const pr=T<155.9?.22+.02*(T-153):lerp(.28,1,u(T,155.9,157.12)),se=Math.max(0,Math.round(20*(1-u(T,155.9,157.12))));
 X.ekr(c,T,{pech:T>157.95?(T-157.95)*1.9:0,kn:0,chas:'1431',ok:T<ZK+.22?{k:1-ei(u(T,ZK,ZK+.2)),pr,sek:se,t0:100}:null,got:T>ZK?1-u(T,157.72,157.84):0,kur:T>157.5?[lerp(1240,1010,io(u(T,157.8,158.1))),lerp(690,860,io(u(T,157.8,158.1)))]:null});pic(c,'nb_pered',-220,-130,2360,1760);
 if(T>157.12&&T<157.6)for(let i=0;i<9;i++){const a=i/9*TAU,e=eo(u(T,157.14,157.5));zvezda(c,960+Math.cos(a)*(120+330*e),590+Math.sin(a)*(60+210*e),20*Math.sin(Math.PI*u(T,157.14,157.58)),i%2?'#ffd23f':'#41c96a')}
 // рука с вопросом и лапа, которая жмёт «Нет»
 if(uh_<1){const p=eo(u(T,152.9,153.3)),x=lerp(1500,960,p)+uh_*500,y=lerp(-300,560,p)-uh_*1150,s=.92,a=-.262+.012*Math.sin(T*2.2);ruka(c,T,x,y,s,a,{ekr:g=>voprosN(g,T),ob:1});
  // точка кнопки «Нет» на экране
  const bx=x,by=y+(722-433)*.753*s,k=kf(T,[[154.5,0],[155.14,.86,eo],[N30,1,ei],[N30+.14,.8,eo],[155.62,0,ei]]);if(k>0)lapa(c,bx+20+(1-k)*170,by+46+(1-k)*760,-.12-(1-k)*.25,.16,{s:.6});
  if(d>0)shtr(c,bx,by,150,230,9,0,TAU,u(d,0,.24),9,6)}
 c.restore()}
// ---- 35. Внутри головы: мозг-домик, кот жмёт кнопку, выскакивают ролики; потом колпак
const NZ=[189.98,190.36,190.7,191.02,191.32,191.6,191.88,192.5,192.98],KOL=193.72;
function komnatka(c,T){// координаты картинки с кнопкой (×2)
 const d=T-KOL,nz=NZ.some(t=>T>=t&&T<t+.15)&&T<KOL,pos=nz||T>192.98&&T<193.1,kn=NZ.reduce((s,t)=>Math.max(s,T>=t?1-u(T,t+.1,t+.22):0),0)*(T<KOL?1:0),ot=d>0?eo(u(d,0,.16)):0;
 // телефонная лента, куда мозг смотрит: лоток, откуда вылетает удовольствие
 ten(c,1040,1884,480,26,.34);ten(c,1840,1890,460,26,.34);pic(c,'kn_stul',630,1030);
 // карточки-удовольствия выпрыгивают из-за тумбочки
 NZ.forEach((t0,i)=>{const p=T-t0-.03;if(p<0||p>1.5||T>KOL+.7&&p>1.2)return;const k=u(p,0,.2),x=1980+i%3*70+p*210+hash(i*3)*60,y=1330-620*Math.sin(Math.min(Math.PI*.5,p*4.4))+(p>.36?1300*(p-.36)**2:0),r=(hash(i*5.1)-.5)*.5+p*.5;c.save();c.globalAlpha=1-u(p,1.1,1.5);kartochka(c,POR[(i*2+1)%POR.length],x,y,.34*back(k,1.7),r,{ten:1});c.restore();if(i%2==0)for(let j=0;j<3;j++){const q=u(p,.08+j*.06,.95);if(q>0&&q<1)serd(c,1690+j*90+Math.sin(q*7+j)*24,1120-q*430-j*30,(1.5+.5*hash(i+j))*Math.sin(Math.PI*Math.min(1,q*1.4+.1)),1-ei(q),'#ff4d6d')}});
 pic(c,'kn_tumba',1430,1240);c.save();c.beginPath();c.moveTo(1500,900);c.lineTo(2200,900);c.lineTo(2200,1284);c.lineTo(1986,1284);c.quadraticCurveTo(1838,1318,1690,1284);c.lineTo(1500,1284);c.closePath();c.clip();pic(c,'kn_kup',1680,1190+20*kn);c.restore();
 const zv=T<189.7?[0,0]:[0,0],hv=5*Math.sin(T*(T<KOL?7:2.4)),uh=[d>0?-8*spr(d,3,4):0,d>0?8*spr(d,3,4):0];
 if(pos)kot(c,'kn_a',{x:1157,y:1500,s:1,T,dyh:.3,zr:zv,hv,uh,og:{h:.2,st:'n'}});
 else{const h=d>0?hop(T,KOL+.02,40):{y:0,sy:1,sx:1};kot(c,'kn_b',{x:1180-46*ot,y:1490+h.y,s:1,sy:h.sy,sx:h.sx,r:-.05*ot,T,dyh:.4,zr:d>0?[kf(T,[[KOL,0],[KOL+.15,8,eo]]),kf(T,[[KOL,0],[KOL+.15,-16,eo],[194.4,-16],[194.7,14,ss]])]:zv,hv,uh,ml:[[189.3,.05],[194.15,.05]],og:{h:d>0?lerp(.2,.12,ot):.17,st:'n'}})}
 // стеклянный колпак
 if(d>-.16){const f=Math.min(1,(d+.16)/.16),y=lerp(-900,0,f*f),s=.98;if(d>0){for(const q of [0,1])shtr(c,1838,1330,330,470,7,q?-.5:Math.PI-.5,q?.5:Math.PI+.5,u(d,0,.26),15,q)}c.save();c.translate(1838,1462+y);c.rotate(d>0?.014*sprs(d,3,7):0);pic(c,'d_kolp',-300*s,-600*s-10,600*s,700*s);c.restore();if(d>0)pyl(c,T,KOL,1838,1450,12,{r:26,v:300,w:300})}
 if(d>.1){const k=back(u(d,.1,.3),2);c.save();c.translate(1838,740);c.scale(k,k);nad(c,'15 секунд',0,0,130,{al:'center',ob:30});c.restore()}}
function domik(c,T,s,otkr){// домик-мозг: x,y — середина пола
 c.save();c.scale(s,s);c.shadowColor='rgba(74,44,32,.3)';c.save();pic(c,'mozg_dom',-880,-1106);c.restore();
 const AR=(q)=>{const w=486-q,h=606-q;c.beginPath();c.moveTo(-w,4);c.lineTo(-w,-h*.42);c.bezierCurveTo(-w,-h*1.06,-w*.5,-h*1.14,0,-h*1.14);c.bezierCurveTo(w*.5,-h*1.14,w,-h*1.06,w,-h*.42);c.lineTo(w,4);c.closePath()};
 AR(-26);c.fillStyle='#e58a90';c.fill();c.lineWidth=9;c.strokeStyle=TU;c.stroke();AR(0);const g=c.createLinearGradient(0,-800,0,0);g.addColorStop(0,'#ffe9d2');g.addColorStop(1,'#fff6ea');c.fillStyle=g;c.fill();c.save();AR(0);c.clip();
 // пол
 c.fillStyle='#f0a7a4';c.fillRect(-700,-96,1400,120);lin_(c,[[-700,-96],[700,-96]],5,'#9c4e55',3);
 c.save();c.translate(-588,-46-1884*.42+8);c.scale(.42,.42);komnatka(c,T);c.restore();
 // створки
 if(otkr<1){const w=510*(1-otkr);for(const zn of [-1,1]){c.save();c.translate(zn*(510-w/2),0);c.scale(w/590,1);c.fillStyle='#f3b57c';c.fillRect(-295,-840,590,860);for(let i=1;i<5;i++)lin_(c,[[-295+i*118,-840],[-295+i*118,10]],5,'#a5683a',i);lin_(c,[[-295,-840],[-295,10],[295,10],[295,-840]],9,TU,2);c.beginPath();c.arc(-zn*230,-330,24,0,TAU);c.fillStyle='#ffd23f';c.fill();c.lineWidth=7;c.strokeStyle=TU;c.stroke();c.restore()}}
 c.restore();AR(0);c.lineWidth=9;c.strokeStyle=TU;c.stroke();lin_(c,[[-900,4],[900,4]],8,TU,6);c.restore()}
function s35a(c,T){bel(c);const p=back(u(T,186.85,187.22),1.6),o=io(u(T,187.7,188.12)),q=io(u(T,188.35,189.75)),z=lerp(.93,2.1,q),d=T-187.74,X_=lerp(960,900,q),Y_=lerp(1046,1046+560,q);c.save();c.translate(X_,Y_);c.scale(z*Math.max(.02,p),z*Math.max(.02,p));if(d>0&&d<.6)c.rotate(.012*spr(d,6,8));ten(c,0,8,900,34,.3);domik(c,T,1,o);
 for(const zn of [-1,1])shtr(c,zn*760,-900,120,250,4,zn>0?-1.1:Math.PI-.1,zn>0?.1:Math.PI+1.1,u(T,187.2,187.5),13,zn+3);c.restore()}
function s35b(c,T){// та же комната крупно: стены розовые, как внутри домика
 const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'#ffe9d2');g.addColorStop(1,'#fff6ea');c.fillStyle=g;c.fillRect(0,0,W,H);const q=ss(u(T,191.5,192.6)),d=T-KOL,m=naezd([1330,1150,.74],[1420,1130,.80],q),m2=naezd(m,[1440,1100,.80],ss(u(T,193.5,193.9)));c.save();kam(c,m2[0],m2[1]+(d>0?spr(d,8,8)*14:0),m2[2]);
 // складки мозга по краям — комната внутри головы
 c.save();c.translate(1400,1870);c.scale(2.45,2.45);c.globalAlpha=1;c.save();c.beginPath();c.rect(-900,-900,1800,900);const w=470,h=520;c.moveTo(-w,4);c.lineTo(-w,-h*.42);c.bezierCurveTo(-w,-h*1.06,-w*.5,-h*1.12,0,-h*1.12);c.bezierCurveTo(w*.5,-h*1.12,w,-h*1.06,w,-h*.42);c.lineTo(w,4);c.closePath();c.clip('evenodd');pic(c,'mozg_dom',-880,-1106);c.restore();c.beginPath();c.moveTo(-w,4);c.lineTo(-w,-h*.42);c.bezierCurveTo(-w,-h*1.06,-w*.5,-h*1.12,0,-h*1.12);c.bezierCurveTo(w*.5,-h*1.12,w,-h*1.06,w,-h*.42);c.lineTo(w,4);c.lineWidth=3.6;c.strokeStyle=TU;c.stroke();c.restore();
 c.fillStyle='#f0a7a4';c.fillRect(-400,1800,3600,500);lin_(c,[[-400,1800],[3200,1800]],7,'#9c4e55',3);
 komnatka(c,T);c.restore()}
// ---- 36. «Пятнадцать секунд он ищет… и находит то, что лежит прямо перед тобой»
function s36(c,T){bel(c);const f=T-198.24,q=ss(u(T,198.2,199.3)),q2=ss(u(T,199.9,200.9)),m=q2>0?naezd([1330,1290,.90],[1270,1500+18*u(T,200.9,203.2),1.42+.07*u(T,200.9,203.2)],q2):naezd([1672,936,.58],[1330,1290,.90],q),sv=ss(u(T,200.3,201.1));c.save();kam(c,...m);
 const Z=[[194.9,40,20],[196.0,40,20],[196.12,-46,-52],[196.75,-46,-52],[196.9,30,-60],[197.35,30,-60],[197.5,58,-22],[198.05,58,-22],[198.24,-40,58],[203.2,-40,58]];const zr=[kf(T,Z.map((e,i)=>i?[e[0],e[1],eo]:[e[0],e[1]])),kf(T,Z.map((e,i)=>i?[e[0],e[2],eo]:[e[0],e[2]]))];
 kot(c,'z_okno',{x:1672,y:1882,s:1,T,dyh:0,mig:0,zr:[zr[0]*.62,zr[1]*.62],hv:4*Math.sin(T*(T<198.2?1.6:4)),uh:[f>0?6*spr(f,3,4):0,f>0?-6*spr(f,3,4):0],ml:[[195.5,.12],[196.82,.05],[199.2,.06],[201.6,.06]],og:{h:lerp(.13,.22,sv),st:{n:1,z:0}}});
 // телефон под колпаком на краю стола: туда нельзя
 const hx=2860,hy=1640;ten(c,hx,hy+16,250,30,.42);c.save();c.translate(hx,hy-16);pic(c,'v_tlezh',-190,-114,380,217);c.restore();svet(c,hx,hy-40,240,'160,208,255',.3+.12*Math.sin(T*5));
 // отсчёт — внутри колпака, над запертым телефоном
c.save();c.translate(hx,hy+20);c.scale(.84,.84);pic(c,'d_kolp',-300,-600,600,700);c.restore();nad(c,String(clamp(15-Math.floor((T-195.3)*2.1),0,15)),hx,hy-200,150,{al:'center',ob:30});
 // свет от листа — на морду
 if(sv>0){svet(c,1200,1780,760,'255,206,110',.5*sv);svet(c,1350,1450,420,'255,214,130',.26*sv)}
 // лист: «Отчёт» ложится на бумагу в её же наклоне
 c.save();put(c,[[772,1742],[1225,1682],[1640,1852],[1580,1890],[1026,1890]]);c.clip();if(sv>0){c.fillStyle='rgba(255,236,170,'+(.55*sv)+')';c.fillRect(700,1650,1000,260)}c.setTransform(...(()=>{const t=c.getTransform(),A=[.991,-.131],B=[.926*1.25,.379*1.25];return[t.a*A[0]+t.c*A[1],t.b*A[0]+t.d*A[1],t.a*B[0]+t.c*B[1],t.b*B[0]+t.d*B[1],t.a*772+t.c*1742+t.e,t.b*772+t.d*1742+t.f]})());bukvy(c,'Отчёт',226,112,112,T,200.86,{al:'c',dt:.05,ob:0,col:'#3b2d2a'});for(let i=0;i<4;i++)lin_(c,[[50,158+i*34],[50+350*u(T,201.2+i*.14,201.5+i*.14),158+i*34]],6,'#b7a89c',i);c.restore();
 for(let i=0;i<12;i++){const t0=200.6+i*.21,k=u(T,t0,t0+1.1);if(k<=0||k>=1)continue;zvezda(c,880+hash(i*3.1)*640,1760-hash(i*1.7)*40-k*260,(12+12*hash(i))*Math.sin(Math.PI*k),i%3?'#ffd23f':'#fff3c4')}c.restore()}
const PL=[[145.72,'s29',s29,[...KT('z_nbt'),'nbt_lapa','tel_zad','bumaga','r_tel','r_pust','r_bol','ogon_n',...X.SL]],[152.94,'s30',s30,[...SLT,...X.SL,'nb_pered','bumaga','ik_tt','r_tel','r_pust','r_bol','lapa_kota','ogon_n',...Array.from({length:20},(_,i)=>'ek_s'+i)]],
 [186.95,'s35a',s35a,[...SLT,...KT('kn_a'),...KT('kn_b'),'mozg_dom','kn_stul','kn_tumba','kn_kup','d_kolp','ogon_n']],[189.75,'s35b',s35b,[...SLT,...KT('kn_a'),...KT('kn_b'),'mozg_dom','kn_stul','kn_tumba','kn_kup','d_kolp','ogon_n']],[194.92,'s36',s36,[...KT('z_okno'),'d_kolp','v_tlezh','ogon_n','ogon_z']]];
module.exports={PL,domik,komnatka};
