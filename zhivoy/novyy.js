'use strict';
// Новый ролик: node zhivoy/novyy.js ПАПКА --golos ../audio_fixed.flac [--slova slova.json] [--do СЕК]
// Из слов с секундами (zhivoy/slova.py) пишет черновик: sceny_1.js, sceny_2.js… (по файлу на минуту), sceny_0.js с переходами,
// rolik.json и zvuki.json — и печатает план: по строке на сцену, с секундой каждого слова, подходящей сценой L05 и приёмом канала.
// Черновик сразу рисуется, но это не ролик, а разметка: каждая его сцена помечена ch(), и пока такие остались, sobrat.py ролик не отдаст.
// Порядок работы: прочитать план целиком, решить каждую сцену словами и писать файл минуты заново, не правя черновик по строчке.
const fs=require('fs'),path=require('path'),A=process.argv.slice(2),opt=(n,d)=>{const i=A.indexOf('--'+n);return i<0?d:A[i+1]},dir=path.resolve(A[0]||'.');
const O=JSON.parse(fs.readFileSync(__dirname+'/../library/nabor/opis.json','utf8')),F=JSON.parse(fs.readFileSync(path.resolve(dir,opt('slova','slova.json')),'utf8')),DO=+opt('do',1e9),golos=opt('golos','');
if(fs.existsSync(dir+'/sceny_1.js')&&!A.includes('--zanovo'))throw Error('в папке уже есть сцены; поверх — только с --zanovo');
const M=require('./mir.js'),{IMG,load}=require('./sloy.js');
// ---------- планы: 2–4 секунды, граница на знаке или паузе
const P=[];for(const f of F){let c=[];f.w.forEach((w,i)=>{c.push(w);const s=f.w[i+1],L=w.end-c[0].start,ost=f.w[f.w.length-1].end-w.end;if(!s)return;const zn=/[,.!?…:;]»?$/.test(w.word),kon=/[.!?…]»?$/.test(w.word),svyaz=!zn&&/^(и|а|но|да|в|на|с|со|к|ко|у|о|об|от|до|из|за|по|не|ни|что|как|для|про|при|без|это|мой|моя|твой|твоя|я|ты|он|она|мы|они)$/i.test(w.word),pz=s.start-w.end>.16;if(!svyaz&&((L>=1.3&&kon&&ost>=1.1)||(L>=1.8&&(zn||pz)&&ost>=1.2)||(L>=3.6&&ost>=1.3))){P.push({n:f.n,w:c});c=[]}});if(c.length)P.push({n:f.n,w:c})}
P.forEach((p,i)=>{p.a=i?+(p.w[0].start-.07).toFixed(2):0});P.forEach((p,i)=>{p.b=i+1<P.length?P[i+1].a:+(p.w[p.w.length-1].end+1.2).toFixed(2)});const PL=P.filter(p=>p.a<DO);
// ---------- подбор по словам: основа слова в описании набора
const osn=s=>(s.toLowerCase().match(/[а-яё]{4,}/g)||[]).map(w=>w.slice(0,w.length>6?5:4)),STOP=new Set(osn('когда если потом даже только этот этого если просто может можно нужно очень больше меньше самое самый чтобы время вообще сейчас каждый будет было быть есть тебе тебя себя своё через между перед после'));
const KATS=['predmety','kartiny','mesta','lyudi','noutbuk'],BAZA=KATS.flatMap(k=>Object.entries(O[k]||{}).filter(([n])=>n!=='_'&&M.iskat(n)).map(([n,t])=>({n,k,t,o:new Set(osn(t))})));
const podbor=(s,k)=>{const o=osn(s).filter(x=>!STOP.has(x));return BAZA.filter(b=>!k||k.includes(b.k)).map(b=>({...b,v:o.filter(x=>b.o.has(x)).length/Math.sqrt(b.o.size+1)})).filter(b=>b.v>0).sort((x,y)=>y.v-x.v)};
// поза кота по смыслу фразы; одна и та же — не чаще раза в восемь планов
const POZY=[[/груст|плох|хуж|стыд|уста|вин[аы]|боль|тяж/,['k_pech','k_most','k_upal','kot_skuka']],[/рад|получ|готов|успе|легч|смог|побед/,['k_chasy0','k_shag','kot_otdyh','k_park']],[/почему|как |зна[ею]|думал|понят|вопрос|\?/,['k_ruki','k_cheshet','kot_plechi','kot_dumaet']],[/скук|скуч|жда|ждё|лень|тян/,['kot_skuka','k_podush','k_magnit']],[/зл|бес|драк|борь|сил[аы] воли/,['k_boks','kot_tel1']],[/телефон|лент|листа|экран|видео|уведом/,['k_zaval','k_dumal','kot_tel2','k_podush']],[/спать|сон|ноч|утр/,['kot_skuka','k_dysh']]],OBSH=['k_ruka','k_bar','kot_dumaet','kot_lapa','k_kolpak','k_pech','k_ruki','dvoe_kot','k_cheshet','kot_plechi','k_dysh'],byli=[];
const poza=s=>{const L=[...POZY.filter(([r])=>r.test(s.toLowerCase())).flatMap(q=>q[1]),...OBSH].filter(M.iskat),n=L.find(x=>!byli.slice(-8).includes(x))||L[0];byli.push(n);return n};
// что звучит → чем канал это показывает (таблица с объяснением — README.md). Это подсказка: ставить, только если показывает смысл фразы
const PRIEM=[
 [/исследован|учён|универс|профессор|психолог|журнал|эксперимент/i,"SH.statya, SH.citata (текст — docs/sources/quotes.json)"],
 [/улик|расследов|виноват|кто (крад|ворует)|разбер[её]м/i,"SH.doska, один раз на ролик"],
 [/процент|из ста|из десяти|из \S+ человек|кажд[а-яё]+ (втор|трет|четв|пят)|большинств|почти все/i,"SH.iz, SH.krug"],
 [/половин|треть|четверт|часть (дня|времени)/i,"SH.krug"],
 [/вдвое|втрое|в \S+ раза?[ ,.]|(больше|меньше|сильнее|чаще|реже),? чем/i,"SH.stolbiki"],
 [/раст[её]т|пада(ет|ют)|со временем|постепенно|вс[её] (больше|сильнее|хуже|лучше|слабее)/i,"SH.liniya, SH.gradusnik"],
 [/перевес|перевеш|важнее|выбор|выбира|против|что легче/i,"SH.vesy"],
 [/снова|опять|по кругу|каждый раз|раз за разом|привычк/i,"SH.snova"],
 [/ступен|чуть (больше|дольше)|каждый день/i,"SH.stupeni"],
 [/сил(а|ы|у|ой)? |энерги|устал|заряд|выдох/i,"SH.batareya, SH.gradusnik"],
 [/погугл|загугл|поиск|искал|нашёл|найти/i,"SH.poisk"],
 [/на самом деле|настоящ|ответ|секрет|правда/i,"SH.zakras"],
 [/поэтому|из-за|потому что|приводит|приуч/i,"SH.prichina"],
 [/говор(ит|ят|ил)|сказал|голос|позвон|друг|мама/i,"SH.golosovoe"],
 [/(^| )(дни|недел|месяц|год|лет)/i,"SH.shkala, SH.melkanie"],
 [/помнишь|в начале|вернёмся|обратно/i,"SH.peremotka"],
 [/превра|становится|меняет/i,"SH.pereteh"],
 [/сил[аы] воли|хватит|прочь|забудь/i,"SH.vytolknut"],
 [/стоп|стой|подожди|погоди/i,"SH.stop"],
 [/люди|людей|студент|участник|толп/i,"SH.upalo, SH.iz"],
 [/\d|секунд|минут|часов|часа|час /i,"SH.otschet, P.chislo, надпись"],
 [/шаг|во-первых|перв(ое|ый)|втор(ое|ой)|трет(ье|ий)|список|правил|план/i,"SH.spisok, P.punkty"],
 [/раньше|теперь|был[аои]? .*стал|вместо/i,"SH.bylo, переход stirka"],
 [/(^| )(ты|тебе|тебя|твой|твоя|твоё)( |,|\?|$)/i,"SH.govorit, раз в 90–180 с"],
 [/присмотр|мелк|детал|заметь|смотри/i,"P.lupa, P.prozhektor"],
 [/главное|важно|запомни/i,"nad с {kist:1} или {podch:'слово'}"],
 [/вдруг|внезапно|и тут|резко/i,"переход hlyost, nad с {let:'r'}"],
];
// место действия по словам: стол сверху, комната или картинка владельца. L04 сначала вышел белым листом с котом посередине (рисунок — 28 % кадра против 50 в L05),
// потому что места никто не предложил. Теперь место есть у каждой третьей сцены; повторяется — то, что показывали давнее всего
const MESTO=[
 [/лист[а-яё]{0,2}( |,|\.|$)|бумаг|блокнот|альбом|напис|напиш|запис|пиш[уе]|рисов|рисую|рисун|план|спис(ок|ке)|карточк|заметк|черт[аы]|строчк|страниц/i,['stol']],
 [/ноч[ьи]|засып|засн|усн|спать|спишь|сплю|кроват|одеял|подушк/i,['k_krovat','k_noch','z_bodr']],
 [/утр[оа]|просн|просып|будильник|проспа|встаю|встал/i,['z_ust','z_bodr']],
 [/вечер|кресл|диван|один дома|одиноч/i,['z_015','z_056']],
 [/ноутбук|работ|проект|уч[её]б|учиш|курс|дел[оау]( |,|\.|$)|сажусь|сесть|сел[аи]? /i,['z_kof','z_nau','z_okno']],
 [/дума|решаю|решил|выбира|мысл/i,['z_nbt']],
 [/улиц|(^| )(ид(у|ёт|ёшь|ти)|шёл|шла|путь|пути)( |,|\.|$)|дорог|гуля|бегу|бежа|парк/i,['z_park']],
 [/друз|друг[а-яё]? |вместе|вдвоём|рядом|напарник/i,['z_057']],
 [/дома( |,|\.|$)|квартир|уборк|убира|посуд|вещ[иейа]|порядок/i,['z_043','z_pos','komnata']],
 [/напомин|стикер|листоч/i,['z_stik']]],OBSHCH=['stol','komnata','z_nbt'],bylo={};
