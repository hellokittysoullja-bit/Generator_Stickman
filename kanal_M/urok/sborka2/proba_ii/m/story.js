const D='/home/user/library_M/dvizhok/';const Z=require(D+'shapka.js');const{X,Q,W,H,ln,tucha,mozg}=Z;const TI=[[34.9,35.7,-4],[37,37.4,-4],[43.9,44.6,-5]];const snd=(k,t,g=0)=>Z.snd(k,t,g-2+(TI.find(q=>t>q[0]&&t<q[1])||[0,0,0])[2]);const L=require(D+'lib');for(const[k,t,g]of[['molniya:vniz',44.787,-8],['bumaga:list',35.731,-6],['odeyalo',60,-8],['odeyalo',60.55,-8]])L.snd(k,t,g);const{clamp,lerp,eo,rnd}=L;
const K=require(D+'kukla'),O=require(D+'ozhiv'),MI=require(D+'mikro'),MO=require(D+'montazh'),PE=require(D+'perehody'),KR=require(D+'krup'),AK=require(D+'aktery'),IG=require(D+'igra2'),V2=require(D+'veshi2'),V1=require(D+'veshi1'),V3=require(D+'veshi3');
const{kartinka:kr,znak,pogoda,mysl,tekst,otruki,kuklaNa,prevr,stavka}=O,{fig,lin}=K,{sin,cos,PI,min,max,abs}=Math;
const INK='#141414',BU='#F4EFE2',KRAS='#E2503A',ZH='#F2C14E',ZEL='#7FA98C';
const p1=(T,a,d)=>clamp((T-a)/d),sm=p=>{p=clamp(p);return p*p*(3-2*p)},bk=p=>{p=clamp(p);const s=1.7;return 1+(s+1)*Math.pow(p-1,3)+s*Math.pow(p-1,2)};
const at=(c,x,y,k,f,r=0)=>{c.save();c.translate(x,y);if(r)c.rotate(r);typeof k=='number'?c.scale(k,k):c.scale(...k);f(c);c.restore()};
const bx=(c,x,y,w,h,col,lw=10,s=1)=>fig(c,[[x,y,1],[x+w,y,1],[x+w,y+h,1],[x,y+h,1]],col,lw,s);
const el=(c,x,y,rx,ry,col,lw=9,s=1)=>fig(c,[...Array(14)].map((_,i)=>{const a=i/14*2*PI,k=1+.025*sin(i*2.7+s);return[x+cos(a)*rx*k,y+sin(a)*ry*k]}),col,lw,s);
const v=(c,n,x,y,h,T,o,w)=>at(c,x,y,1,c=>stavka(c,o?[n,o]:n,h,T,w));
const sc=(t,tr,f,o={})=>{Q(t,tr,f);Object.assign(X[X.length-1],{cam:0},o)};
// ТЕЛЕФОН: низ корпуса в (0,0), высота 270. zar 0…1, f — лицо из V2.mord, um 0…1 — погас, nog — фаза бега, ruk 1 — тянет ручки
const tel=(c,x,y,k,T,o={})=>at(c,x,y,k,c=>{const um=o.um||0;if(o.nog!==undefined)V2.nog(c,0,-20,34,52,o.nog,T,{w:11,b:KRAS});else if(o.stoi)V2.nog(c,0,-20,34,46,null,T,{w:11,b:KRAS});
 c.translate(0,o.nog!==undefined||o.stoi?-44:0);if(o.kr)for(const s of[-1,1]){const m=.25*sin(T*16);fig(c,[[s*70,-170],[s*140,-235-m*90],[s*200,-215-m*120],[s*170,-170-m*60],[s*185,-140-m*50],[s*140,-130],[s*70,-120]],BU,9,s+4)}
 if(o.ruk)for(const s of[-1,1]){lin(c,[[s*72,-120],[s*112,-150-10*sin(T*11+s)],[s*(120-20*o.ruk),-200-14*sin(T*11+s)]],13,s+3);el(c,s*(120-20*o.ruk),-204-14*sin(T*11+s),15,14,BU,7,s)}
 fig(c,[[-78,-262],[-64,-274],[64,-274],[78,-262],[78,-12],[64,0],[-64,0],[-78,-12]],o.kor||'#3A3F4A',11,3);const ek=um>=1?'#23262B':o.ek||'#BFD9D2';fig(c,[[-60,-244,1],[60,-244,1],[60,-34,1],[-60,-34,1]],ek,7,5);
 if(um<1){c.save();c.globalAlpha*=1-um;const z=o.zar??.9;if(!o.verh&&!o.kn){bx(c,14,-232,34,17,'#F4EFE2',4,2);c.fillStyle=z<.15?KRAS:ZEL;c.fillRect(17,-229,max(3,28*z),11)}c.restore();if(o.verh)ln(c,o.verh,0,-212,50,sin(T*20)>-.2?KRAS:'#8E2C1E','center','Com');if(o.kn>0)at(c,0,-212,[o.kn,o.kn*(o.nazh?.9:1)],c=>{bx(c,-57,-20,114,40,o.nazh?'#4F7F60':ZEL,5,4);ln(c,'ЗАПИСЬ',0,2,24,BU,'center','Com')});if(o.lico!==0)V2.mord(c,0,o.verh||o.kn!==undefined?-138:-158,24,T,o.f||'dovol',{lx:o.lx,ly:o.ly,sk:ek,d:30,tk:o.tk});if(o.s)ln(c,o.s,0,-70,o.sz||46,z<.15?KRAS:INK,'center','Com')}
 else{for(const s of[-1,1]){lin(c,[[s*28-13,-171],[s*28+13,-145]],7,1,'#8B8F98');lin(c,[[s*28+13,-171],[s*28-13,-145]],7,2,'#8B8F98')}lin(c,[[-18,-104],[0,-112],[18,-104]],7,3,'#8B8F98')}},o.r||0);
