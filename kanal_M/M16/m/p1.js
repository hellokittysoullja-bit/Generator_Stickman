// 0–28,8 вступление
const O=require('./obsh');const {Z,K,KR,A2,I,PE,MO,MI,V1,V2,V3,S1,S2,VA,pun,PU,sm,gorb,okn,bk,po,plan,vk,put,nad,A,otryad}=O;const {W,H,INK,PAPER,clamp,lerp,rnd,ln,g,bx,el,sh,li,pl,limb,snd}=Z;const {sin,cos,PI,abs,min,max,floor}=Math;
const E=require('./mes');
// 1. улица: Сёма идёт, советы топают следом
const S1_=[[-.6,'идёт довольно к 1740',{d:4.0}],[3.45,'разворот'],[3.75,'лицо','podozr'],[4.05,'прищурился']];
plan(0,'cut',(c,T)=>{const s=I.spektakl(T,S1_,{x:560,y:1010,h:760,zhizn:1}),st=sm((T-3.45)/.3),z=put(T,[[0,1.02],[.8,1],[3.4,.74],[4.5,.72]])[0],cx=put(T,[[0,s.x-250],[4.5,s.x-620]])[0];
 vk(c,max(560,cx),540-(1/z-1)*330,z,()=>{E.ulica(c,T);const f=T*1.75;
  for(let j=13;j>=0;j--){const zh=sm((T-3.5-j*.045)/.22),x=s.x-330-j*lerp(168,142,zh),st2=T>3.5+j*.045;pun(c,j,x,1010+((j*5)%3-1)*16,300,T,{f:st2?null:f+j*.23,lico:st2?(j%2?'nevin':'dovol'):'dovol',lx:st2?(j%2?-.8:.8):.4,r:st2?.1*(1-sm((T-3.55-j*.045)/.4)):0})}
  I.nesi(c,T,s,{})});snd('shagi:asfalt:n=7:dt=.5',.1,-9);for(let i=0;i<9;i++)snd('shagi:kover:n=2:dt=.13',.3+i*.36,-15);snd('skrip',3.52,-7);snd('hrust:n=3',3.7,-14)},{fon:'ulica'});
// 2. общее фото: номера
const FX=i=>i<5?[260+i*270,560]:i<9?[395+(i-5)*270,775]:[260+(i-9)*270,1000];
plan(4.5,'hlyst',(c,T)=>{const z=put(T,[[4.4,1.12],[6.6,1.0]])[0];vk(c,960,540,z,()=>{c.fillStyle='#8E7596';c.fillRect(-300,-200,2600,1500);for(let i=0;i<13;i++){c.fillStyle=i%2?'#866D8F':'#977E9F';c.fillRect(-300+i*200,-200,200,1000)}c.fillStyle='#5F6E73';c.fillRect(-300,800,2600,600);
  for(const[y,x,w]of[[560,130,1340],[775,265,1070]]){bx(c,x,y,w,460,'#A06A42',11,y);li(c,[[x+14,y+44],[x+w-14,y+44]],6,y+1,'#7d4f2e')}
  const pr=T>6.3;for(let i=0;i<14;i++){const[x,y]=FX(i),t=4.72+i*.095,p=bk(T,t,.22);pun(c,i,x,y,215,T,{ruki:pr?'ura':i%4==1?'bok':'vniz',lico:'dovol'});if(p>0){g(c,x+98,y-205,p,()=>{el(c,0,0,42,42,'#F2C14E',8,i,12);ln(c,''+(i+1),0,3,50,INK,'center')})}snd('tick',t,-7+i*.2)}
  A(c,T,[[4.3,'лицо','ulyb'],[5.2,'гордость и сразу провал'],[6.35,'подмигнул']],{x:1690,y:1040,h:760,flip:1});
  const v=gorb(T,6.45,.22);if(v>0){c.fillStyle=`rgba(255,255,255,${v})`;c.fillRect(-300,-200,2600,1500)}snd('foto',6.5,-4);snd('uda:mal',6.04,-8)})});
// 3. дом: тридцать окон
plan(6.85,'polaroid',(c,T)=>{S1.okna30(c,T,{kam:S1.nyrok(0,0,0),otkr:30*sm((T-7.2)/1.4),svet:'utro'})
 ;for(let i=0;i<10;i++)snd('tick',7.25+i*.12,-10)},{fon:'ulica',po:{s:'14 СОВЕТОВ'},kam:[[6.8,960,560,1.12],[8.9,960,540,1,'lin']],kamo:{mir:[0,0,W,H]}});
