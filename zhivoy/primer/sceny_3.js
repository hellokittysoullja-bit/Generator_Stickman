'use strict';
// Витрина, часть третья: вещи, нарисованные кодом (veshchi.js). Лист — SHABLONY.jpg (как пересобрать — sceny_1.js).
// Каждая строка — готовый пример: скопировать, поменять секунды и слова
const {scena}=require('../scena.js'),D=require('../detali.js'),M=require('../mir.js'),PL=[],{u,ss,eo,lerp,back}=M,K='#e2433f',G='#2fa84f';
let T0=131.1;const add=(dl,f)=>{const a=T0,n=t=>+(a+t).toFixed(2);T0=+(T0+dl).toFixed(2);PL.push(f(a,T0,n))};
// холодильник открывается, кот ищет в нём дело
add(2.6,(a,b,n)=>scena('holod',a,b,{kot:{n:'k_bar',x:560,rost:640,gl:0},p:[{x:1330,y:1010,w:400,h:860,stoit:1,d:(c,T)=>D.holod(c,T,860,back(u(T,n(.7),n(1.1)),1))}],ruka:[['а что тут?',600,210,92,n(.9),{al:'c'}]]}));
// кастрюля закипает
add(2.6,(a,b,n)=>scena('kastr',a,b,{kot:{n:'k_cheshet',x:520,rost:640,gl:0},p:[{x:1300,y:990,w:520,h:420,stoit:1,ten:0,d:(c,T)=>D.kastr(c,T,520,ss(u(T,n(.5),n(1.5))))}],nad:[[[['УЖЕ',n(1.1)],['КИПИТ',n(1.4)]],1300,210,120,{cv:'r'}]]}));
// цветок и лейка
add(2.6,(a,b,n)=>scena('cvetok',a,b,{kot:{n:'kot_otdyh',x:520,rost:600,gl:0},p:[{x:1330,y:1010,w:300,h:620,stoit:1,d:(c,T)=>D.cvetok(c,T,620,ss(u(T,n(1.3),n(2.5)))*.6)},
 {x:1390,y:330,w:300,h:10,ten:0,pered:1,d:(c,T)=>{c.scale(-1,1);c.translate(0,lerp(-420,0,eo(u(T,n(.2),n(.6)))));D.leyka(c,T,.92,-.42*ss(u(T,n(.8),n(1.1))),T>n(1),330)}}]}));
// клубок на нитке из лапы: внимание укатилось, кот тянет его назад
add(2.6,(a,b,n)=>scena('klubok',a,b,{kot:{n:'k_bar',x:480,rost:680,gl:T=>[lerp(1000,1560,ss(u(T,n(.3),n(1.5)))),900]},sloi:D.klubok.sl,dop:(c,T)=>{const x=lerp(1000,1560,ss(u(T,n(.3),n(1.5))));D.klubok(c,T,x,890,118,(x-960)/118,{pr:lerp(110,20,u(T,n(.3),n(1.5))),vol:7})}}));
// нитка от лапы к чему угодно: верёвка, провод, поводок
add(2.6,(a,b,n)=>scena('nitka',a,b,{kot:{n:'k_bar',x:480,rost:680,gl:0},p:[{n:'tel_zad',x:1420,y:600,h:620,r:.1,ot:'r',t:n(.2)}],dop:(c,T)=>{if(T>n(.6))D.nitka(c,T,M.lapka(T),[1236,640],{pr:lerp(150,40,ss(u(T,n(.6),n(1.4)))),col:'#c98d5a'})}}));
// долька внимания сторожит телефон
add(2.6,(a,b,n)=>scena('dolka',a,b,{kot:{n:'kot_dumaet',x:480,rost:640,gl:0},p:[{n:'v_tlezh',x:1330,y:760,w:460},{x:1330,y:690,w:300,h:300,ten:0,ot:'u',t:n(.4),d:(c,T)=>D.dolka(c,T,300)}],ruka:[['сторожит его',1330,1000,88,n(1),{al:'c',col:K}]]}));
// мысль облаком, хвост — к голове
add(2.6,(a,b,n)=>scena('mysl',a,b,{kot:{n:'kot_dumaet',x:480,rost:640,gl:[1250,420]},dop:(c,T)=>{const m=back(u(T,n(.3),n(.65)),1.3);D.mysl(c,T,1250,430,760,430,[640,520],m);if(T>n(.8))D.bukvy(c,'а вдруг ответили?',1250,455,66,T,n(.8),{ob:0})}}));
// табличка «выход» загорается
add(2.6,(a,b,n)=>scena('vyhod',a,b,{kot:{n:'k_ruka',x:620,rost:700,gl:0},p:[{x:1330,y:420,w:560,h:200,ten:0,ot:'u',t:n(.3),kach:.5,d:c=>D.vyhod(c,560)}]}));
// записка, черта по слову, крест
add(2.6,(a,b,n)=>scena('zapiska',a,b,{kot:{n:'kot_lapa',x:420,rost:620,gl:0},p:[{x:1270,y:520,w:900,h:560,r:.02,ot:'r',t:n(.1),d:(c,T)=>{D.zapiska(c,900,[['написать письмо',110],['одно предложение',100,G]],560);D.zacherk(c,T,-390,330,-70,n(1));D.krest(c,T,370,-95,40,n(1.6))}}]}));
// полки с едой: фон внутри холодильника
add(2.6,(a,b)=>scena('polki',a,b,{kot:{n:'k_ruki',x:960,rost:640,gl:'z'},fon:c=>{M.bel(c);D.polki(c,60,40,520,1000);D.polki(c,1340,40,520,1000)}}));
module.exports={PL,konec:T0};