const tablo=(c,x,y,k,a,b,T,m)=>at(c,x,y,k,c=>{lin(c,[[-150,-90],[-150,-200]],8,1);lin(c,[[150,-90],[150,-200]],8,2);bx(c,-235,-90,470,180,'#23262B',12,3);ln(c,'СЕЙЧАС',-205,-38,52,BU,'left','Com');ln(c,a,205,-38,72,m?ZH:'#8FD08A','right','Com');ln(c,'ТВОЙ',-205,42,52,BU,'left','Com');ln(c,b,205,42,72,KRAS,'right','Com')},.02*sin(T*1.3));
const plakat=(c,T)=>at(c,365,152,1,c=>{bx(c,-320,-120,640,240,'#F4EFE2',13,5);c.fillStyle='#7FA98C';c.fillRect(-312,-112,624,224);tel(c,-236,100,.76,T,{f:'gord',zar:1});ln(c,'С ТЕЛЕФОНА',74,-52,66,BU,'center','Com');ln(c,'БЕЗ ОЧЕРЕДИ',74,42,64,ZH,'center','Com');for(const[a,b]of[[-302,-104],[302,-104],[-302,104],[302,104]])el(c,a,b,8,8,KRAS,4)},-.012);
// вещь в лапе без поворота вместе с рукой
const rovno=(c,x,y,S,f)=>{c.save();c.rotate(-Math.atan2(y-S[1],x-S[0]));f(c);c.restore()};
const talon=(c,T)=>V1.talon(c,0,90,.9,T,{s:'ПАСПОРТ'});
// 1. улица: телефон ведёт, скука догоняет
const bx_=T=>230+(T-24.5)*510;
sc(24.5,'cut',(c,T,a,e)=>{kr(c,T,'m07_bg_ulica',{t0:a,t1:e,cam:[[a,560,630,1.42],[e,1330,640,1.5,'rovno']],pod:c=>{v(c,'taksi',2100-(T-24.5)*560,905,170,T,{v:1})},nad:c=>{const x=bx_(T),h=600;tucha(c,x-lerp(820,440,sm(p1(T,24.9,2.1))),560,.92,T,{lx:.8,lid:.35,m:.3+.4*abs(sin(T*5)),s:'СКУКА'});
 v(c,'luzha',930,1020,70,T);MI.m_bryzg(c,940,985,1.5,T,25.85,26.6);const og=T>26.5&&T<27.05;K.kuk(c,x,1000,h,T,K.shag((x-300)/420,{k:250,up:210,lean:.32,lico:og?'shok':'strah'}),{lx:og?-1:.7});MI.m_skorost(c,x-120,700,1.1,T,24.6,27.6,{w:240,h:240});
 tel(c,x+240+16*sin(T*4),1000-abs(sin(T*13))*22,.62,T,{nog:T*3.4,f:'dovol',ruk:1,lx:-.7,r:.12});for(let i=0;i<9;i++)snd('shagi:asfalt',24.6+i*.31,-11);snd('plesk:mal',25.87,-6);snd('svist:niz',25.0,-10)}})},{fon:'ulica'});
