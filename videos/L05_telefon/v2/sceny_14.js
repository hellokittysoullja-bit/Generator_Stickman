'use strict';
// 5:03–5:39. Первые три дня хуже: мозг злится и успокаивается; один вечер, тридцать дней, «до и после», четыре часа
const M=require('./mir.js');
const {W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,GLAZ,kam,naezd,zt,ogon,dym,zvezda,lin_,ugl,put,akv,pic,kot,hop,bel,svet,ten,shtr,nadst,R,TU,X,EW,EH,lenta,rolik,tel,SLT,SLD,znachok,lapa,nad,krP,konf,iskat,serd,POR,strel,komnata,okno,lampa,LAM,okr}=M;
const {pyl,puf}=require('./sceny_4.js'),{kartochka}=require('./sceny_6.js'),{bukvy,boksr}=require('./sceny_7.js'),{galka,chasy4}=require('./sceny_11.js'),{domik}=require('./sceny_10.js'),{tyan}=require('./sceny_2.js');
const KT=n=>[n,n+'_bz','zr_'+n,'zv_'+n].filter(iskat),SLK=['bumaga','stena','komn','skam','kot_spina','obl1','obl2','kusty','lampa','ogon_n','ogon_z'];
// след лапки
const sled=(c,x,y,s,col,r=0)=>{c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);c.fillStyle=col;for(const [X_,Y_,a,b,q] of [[-58,-14,19,26,-.5],[-22,-52,20,28,-.15],[22,-52,20,28,.15],[58,-14,19,26,.5]]){c.beginPath();c.ellipse(X_,Y_,a,b,q,0,TAU);c.fill()}c.beginPath();c.moveTo(0,-10);c.bezierCurveTo(34,-10,60,32,48,54);c.bezierCurveTo(38,72,16,60,0,60);c.bezierCurveTo(-16,60,-38,72,-48,54);c.bezierCurveTo(-60,32,-34,-10,0,-10);c.fill();c.restore()};
// паутина из угла
const pautina=(c,x,y,r,a0,a1,k=1,col='rgba(128,120,126,.85)',w=4)=>{if(k<=0)return;for(let i=0;i<5;i++){const a=lerp(a0,a1,i/4);lin_(c,[[x,y],[x+Math.cos(a)*r*.5*k,y+Math.sin(a)*r*.5*k],[x+Math.cos(a)*r*k,y+Math.sin(a)*r*k]],w,col,i)}for(let j=1;j<=3;j++){const P=[];for(let i=0;i<5;i++){const a=lerp(a0,a1,i/4),q=r*j/3.4*k;P.push([x+Math.cos(a)*q,y+Math.sin(a)*q]);if(i<4){const b=lerp(a0,a1,(i+.5)/4);P.push([x+Math.cos(b)*q*.86,y+Math.sin(b)*q*.86])}}lin_(c,P,w*.8,col,j)}};
// отрывной календарь: число n, прежний лист улетает в t0
function listok(c,x,y,s,n,T,t0){c.save();c.translate(x,y);c.scale(s,s);pic(c,'kalendar',-128,-160,256,319);const cf=(g,m)=>{g.textAlign='center';g.font='42px Ruka800';g.fillStyle=TU;g.fillText('день',6,-34);g.font='150px Ruka800';g.fillStyle='#e2433f';g.fillText(String(m),2,88)};cf(c,n);const k=u(T,t0,t0+.42);if(n>1&&k>0&&k<1){c.save();c.translate(-120*k,-330*eo(k));c.rotate(-1.1*k);c.globalAlpha=1-ei(k);put(c,[[-88,-92],[112,-96],[96,112],[-104,122]]);c.fillStyle='#fffaf3';c.fill();c.lineWidth=5;c.strokeStyle=TU;c.stroke();cf(c,n-1);c.restore()}c.restore()}
const ark=(c,w,h)=>{c.moveTo(-w,4);c.lineTo(-w,-h*.42);c.bezierCurveTo(-w,-h*1.06,-w*.5,-h*1.13,0,-h*1.13);c.bezierCurveTo(w*.5,-h*1.13,w,-h*1.06,w,-h*.42);c.lineTo(w,4);c.closePath()};
// ---- 50. «Только первые три дня будет хуже… И это хороший знак»
const D50=[304.2,304.66,305.12],Z50=307.34;
function s50(c,T){bel(c);const n=T<D50[0]?0:T<D50[1]?1:T<D50[2]?2:3,tn=n?D50[n-1]:303,dn=T-tn,o=io(u(T,308.05,308.42)),q=io(u(T,308.62,309.72)),dz=T-Z50,us=ss(u(T,307.5,308.5)),sil=[0,1,2,3.4][n]*(1-us);
 const kr=n?lerp([0,.3,.6][n-1],[.3,.6,1][n-1],ss(u(dn,0,.22)))*(1-us):0,tr=sil*4.5*Math.sin(T*TAU*(5+n*1.7)),h=n?hop(T,tn,18+16*n):hop(T,303.5,16);
 const m=naezd([950,552,1+.02*u(T,303.5,307)],[1150,792,2.62],q);c.save();kam(c,m[0],m[1]+(dz>0?spr(dz,8,12)*8:0)*(1-q),m[2]);
 for(let i=0;i<n*2;i++){const zn=i%2?1:-1;dym(c,1150+zn*(470+30*i),640-60*i,240+40*n,T*1.6,.5*(1-us)+.02,i*1.7)}
 ten(c,1150,1022,700,30,.3);c.save();c.translate(1150+tr,1014+h.y);c.rotate(tr*.0012);domik(c,T,.74*h.sy,o);if(kr>0){c.save();c.scale(.74*h.sy,.74*h.sy);c.beginPath();c.rect(-1000,-1200,2000,1260);ark(c,512,632);c.clip('evenodd');c.globalAlpha=.8*kr;c.imageSmoothingQuality='high';c.drawImage(okr('mozg_dom','#ff5f4a'),-880,-1106);c.restore()}c.restore();
 D50.forEach((t,i)=>{for(const zn of [-1,1])shtr(c,1150+zn*600,560,70,190+50*i,5,zn>0?-.9:Math.PI-.9,zn>0?.7:Math.PI+.7,u(T,t,t+.26),13+2*i,i*2+zn+3)});if(n==3&&T<307.4)for(let j=0;j<4;j++){const t=305.5+j*.46;for(const zn of [-1,1])shtr(c,1150+zn*600,560,80,220,5,zn>0?-.9:Math.PI-.9,zn>0?.7:Math.PI+.7,u(T,t,t+.24),13,j+zn)}
 if(T>D50[0]-.16){const k=back(u(T,D50[0]-.16,D50[0]+.04),1.8);listok(c,262,392,1.5*k,Math.max(1,n),T,tn)}
 // знак втыкается в пол
 if(T>Z50-.3){const p=u(T,Z50-.26,Z50),x=650,y=1040+lerp(-1300,0,p*p);c.save();c.translate(x,y);c.rotate(dz>0?.06*sprs(dz,2.6,4.5):-.05);ten(c,0,2,110,16,.4*p);put(c,ugl(-17,-440,34,440,8));c.fillStyle='#d8c0a0';c.fill();c.lineWidth=7;c.strokeStyle=TU;c.stroke();c.beginPath();c.arc(0,-560,178,0,TAU);c.fillStyle='#4cc45c';c.fill();c.lineWidth=11;c.stroke();c.beginPath();c.arc(0,-560,150,0,TAU);c.lineWidth=10;c.strokeStyle='#fff';c.stroke();sled(c,0,-566,1.45,'#fff');c.restore();if(dz>0){pyl(c,T,Z50,x,1040,9,{r:28,v:320,w:360});shtr(c,x,480,205,300,12,0,TAU,u(dz,0,.26),14,3)}}
 c.restore()}