const mesto=(s,i,pust)=>{const L=[...new Set(MESTO.filter(([r])=>r.test(s)).flatMap(q=>q[1]))],K=L.length?L:pust>=2?OBSHCH:[],n=K.filter(x=>i-(bylo[x]??-99)>5).sort((x,y)=>(bylo[x]??-99)-(bylo[y]??-99))[0];if(!n||pust<1)return null;bylo[n]=i;return n};
// предметы и места по теме слов: то, что описанием не найти
const TEMY=[[/телефон|смартфон|экран|гаджет/i,'телефон: SH.telefon (от первого лица), tel() с живым экраном, v_tlezh — лежит'],[/лент|листа|листн|рилс|шортс|ролик|видео|палец/i,'живая лента: SH.telefon({sw:[…]}) или p:{d:(c,T)=>M.tel(…,g=>M.lenta(…))}'],[/уведом|сообщен|чат|написал|пишет/i,'уведомления uv_*, пузыри на экране'],[/вкладк|браузер|компьютер|ноутбук|работ|отчёт|файл|документ|проект/i,"fon:'komnata' с ekran, nb_bok, картины z_kof, z_nbt, z_nau"],[/секунд|минут|час|врем/i,'v_bud будильник, d_nast часы, pes и v_ped песочные, SH.otschet'],[/день|дня|недел|месяц|год|завтра|вчера|сегодня/i,'d_kal + d_l1…14, kalendar, d_ned, SH.shkala'],[/купи|магазин|касс|деньг|рубл/i,'магазин: m_polka, m_mon, l_kass, l_muzh, l_zhen'],[/книг|чита|глав|страниц/i,'z_015 — читает в кресле, v_list'],[/мозг|голов|дофамин|мысл/i,'mozg_dom — мозг как дом, внутри kn_tumba с кнопкой'],[/рыб/i,'rybka, akva'],[/кофе|чай|еда|печень/i,'kruzhka_lapka, stakan_kofe, chainik, sg_pech, popkorn'],[/спать|спал|сон|ноч|кроват|просып|вста[тл]/i,'k_noch, k_krovat, z_ust, z_bodr'],[/друз|люд|гост|праздник|челове/i,'z_056 с гостями o56_*, толпа um_0…7, l_*, SH.iz'],[/двер|комнат|дома|шкаф/i,'komn, dver_vn, dv_kom, shk3_fon'],[/побед|цел[ьи]|результат|финал|конц/i,'kubok, stupeni с флажком, конфетти'],[/провер|экзамен|учёб|студент/i,'uf_1…3 за партами, bloknot']];
// готовая сцена L05 по смыслу: сходство слов фразы с тем, что в сцене происходит, написано и звучало
const S5=JSON.parse(fs.readFileSync(__dirname+'/l05.json','utf8')),N5=JSON.parse(fs.readFileSync(__dirname+'/l05_slova.json','utf8')),BZ5=Object.entries(S5).map(([n,chto])=>({n,chto,o:new Set(osn(chto)),z:new Set(osn(Object.keys(N5[n]?.nad||{}).join(' ')))}));
const podobr5=s=>{const o=osn(s).filter(x=>!STOP.has(x));return BZ5.map(b=>({...b,v:o.reduce((v,x)=>v+(b.o.has(x)?1:0)+(b.z.has(x)?.8:0),0)/Math.sqrt(b.o.size+3)})).filter(b=>b.v>0).sort((x,y)=>y.v-x.v).slice(0,2)};
const mm=t=>`${Math.floor(t/60)}:${(t%60).toFixed(1).padStart(4,'0').replace('.',',')}`,VKH=['r','u','pop','d'];
(async()=>{
 const kus={},plan=[];let proshl=null,govor=0,pust=1,mest=0;for(let i=0;i<PL.length;i++){const p=PL[i],s=p.w.map(w=>w.word).join(' '),m=1+Math.floor(p.a/60),n='s'+(i+1),L=podbor(s,['predmety','noutbuk']).filter(b=>b.n!==proshl),kart=podbor(s,['kartiny','mesta','lyudi']),sleva=i%2==0,pz=poza(s),t=p.w[Math.min(p.w.length-1,Math.floor(p.w.length*.4))].start;
  const kot=`kot:{n:'${pz}',x:${L[0]?(sleva?600:1320):960},rost:${L[0]?740:860}}`;let pr='';if(L[0]){await load(L[0].n);const im=IMG[L[0].n],k=im.width/im.height,h=Math.round(Math.min(620,620/k));pr=`,p:[{n:'${L[0].n}',x:${sleva?1340:580},y:${k>1.3?620:560},h:${h},ot:'${sleva?VKH[i%4]:['l','u','pop','d'][i%4]}',t:${t.toFixed(2)}}]`;proshl=L[0].n}
  const l5=podobr5(s),zov=[...new Set(PRIEM.filter(([r])=>r.test(s)).map(q=>q[1]))].slice(0,4),tema=TEMY.filter(([r])=>r.test(s)).map(q=>q[1]);const ms=mesto(s,i,pust);if(ms){pust=0;mest++}else pust++;
  // стол — вид сверху: кота там нет, есть лапа; в комнате кот стоит сам; на картинке владельца он уже нарисован
  let stroka=`scena('${n}',${p.a},${p.b},{${ms?`fon:'${ms}',`:''}${ms&&ms!='komnata'?'kot:[]':kot}${ms&&ms!='stol'?'':pr}})`;
  // кот обращается к зрителю: на «ты», не раньше 25-й секунды и не чаще раза в 100 секунд
  if(i&&p.a>25&&p.a-govor>100&&/(^| )(ты|тебе|тебя|твой)( |,|\?|$)/i.test(s)){govor=p.a;stroka=`SH.govorit('${n}',${p.a},${p.b},{scn:PL[PL.length-1][2],sloi:PL[PL.length-1][3],x:${sleva?520:1400}})`}
  (kus[m]=kus[m]||[]).push(`// ${mm(p.a)}–${mm(p.b)} · фраза ${p.n} · «${s}»\n//   ${p.w.map(w=>w.word.replace(/[,.!?…:;«»"]/g,'')+' '+w.start.toFixed(2)).join(' · ')}\n`+(L.length+kart.length+tema.length?`//   в наборе: ${[...L.slice(0,3).map(b=>b.n+' — '+b.t),...kart.slice(0,2).map(b=>b.n+' — '+b.t),...tema].join('; ')}\n`:'')+(l5.length?`//   из L05: ${l5.map(b=>b.n+' — '+b.chto).join(' | ')}\n`:'')+(zov.length?`//   приём: ${zov.join(' | ')}\n`:'')+`add(ch(${stroka}));\n`);
  plan.push(`${n} ${p.a.toFixed(2)}–${p.b.toFixed(2)} ${p.w.map(w=>w.word+' '+w.start.toFixed(2)).join(' ')}`+(l5.length?`\n    L05: ${l5.map(b=>b.n+' '+b.chto).join(' | ')}`:'')+(ms?`\n    место: ${ms}`:'')+(zov.length?`\n    ${zov.join(' | ')}`:'')+(L.length+kart.length?`\n    набор: ${[...L.slice(0,3),...kart.slice(0,2)].map(b=>b.n).join(' ')}`:''))}
 const shap=m=>`'use strict';\n// Минута ${m}. Черновик из novyy.js: у каждой сцены решить, что происходит, и переписать строку. Параметры — zhivoy/scena.js и zhivoy/shablony.js,\n// как выглядит каждый вид — zhivoy/primer/SHABLONY.jpg, что есть в наборе — library/nabor/katalog/*.jpg\nconst Z='${path.relative(dir,__dirname)||'.'}/',{scena,ch}=require(Z+'scena.js'),SH=require(Z+'shablony.js'),L5=require(Z+'gotovye.js'),M=require(Z+'mir.js'),D=require(Z+'detali.js'),P=require(Z+'priemy.js');\nconst PL=[],NAD=[],add=e=>PL.push(e);\n`;
 for(const m in kus)fs.writeFileSync(`${dir}/sceny_${m}.js`,shap(m)+kus[m].join('')+'module.exports={PL,NAD};\nvoid[scena,ch,SH,L5,M,D,P];\n');
 // переходы: примерно на двух стыках из трёх, вид и звук подряд не повторяются; вид потом выбрать по смыслу
 const V=[['tolchok',"{kuda:'l',"],['stranica','{'],['razrez','{'],['list',"{ot:'r',"],['rasfokus','{'],['krug','{x:960,y:540,'],['tolchok',"{kuda:'u',"],['dveri','{'],['obryv','{'],['lapa',"{kuda:'l',"],['hlyost',"{kuda:'l',"],['stirka','{']];let k=0;
 const PER=PL.slice(1).flatMap((p,i)=>i%3==1?[]:[(q=>`[${p.a},'${q[0]}',${q[1]}why:'ЧЕРНОВИК: почему здесь переход'}]`)(V[k++%V.length])]);
 fs.writeFileSync(dir+'/sceny_0.js',`'use strict';\n// Переходы: [склейка, вид, {настройки, why}], звук подберётся сам (свой — zv: [звук, дБ к речи]). Виды и смысл — zhivoy/perehody.js. На прямом разговоре и на шутке — простая склейка\nconst PER=[\n${PER.join(',\n')}\n];\nmodule.exports={PL:[],PER};\n`);
 fs.writeFileSync(dir+'/rolik.json',JSON.stringify({nazvanie:path.basename(path.dirname(dir)),golos,dlina:+Math.min(PL[PL.length-1].b,DO).toFixed(2),razmer:1},null,1));if(!fs.existsSync(dir+'/zvuki.json'))fs.writeFileSync(dir+'/zvuki.json','[\n]\n');
 console.log(plan.join('\n'));console.log(`место действия предложено ${mest} сценам из ${PL.length} (в L05 — 34 из 111). Как выглядят — zhivoy/primer/FONY.jpg; не подходит по смыслу — взять другое, а не белый лист`);console.log(`сцен ${PL.length}, в среднем ${(PL[PL.length-1].b/PL.length).toFixed(1)} с, файлы: ${Object.keys(kus).map(m=>`sceny_${m}.js`).join(' ')} и sceny_0.js с переходами (${PER.length})`)})();