// 4. тантамареска: у него всё хорошо
const tanta=(c,T,o={})=>{const G='#5E86A0';g(c,960,1040,1,()=>{pl(c,[[-430,0],[-430,-960],[430,-960],[430,0]],'#F2C14E',14,3);pl(c,[[-396,-30],[-396,-926],[396,-926],[396,-30]],'#F6DFA0',7,4);for(let i=0;i<14;i++){const a=i/14*6.283;c.fillStyle='rgba(242,150,60,.28)';c.beginPath();c.moveTo(0,-560);c.arc(0,-560,900,a,a+.22);c.closePath();c.save();c.beginPath();c.rect(-392,-920,784,886);c.clip();c.beginPath();c.moveTo(0,-560);c.arc(0,-560,900,a+T*.12,a+.22+T*.12);c.closePath();c.fill();c.restore()}
  // тело героя плаката
  sh(c,[[-120,-420],[-250,-300],[-300,-60],[-90,-120],[90,-120],[300,-60],[250,-300],[120,-420]],'#C4553F',11,5);sh(c,[[-130,-430],[-160,-250],[-90,-120],[90,-120],[160,-250],[130,-430],[60,-460],[-60,-460]],'#6E9B8B',11,6);limb(c,[[-130,-390],[-250,-420],[-280,-560]],54,'#6E9B8B',7);limb(c,[[130,-390],[220,-290],[120,-240]],54,'#6E9B8B',8);el(c,-280,-590,42,42,'#F6F1E4',10,9);el(c,120,-240,40,40,'#F6F1E4',10,10);limb(c,[[-56,-130],[-66,-34]],62,'#33506A',11);limb(c,[[56,-130],[66,-34]],62,'#33506A',12);
  sh(c,[[-300,-640],[-250,-650],[-240,-720],[-300,-740],[-350,-700],[-340,-650]],'#7E9A5B',9,13);li(c,[[-296,-736],[-284,-770]],9,14);
  ln(c,'у меня',0,-372,50,PAPER,'center');ln(c,'ВСЁ ХОРОШО',0,-312,52,'#F6DFA0','center');
  c.save();c.beginPath();c.ellipse(0,-640,158,150,0,0,7);c.clip();c.fillStyle='#4E5A60';c.fillRect(-200,-820,400,360);o.lico&&o.lico();c.restore();el(c,0,-640,158,150,'rgba(0,0,0,0)',13,15,22)},0)};
plan(8.9,'komiks',(c,T)=>{vk(c,960,put(T,[[8.9,620],[10.8,560],[12.6,520]])[0],put(T,[[8.8,1.0],[11.6,1.06],[12.7,1.42],[13.8,1.46]])[0],()=>{c.fillStyle='#8FC3D6';c.fillRect(-300,-200,2600,1300);for(let i=0;i<4;i++)el(c,((i*640+T*24)%2700)-300,130+(i%2)*110,150,52,'#F4F1E4',9,i,11);c.fillStyle='#8FA765';c.fillRect(-300,900,2600,400);li(c,[[-300,900],[2300,900]],10,1);for(let i=0;i<9;i++)V3.zmey_v&&0;
  const S=[[9.75,'лицо','sosred'],[10.4,'лицо','ulyb'],[11.2,'лицо','gord'],[12.72,'лицо','radost'],[13.25,'подмигнул']],py=put(T,[[8.9,330],[9.5,330],[10.05,30],[10.3,0]])[0]+gorb(T,10.3,.25)*-22;
  tanta(c,T,{lico:()=>{I.morda(c,T,S,{x:0,y:-618+py,r:150,plechi:0})}});for(const i of[8,1,5])pun(c,i,{8:330,1:1590,5:1760}[i],1020,250,T,{ruki:T>12.6?'ura':'vniz',lx:i==8?.7:-.7});if(T>12.7)MI.m_iskry(c,960,400,3.6,T,12.7,13.8,{n:9});snd('hrust',9.9,-12);snd('uda:mal',10.3,-7);snd('dzyn',12.72,-3)})},{fon:'park',po:{n:5}});
// 5. девятый день: список в морозилку
plan(13.8,'shtamp',(c,T)=>{const v=put(T,[[14.6,0],[14.95,1],[16.05,1],[16.35,0]])[0];S1.kuhnya30(c,T,{den:9,svet:'noch',geroi:(c,T)=>{
  if(T<15.55)V2.svitok(c,1905,880,.62*(1-0),T,{vid:'gord',f:T*3,ten:0});V2.moroz(c,2000,1010,1.02,T,{v,sp:T>15.5?1:0});
  I.akt(c,T,[[13.5,'лицо','hitro'],[13.9,'оглянулся'],[14.7,'тянет лапу',[1890,470],{d:1.5}],[15.2,'лицо','nadutsya'],[16.45,'сделал вид, что ни при чём']],{x:1600,y:1010,h:760})}});snd('dverca',14.7,-4);snd('bumaga:myat',15.4,-5);snd('dverca:zakr',16.32,-1)},{fon:'noch',po:{s:'ДЕНЬ 9'},kam:[[13.8,1650,560,1.12],[15.4,1760,540,1.3,'myagko'],[16.3,1750,540,1.36,'lin'],[17.1,1640,540,1.2,'myagko']],kamo:{mir:[0,0,2300,H],tr:[[16.32,.5]]}});