// ---- комната мозга: стены в складках, пол, пульт под колпаком
function steny(c){const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'#ffe9d2');g.addColorStop(1,'#fff6ea');c.fillStyle=g;c.fillRect(0,0,W,H)}
function mozgi(c){c.save();c.translate(1400,1870);c.scale(2.45,2.45);c.save();c.beginPath();c.rect(-900,-900,1800,900);ark(c,470,520);c.clip('evenodd');pic(c,'mozg_dom',-880,-1106);c.restore();c.beginPath();ark(c,470,520);c.lineWidth=3.6;c.strokeStyle=TU;c.stroke();c.restore();c.fillStyle='#f0a7a4';c.fillRect(-900,1800,4600,600);lin_(c,[[-900,1800],[3700,1800]],7,'#9c4e55',3)}
function pult(c,T,nz,kol,o={}){const d=T-kol,kn=T<kol?nz.reduce((s,t)=>Math.max(s,T>=t?1-u(T,t+.1,t+.22):0),0):0;ten(c,1840,1890,460,26,.34);
 nz.forEach((t0,i)=>{const p=T-t0-.03,ns=T>312.16&&T<313.5?1-u(T,312.16,312.3):1;if(p<0||p>1.4)return;const k=u(p,0,.2),x=1960+i%3*80+p*220+hash(i*3+1)*60,y=1330-640*Math.sin(Math.min(Math.PI*.5,p*4.4))+(p>.36?1300*(p-.36)**2:0),r=(hash(i*5.1)-.5)*.5+p*.5;c.save();c.globalAlpha=1-u(p,1.05,1.4);kartochka(c,POR[(i*3+2)%POR.length],x,y,.34*back(k,1.7),r,{ten:1});c.restore();for(let j=0;j<3;j++){const q=u(p,.08+j*.06,.95);if(q>0&&q<1&&ns>0)serd(c,1690+j*90+Math.sin(q*7+j)*24,1120-q*430-j*30,(1.5+.5*hash(i+j))*Math.sin(Math.PI*Math.min(1,q*1.4+.1)),(1-ei(q))*ns,'#ff4d6d')}});
 pic(c,'kn_tumba',1430,1240);c.save();c.beginPath();c.moveTo(1500,900);c.lineTo(2200,900);c.lineTo(2200,1284);c.lineTo(1986,1284);c.quadraticCurveTo(1838,1318,1690,1284);c.lineTo(1500,1284);c.closePath();c.clip();pic(c,'kn_kup',1680,1190+20*kn);c.restore();
 if(d>-.16){const f=Math.min(1,(d+.16)/.16),y=lerp(-900,0,f*f),s=.98,uk=o.ud||0;if(d>0)for(const q of [0,1])shtr(c,1838,1330,330,470,7,q?-.5:Math.PI-.5,q?.5:Math.PI+.5,u(d,0,.26),15,q);c.save();c.translate(1838+uk*14,1462+y);c.rotate((d>0?.014*sprs(d,3,7):0)+uk*.03);pic(c,'d_kolp',-300*s,-600*s-10,600*s,700*s);c.restore();if(d>0)pyl(c,T,kol,1838,1450,12,{r:26,v:300,w:300})}}
