'use strict';
// Мир новой версии L05: движок и комната пробы L06, живой телефон с лентой, часы, предметы. Сцены — sceny_*.js, рендер — proba5.js
const fs=require('fs'),V6=__dirname+'/../../L06_proba/',E=require(V6+'v3/dvig3.js'),X=require(V6+'v3/ekran3.js'),S6=require(V6+'v3/sceny3.js');
const {loadImage}=require('/home/user/library_M/dvizhok/node_modules/@napi-rs/canvas');
const {createCanvas,W,H,TAU,clamp,lerp,u,ss,eo,eo5,ei,io,back,spr,sprs,hash,noise,kf,IMG,POZ,GLAZ,kam,naezd,cx,zt,ogon,dym,zvezda,lin_,ugl,put,akv,txt,pic,kus,kot,hop,bel,svet,ten,shtr,nadst,mip,R}=E,TU='#1d1716';
const GDE=[__dirname+'/sloi'].concat(['v3/sloi','v2/sloi','sloi','x2'].map(p=>V6+p),__dirname+'/../../../library/predmety');
const iskat=n=>GDE.map(p=>p+'/'+n+'.png').find(p=>fs.existsSync(p));
async function load(n){if(IMG[n])return;const f=iskat(n);if(!f)throw Error('нет слоя '+n);IMG[n]=await loadImage(f)}
// позы и зрачки новых вырезок — рядом со слоями
for(const [f,o] of [['pozy5.json',POZ],['zrachki5.json',GLAZ]])if(fs.existsSync(__dirname+'/'+f))Object.assign(o,JSON.parse(fs.readFileSync(__dirname+'/'+f)));
// надпись белым с тушью: подписи внутри роликов
const nad=(c,s,x,y,z,o={})=>{c.save();c.font=`${z}px ${o.f||'Ruka800'}`;c.textAlign=o.al||'left';c.lineJoin='round';if(o.ob!==0){c.lineWidth=o.ob||z*.2;c.strokeStyle=o.tu||TU;c.strokeText(s,x,y)}c.fillStyle=o.col||'#fffdf8';c.fillText(s,x,y);c.restore()};
const krP=(x,y,r,n=40)=>Array.from({length:n+1},(_,i)=>[x+Math.cos(i/n*TAU)*r,y+Math.sin(i/n*TAU)*r]);
const serd=(c,x,y,k,a=1,col='#fff')=>{c.save();c.globalAlpha*=a;put(c,Array.from({length:40},(_,i)=>{const t=i/40*TAU;return[x+k*22*Math.sin(t)**3,y-k*1.35*(13*Math.cos(t)-5*Math.cos(2*t)-2*Math.cos(3*t)-Math.cos(4*t))]}));c.fillStyle=col;c.fill();c.lineWidth=4*k;c.strokeStyle=TU;c.lineJoin='round';c.stroke();c.restore()};
// ---------- ролики ленты: экран телефона 406×866, у каждого своё движение
const EW=406,EH=866,sred=(c,n,x,y,w,r=0,s=1)=>{const im=IMG[n],h=w*im.height/im.width;c.save();c.translate(x,y);if(r)c.rotate(r);c.scale(s,s);pic(c,n,-w/2,-h,w,h);c.restore()};
const ROL={
 ryba:{f:'ryba',t:'Он её любит',a:'мурлыка',d(c,T){for(let i=0;i<4;i++){const p=(T*.7+i/4)%1;serd(c,90+i*70+18*Math.sin(T*3+i),500-p*330,.9+.3*hash(i),Math.min(1,p*5,(1-p)*4),'#ff4d5e')}sred(c,'sg_ryba',178,700,356,.06*Math.sin(T*5.2))}},
 mysh:{f:'mysh',t:'Сейчас поймает…',a:'охотник',d(c,T){const p=(T*.9)%1;sred(c,'sg_mysh',215,640,430,-.03*Math.sin(p*TAU),1+.02*Math.sin(p*TAU));sred(c,'sg_mysh1',76+20*Math.sin(T*9),690,130,.08*Math.sin(T*18))}},
 igra:{f:'igra',t:'Прошёл за секунду',a:'геймер',d(c,T){sred(c,'sg_tv',205,650,372,.02*Math.sin(T*6));for(let i=0;i<5;i++){const p=(T*.8+i/5)%1,x=60+i*66,y=330-p*180;c.save();c.globalAlpha*=Math.sin(Math.PI*p);const w=Math.abs(Math.cos(T*7+i))*17+3;c.beginPath();c.ellipse(x,y,w,19,0,0,TAU);c.fillStyle='#ffd24a';c.fill();c.lineWidth=4;c.strokeStyle=TU;c.stroke();c.restore()}}},
 popkorn:{f:'popkorn',t:'Хрум-хрум',a:'повар',d(c,T){for(let i=0;i<8;i++){const p=(T*1.1+i*.137)%1,x=203+(i-3.5)*42*(.5+p*.6),y=520-Math.sin(Math.PI*p)*(190+60*hash(i));c.save();c.translate(x,y);c.rotate(p*6+i);for(const [a,b] of [[-9,0],[8,-5],[3,9]]){c.beginPath();c.arc(a,b,12,0,TAU);c.lineWidth=7;c.strokeStyle=TU;c.stroke()}for(const [a,b] of [[-9,0],[8,-5],[3,9]]){c.beginPath();c.arc(a,b,12,0,TAU);c.fillStyle='#fff0c0';c.fill()}c.restore()}sred(c,'sg_popkorn2',203,716,350,.02*Math.sin(T*16))}},
 more:{f:'more',t:'Просто море',a:'тишина',d(c,T){const y=520+Math.sin(T*.7)*20;c.save();c.beginPath();c.rect(0,0,EW,540);c.clip();pic(c,'sh_solnce',73,y-170,260,260);c.restore();for(let i=0;i<5;i++)pic(c,'sh_volna',-110+50*Math.sin(T*1.6+i*1.7),566+i*58,560,60)}},
 gol:{f:'gol',t:'Гоооол!',a:'мяч',d(c,T){const p=(T*.85)%1,k=Math.min(1,p*1.5),x=lerp(90,250,k),y=lerp(700,360,k)-Math.sin(Math.PI*k)*120,s=lerp(150,74,k);c.save();c.translate(x,y+(p>.67?Math.min(90,(p-.67)*420):0));c.rotate(T*7);pic(c,'sg_myach2',-s/2,-s/2,s,s);c.restore()}},
 klubok:{f:'klubok',t:'Смотри до конца',a:'пряжа',d(c,T){sred(c,'sg_klubok',222,650,400,.03*Math.sin(T*7));const x=92+44*Math.sin(T*2.6);c.save();c.translate(x,640);c.rotate(Math.sin(T*2.6)*.9);pic(c,'sg_klubok1',-78,-70,156,142);c.restore()}},
 noski:{f:'noski',t:'Носки. Минус 3 %',a:'реклама',d(c,T){sred(c,'sh_nosok',158,560,170,.14*Math.sin(T*5));c.save();c.translate(262,560);c.scale(-1,1);sred(c,'sh_nosok',0,0,170,.14*Math.sin(T*5+1));c.restore()}},
 pech:{f:'pech',t:'Рецепт печенья',a:'сладкое',d(c,T){c.save();c.translate(203,420);c.rotate(T*.6);const z=1+.03*Math.sin(T*6);c.scale(z,z);pic(c,'sg_pech',-172,-172,344,344);c.restore()}},
 park:{f:null,t:'Гуляю за тебя',a:'прогулка',d(c,T){pic(c,'sg_park',-60-26*Math.sin(T*.8),0,577,866)}}};