// 6. пятнадцатый: с другом спина к спине
plan(17.2,'hlyst',(c,T)=>{const d=sm((T-18.35)/.35)*90+sm((T-19.2)/.8)*60;S1.kvart(c,T,{st:'prav',svet:'vecher',geroi:(c,T)=>{I.vmeste(c,T,[{x:1330,y:1030,flip:0,S:[[17.1,'лицо','ulyb'],[17.7,'лицо','podozr'],[18.35,'разозлился и сдулся'],[18.9,'разворот'],[19.35,'скрестил лапы и ждёт'],[19.7,'косится']]},{kto:'ryzhiy',x:1900,y:1030,flip:1,S:[[17.1,'лицо','ulyb'],[17.8,'лицо','serd'],[18.5,'обиделся'],[19.05,'разворот'],[19.6,'скрестил лапы и ждёт']]}])
  ;if(T>18.4)MI.m_zlost(c,1610,250,1.7,T,18.45,20.1,{})}});snd('myau:ship',18.4,-9);snd('uda:glu',18.42,-4)},{po:{r:'L'},kam:[[17.2,1560,600,1.12],[18.35,1600,600,1.2,'lin'],[18.6,1610,590,1.36,'myagko'],[20.2,1610,590,1.4,'lin']],kamo:{mir:[0,0,2560,H],tr:[[18.42,.5]]}});
// 7. к тридцатому: одиннадцать уходят, три силуэта
let BL;const sil=(c,n,x,y,h)=>{if(!BL)BL={};if(!BL[n]){const q=O.L.createCanvas(700,700),d=q.getContext('2d');if(n=='drug')A2.kto(d,'ryzhiy',330,660,560,2,'stoit',{ten:0});else pun(d,n,350,640,430,1,{ten:0});d.globalCompositeOperation='source-in';d.fillStyle='#1B2233';d.fillRect(0,0,700,700);BL[n]=q}c.drawImage(BL[n],x-h*.7,y-h*1.3,h*1.4,h*1.4)};
const TRI=[8,13,'drug'];const PM=[[22.9,0,2],[23.45,0,1],[24.0,1,2],[24.5,0,2],[26.7,0,1],[27.25,1,2]];const naper=(T,k)=>{let p=k,j=0;for(const[t,a,b]of PM){if(T<t)break;const u=sm((T-t)/.42);if(p==a){j=u<1?sin(u*PI):0;if(u>=1)p=b;else return[lerp(a,b,u),j]}else if(p==b){j=u<1?-.7*sin(u*PI):0;if(u>=1)p=a;else return[lerp(b,a,u),j]}}return[p,0]};
plan(20.2,'rvan',(c,T)=>{const z=put(T,[[20.2,1],[22.5,1.02],[25.3,1.12],[28.4,1.2]])[0];vk(c,960,560,z,()=>{c.fillStyle='#39456B';c.fillRect(-300,-200,2600,1500);c.fillStyle='#2A3352';c.fillRect(-300,900,2600,500);const t0=21.55;
  for(let k=0;k<3;k++){const p=bk(T,22.05+k*.12,.3);if(p>0){c.fillStyle='rgba(255,232,160,.20)';c.beginPath();c.moveTo(420+k*540-30,-200);c.lineTo(420+k*540+30,-200);c.lineTo(420+k*540+220*p,960);c.lineTo(420+k*540-220*p,960);c.fill();c.fillStyle='rgba(255,232,160,.45)';c.beginPath();c.ellipse(420+k*540,960,220*p,44*p,0,0,7);c.fill()}}
  for(let i=0;i<14;i++){const q=sm((T-20.35-(i%7)*.12)/.35),x0=150+i*125,u=max(0,T-20.35-(i%7)*.12);if(T>22.15)continue;const nx=(i%2?1:-1),X=x0+nx*u*u*1500;pun(c,i,X,960+(i%2)*30,230,T,{f:q>0?T*2.6:null,flip:nx<0?1:0})}
  for(let k=0;k<3;k++){const p=bk(T,22.05+k*.12,.35);if(p>0){const [px,pj]=naper(T,k);const j=abs(sin(T*3+k))*10+pj*70;sil(c,TRI[k],420+px*540,955-j,440*p*(1-.12*pj))}const q=bk(T,25.4+k*.42,.3);if(q>0)g(c,420+k*540,330+sin(T*3+k)*10,q,()=>nad(c,'?',0,0,230,T,0,{srazu:1,col:'#F2C14E'}));snd('uda:mal',22.06+k*.12,-5);snd('pop',25.4+k*.42,-4)}
  snd('shagi:kover:n=9:dt=.12',20.5,-8);for(const q of PM)snd('svist:tonko',q[0]+.2,-9)})},{});
Object.assign(module.exports,{tanta,sil});