// ---- 51а. «Мозг привык получать маленькое удовольствие за секунду, а теперь его заставляют ждать, и он злится»
const NZ=[310.34,310.78,311.2,311.6,311.98,312.36],K51=313.44,U51=[315.52,315.86,316.12];
function s51a(c,T){steny(c);const q=ss(u(T,312.6,313.5)),d=T-K51,bk=T>315.2,m=naezd([1350,1150,.76],[1400,1110,.82],q),tu=U51.reduce((a,t)=>a+(T>t?spr(T-t,7,11)*12:0),0);c.save();kam(c,m[0]+tu,m[1]+(d>0?spr(d,8,8)*14:0),m[2]);mozgi(c);
 const ud=U51.reduce((a,t)=>a+(T>t?sprs(T-t,7,8):0),0),d3=T-315.2;
 if(!bk){ten(c,1040,1884,480,26,.34);pic(c,'kn_stul',630,1030)}else{const p=u(d3,0,.5);if(p<1){c.save();c.translate(1050-1300*eo(p),1500-300*Math.sin(Math.PI*p*.8));c.rotate(-2.2*p);pic(c,'kn_stul',-420,-480);c.restore()}}
 pult(c,T,NZ,K51,{ud});
 // за секунду
 if(T>312.3&&T<K51){const k=back(u(T,312.34,312.52),2)*(1-ei(u(T,K51-.16,K51-.02)));c.save();c.translate(1800,756);c.scale(k,k);nad(c,'1 сек',0,0,154,{al:'center',ob:32});c.restore()}
 if(T>313.7){const k=back(u(T,314.0,314.2),2),s=clamp(15-Math.floor(T-314.57),0,15);c.save();c.translate(1868,736);c.scale(k,k);nad(c,'жди '+s+' сек',0,0,128,{al:'center',ob:28});c.restore()}
 if(!bk){const nz=NZ.some(t=>T>=t&&T<t+.15),ot=d>0?eo(u(d,0,.16)):0,h=d>0?hop(T,K51+.02,40):{y:0,sy:1,sx:1},hv=5*Math.sin(T*(d<0?7:2.4)+0),zl=ss(u(T,314.7,315.15));
  if(nz)kot(c,'kn_a',{x:1157,y:1500,s:1,T,dyh:.3,hv,og:{h:.2,st:'n'}});else kot(c,'kn_b',{x:1180-46*ot,y:1490+h.y,s:1,sy:h.sy,sx:h.sx,r:-.05*ot+zl*.01*Math.sin(T*50),T,dyh:.4,zr:d>0?[kf(T,[[K51,0],[K51+.15,8,eo],[314.3,8],[314.45,-6,eo],[314.9,-6],[315.0,12,eo]]),kf(T,[[K51,0],[K51+.15,-16,eo],[314.3,-16],[314.45,16,ss],[314.9,16],[315.0,2,eo]])]:[0,0],hv,uh:[d>0?-8*spr(d,3,4):0,d>0?8*spr(d,3,4):0],ml:[[310.05,.05],[314.6,.05]],og:{h:lerp(d>0?.12:.17,.24,zl),st:'n'}})}
 else{const bl=t=>{const d=T-t;return d<-.16||d>.28?0:d<-.06?-.5*ss(u(d,-.16,-.06)):d<0?lerp(-.5,1,u(d,-.06,0)):1-ss(u(d,.05,.24))},v=U51.reduce((a,t)=>a+bl(t),0),h=hop(T,315.22,50);ten(c,760,1884,520,28,.36);
  for(const t of U51)shtr(c,1560,1290,120,270,10,1.6,4.7,u(T,t,t+.2),16,t*7|0,'#ff8a2b');
  kot(c,'k_boks',{x:714+v*66,y:1880+h.y,s:.66,T,r:.05*v-.01,sy:h.sy,sx:h.sx,hv:10*Math.sin(T*8),uh:[-3*v,3*v],og:{h:.21,st:'n'},nad:g=>{boksr(g,v)}});
  dym(c,520,900,330,T*1.8,.6,1);dym(c,960,860,330,T*1.8,.6,2.4)}
 c.restore()}