// 2. глаза: туча в зрачках
sc(27.4,'hlyst',(c,T,a,e)=>{MO.plan(c,T,'krupno_glaza',a,e,()=>{},{lico:'strah',zr:4.6,drozh:3,gl:[[a,.5,0],[27.62,-.35,.02]],otr:(c,x,y,rx,ry)=>tucha(c,x,y+4,lerp(.2,.46,sm(p1(T,27.45,.8))),T,{lid:.2,m:.8})});snd('serdce:1.2:bystro',27.5,-4)},{po:{r:'L'},fon:'ulica'});
// 3. очередь
sc(28.72,'morg',(c,T,a,e)=>{kr(c,T,'m07_sc_ochered',{t0:a,t1:e,cam:[[a,1250,230,2.3],[28.95,1250,230,2.3],[29.6,1330,390,1.38,'plavno'],[30.55,1130,390,1.38,'plavno'],[30.74,1130,392,1.4],[31.15,1145,510,2.1,'plavno'],[e+.4,1145,515,2.3]],nad:c=>{tablo(c,1240,142-330*p1(T,30.52,.24)**2,.86,T>30.1?'10':'9','47',T,T>30.1&&T<30.6);snd('dzyn',30.1,-9);
 at(c,1690,128,1,c=>V2.pautina(c,0,0,.72,T,{pauk:1}));MI.m_muha(c,1590,225,.8,T,28.8,31);MI.m_zzz(c,880,215,1.1,T,29.6,31.2);snd('tikane:2.2:dt=.5',28.9,-10)}})},{fon:'komnata'});
// 4. телефон умирает в лапе
sc(31.2,'krugT',(c,T,a,e)=>{const um=p1(T,31.88,.16),k=T>31.88;MO.plan(c,T,'krupno_lapa',a,e,(g,t)=>kr(g,t,'m07_sc_ochered',{cam:'stoit',t0:a,t1:e}),{key:'och_raz',x:980,y:905,k:2.3,S:[1500,1660],vesh:(c,T)=>rovno(c,980,905,[1500,1660],c=>{tel(c,-10,-4,1.2,T,{um,zar:.02,migat:1,f:T<31.5?'ustal':'strah',verh:um>0?'':'1 %',r:k?.05*sin((T-31.88)*30)*Math.exp(-(T-31.88)*5):.02*sin(T*30)})})});
 if(T>32){const p=sm(p1(T,32,.9));c.save();c.globalAlpha=min(1,p1(T,32,.12));tel(c,1330+70*sin(p*5),560-p*330,1.1,T,{kr:1,f:'spit',ek:'#F4EFE2',kor:'#DAD4C4'});c.restore()}snd('tick',31.35,-5);snd('tick',31.6,-5);snd('bad',31.88,-3);snd('myau:vopros',32.05,-12)},{po:{x:960,y:650},fon:'komnata'});
// 5. ну всё
const KASS=(c,w,h,T)=>{c.fillStyle='#D9CDB4';c.fillRect(0,0,w,h);AK.kto(c,'kassirsha',w/2,h*3.15,h*3.3,T,'stoit',{ten:0})};
const ZH5=[[32.6,'stoit'],[33.05,'smotrit_vniz',.22],[33.62,'za_golovu',.2,'rezko'],[34.34,'ruki_vverh',.22,'rezko'],[35.02,'upal',.26,'rezko']];
sc(32.95,'shnurok',(c,T,a,e)=>{kr(c,T,'m07_bg_pasport',{t0:a,t1:e,cam:[[a,1230,560,1.4],[34.2,1110,560,1.3,'plavno'],[34.95,1110,565,1.3],[e+.4,1150,640,1.5,'plavno']],tr:[[35.12,.9]],nad:c=>{plakat(c,T);prevr(c,T,'m07_bg_pasport','ekran',KASS,a-1,99,{vid:'srazu',yark:0});
 const z=p1(T,35.25,.16);if(z>0){c.save();c.beginPath();c.rect(1532,244,274,180);c.clip();bx(c,1526,240-186*(1-z),288,184,'#A8A08E',9,2);for(let i=1;i<5;i++)lin(c,[[1530,240-186*(1-z)+i*37],[1812,240-186*(1-z)+i*37]],5,i,'#7E7767');c.restore();if(z>=1)at(c,1670,345,1,c=>{bx(c,-112,-46,224,92,BU,9,4);ln(c,'ОБЕД',0,4,76,KRAS,'center','Com')},.06*sin((T-35.4)*14)*Math.exp(-(T-35.4)*3))}
 const x=1090,q=K.igra(T,ZH5);q.lico=undefined;K.kuk(c,x,975,640,T,K.igra(T,ZH5),{});if(T>35.1)MI.m_pyl(c,x,975,1.7,T,35.1,36);
 const f=p1(T,35.02,.55);if(T>34.95&&T<37)at(c,lerp(1240,1030,sm(f))+60*sin(f*9)*(1-f),lerp(520,845,f),.62,c=>talon(c,T),.5*sin(f*8)*(1-f)-.18);
 if(T>33.55&&T<34.4)MI.m_voskl&&znak(c,T,'m07_bg_pasport','pot',33.6,34.6,{x:x+60,y:470,k:1.2});snd('uda',35.12,-2);snd('dverca',35.27,-5);snd('bumaga:list',35.5,-8)}})},{po:{x:900,d:.5},fon:'komnata'});
