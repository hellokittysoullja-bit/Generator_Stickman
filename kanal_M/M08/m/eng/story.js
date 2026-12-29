// ПРОБА М08: голос из М07 (28,5–73,4 с), ни одной картинки М07 и ни одной новой: библиотека + рисование кодом
const P=require('./pom');const {M,L,X,S,at,C,G,R,Y,GT,RT,INK,wob,room,ln,hw,cross,arrow,paper,list,cnt,face,panel,bub,phone,walk,Q,TX,PO,FC,K}=P;
const D=require('./ris');const {W,H,clamp,lerp,io,eo,pop,pose,text,box,snd}=L;M.END=44.9;const O=28.5,a_=(p,t=0)=>at(p,t-O);
const cam=(c,z,x,y,f)=>{c.save();c.translate(W/2,H/2);c.scale(z,z);c.translate(-x,-y);f();c.restore()};
// 1 очередь
Q(0,'cut',(c,T,a,e)=>{const p=io((T-a)/(e-a+.2));cam(c,lerp(1.0,1.055,p),lerp(960,935,p),lerp(540,522,p),()=>{D.pasp(c,T);pose(c,'m05_lyudi3',250,930,700,T);pose(c,'m03_korobki3',610,935,700,T);D.babka(c,960,935,660,T,{arm:0,flip:1});pose(c,'m05_lyudi0',1270,930,690,T,{flip:0});D.lenta(c,[420,790,1130,1430],1000)});});
// 2 телефон садится
Q(a_('у',31)-.05,'L',(c,T,a,e)=>{room(c,'dark',0);const d=a_('телефон',31.7)+.15,off=T>=d;if(off)snd('off',d,0);const z=1+(T-a)*.05;cam(c,z,960,540,()=>{D.limb(c,[[700,1300],[760,1060],[850,900]],210,D.HOOD,1);D.sh(c,[[742,850],[850,800],[985,868],[965,950],[850,985],[735,935]],'#8A8482',11,2);D.sh(c,[[760,560],[960,500],[1150,560],[1160,760],[1040,900],[860,910],[760,800]],D.FUR,11,3);D.tel(c,960,470,2.1,.05,{scr:off?'#14161a':'#F3EEE2',f:()=>{if(!off){const bl=Math.floor((T-a)*5)%2;D.bx(c,-52,-66,96,48,'#fff',6,9);c.fillStyle='#23262b';c.fillRect(46,-52,8,20);if(bl){c.fillStyle=R;c.fillRect(-46,-60,14,36)}ln(c,'1%',0,28,62,R,'center','Pix')}else{const p=clamp((T-d)/.2);if(p<1){c.fillStyle='#fff';c.fillRect(-80*(1-p),-2,160*(1-p),5)}}}});[0,84,166].forEach((w,i)=>D.limb(c,[[1168,600+w],[1140,596+w],[1104,606+w]],58,D.FUR,20+i));D.limb(c,[[745,800],[722,690],[772,590]],72,D.FUR,30)})});
// 3 умру
Q(a_('он',32.6)-.05,'zoom',(c,T,a)=>{face(c,'m06_lica0','mauve',T,a,{x:560});D.mogila(c,1330,430,1.35,T,a_('умру')-.25)});
// 4 злится
Q(a_('минут',35.9)-.05,'cut',(c,T,a,e)=>{room(c,'red');pose(c,'m04_zloy0',1330,1000,860*(1+(T-a)*.03),T);TX(c,T,[['5 МИНУТ',520,360,170,a+.1],['ЗЛИТСЯ',520,600,130,a_('злится')-.05,{color:RT}]],a);const k=pop(T,a_('злится'),.2,null);if(k>0)for(let i=0;i<3;i++){const q=(T*1.3+i/3)%1;c.globalAlpha=1-q;D.el(c,1290+i*70,170-q*110,26+q*22,22+q*18,'#D9CDB4',8,60+i,8);c.globalAlpha=1}});
// 5 разговор
Q(a_('а',37.7)-.05,'L',(c,T,a,e)=>{const p=io((T-a)/(e-a+.3));cam(c,lerp(1.0,1.055,p),lerp(960,940,p),lerp(540,522,p),()=>{D.pasp(c,T,'Б-010');D.babka(c,1190,985,800,T,{talk:T>a_('женщиной')});pose(c,T<a_('женщиной')?'m05_spor2':'m05_spor0',640,985,800,T)})});
// 6 бабушка крупно
Q(a_('она',40.7)-.1,'cut',(c,T,a,e)=>{cam(c,1.8+(T-a)*.03,1000,372,()=>{room(c,'sage',0);D.babka(c,1190,1010,860,T,{talk:1})});bub(c,'А вы через интернет\nне записались?',500,200,T,a_('можно',42)-.05,{sz:70})});
// 7 Сёма
Q(a_('записаться')+.35,'zoom',(c,T,a)=>{face(c,'m02_lica3','tan',T,a,{x:1250});TX(c,T,[['ТАК МОЖНО\nБЫЛО?',460,470,140,a+.1]],a)});
// 8 три места
Q(a_('подумай')-.05,'L',(c,T,a,e)=>{const w=W/3,t=[a+.1,a_('ты',46.2),a_('тебе',47.4)];c.fillStyle=C.dark;c.fillRect(0,0,W,H);
 panel(c,0,w,T,t[0],()=>{c.fillStyle=C.teal;c.fillRect(0,0,w,H);D.bx(c,-20,640,300,420,'#A98A5C',10,3);D.bx(c,-20,600,320,46,'#D9CDB4',10,4);D.bx(c,390,120,200,260,'#A9C2C9',10,5);wob(c,490,120,490,380,8,INK,6);wob(c,0,940,w,940,8,INK,7);pose(c,'m04_okno1',390,1010,720,T);text(c,'НА КУХНЕ',w/2,80,82,T,t[0]+.15)});
 panel(c,w,w,T,t[1],()=>{c.fillStyle=C.blue;c.fillRect(w,0,w,H);D.bx(c,w+330,250,280,690,'#B08D72',10,8);for(let i=0;i<6;i++)D.bx(c,w+365+(i%2)*110,300+Math.floor(i/2)*190,70,110,i%3?'#5B6B7A':Y,7,9+i);c.fillStyle='#6B6F72';c.fillRect(w,940,w,200);wob(c,w,940,2*w,940,8,INK,16);pose(c,'m06_sbory3',w+280,1005+walk(T),720,T);text(c,'НА УЛИЦЕ',w*1.5,80,82,T,t[1]+.15)});
 panel(c,2*w,w,T,t[2],()=>{c.fillStyle=C.mauve;c.fillRect(2*w,0,w,H);wob(c,2*w,940,W,940,8,INK,17);D.sh(c,[[2*w+40,960],[2*w+30,620],[2*w+90,520],[W-90,520],[W-30,620],[W-40,960]],'#C49A44',11,18);D.sh(c,[[2*w+70,900],[2*w+80,760],[W-80,760],[W-70,900]],'#D3AC58',9,19);pose(c,'m03_telefon0',2*w+320,945,600,T,{ground:0});text(c,'НА ДИВАНЕ',w*2.5,80,82,T,t[2]+.15)})});