// ---- 51б. «К телефону тянет ещё сильнее»: магнит, лапы скребут пол
const G51=317.24,P51=317.62;
function s51b(c,T){steny(c);const d=T-P51,d2=T-G51,m=naezd([1500,1160,.70],[1560,1150,.74],ss(u(T,316.2,317.5)));c.save();kam(c,m[0]+(d>0?spr(d,8,9)*16:0),m[1],m[2]);mozgi(c);
 const s=1.0+.2*back(u(T,G51-.06,G51+.12),2),x=T<316.95?kf(T,[[316.2,720],[316.42,900,eo],[316.62,850,ss],[316.9,980,eo]]):T<G51+.06?lerp(980,950,ss(u(T,316.95,G51))):lerp(950,1540,Math.pow(u(T,G51+.06,P51),1.8)),dr=d<0?Math.sin(T*TAU*9)*(d2>0?7:4):0;
 // волны притяжения
 const N=d2>0?7:4;for(let i=0;i<N;i++){const p=((T*(d2>0?2.2:1.4)+i/N)%1),X_=lerp(2080,x+760,p);if(d>0)break;c.save();c.globalAlpha=.8*Math.sin(Math.PI*p);c.beginPath();c.arc(X_+520,1180,560,Math.PI*.84,Math.PI*1.16);c.lineWidth=lerp(18,9,p);c.strokeStyle='#5aa9ff';c.lineCap='round';c.stroke();c.restore()}
 // следы когтей
 if(x>760)for(let i=0;i<4;i++)lin_(c,[[430+i*36,1846+i*16],[(430+x-560)/2+i*36,1850+i*16],[x-560+i*36,1846+i*16]],7,'#a8525a',i);
 const mw=1120*632/1748*s;c.save();c.translate(2320,1880);c.rotate((d>0?.05*sprs(d,3,5):0)+.004*Math.sin(T*60)*(d<0?1:0));ten(c,0,0,260,22,.36);svet(c,0,-520,760,'120,190,255',.34+(d2>0?.2:0));pic(c,'v_magnit',-mw/2,-1120*s,mw,1120*s);c.restore();
 ten(c,x+40,1884,560*(d>0?.6:1),28,.34);
 if(d<0)kot(c,'k_magnit',{x:x+dr,y:1880-60*Math.sin(Math.PI*.5*u(T,G51+.1,P51)),s:.64,T,r:-.03+.012*Math.sin(T*TAU*6)+.08*u(T,G51+.1,P51),hv:-9,uh:[-5,-5],og:{h:d2>0?.27:.2,st:'n',nak:0}});
 else{const h=hop(T,P51,40);shtr(c,2160,1300,120,300,12,1.7,4.6,u(d,0,.26),18,5);kot(c,'k_kolpak',{x:1790,y:1880+h.y,s:.60,T,r:.07-.03*Math.exp(-d*4),sy:h.sy,sx:h.sx,hv:7*Math.sin(T*8),uh:[-5,-4],og:{h:.27,st:'n'}});for(let i=0;i<7;i++){const q=((T-P51)*1.1+i*.143)%1;if(T-P51>i*.1)serd(c,2130+hash(i*3.1)*380,1060-q*520,(1.4+hash(i))*Math.sin(Math.PI*q),.95,'#ff4d6d')}}
 c.restore()}
// ---- 52а. «Значит, схема работает»: карточка, лапа ставит галочку
function s52a(c,T){bel(c);const t0=319.86,d=T-t0,pd=u(T,318.72,319.02),e=eo(pd),z=1+.05*u(T,318.7,320.45),x=930,y=540;c.save();kam(c,960,540+(d>0?spr(d,8,12)*9:0),z);nadst(c,'v_karta2',x+lerp(-900,0,e),y+lerp(300,0,e),-.05+lerp(-.6,0,e),1.8,{w:420,h:520,vys:1-e});
 const k=u(T,t0,t0+.2);if(k>0){c.save();c.translate(x+296,y+376);c.scale(1+.3*Math.sin(Math.PI*k),1+.3*Math.sin(Math.PI*k));c.rotate(-.12);c.beginPath();c.arc(0,0,112,0,TAU);c.fillStyle='#5fcf5a';c.fill();c.lineWidth=12;c.strokeStyle=TU;c.stroke();galka(c,-2,6,2.9,k,'#fff');c.restore();shtr(c,x+296,y+376,140,230,13,0,TAU,u(d,0,.26),15,3)}
 const q=kf(T,[[319.2,[1700,1500,.3]],[319.66,[1470,1010,.8],eo],[t0,[x+318,y+420,0],ei],[t0+.12,[x+318,y+420,0]],[t0+.42,[1640,1220,.5],eo],[320.45,[1760,1460,.4],ss]]);if(T>319.2)lapa(c,q[0],q[1]+20,-.42,q[2],{s:1.05});c.restore()}
// ---- 52б. «Через несколько дней он перестаёт спорить»: тот же угол, четыре дня подряд
const DN=[[320.4,4,'k_boks',.62,820,.22,'n'],[320.84,5,'kot_dumaet',.74,900,.15,'n'],[321.26,6,'k_pech',.62,940,.13,'n'],[321.74,7,'kot_otdyh',.80,900,.15,'g']];
function s52b(c,T){steny(c);let i=0;while(i<3&&T>=DN[i+1][0])i++;const [t0,n,p,s,x,og,st]=DN[i],d=T-t0,m=naezd([1330,1130,.74],[1180,1130,.84],ss(u(T,321.7,323.1)));c.save();kam(c,m[0],m[1],m[2]);mozgi(c);listok(c,560,700,1.75,n,T,t0);pult(c,T,[],300,{ud:i==0?.6*Math.sin(T*40)*Math.exp(-d*4):0});
 if(i>1)pautina(c,1550,1444,190,-Math.PI*.985,-Math.PI*.56,ss(u(T,321.3,321.9)));
 const h=hop(T,t0,24+(i==3?20:0));ten(c,x+20,1884,440,28,.36);
 kot(c,p,{x,y:1880+h.y,s,sy:h.sy,sx:h.sx,T,r:i==0?.02*Math.sin(T*30):0,zr:i==1?[lerp(18,4,ss(u(T,321.0,321.15))),-10]:i==2?[26,-14]:null,hv:i==0?10*Math.sin(T*9):5*Math.sin(T*2.2),uh:[4*spr(d,3,5),-4*spr(d,3,5)],og:{h:og,st},nad:i?undefined:g=>boksr(g,0)});c.restore()}
