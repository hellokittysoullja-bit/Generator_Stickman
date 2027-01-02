'use strict';
// Витрина, часть вторая: старые приёмы канала в живом виде и то, что ставится поверх любой сцены. Лист — SHABLONY.jpg (как пересобрать — sceny_1.js).
// Секунды внутри сцены считаются от её начала: n(0.5) — через полсекунды. В ролике вместо них — секунды слов из голоса
const {scena}=require('../scena.js'),SH=require('../shablony.js'),M=require('../mir.js'),P=require('../priemy.js'),PL=[],{slova}=SH;
let T0=51;const add=(dl,f)=>{const a=T0,n=t=>+(a+t).toFixed(2);T0=+(T0+dl).toFixed(2);PL.push(f(a,T0,n))},E=i=>PL[i];
// весы: что перевешивает
add(3.6,(a,b,n)=>SH.vesy('vesy',a,b,{lev:['палец',n(.5)],prav:['скука',n(1.3),{n:'v_tucha',h:250}],per:'p',tp:n(2.1),nad:[[slova('ДЕЛО НЕ В ПАЛЬЦЕ',n(2.2)),1255,124,104]]}));
// снова и снова по кругу
add(4,(a,b,n)=>SH.snova('snova',a,b,{U:[['листаю',n(.4)],['а вдруг?',n(1.1)],['повезло!',n(1.8)]],og:n(2.3)}));
// по ступеням: каждый день чуть дольше
add(4,(a,b,n)=>SH.stupeni('stupeni',a,b,{S:[['10 минут',n(.6)],['12 минут',n(1.4)],['15 минут',n(2.2)]],fl:n(2.9)}));
// запас сил
add(3.8,(a,b,n)=>SH.batareya('batareya',a,b,{K:[[a,.55],[n(.6),.5],[n(1.5),.16],[n(2.3),.16],[n(3.1),1]],podp:'сила воли',t:n(.4)}));
// поиск и пустая выдача
add(3.8,(a,b,n)=>SH.poisk('poisk',a,b,{s:'внимание 8 секунд исследование',t:n(.4),t2:n(1.8),net:'ничего не найдено'}));
// закрашенная строка: настоящий ответ под полоской
add(3.2,(a,b,n)=>SH.zakras('zakras',a,b,{zg:'почему откладываю',S:['это не лень','и не сила воли',''],slovo:'неприятное чувство',t:n(1.4)}));
// причина и следствие
add(3.2,(a,b,n)=>SH.prichina('prichina',a,b,{A:['приучили|убегать',n(.5),{n:'v_tlezh',h:190}],B:['приучим|возвращаться',n(1.8),{n:'bloknot',h:210}]}));
// доска расследования: один раз на ролик
add(6.6,(a,b,n)=>SH.doska('doska',a,b,{K:[{ris:E(1)[2],sloi:E(1)[3],podp:'палец тянется сам',t:n(.2),zam:'каждые|6 минут'},{ist:'ward2017',podp:'Остин, 2017',t:n(1.9),zam:'хватит того,|что он рядом'},{n:'v_zamok',podp:'Гейдельберг, 2023',t:n(3.5),zam:'пауза|работает'}],zg:'КТО КРАДЁТ ВНИМАНИЕ?',to:n(4.9)}));
// чужой голос
add(3,(a,b,n)=>SH.golosovoe('golosovoe',a,b,{S:[['с',n(.5)],['понедельника',n(.62)],['ждём',n(1.4)],['выходных',n(1.8)]]}));
// годы мелькают
add(2.8,(a,b,n)=>SH.melkanie('melkanie',a,b,{K:['d_l1','kalendar','d_l4',E(3)[2],'d_l7',E(0)[2],'d_l10','d_l12'],sloi:[...E(3)[3],...E(0)[3]],t:n(.5),sh:.19}));
// перемотка назад: «помнишь, в начале…»
add(2,(a,b)=>SH.peremotka('peremotka',a,b,{K:[[E(5),E(5)[0]+1,E(5)[0]+3],[E(2),E(2)[0]+.4,E(2)[0]+2.9],[E(0),E(0)[0]+.2,E(0)[0]+2.4]]}));
// одно превращается в другое: гора — в ступени
add(4,(a,b,n)=>SH.pereteh('pereteh',a,b,{podp:'всё сразу|первый шаг',t:n(1.4)}));
// кот выталкивает старую мысль
add(3.2,(a,b,n)=>SH.vytolknut('vytolknut',a,b,{s:'СИЛА ВОЛИ',T_:[n(1),n(1.5),n(2)]}));
// «стоп»: всё в сером, кот в цвете
add(2.2,(a,b,n)=>SH.stop('stop',a,b,{e:E(1),ts:E(1)[0]+3.4,nad:'СТОП',t:n(.3),x:330,y:230}));
// слово упало, все подпрыгнули
add(2.6,(a,b,n)=>SH.upalo('upalo',a,b,{nad:'СТУДЕНТЫ',t:n(.6)}));
// ---------- поверх любой сцены: в dop, или обернуть готовую строку — как лупа и прожектор
add(2.4,(a,b,n)=>scena('koltsa',a,b,{kot:{n:'k_ruka',x:560,rost:720},p:[{n:'v_bud',x:1350,y:1010,h:620,stoit:1,nad:(c,T)=>{c.translate(11,-290);M.cifer(c,168,{ch:.2,mn:T*.4,cm:'#e2433f'})}}],sloi:['d_cif'],dop:(c,T)=>P.koltsa(c,T,1360,700,n(.5),{r:330})}));
add(2.2,(a,b,n)=>scena('obvesti',a,b,{kot:{n:'kot_dumaet',x:480,rost:640,gl:0},p:[{n:'v_karta2',x:1250,y:560,h:860}],dop:(c,T)=>P.obvesti(c,T,1250,460,300,120,n(.6))}));
add(2.4,(a,b,n)=>SH.lupa('lupa',a,b,{e:E(7),ts:E(7)[0]+6.4,tx:930,ty:672,x:935,y:612,r:170,t:n(.4)}));
add(2.4,(a,b,n)=>{const e=E(15);return[a,'prozhektor',(c,T)=>{e[2](c,T);P.prozhektor(c,T,1350,740,300,360,n(.5),n(2))},e[3]]});
add(2,(a,b,n)=>scena('udiv',a,b,{kot:{n:'kot_plechi',x:960,rost:700,gl:'z'},dop:(c,T)=>P.udiv(c,T,960,330,40,n(.5),{sdv:190})}));
add(3.2,(a,b,n)=>scena('chislo',a,b,{kot:{n:'k_chasy0',x:430,rost:700,gl:[1300,500]},dop:(c,T)=>P.chislo(c,T,6500,1270,500,330,n(.4),n(1.4),{podp:'человек узнали себя',zp:84,col:'#ffd35c'})}));
add(2.4,(a,b,n)=>{const e=E(11),d=e[0]+3.2-a;return[a,'kino',(c,T)=>{e[2](c,Math.min(e[0]+3.95,T+d));P.kino(c,T,n(.3),n(2))},e[3]]});
add(2.4,(a,b,n)=>scena('punkty',a,b,{kot:{n:'k_pech',x:960,rost:700,gl:'z'},nad:[[slova('ШАГ ВТОРОЙ',n(.5)),760,190,130,{podch:1}]],dop:(c,T)=>{P.punkty(c,T,3,1,n(.5));P.stakan(c,T,1640,980,1.3,Math.min(1,(T-a)/1.8),{t1:n(1.8)})}}));
// жирная строка: закраска кистью с чертой под главным словом, влёт сбоку, молочная
const nd=(im,S,o,poza)=>add(2.9,(a,b,n)=>scena(im,a,b,{kot:{n:poza,x:960,rost:600,gl:'z'},nad:[[slova(S,n(.5),.3),960,210,150,o]]}));
nd('kist','САМ ПЕРВЫЙ ШАГ',{kist:1,podch:'ПЕРВЫЙ'},'k_ruki');nd('vlet','И ТУТ ОН ЗВОНИТ',{let:'r'},'k_zaval');nd('moloko','ОДНО ДЕЛО',{cv:'m',podch:1},'kot_dumaet');
// переходы: каждый вид по разу. Звук у них не назван — zvuk.py подберёт по виду сам; на прямом разговоре и на шутке — простая склейка
const VIDY=[['vesy','list',{ot:'r'}],['stupeni','tolchok',{kuda:'u'}],['poisk','naezd',{x:1290,y:470}],['prichina','stranica'],['doska','list',{ot:'u'}],['golosovoe','tolchok',{kuda:'l'}],['melkanie','krug',{x:1180,y:540}],['peremotka','klubok',{kuda:'l'}],['pereteh','rasfokus'],['stop','razrez'],['koltsa','dveri'],['lupa','klyaksa',{x:985,y:590}],['udiv','obryv'],['kino','lapa',{kuda:'l'}],['vlet','hlyost',{kuda:'l'}],['moloko','stirka']];
const PER=VIDY.map(([im,v,o])=>[PL.find(e=>e[1]==im)[0],v,{...o,why:'витрина: так выглядит '+v}]);
module.exports={PL,PER,konec:T0};
