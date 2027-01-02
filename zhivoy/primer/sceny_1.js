'use strict';
// Витрина: по одной сцене каждого вида. Лист с ней — SHABLONY.jpg (пересобрать: KOL=5 SHIR=2400 DO=157.1 node zhivoy/rend.js zhivoy/primer sceny zhivoy/primer/SHABLONY.jpg). Копировать строку отсюда и менять слова, секунды, предметы
const {scena}=require('../scena.js'),SH=require('../shablony.js'),M=require('../mir.js'),{tel,lenta,SLT,SLD,budil}=M,PL=[];
const add=e=>PL.push(e);
// кот и предмет: предмет падает на своё слово, кот вздрагивает и смотрит на него
add(scena('kot_i_predmet',0,3,{kot:{n:'k_ruka',x:600,rost:760,gl:[[0,'z'],[.8,0]],pryg:[.82]},p:[{n:'v_bud',x:1330,y:1010,h:640,stoit:1,ot:'u',t:.55,nad:(c,T)=>{c.translate(11,-300);M.cifer(c,172,{ch:.2+T*.02,mn:T*.4,cm:'#e2433f'})}}],udar:[.8],nad:[[SH.slova('ПОДЪЁМ',.85),1330,190,120]],sloi:['d_cif']}));
// кот и живой телефон
add(scena('kot_i_telefon',3,6,{kot:{n:'k_bar',x:560,rost:700,gl:0,ogon:[[4.6,'z']]},p:[{x:1300,y:540,w:470,h:940,r:.04,ot:'r',t:3.2,d:(c,T)=>tel(c,0,0,.98,0,g=>lenta(g,T,[4,4.7,5.4],{i0:3}),{ten:1}),sloi:[...SLT,...SLD]}],ruka:[['ещё одно',790,250,80,4.2,{ob:0}]]}));
add(SH.govorit('govorit',6,9,{scn:PL[1][2],sloi:PL[1][3],nad:'И ДЕЛО|НЕ В ТЕЛЕФОНЕ',t:7.4,cv:'g',kg:112}));
add(SH.statya('statya',9,12,{ist:'ward2017',kto:'uf_n',nad:'ИССЛЕДОВАНИЕ 2017',t:9.6,sloi:['zru_l','zru_r']}));
add(SH.citata('citata',12,15,{ist:'ward2017',mark:'the mere presence of these devices reduces available cognitive capacity',t:12.3,t2:13.6,perevod:'телефон рядом, и думать труднее',tp:13.2}));
add(SH.krug('krug',15,18,{A:[[.22,'работа',15.7],[.78,'лента',16.5]],zg:'куда ушёл день'}));
add(SH.stolbiki('stolbiki',18,21,{B:[[.25,'день 1',18.5],[.5,'день 2',19],[.95,'день 3',19.6,'#f0564f']],zg:'тянет сильнее'}));
add(SH.liniya('liniya',21,24,{P:[[0,.1],[.2,.45],[.45,.95],[.7,.4],[1,.12]],zg:'желание',ox:'минуты',t:21.6,t2:23}));
add(SH.gradusnik('gradusnik',24,27,{K:[[24,.1],[24.9,.95],[26,.95],[26.8,.3]],podp:'сил|осталось'}));
add(SH.iz('iz',27,30,{nad:'29 ИЗ 30',kto:[14],t:27.7,tb:28.9}));
add(SH.shkala('shkala',30,33,{F:[[.02,'утро',30.4],[.38,'обед',31],[.7,'вечер',31.6],[.97,'ночь',32.2]],K:[[30.3,0],[32.4,1]]}));
add(SH.bylo('bylo',33,36,{A:PL[1][2],B:PL[0][2],sloi:[...PL[0][3],...PL[1][3]],podp:'было|стало',t:[33.1,34]}));
add(SH.telefon('telefon',36,39,{sw:[36.9,37.7,38.4]}));
add(SH.spisok('spisok',39,42,{zg:'план',S:[['убрать телефон',39.6,40.6],['пауза',40.1,41.1],['одно дело',40.6,41.6]]}));
add(SH.otschet('otschet',42,45,{ot_:15,podp:'секунд'}));
add(SH.kartina('kartina',45,48,{fon:'z_kof',x:990,y:475,zum:1.05}));
add(SH.stol('stol',48,51,{A:[[48,[1500,1500,-.1,1]],[48.8,[1250,760,-.1,.6]],[49,[1250,800,-.1,0]],[50.4,[1250,800,-.1,0]],[51,[1500,1500,-.1,1]]]}));
module.exports={PL};