// 6. стол сверху
sc(36.0,'kartochka',(c,T,a,e)=>{const hit=37.14,h=T-hit,dr=h>0?Math.exp(-h*7)*22*sin(h*52):0,pr=(i,b)=>h>0&&h<.5?-abs(sin(h/.5*PI*1.0))*b:0,z=1.02+.07*p1(T,a,1.9)+(h>0?.05*Math.exp(-h*4):0);c.save();c.translate(960+dr,540-dr*.6);c.scale(z,z);c.rotate(-.05+.022*(T-a));c.translate(-960,-540);
 const zam=h>-.22&&h<0?-90:0,br=T<36.9;MO.stolSverhu(c,T,{l:[470,730+(br?-18*max(0,sin(T*17)):0)],r:[1380,(h>0?660:700)+zam*1.4+(br?-22*max(0,sin(T*17+1.4)):0)],kl:'lad',kr:T>36.88?'kul':'lad',vesh:(c,T)=>{if(h>0)MI.m_treshch(c,1380,560,2.4,T,hit,39,{st:1});
  at(c,330,330+pr(0,34),1.9,c=>V3.kofe_stak(c,0,110,1,T,{v:.2}),-.1);lin(c,[[1700,-60],[1640,160],[1480,250],[1530,380],[1420,470]],9,3,'#6E6A66');at(c,1395,440+pr(1,60),1.25,c=>{fig(c,[[-90,-14],[70,-14],[110,0],[70,14],[-90,14]],'#4C6A8C',9,2)},-.6+(h>0?.5*sm(h*4):0));
  at(c,900,500+pr(2,26),2.9,c=>talon(c,T),.05+(h>0?-.12*sm(h*5):0));at(c,1590,330+pr(3,40),1.9,c=>{MI.m_krugVr(c,0,0,1,T,a-.3,e+1,{a:0,b:.0833*sm(p1(T,36.0,.9)),col:KRAS})});at(c,570,500+pr(4,44),1,c=>stavka(c,['kalkul',{v:h>0?1:0}],290,T),.12);
}});if(h>0)MI.m_udar(c,1380,560,2.3,T,hit,hit+.5);c.restore();for(let i=0;i<6;i++)snd('tick',36.1+i*.13,-8);snd('uda',hit,0);snd('grohot',hit+.06,-9)},{po:{col:'#B98A56',d:.8},fon:'komnata'});
// 7. бабушка рассказывает
const RAS=[['sviter_bab',38.25],['pelmeni',39.05],['tort_svad',39.8]];
sc(37.85,'prohozhiy',(c,T,a,e)=>{kr(c,T,'m07_sc_zhenshina',{t0:a,t1:e,cam:[[a,1330,420,1.5],[38.12,1310,425,1.48],[38.62,960,520,1.05,'plavno'],[e+.4,940,520,1.09]],nad:c=>{otruki(c,T,'m07_sc_zhenshina','palets','luchi',37.95,38.8);
 mysl(c,T,'m07_sc_zhenshina',(c,w,h,T)=>{c.fillStyle='#C9D8D2';c.fillRect(-w/2,-h/2,w,h);RAS.forEach(([n,t],i)=>{const u=p1(T,t+.6,.26),d=RAS[i+1]?p1(T,RAS[i+1][1]+.5,.2):0;if(u<=0||d>=1)return;at(c,-d*w*.9,h*[.44,.34,.42][i]+(1-bk(u))*h*.8,1,c=>stavka(c,[n,{v:0}],h*[1,.8,.9][i],T,w*.95),.05*sin(T*5))})},38.55,41.3,{x:420,y:340,w:720,h:520});RAS.forEach(q=>snd('pop',q[1]+.62,-5))}})},{fon:'komnata'});