const POR=['ryba','mysh','igra','popkorn','more','klubok','gol','pech','noski','park'];
// счётчики под сердцем, ответами, закладкой, стрелкой — у каждого ролика свои
const SCH={ryba:['1,2 млн','8 451','96 т','41 т'],mysh:['640 т','3 118','22 т','17 т'],igra:['87 т','2 046','9 т','5 т'],popkorn:['312 т','1 507','48 т','12 т'],more:['2,4 млн','15 т','310 т','88 т'],klubok:['905 т','6 209','71 т','33 т'],gol:['1,8 млн','24 т','54 т','120 т'],noski:['412','96','18','7'],pech:['530 т','4 480','260 т','64 т'],park:['76 т','812','11 т','4 т']};
const chis=(c,s,x,y)=>{c.save();c.font='15px Ruka600';c.textAlign='center';c.shadowColor='rgba(0,0,0,.55)';c.shadowBlur=4*zt(c);c.fillStyle='#fff';c.fillText(s,x,y);c.restore()};
function rolik(c,n,T,o={}){const q=ROL[n];if(q.f)pic(c,'sh_f_'+q.f,0,0,EW,EH);q.d(c,T+hash(q.t.length)*3);if(o.chist)return;pic(c,'sh_ui',0,0,EW,EH);SCH[n].forEach((s,i)=>chis(c,s,362,[472,558,632,706][i]));
  // пластинка со звуком крутится
  c.save();c.translate(362,752);c.rotate(T*2.2);c.beginPath();c.arc(0,0,21,0,TAU);c.fillStyle='#17151a';c.fill();for(const r of [17.5,14]){c.beginPath();c.arc(0,0,r,0,TAU);c.lineWidth=1.1;c.strokeStyle='#4a4750';c.stroke()}c.beginPath();c.arc(0,0,10,0,TAU);c.fillStyle=['#fe2c55','#ffb25a','#25c4ee','#8f7bff'][q.t.length%4];c.fill();c.beginPath();c.arc(4,-3,2.4,0,TAU);c.fillStyle='#fff';c.fill();c.restore();
  c.save();c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=5*zt(c);nad(c,'@'+q.a,18,736,23,{f:'Ruka800',ob:0});nad(c,q.t,18,772,27,{f:'Ruka600',ob:0});c.restore();const p=(T*.23+hash(q.t.length*1.7))%1;c.fillStyle='rgba(255,255,255,.35)';c.fillRect(0,795,EW,3);c.fillStyle='#fff';c.fillRect(0,795,EW*p,3)}