// 9 лифт
Q(a_('например')-.05,'zoom',(c,T,a,e)=>{const o=a_('открыть')-.15,f=Math.min(5,1+Math.floor((T-a)/(o-a)*4.99)),d=io((T-o)/.6);if(T>=o)snd('dzyn',o,-3);cam(c,1+(T-a)*.02,960,540,()=>{D.lift(c,T,f,d,{still:d>0});pose(c,'m03_korobki3',930,1010,740,T)});TX(c,T,[['20 СЕКУНД',262,400,84,a_('двадцать')-.05]],a);if(T>=a_('открыть'))TX(c,T,[['УЖЕ\nВ ТЕЛЕФОНЕ',262,700,78,a_('открыть'),{color:RT}]],a)});
// 10 мозг
Q(a_('мозг')-.05,'iris',(c,T,a,e)=>{room(c,'rose');const t0=a_('паузу')-.2;let m=0;for(let i=0;i<4;i++){const s=t0+i*.42,p=(T-s)/.42;if(p>0&&p<1.25)m=Math.max(m,Math.sin(clamp(p/1.25)*3.14))}D.mozg(c,1180,560,1.35,T,m,{look:T<t0+1.7?-.5:0,ly:.1});for(let i=0;i<4;i++){const s=t0+i*.42,p=clamp((T-s)/.42);if(p>0&&p<1){D.tel(c,lerp(-100,1165,p),lerp(640,690,p)-Math.sin(p*3.14)*230,lerp(1,.32,p),p*5)}if(T>=s+.42)snd('crunch',s+.42,-2)}TX(c,T,[['ПАУЗА?',400,930,130,a_('любую')-.05],['ЕЩЁ!',400,190,170,a_('занять')-.1,{color:Y}]],a)});
// 11 минута
Q(a_('и',57.1)-.05,'L',(c,T,a,e)=>{room(c,'dark',930);const s=52+Math.min(6.9,(T-a)*2.6)+(T-a>2.6?Math.sin(T*16)*.35:0);D.chasy(c,560,430,330,s,T);pose(c,'m03_ustal1',1340,1010,700*(1+(T-a)*.02),T);TX(c,T,[['1 МИНУТА',1340,170,130,a_('минута')-.05],['БЕЗ ДЕЛА',560,900,100,a_('без',58.2)-.05,{color:RT}]],a);if(Math.floor(T*2)!=Math.floor((T-.034)*2)&&T>a+.4)snd('tick',Math.floor(T*2)/2,-2)});
// 12 список
Q(a_('поэтому')-.05,'zoom',(c,T,a)=>{room(c,'ochre',0);list(c,1330,540,900,660,T,a+.05,'Короткие паузы',[{s:'Лифт',t:a_('таких',61)},{s:'Микроволновка',t:a_('коротких',61)},{s:'Чайник',t:a_('пауз',62)-.12}],{cps:45});pose(c,'m02_lica1',430,1110,930,T,{ground:0})});
// 13 лифт без телефона
Q(a_('едешь',63.3)-.05,'cut',(c,T,a)=>{D.lift(c,T,2+Math.floor((T-a)*2));pose(c,'m06_kalendar3',930,1010,740,T);TX(c,T,[['ПРОСТО\nЕДЕШЬ',290,430,110,a+.15,{color:GT}]],a)});
// 14 кухня
Q(a_('ждёшь')-.05,'L',(c,T,a,e)=>{const p=io((T-a)/(e-a));cam(c,lerp(1.0,1.1,p),lerp(960,1000,p),lerp(540,520,p),()=>{D.kuh(c,T,44-Math.floor((T-a)*1.0));pose(c,'m05_spor2',520,985,800,T);const t=a_('телефон',66.4);if(T>=t){box(c,962,598,pop(T,t),()=>{c.save();c.scale(1,.35);D.tel(c,0,0,.5,1.5);c.restore()})}});TX(c,T,[['НЕ ДОСТАЁШЬ',470,120,104,a_('не',66.9)-.02,{color:GT}]],a)});
// 15 рука лезет
Q(a_('первые')-.05,'zoom',(c,T,a)=>{const s=a_('рука'),p=eo((T-s)/.9),g=clamp((T-a_('карман')+.2)/.25);const jig=Math.sin(T*17)*5*p;D.karman(c,T,.55+g*.34,lerp(1500,1010,p)+jig,lerp(-260,330,p)-g*40,{grab:g,shake:g});TX(c,T,[['САМА ЛЕЗЕТ',400,940,110,a_('сама')-.02,{color:RT}]],a)});
// 16 нормально
Q(a_('это',70.4)-.05,'cut',(c,T,a)=>{face(c,'m05_lica0','sage',T,a,{x:1230});TX(c,T,[['ЭТО\nНОРМАЛЬНО',470,500,132,a+.1,{color:GT}]],a)});
// 17 обратно
Q(a_('просто',71.4)-.05,'cut',(c,T,a)=>{const s=a_('обратно')-.1,p=io((T-s)/.45);if(T>=s+.3)snd('hit',s+.3,-3);D.karman(c,T,lerp(.89,-.12,p),1010,lerp(290,560,p)-eo((T-s-.6)/.3)*500,{grab:1-p});TX(c,T,[['УБЕРИ ОБРАТНО',420,940,96,s,{color:GT}]],a)});
module.exports={X,END:M.END};