// 8. телефон бабушки
sc(41.05,'hlyst',(c,T,a,e)=>{const nz=T>43.02,z=1+.05*p1(T,a,2.4),y0=925,na=T>42.94&&T<43.12;MO.plan(c,T,'krupno_lapa',a,e,(g,t)=>kr(g,t,'m07_sc_zhenshina',{cam:'stoit',t0:a,t1:e}),{key:'bab_raz',x:820,y:y0,k:2.3,S:[300,1700],kz:-1,kist:'kul',vesh:(c,T)=>rovno(c,820,y0,[300,1700],c=>tel(c,20,-2,1.35,T,{f:T>42.4&&!nz?'udiv':nz?'syt':'gord',ly:T>42.4?-.7:0,zar:1,ek:'#EDE7D8',kn:max(.01,bk(p1(T,41.75,.25))),nazh:na,r:.035*sin(T*5)}))});
 c.save();c.translate(960,540);c.scale(z,z);c.translate(-960,-540);if(nz){const p=eo(p1(T,43.02,.35));at(c,1400,lerp(560,430,p),lerp(.2,1.75,p),c=>{bx(c,-105,-130,210,260,BU,10,6);ln(c,'0',0,-28,150,ZEL,'center','Com');ln(c,'МИНУТ',0,82,46,INK,'center','Com')},.08);MI.m_iskry(c,1400,430,2.2,T,43.1,44)}
 const u=sm(p1(T,42.42,.4)),q=sm(p1(T,43.14,.22));if(T>42.42&&q<1)PE.ruchka(c,lerp(lerp(1500,960,u),1500,q)-(na?26:0),lerp(lerp(900,360,u),900,q)-(na?14:0),{k:1.7,S:[1900,1400],kist:'ukaz'});c.restore();snd('pop',41.78,-5);snd('lampochka:pat',42.98,2);snd('kassa',43.06,-7)},{po:{r:'R'},fon:'komnata'});
// 9. плакат над головой
const S9=[[43,'sidit'],[43.98,'sidit',.2]];
sc(43.42,'cut',(c,T,a,e)=>{kr(c,T,'m07_bg_pasport',{t0:a,t1:e,cam:[[a,455,425,2.9],[43.8,455,425,2.85],[44.02,768,432,1.25,'plavno'],[e+.5,768,432,1.25]],tr:[[44.0,.55]],nad:c=>{plakat(c,T);prevr(c,T,'m07_bg_pasport','ekran',KASS,a-1,99,{vid:'srazu',yark:0});otruki(c,T,'m07_bg_pasport',[60,40,672,262],'luchi',44.02,45);
 const G=IG.spektakl(T,[[43.5,'смотрит',420,60],[43.95,'хлопнул себя по лбу']],{x:425,y:692,h:505,nachalo:'sidit',lico:'grust'});IG.nesi(c,T,G,{ten:0});snd('uda',44.0,-1);snd('oof',44.35,-6)}})},{fon:'komnata'});
// 10. из кармана
const HV=[45.9,46.42,46.86];
sc(45.1,'zastezhka',(c,T,a,e)=>{const ot=sm(p1(T,45.05,.5));MO.izKrai(c,'karman',T,.35+.65*ot,()=>{c.fillStyle='#8B937C';c.fillRect(-50,-50,W+100,H+100);bx(c,1180,-40,620,150,ZH,12,3);KR.anfas(c,960,330,330,T,HV.some(t=>T>t-.1&&T<t+.16)?'hitro':'skuka',{ly:.7,plechi:0})});
 let n=0,u=0;for(const t of HV){const p=T-t;if(p>-.16&&p<.34)u=p<0?0:sin(clamp(p/.34)*PI);if(p>.05)n++}const L0=HV.find(t=>T>t-.28&&T<t+.36),ty=1010-u*470;tel(c,1000,ty,1.35,T,{stoi:0,f:n<1?'dovol':n<2?'udiv':'ustal',zar:.9-.25*n,ly:-.8,ruk:n<2?1:0});
 if(L0){const p=T-L0,yy=p<0?lerp(-200,ty-300,sm((p+.28)/.28)):ty-300-(p>.28?(p-.28)*4000:0);PE.ruchka(c,1000,yy,{k:1.9,S:[2150,-260],kist:'kul',z:-1})}
 c.save();for(let i=0;i<7+n;i++){const x=1330+i%5*44+(i>4?40:0),y=i>4?760:640;if(i%5==4)lin(c,[[x-190,y+66],[x-20,y-6]],12,i,BU);else lin(c,[[x,y],[x+7,y+74]],12,i,BU)}c.restore();HV.forEach(t=>{snd('svist:tonko',t-.04,-7);snd('marker',t+.08,-8)})},{po:{d:.9},fon:'komnata'});