// ---- 53а. «Вот так за один вечер можно перестать залипать в телефоне»: вечер, лапы отлипают
const L53=[325.2,325.42,325.7],V53=325.74;
function s53a(c,T){bel(c);const k=kf(T,[[323.15,.18],[325.0,1,x=>x*x*(3-2*x)]]),on=324.42,lk=u(T,on,on+.12),d=T-V53,z=lerp(.93,1.0,u(T,323.15,327))*(d>0?1+.02*spr(d,5,8):1);c.save();kam(c,2330-120*ss(u(T,325.6,326.4))+(d>0?spr(d,8,10)*8:0),700,z);komnata(c,g=>X.ekr(g,T,{got:1,chas:T<324.3?'1840':'2108'}),{okno:()=>okno(c,T,k,{dx:1500*ss(u(T,323.15,325.2))})});lampa(c,lk);
 const Y=1096,s=.44,ry=T<L53[0]?kf(T,[[323.15,0],[323.55,0],[323.85,90,eo],[324.0,40,ei],[324.2,60],[324.5,190,eo],[324.66,120,ei],[324.8,140],[325.2,330,eo]]):T<L53[2]?lerp(330,420,u(T,L53[0],L53[2])):420,dr=d<0?Math.sin(T*TAU*11)*2.4*clamp(ry/160):0,x=2126-ry+dr,TX=2650;
 // телефон на столе: качнулся и погас
 const tl=d>0?.16*sprs(d,2.2,3):-.03*clamp(ry/300);ten(c,TX,Y+2,150,18,.42);c.save();c.translate(TX,Y-4);c.rotate(tl);const gs=.96*u(T,326.1,326.3);tel(c,0,-226,.5,0,g=>lenta(g,T,Math.floor((T-323)*1.2)+io(clamp((((T-323)*1.2)%1)/.35)),{i0:6,d:1}),{ten:0,gas:gs});c.restore();
 const A=[[TX-108,Y-150],[TX-108,Y-232],[TX-106,Y-190]],W2=(px,py)=>[x+(px-900)*s,Y+(py-1480)*s],B=[W2(1650,1090),W2(1880,930),W2(1780,1010)];
 if(T<V53+.4)A.forEach((a,i)=>tyan(c,a,d>0?[a[0]-420,a[1]]:B[i],15-i*2,u(T,L53[i],L53[i]+.16),i));
 for(const t of L53)shtr(c,2360,Y-190,40,150,7,0,TAU*.8,u(T,t,t+.18),9,t*9|0);
 if(d<0){ten(c,x+20,Y+4,330,20,.4);kot(c,'k_magnit',{x,y:Y,s,T,r:-.03-.10*clamp(ry/330),hv:-6,uh:[-3,-3],og:{h:.15,st:'n',nak:0}})}
 else{const p=u(d,0,.34),h=hop(T,V53+.34,22);ten(c,1690,Y+4,300,20,.4*p);kot(c,'k_upal',{x:lerp(1860,1690,eo(p)),y:Y-150*Math.sin(Math.PI*p)+h.y,s:.52,T,r:-.5*(1-eo(p)),sy:h.sy,sx:h.sx,hv:6*Math.sin(T*5),ml:[[326.5,.06]],og:{h:.15,st:'n'}});if(d>.34)pyl(c,T,V53+.34,1690,Y,9,{r:20,v:260,w:320})}
 c.restore()}