// главный экран телефона: ik — [имя, подпись, значок над углом]; mod(i) двигает отдельный значок
const IK=[['kal','Календарь'],['foto','Фото'],['kam','Камера'],['pogoda','Погода'],['chasy','Часы'],['pochta','Почта',3],['zam','Заметки'],['nastr','Настройки',1],['muz','Музыка'],['saf','Браузер'],['zdor','Здоровье'],['kalk','Калькулятор'],['tt','TikTok',12],['insta','Instagram',7],['yt','YouTube',4],['tg','Telegram',48]],
 ikM=i=>i<12?[56+(i%4)*98,132+(i/4|0)*112]:[60+(i-12)*95.4,796],IKR=70;
function znachok(c,i,o={}){const [n,t,b]=IK[i],r=IKR/2;pic(c,'ik_'+n,-r,-r,IKR,IKR);if(b&&!o.bez){c.beginPath();c.font='18px Ruka800';const w=Math.max(25,c.measureText(''+b).width+14);put(c,ugl(r-w+9,-r-9,w,25,12.5));c.fillStyle='#ff3b30';c.fill();c.textAlign='center';c.fillStyle='#fff';c.fillText(b,r-w/2+9,-r+10)}}
function domoy(c,T,o={}){pic(c,'te_dom',0,0,EW,EH);IK.forEach((q,i)=>{const [x,y]=ikM(i),m=o.mod?o.mod(i):null;if(m===0)return;c.save();c.translate(x+(m?m.x||0:0),y+(m?m.y||0:0));if(m&&m.r)c.rotate(m.r);if(m&&m.s)c.scale(m.s,m.s);if(m&&m.a!=null)c.globalAlpha*=m.a;znachok(c,i,m||{});c.restore();if(i<12&&!(m&&m.bezt)){c.save();c.font='15px Ruka600';c.textAlign='center';c.shadowColor='rgba(20,16,50,.55)';c.shadowBlur=4*zt(c);c.fillStyle='#fff';c.fillText(q[1],x,y+53);c.restore()}})}
// лента: sw — моменты смахиваний, i0 — с какого ролика
function lenta(c,T,sw=[],o={}){let i=0;while(i<sw.length&&T>=sw[i])i++;const N=POR.length,b=((o.i0||0)+i)%N,a=(b-1+N)%N,t0=i?sw[i-1]:-9,k=eo5(u(T,t0,t0+(o.d||.3)));if(k<1&&i){c.save();c.translate(0,-EH*k);rolik(c,POR[a],T);c.restore();c.save();c.translate(0,EH*(1-k));rolik(c,POR[b],T);c.restore()}else rolik(c,POR[b],T)}
// телефон спереди: x,y — центр корпуса; ekr рисует экран 406×866
function tel(c,x,y,s,r,ekr,o={}){c.save();c.translate(x,y);if(r)c.rotate(r);c.scale(s*(o.sx||1),s*(o.sy||1));if(o.ten){c.save();const z=zt(c);c.shadowColor=`rgba(74,44,32,${.36*(1-.35*(o.vys||0))})`;c.shadowBlur=(12+34*(o.vys||0))*z;c.shadowOffsetX=(8+34*(o.vys||0))*z;c.shadowOffsetY=(14+70*(o.vys||0))*z;put(c,ugl(-219,-449,438,898,74));c.fillStyle='#33313a';c.fill();c.restore()}c.save();put(c,ugl(-204,-434,408,868,57));c.clip();c.translate(-203,-433);c.fillStyle='#17151a';c.fillRect(-2,-2,EW+4,EH+4);if(ekr)ekr(c);if(o.gas>0){c.fillStyle=`rgba(20,18,24,${o.gas})`;c.fillRect(-2,-2,EW+4,EH+4)}c.restore();pic(c,'tel5',-232,-460,464,920);if(o.nad)o.nad(c);c.restore()}
// уведомление поверх экрана: n — слой uv_*, y — где, k — появление
const uved=(c,n,y,k)=>{if(k<=0)return;const z=k<1?lerp(.7,1,back(k,1.9)):1;c.save();c.globalAlpha*=clamp(k*4);c.translate(EW/2,y);c.scale(z,z);pic(c,n,-194,-61,388,122);c.restore()};
const SLT=['tel5','sh_ui','sh_solnce','sh_volna','sh_nosok','sg_ryba','sg_mysh','sg_mysh1','sg_tv','sg_popkorn2','sg_myach2','sg_klubok','sg_klubok1','sg_pech','sg_park',...['ryba','mysh','igra','popkorn','more','gol','klubok','noski','pech'].map(n=>'sh_f_'+n)],SLD=['te_dom','tel5',...IK.map(q=>'ik_'+q[0])];
module.exports={...E,...S6.pom,X,TU,IK,ikM,IKR,znachok,domoy,SLD,load,iskat,nad,krP,serd,EW,EH,ROL,POR,rolik,lenta,tel,uved,sred,SLT};