// 11. скука ещё спит
sc(47.5,'odeyalo',(c,T,a,e)=>{kr(c,T,'m06_bg_prihozhaya',{t0:a,t1:e,cam:[[a,960,560,1.12],[e+.4,860,560,1.34,'plavno']],nad:c=>{const y=520+10*sin(T*1.6);lin(c,[[480,420],[560,y+60],[840,y+215],[1120,y+60],[1330,300]],12,3);tucha(c,840,y,.95,T*.6,{lid:.98,ly:1});fig(c,[[520,y+48],[660,y+190],[840,y+226],[1010,y+190],[1150,y+48],[1010,y+110],[840,y+130],[660,y+110]],'#B4665A',12,4);
 at(c,845,y-22,1,c=>{fig(c,[[-165,-42],[165,-42],[172,10],[100,48],[30,22],[-30,22],[-100,48],[-172,10]],'#4C6A8C',11,2);for(const s of[-1,1])lin(c,[[s*85-30,2],[s*85,16],[s*85+30,2]],8,s+2,BU)});MI.m_zzz(c,1060,y-130,1.9,T,47.6,49.4);
 const x=lerp(1640,1010,sm(p1(T,47.7,1.3)));tel(c,x,985-14*abs(sin(T*7)),.8,T,{nog:T*1.1,f:'strah',lx:-.4,ly:-.6,r:-.06});snd('hrap',47.75,-5);for(let i=0;i<4;i++)snd('skrip:pol',47.9+i*.32,-15)}})},{po:{d:.8,col:['#B4665A','#F2C14E','#4C6A8C']},fon:'komnata'});
// 12. лифт, кукла
const lift_v=(c,T)=>{at(c,352,330,1,c=>{bx(c,-92,-120,184,240,BU,9,4);ln(c,'НЕ',0,-62,58,KRAS,'center','Com');ln(c,'ПРЫ-',0,2,56,INK,'center','Com');ln(c,'ГАТЬ',0,62,56,INK,'center','Com')},.05);v(c,'korobka_mesta',1195,1000,215,T);v(c,'cvetT',1195,800,250,T);AK.kto(c,'sosed',1430,1012,745,T,K.igra(T,[[49,'stoit'],[50.2,'zevaet',.3],[51.3,'stoit',.3]]),{flip:1})};
const S12=[[49.35,'смотрит',1800,300],[50.35,'вздохнул'],[51.12,'косится']];
sc(49.22,'pereg',(c,T,a,e)=>{kr(c,T,'m07_bg_lift',{t0:a,t1:e,cam:[[a,1240,520,1.24],[49.9,1230,520,1.22],[50.5,960,550,1.05,'plavno'],[51.0,960,555,1.08],[e+.3,900,600,1.42,'plavno']],nad:c=>{lift_v(c,T);const G=IG.spektakl(T,S12,{x:790,y:1010+4*sin(T*24)*Math.exp(-max(0,T-49.45)*4),h:745,lico:'skuka'});IG.nesi(c,T,G,{});const u=bk(p1(T,50.95,.35));if(u>0&&T>50.95){c.save();c.beginPath();c.rect(400,300,900,455);c.clip();tel(c,905,860-u*110,.5,T,{f:'hitro'==1?'':'dovol',lx:-.6,ly:-.7,ruk:1,r:.12+.06*sin(T*14)});c.restore()}
 tekst(c,T,'m07_bg_lift','#',50.4,51.64,{vid:'otschet',ot:20,skor:3,x:1085,y:330,kegl:270});otruki(c,T,'m07_bg_lift','knopka5','krug',49.6,50.7);snd('zvonok:lift',49.35,-6);snd('svist:tonko',50.98,-9)}});pogodaLift(c,T)},{po:{os:'y'},fon:'komnata'});
function pogodaLift(){}
// 13. лифт, картинка: проехал свой этаж
sc(51.62,'dveri',(c,T,a,e)=>{kr(c,T,'m07_sc_lift',{t0:a,t1:e,cam:[[a,1330,420,1.62],[51.95,1290,430,1.66],[52.28,960,540,1.05,'plavno'],[e+.4,940,530,1.08]],nad:c=>{pogoda(c,T,'m07_sc_lift','migaet',a-.5,e+1);const et=T<52.4?4:T<52.8?5:T<53.15?6:7,d=min(1,p1(T,[52.4,52.8,53.15].filter(t=>t<=T).pop()||0,.16));at(c,410,320,1.3,c=>{bx(c,-190,-190,380,340,'#23262B',14,2);c.save();c.beginPath();c.rect(-180,-180,360,320);c.clip();ln(c,''+et,0,-12+(1-d)*190,270,et==5?'#8FD08A':et>5?KRAS:ZH,'center','Com');if(d<1)ln(c,''+(et-1),0,-12-d*190,270,ZH,'center','Com');c.restore()});
 at(c,410,620,1.15,c=>{for(let i=3;i<8;i++){const X=(i-5)*112;el(c,X,0,44,44,i==5?ZH:BU,9,i);ln(c,''+i,X,4,54,INK,'center','Com')}});MI.m_krug(c,410,620,.7,T,52.3,55);
 tekst(c,T,'m07_sc_lift','МИМО',52.84,54.3,{vid:'ladno',x:410,y:800,kegl:170,col:KRAS});[52.4,52.8,53.15].forEach(t=>snd('tick',t,-3));snd('dzyn',52.42,-8);snd('bad',52.86,-7)}})},{po:{n:3,col:'#7A5A40'},fon:'komnata'});