// ---- 53б. «Тридцать дней»: кот пробегает месяц, на каждом дне след
const K30=[327.12,328.78],CW=196,CH=150,X30=374,Y30=270;
function s53b(c,T){bel(c);const f=lerp(0,30,u(T,...K30)),n=Math.floor(f),d=T-K30[1],z=1.0+.05*u(T,327,329.4);c.save();kam(c,960,545+(d>0?spr(d,8,12)*9:0),z);
 c.save();c.shadowColor='rgba(74,44,32,.3)';c.shadowBlur=34*z;c.shadowOffsetY=16*z;put(c,ugl(X30-46,Y30-196,CW*6+92,CH*5+240,34));c.fillStyle='#fffdf8';c.fill();c.restore();c.save();put(c,ugl(X30-46,Y30-196,CW*6+92,CH*5+240,34));c.clip();c.fillStyle='#ff7a66';c.fillRect(X30-60,Y30-210,CW*6+120,170);c.restore();lin_(c,ugl(X30-46,Y30-196,CW*6+92,CH*5+240,34),9,TU,2,true);lin_(c,[[X30-44,Y30-40],[X30+CW*6+44,Y30-40]],7,TU,3);
 for(let i=0;i<7;i++){const x=X30+60+i*(CW*6-120)/6;lin_(c,[[x,Y30-226],[x,Y30-160]],20,TU,i);lin_(c,[[x,Y30-226],[x,Y30-160]],9,'#dfe5ee',i)}
 c.font='110px Ruka800';c.textAlign='center';c.fillStyle='#fff';c.fillText('30 дней',960,Y30-74);
 for(let i=0;i<30;i++){const x=X30+(i%6)*CW,y=Y30+Math.floor(i/6)*CH,on=i<f-.3,p=u(f,i+.3,i+1.6);put(c,ugl(x+10,y+8,CW-20,CH-16,18));c.fillStyle=on?['#ffe9c4','#d8f3cc','#d8ebff'][Math.floor(i/6)%3]:'#f6f1ec';c.fill();lin_(c,ugl(x+10,y+8,CW-20,CH-16,18),4.5,on?TU:'#cfc4bb',i,true);c.font='44px Ruka800';c.textAlign='left';c.fillStyle=on?'#7a6a60':'#a99d94';c.fillText(String(i+1),x+26,y+54);if(on){const e=back(p,2.4);sled(c,x+CW*.6,y+CH*.56,.62*e,'#ff8a3c',(hash(i*2.7)-.5)*.5)}}
 // кот бежит по строкам
 if(f<30){const r=Math.floor(f/6),q=f-r*6,x=X30+(q+.1)*CW,y=Y30+(r+1)*CH-14,sk=Math.abs(Math.sin(f*Math.PI));kot(c,'k_shag',{x,y:y-46*sk,s:.135,T,r:-.08*Math.cos(f*Math.PI*2),hv:8*Math.sin(T*20),uh:[4*Math.sin(T*26),-4*Math.sin(T*26)],og:{h:.17,st:'n'}})}
 else{const h=hop(T,K30[1]+.04,34);shtr(c,X30+CW*6+134,860,250,350,12,0,TAU,u(d,0,.26),13,4);ten(c,X30+CW*6+134,1052,220,20,.3);puf(c,X30+CW*6+134,1056,.52,'#8fb7ea');kot(c,'kot_otdyh',{x:X30+CW*6+134,y:1000+h.y,s:.42,sy:h.sy,sx:h.sx,T,hv:6*Math.sin(T*3),og:{h:.16,st:'g'}});konf(c,T,K30[1],X30+CW*5.6,Y30+CH*4.4,26,{v:900,sh:1})}
 c.restore()}
// веки уставшего кота: верхняя линия глаза и нижняя — по рисунку
const VEKI=[[[[1286,1362],[1350,1351],[1400,1345],[1450,1341],[1506,1338]],[[1290,1364],[1300,1390],[1320,1407],[1350,1418],[1385,1422],[1420,1419],[1455,1408],[1480,1390],[1502,1346]]],[[[1662,1335],[1720,1336],[1760,1338],[1800,1342],[1850,1351],[1891,1361]],[[1667,1342],[1675,1370],[1695,1392],[1725,1408],[1760,1415],[1790,1416],[1825,1411],[1855,1399],[1887,1364]]]];
// ---- 53в. «Самое большое „до и после“ в твоей жизни»: шторка между двумя утрами
function s53v(c,T){bel(c);const XS=kf(T,[[329.3,2100],[331.05,2100],[331.4,1560,eo],[331.7,1590],[332.42,-90,x=>x*x*(3-2*x)],[332.6,-140,eo],[333.5,-140]]),z=.652*(1+.035*u(T,329.3,333.4)),d=T-332.4;
 const kd=g=>{g.translate(960,560);g.scale(z,z);g.translate(-1536,-1130)};
 c.save();kd(c);pic(c,'z_ust');const mg=(T*1.6%1)<.62;if(!mg){c.fillStyle='rgba(38,34,36,.72)';put(c,[[462,1350],[482,1348],[482,1432],[462,1432]]);c.fill()}
 // веки тяжёлые: глаз смыкается и опять приоткрывается
 const v=clamp(.5-.5*Math.cos((T-329.3)*2.6))*.66*(T<331.6?1:.3);VEKI.forEach(([V,N],q)=>{const n=24,at=(P,t)=>{const x=lerp(P[0][0],P[P.length-1][0],t);let i=0;while(i<P.length-2&&P[i+1][0]<x)i++;const f=(x-P[i][0])/(P[i+1][0]-P[i][0]);return[x,lerp(P[i][1],P[i+1][1],f)]},L=[];for(let i=0;i<=n;i++){const t=i/n,A=at(V,t),B=at(N,t);L.push([lerp(A[0],B[0],v),lerp(A[1],B[1]-4,v)])}
  if(v>.012){c.save();c.beginPath();V.forEach((p,i)=>i?c.lineTo(p[0],p[1]-15):c.moveTo(p[0],p[1]-15));for(let i=n;i>=0;i--)c.lineTo(L[i][0],L[i][1]);c.closePath();c.clip();const im=IMG['z_ust'],x0=V[0][0]-12,w=V[V.length-1][0]-x0+12;c.drawImage(im,x0,1238,w,86,x0,1316,w,86);c.fillStyle='rgba(28,24,25,.16)';c.fillRect(x0,1300,w,130);c.restore();lin_(c,L,15,'#141011',q+1)}});
 for(let i=0;i<3;i++){const p=((T-329.3)*.55+i/3)%1;c.save();c.globalAlpha=Math.sin(Math.PI*p)*.9;c.font=(70+70*p)+'px Ruka800';c.fillStyle='#5b7fc7';c.fillText('z',1990+p*180+20*Math.sin(p*6+i),1010-p*330);c.restore()}
 c.restore();
 if(XS<1960){c.save();c.beginPath();c.rect(XS,0,W-XS+4,H);c.clip();c.fillStyle='#fff';c.fillRect(0,0,W,H);kd(c);const sv=ss(u(T,331.6,332.6));kot(c,'z_bodr',{x:1536,y:2048,s:1,T,dyh:0,mig:0,zr:[kf(T,[[331,-30],[332.4,-30],[332.55,0,eo],[333.5,0]]),kf(T,[[331,0],[332.4,0],[332.55,-4,eo]])],uh:[d>0?5*spr(d,3,4):0,d>0?-5*spr(d,3,4):0],ml:[[332.72,.05],[332.9,.04]]});svet(c,1770,1180,1500,'255,222,140',.13*sv);for(let i=0;i<10;i++){const q=((T-331.4)*.6+hash(i*3.7))%1;zvezda(c,1100+hash(i*1.9)*1350,1180-hash(i*5.3)*560-q*90,(15+16*hash(i))*Math.sin(Math.PI*q)*sv,i%3?'#ffd23f':'#fff3c4')}c.restore()}
 // шторка и лапа на ней
 if(XS<2050){c.fillStyle=TU;c.fillRect(XS-13,0,26,H);c.fillStyle='#fff';c.fillRect(XS-6.5,0,13,H);c.beginPath();c.arc(XS,560,76,0,TAU);c.fillStyle='#fff';c.fill();c.lineWidth=11;c.strokeStyle=TU;c.stroke();for(const zn of [-1,1]){c.beginPath();c.moveTo(XS+zn*52,560);c.lineTo(XS+zn*20,534);c.lineTo(XS+zn*20,586);c.closePath();c.fillStyle='#ff8a3c';c.fill();c.lineWidth=6;c.stroke()}
  const uh=ei(u(T,332.62,333.0));if(uh<1)lapa(c,XS+34,632+uh*700,.06+.05*Math.sin(T*3),.05,{s:.78})}
 const k1=back(u(T,331.42,331.6),2);if(k1>0&&XS>60){c.save();c.beginPath();c.rect(0,0,XS-14,H);c.clip();c.translate(330,230);c.scale(k1,k1);nad(c,'до',0,0,230,{al:'center',ob:44});c.restore()}
 // «после» лежит на чистой стене, на картинки не заходит; шторка стирает одно слово и открывает другое
 if(XS<1500){c.save();c.beginPath();c.rect(XS+14,0,W+200,H);c.clip();nad(c,'после',640,230,215,{al:'center',ob:42});c.restore()}}
// ---- 54а. «Так я теперь работаю…»: письмо, которое лежало «в конце», открывается
const O54=333.62,Q54=334.2;
function s54a(c,T){bel(c);const d=T-Q54,z=1+.05*u(T,333.35,334.7),p=u(T,333.3,333.5),kl=io(u(T,O54,O54+.24)),ls=back(u(T,O54+.2,Q54+.02),1.3),x=960,y=760,w=980,h=560,cs=Math.cos(kl*Math.PI);c.save();kam(c,960,560+(d>0?spr(d,8,12)*9:0),z);const ey=lerp(700,0,eo(p));c.translate(0,ey);
 svet(c,x,y-300,760,'255,214,120',.5*ls);ten(c,x,y+300,560,34,.36);
 const E=(P,f)=>{put(c,P);c.fillStyle=f;c.fill();c.lineWidth=11;c.lineJoin='round';c.strokeStyle=TU;c.stroke()},L=x-w/2,R_=x+w/2,V=y-h/2,N=y+h/2;
 // клапан за карточкой, когда открыт
 E([[L,V],[R_,V],[R_,N],[L,N]],'#efe9e2');if(cs<0)E([[L,V],[x,V+330*cs],[R_,V]],'#fbf7f2');
 // карточка
 if(ls>0){const Y=lerp(y+40,y-330,ls);c.save();c.beginPath();c.rect(0,-900,W,V+900+h*.5);c.clip();c.save();c.translate(x,Y);c.rotate(d>0?.02*sprs(d,2.6,5):0);put(c,ugl(-400,-250,800,560,26));c.fillStyle='#fff7dc';c.fill();c.lineWidth=9;c.strokeStyle=TU;c.stroke();nad(c,'4 часа',0,-18,178,{al:'center',ob:36,col:'#ff8a3c'});c.font='84px Ruka800';c.textAlign='center';c.fillStyle=TU;c.fillText('подряд',0,96);c.restore();c.restore();if(d>0)shtr(c,x,y-370,470,600,14,-Math.PI*.98,-.02,u(d,0,.28),16,5)}
 E([[L,V],[x-60,y+30],[L,N]],'#fffdfa');E([[R_,V],[x+60,y+30],[R_,N]],'#fffdfa');E([[L,N],[x-70,y+6],[x,y-24],[x+70,y+6],[R_,N]],'#fff');
 if(cs>=0){E([[L,V],[x,V+330*cs],[R_,V]],'#fff');if(cs>.2){c.save();c.translate(x,V+300*cs);c.scale(1,cs);c.beginPath();c.arc(0,0,92,0,TAU);c.fillStyle='#fff';c.fill();sled(c,0,-4,1.15,'#8b8688');c.restore()}}
 // лапы держат конверт
 lapa(c,L+70,N-16,.42,.05,{s:.86});lapa(c,R_-70,N-16,-.42,.05,{s:.86,fl:1});c.restore()}