// 14. мозг затыкает паузы
const PAZ=[[372,55.5],[610,56.56]];
sc(53.95,'klubok',(c,T,a,e)=>{const kick=PAZ.map(q=>T-q[1]);kr(c,T,'m05_bg_kuhnya_holod',{t0:a,t1:e,cam:[[a,1080,600,1.3],[54.75,740,580,1.2,'plavno'],[e+.4,740,580,1.26]],tr:PAZ.map(q=>[q[1],.6]),nad:c=>{const raz=PAZ.map(q=>bk(p1(T,q[1],.25))),pr=i=>{let y=0;for(const h of kick)if(h>0&&h<.3)y=-sin(h/.3*PI)*30;return y};
 v(c,'toster',252-raz[0]*8,668+pr(0),175,T);v(c,'kofe_stak',492,668+pr(1),190,T);v(c,'budilnik_zl',728+raz[1]*8,668+pr(2),205,T,{f:'ustal',v:0});if(T<55.6)otruki(c,T,'m05_bg_kuhnya_holod',[330,520,415,665],'ramka',55.0,55.62);
 PAZ.forEach(([x,t],i)=>{const p=p1(T,t-.42,.42);if(p<=0)return;const y=p<1?lerp(585,662,p*p)-sin(p*PI)*130:662+pr(i),X=p<1?lerp(862,x,p):x;at(c,X,y,[1-(p>=1&&kick[i]<.16?.18:0),1],c=>tel(c,0,0,.62,T,{f:p<1?'udiv':'dovol',zar:.8,r:p<1?(1-p)*6:0}))});const dv=PAZ.some(q=>T>q[1]-.55&&T<q[1]-.3);mozg(c,1090+(dv?-30:0),650-(dv?40:0),.86,T,0,{});PAZ.forEach(([x,t],i)=>{const a0=i?55.72:54.15;if(T>a0&&T<t-.42){const q=bk(p1(T,a0,.25)),Y=lerp(760,585,q)+6*sin(T*9);lin(c,[[905,700],[870,690],[866,Y+12]],24,3,INK);lin(c,[[905,700],[870,690],[866,Y+12]],13,3,'#C98A86');tel(c,862,Y,.62,T,{f:'dovol',zar:.8,ruk:1});el(c,866,Y+2,21,17,'#C98A86',7,2)}});snd('uda:glu',55.5,-3);snd('uda:glu',56.56,-3);snd('svist:niz',55.1,-9);snd('svist:niz',56.16,-9)}})},{fon:'kuhnya'});
// 15. минута
sc(57.25,'zevok',(c,T,a,e)=>{kr(c,T,'m07_sc_minuta',{t0:a,t1:e,cam:[[a,1100,560,1.12],[58.4,960,540,1.03,'plavno'],[e+.5,1000,520,1.14]],svet:{vid:'noch',t0:58.7,d:1.1},nad:c=>{const TT=[[57.2,'1:00'],[58.0,'0:59'],[59.2,'0:58']],q=TT.filter(r=>r[0]<=T).pop()||TT[0],u=bk(p1(T,q[0],.2));at(c,440,250,[lerp(.86,1,u),lerp(1.16,1,u)],c=>{bx(c,-270,-125,540,250,'#23262B',14,3);ln(c,q[1],0,4,210,'#8FD08A','center','Com')});
 v(c,'ulitka_rab',lerp(120,820,p1(T,57.3,3)),985,240,T,{v:1});MI.m_vzglyad&&0;const pa=sm(p1(T,58.6,.9));if(pa>0){c.save();c.globalAlpha=pa;at(c,176,378,[1.7*pa,1.7*pa],c=>V2.pautina(c,0,0,1.0,T,{pauk:1}));c.restore()}
 [57.95,58.55,59.2].forEach(t=>snd('tick',t,-1));znak(c,T,'m07_sc_minuta','mnogot',59.3,60.6,{x:1730,y:130,k:1.5})}})},{po:{x:1400,y:690},fon:'komnata'});