// ---- 54б, 54в. Одни и те же часы: теперь четыре часа — раньше не выдерживал двадцати минут
function s54b(c,T){bel(c);const h4=4*io(u(T,334.72,335.44)),d=T-335.44,m=naezd([1690,960,.60],[1700,960,.62],u(T,334.6,336.05));c.save();kam(c,m[0],m[1]+(d>0?spr(d,8,12)*8:0),m[2]);svet(c,1660,1100,1500,'255,214,120',.3);
 kot(c,'z_nau',{x:1672,y:1882,s:1,T,dyh:0,mig:0,zr:[6*Math.sin(T*5),4],hv:4*Math.sin(T*2.2),uh:[0,0],og:{h:.17,st:'g'}});dym(c,670,1290,170,T*1.2,.5,3);chasy4(c,T,690,560,1.75,9+h4,h4);if(d>-.04){const e=back(u(d,-.04,.14),2);c.save();c.translate(2620,470);c.scale(e,e);nad(c,'4 часа',0,0,270,{al:'center',ob:48});c.restore();shtr(c,690,560,430,540,12,0,TAU,u(d,0,.26),15,9)}c.restore()}
const S54=337.4,FC54=[1092,1226],NK54=.44;
function s54v(c,T){bel(c);const mi=20*ss(u(T,336.3,337.3)),d=T-S54,m=naezd([1560,1010,.60],[1540,1010,.63],u(T,336.0,338.8));c.save();kam(c,m[0],m[1]+(d>0?spr(d,8,12)*8:0),m[2]);
 const vy=eo(u(T,S54-.16,S54+.1)),h=T>336.9?1:0,zx=kf(T,[[336,0],[336.7,0],[336.85,-46,eo],[337.0,0,eo],[337.15,-50,eo],[339,-50]]),zy=kf(T,[[336,4],[336.7,4],[336.85,40,eo],[337.0,4,eo],[337.15,50,eo],[339,50]]);
 kot(c,'z_nbt',{x:1535,y:2048,s:1,T,dyh:0,mig:0,zr:[zx,zy],hv:(h?9:4)*Math.sin(T*(h?5:1.8)),uh:[d>0?4*spr(d,3,5):0,d>0?-4*spr(d,3,5):0],ml:[[336.4,.05],[338.2,.06]],og:{h:.15-.03*u(d,0,.4),st:'n'}});
 if(vy>0){const s=236/642,l=330*(1-vy);svet(c,1190,1010,330,'150,205,255',.24*vy);c.save();c.beginPath();c.rect(600,600,1100,799);c.clip();c.translate(FC54[0]-Math.sin(.13)*l,FC54[1]+Math.cos(.13)*l);c.rotate(NK54);c.scale(s,s);pic(c,'tel_zad',-321,-588);c.restore();pic(c,'nbt_lapa',854,1189)}
 chasy4(c,T,2590,452,1.36,9+mi/60,mi/60);if(d>-.05){const e=back(u(d,-.05,.13),2);c.save();c.translate(2590,872);c.scale(e,e);nad(c,'20 минут',0,0,150,{al:'center',ob:34,col:'#ff6a4d'});c.restore();shtr(c,2590,452,330,420,12,0,TAU,u(d,0,.26),15,7)}c.restore()}

const BR=['mozg_dom','kn_stul','kn_tumba','kn_kup','d_kolp','kalendar','ogon_n','bumaga'];
const PL=[[303.5,'s50',s50,[...SLT,...BR,...KT('kn_a'),...KT('kn_b')]],[309.72,'s51a',s51a,[...SLT,...BR,...KT('kn_a'),...KT('kn_b'),...KT('k_boks'),'boks_ruka2']],[316.2,'s51b',s51b,[...SLT,...BR,'v_magnit','k_magnit','k_kolpak']],[318.72,'s52a',s52a,['v_karta2','lapa_kota','bumaga']],[320.4,'s52b',s52b,[...SLT,...BR,'ogon_g','boks_ruka2',...KT('k_boks'),...KT('kot_dumaet'),...KT('k_pech'),...KT('kot_otdyh')]],
 [323.15,'s53a',s53a,[...SLT,...SLK,...X.SL,'k_magnit',...KT('k_upal')]],[327.0,'s53b',s53b,['bumaga','ogon_n','ogon_g',...KT('k_shag'),...KT('kot_otdyh')]],[329.3,'s53v',s53v,['z_ust',...KT('z_bodr'),'lapa_kota']],[333.35,'s54a',s54a,['lapa_kota','bumaga']],[334.66,'s54b',s54b,['d_nast','ogon_n','ogon_g',...KT('z_nau')]],[336.02,'s54v',s54v,['d_nast','ogon_n','tel_zad','nbt_lapa',...KT('z_nbt')]]];
module.exports={PL,sled,pautina,listok};