// 16. сейф
const telV=function telV(c,x,y,k,T){T<62.03&&tel(c,0,0,.5,T,{f:T<62?'strah':'ustal',ruk:1,zar:.8})};
const S16=[[60.2,'stoit'],[59,'beret',{v:telV,iz:[900,700],h:170,w:170}],[60.6,'dumaet'],[61.35,'kladet',{na:[318,690]}],[62.2,'klass'],[62.85,'vboki']];
sc(60.35,'zanav',(c,T,a,e)=>{kr(c,T,'m06_bg_prihozhaya',{t0:a,t1:e,cam:[[a,800,600,1.18],[61.2,640,600,1.42,'plavno'],[62.1,560,590,1.62,'plavno'],[62.4,560,590,1.62],[e+.3,640,580,1.4,'plavno']],nad:c=>{const zk=sm(p1(T,61.9,.22)),dr=T>62.45?5*sin(T*50)*max(0,sin((T-62.45)*7)):0;v(c,'seyf',318+dr,712,270,T,{v:zk,t:max(0,20-Math.floor(max(0,T-62.2))),zv:T>62.45?1:0});if(zk<.3){c.fillStyle='#232830';c.fillRect(268,516,132,134)}
 kuklaNa(c,T,'m06_bg_prihozhaya',S16,{x:660,h:700,flip:1});if(T>62.2)MI.m_krugi(c,318,560,1.1,T,62.6,63.5);snd('dverca:zakr',62.08,0);snd('klyuchi:zamok',62.2,-5);snd('vibro',62.75,-8)}})},{fon:'komnata'});
// 17. лифт без телефона
const S17=[[63.4,'качается'],[63.98,'удивился вещи в лапе']];
sc(63.45,'U',(c,T,a,e)=>{kr(c,T,'m07_bg_lift',{t0:a,t1:e,cam:[[a,960,540,1.12],[e+.4,1010,520,1.3,'plavno']],nad:c=>{const s=(P,t,d=.18)=>{const u=p1(T,t,d);if(u<=0)return;const n=max(2,Math.ceil(u*P.length));lin(c,P.slice(0,n),13,3,BU)};const X0=1240,Y0=470,q=P=>P.map(([x,y])=>[X0+x*1.35,Y0+y*1.35]);s(q([[-105,20],[-118,-140],[-45,-72],[45,-72],[118,-140],[105,20]]),63.5,.14);s(q([[105,20],[78,100],[0,130],[-78,100],[-105,20]]),63.6,.12);
 for(const g of[-1,1]){const u=bk(p1(T,63.7+(g>0?.07:0),.14));if(u>.02)at(c,X0+g*62,Y0-6,u,c=>{const mg=T>64.3&&g<0;if(mg)lin(c,[[-34,4],[0,-16],[34,4]],13,3,BU);else{c.strokeStyle=BU;c.lineWidth=11;c.beginPath();c.ellipse(0,0,33,38,0,0,7);c.stroke();c.fillStyle=BU;c.beginPath();c.arc(-10,8,13,0,7);c.fill()}});[[-.12,30],[.16,50]].forEach(([k,y],i)=>s(q([[g*62,y],[g*165,y+k*150]]),63.84+i*.05,.08))}
 s(q([[-14,34],[14,34],[0,48],[-14,34]]),63.8,.06);s(q([[-34,66],[0,84],[40,58]]),63.95,.12);
 K.kuk(c,760,1010,745,T,K.igra(T,[[63.3,'kachaet'],[63.72,'dumaet',.2],[64.2,'klass',.2]]),{lx:.8,ly:-.4});MI.m_noty(c,860,330,1.1,T,63.4,65);snd('marker',63.6,-7);snd('marker',63.95,-9)}})},{fon:'komnata'});
// 18. каша
sc(64.8,'forma',(c,T,a,e)=>{kr(c,T,'m07_sc_mikro',{t0:a,t1:66.4,cam:[[a,1180,455,1.19],[65.15,1180,455,1.19],[65.65,960,530,1.03,'plavno'],[66.4,960,532,1.02]],nad:c=>{prevr(c,T,'m07_sc_mikro','ekran',(c,w,h,T)=>{c.fillStyle='#E9B45F';c.fillRect(0,0,w,h);c.save();c.translate(w*.56+10*sin(T*2.4),h*.88);stavka(c,'kashaS',h*.72,T,w*.8);c.restore()},a-1,99,{vid:'srazu',yark:0});pogoda(c,T,'m07_sc_mikro','par',a,99);
 at(c,560,970,1,c=>stavka(c,['taburet',{cv:0}],330,T));const dr=6*sin(T*50)*max(0,sin(T*7));v(c,'seyf',560+dr,660,340,T,{v:1,t:3,zv:1});MI.m_zvonok(c,560,490,1.2,T,65.2,67,{sh:200});snd('holod:1.6',64.9,-8);snd('vibro',65.35,-6)}})},{po:{a:[1161,475,200],b:[1435,559,200]},fon:'kuhnya'});
sc(66.4,'cut',(c,T)=>{});
module.exports={X,END:Z.M?Z.M.END:300,corner:null};
