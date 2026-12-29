const DW=['ПН','ВТ','СР','ЧТ','ПТ','СБ','ВС'];
// календарь: o.due — обведённый день, o.x — до какого дня зачёркнуто, o.xa — день, который зачёркивают сейчас, o.xt — когда
const cal=(c,x,y,k,T,t0,o={})=>box(c,x,y,(o.s===null?1:pop(T,t0,.28,'paper',-2))*k,()=>{c.rotate(o.rot??-.012);c.fillStyle='rgba(15,15,15,.3)';c.fillRect(-381,-318,780,660);blob(c,0,0,780,660,9,PAPER,9);c.fillStyle=C.red;c.fillRect(-384,-324,768,84);wob(c,-386,-240,386,-240,6,INK,2);ln(c,o.top||'Февраль',0,-280,54,'#fff','center');DW.forEach((d,i)=>ln(c,d,-318+i*106,-200,34,i>4?R:'#7a7266','center'));for(let n=1;n<=28;n++){const cx=-318+((n-1)%7)*106,cy=-125+Math.floor((n-1)/7)*120;ln(c,''+n,cx,cy,50,INK,'center');const cr=n<=(o.x||0);if(cr||(o.xa===n&&T>=o.xt)){const p=cr?1:clamp((T-o.xt)/.25);if(!cr)snd('marker',o.xt,0);wob(c,cx-34,cy-30,cx-34+68*clamp(p*2),cy-30+60*clamp(p*2),9,'#4C566B',n,2);if(p>.5)wob(c,cx+34,cy-30,cx+34-68*(p*2-1),cy-30+60*(p*2-1),9,'#4C566B',n+3,2)}if(o.due===n&&T>=(o.dt??-9)){const p=clamp((T-(o.dt??-9))/.4);if(o.dt)snd('marker',o.dt,0);c.lineWidth=11;c.strokeStyle=R;c.beginPath();c.ellipse(cx,cy,50,46,-.1,-2,-2+6.6*p);c.stroke()}(o.marks||[]).forEach(([d,s,t,col])=>{if(d===n&&T>=t){snd('pop',t,-3);blob(c,cx,cy,104,104,n,col,7);ln(c,s,cx,cy,30,INK,'center')}})}});
// слайд презентации
const slide=(c,x,y,w,T,t0,f,o={})=>box(c,x,y,o.s===null?1:pop(T,t0,.26,'paper',-2),()=>{const h=w*.58;c.rotate(o.rot||0);c.fillStyle='rgba(15,15,15,.3)';c.fillRect(-w/2+9,-h/2+12,w,h);blob(c,0,0,w,h,Math.round(w)%17+(o.i||0),'#F7F2E6',8);f&&f(w,h)});
// окно программы со слайдами
const app=(c,x,y,k,T,t0,name,f)=>box(c,x,y,pop(T,t0,.28)*k,()=>{c.fillStyle='rgba(15,15,15,.3)';c.fillRect(-641,-408,1300,840);blob(c,0,0,1300,840,8,'#D9D2C0',9);c.fillStyle=C.blue;c.fillRect(-645,-415,1290,86);wob(c,-645,-329,645,-329,6,INK,4);ln(c,name,-600,-371,44,'#fff');blob(c,595,-371,46,46,3,R,5);f&&f()});
// переписка: [текст, моё?, когда, печатать?]
const chat=(c,x,y,k,T,t0,who,M)=>box(c,x,y+250,pop(T,t0,.28)*k*1.36,()=>{c.fillStyle='rgba(15,15,15,.3)';c.fillRect(-321,-448,660,920);rr(c,-330,-460,660,920,54,'#2b2f36',12,INK,0);c.fillStyle='#DfE4DA';c.fillRect(-300,-400,600,790);c.fillStyle=C.sage;c.fillRect(-300,-400,600,92);ln(c,who,-270,-354,46,'#fff');let yy=-250;M.forEach(([s,me,t],i)=>{const L2=s.split('\n'),h=54+L2.length*52;if(!me&&i&&T<t&&T>=Math.max(M[i-1][2]+.35,t-2.2)){rr(c,-280,yy-30,150,72,26,'#fff',6,INK,0);for(let q=0;q<3;q++){c.fillStyle='#7a7266';c.beginPath();c.arc(-240+q*35,yy+6-Math.max(0,Math.sin(T*8-q*.9))*11,9,0,7);c.fill()}}if(T>=t){snd(me?'whoosh':'notify',t,me?-5:-4);const q=back((T-t)/.22);c.font=`42px ${fam('Sh')}`;const w=Math.max(...L2.map(l=>c.measureText(l).width))+56,cx=me?280-w/2:-280+w/2;box(c,cx,yy+h/2-30,q,()=>{rr(c,-w/2,-h/2,w,h,26,me?'#CFE8C6':'#fff',6,INK,0);L2.forEach((l,i)=>ln(c,l,-w/2+28,(i-(L2.length-1)/2)*52,42))})}yy+=h+34})});
const big=(c,s,x,y,T,t,o)=>text(c,s,x,y,150,T,t,o);
const sceneP=(n,o)=>(c,T,a,e)=>scene(c,n,T,a,e,o);
const head=(n,s,col)=>(c,T,a)=>{room(c,col,0);text(c,n,W/2,310,360,T,a+.02,{color:Y,s:'board'});text(c,s,W/2,s.includes('\n')?760:735,s.length>16?128:170,T,a+.22,{s:null})};
// рисунок в координатах картинки 1672×941: содержимое экранов и листа
const over=(c,T,t0,t1,o,f)=>{const p=clamp((T-t0+.2)/(t1-t0+.4)),z=lerp(o.z0??1.03,o.z1??1.11,p),s=Math.max(W/1672,H/941)*z;c.save();c.translate(-(1672*s-W)*(o.fx??.5),-(941*s-H)*(o.fy??.5));c.scale(s,s);f();c.restore()};
const sheetTask=(c)=>{c.save();c.translate(1052,467);c.rotate(.16);ln(c,'Презентация',3,-46,16,INK,'center');wob(c,-50,-28,56,-28,3,INK,1,1);ln(c,'срок:',-4,2,20,'#7a7266','center');ln(c,'3 недели',2,30,18,R,'center');c.restore()};
const graph=(c,x,y,w,h,V,col)=>{wob(c,x,y,x+w,y,5,INK,1);wob(c,x,y,x,y-h,5,INK,2);V.forEach((v,i)=>blob(c,x+w*(i+.6)/V.length,y-h*v/2,w/V.length*.6,h*v,i+3,col[i%col.length],5))};
// ================= НАЧАЛО
P('это сёма','white',(c,T,a)=>{room(c,'ochre');pose(c,'a_noutbuk0',1290,1010,840,T);text(c,'ЭТО СЁМА',560,330,190,T,.1);arrow(c,640,460,740,640,960,640,T,.45);});
P('всё делает','zoom',(c,T,a)=>{face(c,'lica1','teal',T,a,{x:1230});const m=Math.floor(clamp((T-a)/1.9)*4);clock(c,420,430,140,m<4?23:0,m<4?56+m:0,T,a+.05);if(m>=4)snd('notify',a+1.9,0)});
P('диплом','L',(c,T,a,e)=>{scene(c,'sc_taxi',T,a,e,{z0:1.02,z1:1.12,fx:.4});clock(c,1560,150,86,9,41,T,at('такси',a));});
P('когда ехал','cut',(c,T,a,e)=>{scene(c,'sc_taxi',T,a,e,{z0:1.55,z1:1.65,fx:.4,fy:.45});clock(c,300,170,86,9,42,T,-9);text(c,'ЗАЩИТА В 10:00',620,950,110,T,at('защиту',a))});
P('подарок','R',(c,T,a,e)=>{scene(c,'sc_zapravka',T,a,e,{z0:1.02,z1:1.12});});
P('потому что остальное','L',(c,T,a)=>{room(c,'dark');['ЦВЕТЫ','КНИГИ','ПОСУДА'].forEach((s,i)=>{const x=360+i*600,t=a+.1+i*.28;box(c,x,500,pop(T,t),()=>{blob(c,0,0,470,560,i+4,['#7E9278','#B0925C','#9A8698'][i],10);blob(c,0,-190,430,110,i+7,PAPER,8);ln(c,s,0,-188,64,INK,'center');blob(c,0,85,330,300,i+9,'#2b2f36',8)});if(T>=t+.35){snd('hit',t+.35,-6);box(c,x,585,back((T-t-.35)/.2),()=>{c.rotate(-.06+i*.05);blob(c,0,0,280,92,i,'#EFE6D3',7);ln(c,'закрыто',0,2,54,R,'center')})}})});
P('при этом','R',(c,T,a)=>{room(c,'mauve');pose(c,'a_nalogi3',480,1000,740,T);list(c,1330,500,1050,760,T,a+.1,'Обещания',[{s:'начну раньше',t:a+.2,x:a+1.2},{s:'начну раньше',t:a+1.4,x:a+2.4},{s:'начну раньше!!',t:at('следующий',a)}],{sz:74,st:150,cps:26})});
P('если у тебя','zoom',(c,T,a)=>{face(c,'a_lica0','tan',T,a,{x:1250});text(c,'У ТЕБЯ\nТАК ЖЕ?',470,430,180,T,a+.25)});
P('то совет','L',(c,T,a)=>{room(c,'dark',0);const t=a+.05;for(let i=0;i<5;i++)paper(c,W/2+(i-2)*30,400+i*70,1080,400,T,t+i*.5,()=>{ln(c,'Начинай пораньше',0,-10,84,INK,'center');ln(c,'совет, раз '+[1,2,3,4,5][i],0,120,44,'#8d8472','center')},(i-2)*.035);cross(c,W/2+60,680,190,T,at('работает',a))});
P('поэтому сегодня','zoom',(c,T,a)=>{room(c,'sage');pose(c,'kalendar2',W/2,1010,900,T)});
P('четыре причины','L',(c,T,a)=>{room(c,'sage',0);text(c,'4 ПРИЧИНЫ',W/2,170,150,T,at('четыре',a));['Время','На часик','Ночь','Страшно'].forEach((s,i)=>paper(c,285+i*450,600,390,460,T,at('четыре',a)+.25+i*.3,()=>{ln(c,''+(i+1),0,-90,150,R,'center','Com');ln(c,s,0,90,64,INK,'center')},(i-1.5)*.02))});
P('и что ему','cut',(c,T,a)=>{face(c,'lica3','ochre',T,a)});
P('начнём','L',head('1','ВРЕМЯ НЕ ЧУВСТВУЕТСЯ','red'));
// ================= 1
P('сёме в понедельник','R',(c,T,a,e)=>{const o={z0:1.05,z1:1.3,fx:.78,fy:.12};scene(c,'sc_zadanie',T,a,e,o);over(c,T,a,e,o,()=>sheetTask(c))});
P('срок три','L',(c,T,a)=>{room(c,'blue',0);cal(c,W/2,545,1.35,T,a,{x:0,due:22,dt:a+.5});});
P('он думает','R',(c,T,a,e)=>{room(c,'sage');pose(c,'b_svoyo2',760,1010,860,T);text(c,'ЭТО МНОГО',1500,560,125,T,at('много',a))});
P('через неделю','L',(c,T,a,e)=>{room(c,'sage');pose(c,'b_svoyo2',760,1010,860,T);text(c,'НЕДЕЛЯ СПУСТЯ',1330,150,110,T,a+.05);text(c,'ЭТО МНОГО',1500,560,125,T,at('самое',a))});
P('а потом случайно','R',(c,T,a)=>{room(c,'mauve');pose(c,'kalendar3',420,1010,760,T);cal(c,1290,520,1.25,T,a,{x:20,due:22});});
P('и понимает','zoom',(c,T,a)=>{const s=at('завтра',a);face(c,'lica0','red',T,a,{x:1180});text(c,'ЗАВТРА',390,480,170,T,s,{color:RT,s:'hit'})});
P('он про неё','L',(c,T,a,e)=>{scene(c,'b_bg_komnata',T,a,e,{z0:1.3,z1:1.35,fx:.2,fy:.9});pose(c,'b_dela1',1000,1050,840,T)});
P('просто она','iris',(c,T,a,e)=>{const p=io((T-a-.5)/1.4);scene(c,'sc_daleko',T,a,e,{z0:lerp(1.02,1.35,p),z1:lerp(1.04,1.4,p),fx:1,fy:.12})});
P('когда до срока','R',(c,T,a)=>{room(c,'dark',780);const D=[21,14,7,3,1],i=Math.min(4,Math.floor(clamp((T-a)/3.2)*5)),s=[34,56,120,290,560][i];icon(c,'a_dela2',W/2+250,780-s*.45,s,T,-9,{s:null});snd('tick',a+i*.64);cnt(c,'ОСТАЛОСЬ '+D[i],560,230,92,T,a,i>3?RT:'#fff');pose(c,'b_dela1',430,1010,560,T)});
P('особенно часто','L',(c,T,a)=>{face(c,'b_lica1','mauve',T,a,{x:1200});text(c,'СДВГ',450,470,230,T,at('сдвг',a))});
P('сколько времени','cut',(c,T,a)=>{room(c,'olive',0);const q=at('сколько',a+.6);box(c,520,520,pop(T,a),()=>{blob(c,0,0,640,520,4,PAPER,10);ln(c,'прошло',0,-150,72,'#7a7266','center');ln(c,'?',0,50,240,INK,'center','Com')});box(c,1400,520,pop(T,q),()=>{blob(c,0,0,640,520,6,PAPER,10);ln(c,'осталось',0,-150,72,'#7a7266','center');ln(c,'?',0,50,240,R,'center','Com')})});
const door=(c,T,a,e,o)=>{scene(c,'bg_prihozhaya',T,a,e,{z0:1.35,z1:1.35,fx:1});};
P('поэтому сёма перестал','zoom',(c,T,a,e)=>{door(c,T,a,e);const t=at('повесил',a);cal(c,1440,330,.62,T,t,{x:0});pose(c,'kalendar0',930,1040,850,T);if(T>=t)snd('hit',t,-6)});
P('срок он','L',(c,T,a)=>{room(c,'mauve',0);cal(c,W/2,545,1.4,T,-9,{s:null,x:0,due:22,dt:at('обвёл',a)});icon(c,'veshi3',1640,300,260,T,a+.1,{s:null,rot:.4})});
P('каждое утро','R',(c,T,a,e)=>{door(c,T,a,e);const t=at('зачёркивает',a);cal(c,1440,330,.62,T,-9,{s:null,x:7,due:22,xa:8,xt:t});pose(c,'kalendar1',1012,1040,866,T)});
P('когда ты каждый','L',(c,T,a)=>{room(c,'teal',0);const b=at('двенадцать',a),d=at('одиннадцать',b);cal(c,700,545,1.3,T,-9,{s:null,x:T<b?9:10,due:22,xa:11,xt:d-.1});const n=T<b?13:T<d?12:11;cnt(c,''+n,1590,480,250,T,n==13?a:n==12?b:d,Y);ln(c,'дней',1590,740,80,'#fff','center')});
P('забыть','cut',(c,T,a)=>{face(c,'lica3','tan',T,a)});
P('можно поставить','R',(c,T,a)=>{room(c,'dark');pose(c,'b_telefon0',470,1010,740,T);box(c,1330,540,pop(T,a+.1),()=>{rr(c,-260,-470,520,940,56,'#2b2f36',13,INK);c.fillStyle=C.blue;c.fillRect(-228,-405,456,800);ln(c,'9:15',0,-320,84,'#fff','center');rr(c,-190,-210,380,330,40,PAPER,7,INK,0);ln(c,'Презентация',0,-150,48,'#7a7266','center');ln(c,'11',0,-20,170,R,'center','Com');ln(c,'дней осталось',0,85,42,INK,'center')})});
// ================= 2
P('вторая причина','zoom',head('2','КАЖЕТСЯ, ЧТО ТАМ НА ЧАСИК','blue'));
P('мы думаем','L',(c,T,a)=>{room(c,'olive',860);const q=at('чем',a);bars(c,T,a,[{x:640,h:190,t:a-.1,c:'#A9A08C',v:'1 ч',n:'кажется'},{x:1280,h:500,t:q,c:Y,v:'3 ч',n:'на деле',tc:Y}])});
P('сёме надо','R',(c,T,a)=>{room(c,'rose');pose(c,'b_telefon2',430,1000,700,T);chat(c,1330,540,1.02,T,a,'Рыжий',[['Приходи к семи',0,a+.35],['Ок',1,a+1.3]])});
P('ехать туда','L',(c,T,a,e)=>{scene(c,'b_bg_komnata',T,a,e,{z0:1.02,z1:1.05,fx:0,fy:.9});const t=at('шесть',a);clock(c,1270,250,130,18,T<t?20+Math.floor(clamp((T-a)/(t-a))*20):40,T,a);pose(c,'b_dela1',1000,1010,640,T);if(T<t)text(c,'ЕХАТЬ 20 МИНУТ',460,240,84,T,at('двадцать',a))});
{const ck=(c,T,t,m)=>clock(c,300,130,86,m<20?18:19,m<20?40+m:m-20,T,t);
P('найти ключи','R',(c,T,a,e)=>{door(c,T,a,e);pose(c,'sbory0',660,1040,600,T);ck(c,T,a,Math.floor((T-a)*6))});
P('вынести','L',(c,T,a,e)=>{scene(c,'b_bg_podezd',T,a,e,{z0:1.02,z1:1.06,fx:1});pose(c,'sbory1',lerp(700,1150,(T-a)/(e-a)),1010,720,T);ck(c,T,-9,8+Math.floor((T-a)*3))});
P('дождаться','L',(c,T,a,e)=>{scene(c,'bg_lift',T,a,e,{z0:1.02,z1:1.02});pose(c,'sbory2',1126,1010,720,T);ck(c,T,-9,13+Math.floor((T-a)*4))});
P('в итоге','R',(c,T,a)=>{room(c,'sage');chat(c,W/2,540,1.06,T,a,'Рыжий',[['Ты где?',0,a+.3],['Уже подъезжаю',1,at('уже',a)]])});
P('а сам','L',(c,T,a,e)=>{scene(c,'b_bg_dvor',T,a,e,{z0:1.02,z1:1.05});pose(c,'sbory3',lerp(300,820,(T-a)/(e-a)),1000,700,T);ck(c,T,a,20)})}
P('с работой','zoom',(c,T,a)=>{room(c,'red');pose(c,'a_noutbuk0',W/2,1010,800,T)});
P('однажды студентов','L',(c,T,a,e)=>{scene(c,'sc_student',T,a,e,{z0:1.02,z1:1.14});});
P('в среднем','R',(c,T,a)=>{room(c,'dark',860);const b=at('тридцать',a),d=at('пятьдесят',b);text(c,'ДИПЛОМ, ДНЕЙ',W/2,130,100,T,a+.05);bars(c,T,a,[{x:480,h:273,t:b,c:'#A9A08C',v:'34',n:'думали'},{x:1440,h:446,t:d,c:Y,v:'55',n:'на деле',tc:Y}])});
P('причём','cut',(c,T,a)=>{room(c,'dark',860);text(c,'ДИПЛОМ, ДНЕЙ',W/2,130,100,T,-9,{s:null});bars(c,T,a,[{x:480,h:273,t:-9,c:'#A9A08C',v:'34',n:'думали'},{x:960,h:391,t:at('случай',a),c:C.red,v:'49',n:'если всё плохо'},{x:1440,h:446,t:-9,c:Y,v:'55',n:'на деле',tc:Y}]);ln(c,'Buehler и др., 1994',W/2,1030,38,'#b9b9b9','center')});
P('поэтому сёма теперь','zoom',(c,T,a)=>{room(c,'ochre');pose(c,'a_noutbuk2',480,1000,720,T);text(c,'× 2',1300,480,420,T,at('умножает',a),{color:Y,s:'hit'})});
P('если кажется','L',(c,T,a)=>{room(c,'blue',0);const q=at('оставляет',a);paper(c,W/2,540,1400,820,T,a,()=>{ln(c,'Вторник',-620,-320,64);wob(c,-620,-265,620,-265,5,INK,3);for(let i=0;i<4;i++){ln(c,(15+i)+':00',-620,-180+i*150,52,'#7a7266');wob(c,-450,-180+i*150,620,-180+i*150,3,'#c9bfa8',i,1)}const h=lerp(140,290,eo((T-q)/.4));if(T>=a+.3){if(T>=q)snd('whoosh',q,0);blob(c,90,-175+h/2,960,h,5,Y,8);ln(c,'Отчёт',-340,-175+h/2,72)}})});
P('иногда он','R',(c,T,a,e)=>{scene(c,'a_bg_igra',T,a,e,{z0:1.02,z1:1.05,fy:.9});pose(c,'b_svoyo0',930,1000,620,T)});
P('но чаще','L',(c,T,a)=>{room(c,'mauve');pose(c,'a_noutbuk0',520,1010,780,T);const m=Math.floor(clamp((T-a-.2)/2)*118);clock(c,1330,430,150,15+Math.floor(m/60),m%60,T,a)});
P('напиши в комментариях','zoom',(c,T,a)=>{room(c,'teal',0);box(c,W/2,540,pop(T,a),()=>{c.fillStyle='rgba(15,15,15,.3)';c.fillRect(-741,-268,1500,560);blob(c,0,0,1500,560,6,'#F3EEE2',9);c.fillStyle=C.mauve;c.beginPath();c.arc(-620,-140,66,0,7);c.fill();c.lineWidth=7;c.strokeStyle=INK;c.stroke();ln(c,'Т',-620,-134,70,'#fff','center');ln(c,'Ты',-520,-180,46,'#7a7266');hw(c,'Быстро протереть пыль',-520,-80,70,T,at('дело',a),24);hw(c,'и вот уже четвёртый час',-520,40,70,T,at('занимает',a)-.6,30)})});
// ================= 3
P('третья причина','zoom',head('3','НОЧЬЮ ВСЁ ПОЛУЧАЕТСЯ','dark'));
P('почему ты','L',(c,T,a)=>{room(c,'mauve',0);const b=at('три',a);box(c,480,540,pop(T,a+.1),()=>{blob(c,0,0,620,640,3,'#2f3a52',10);ln(c,'1 ночь',0,-210,84,'#fff','center');const v=at('сделать',a);if(T<v)for(let i=0;i<5;i++){const p=clamp((T-a)/(v-a)*1.15-i*.18,0,1);if(p>0)wob(c,-200,-90+i*85,-200+400*clamp(p*4)*[1,.8,.95,.6,.85][i],-90+i*85,14,'#8fa3c4',i+1,2)}else{snd('good',v,-4);wob(c,-120,60,-30,150,34,G,1,3);wob(c,-30,150,150,-70,34,G,2,3)}});box(c,1430,540,pop(T,b),()=>{blob(c,0,0,620,640,5,PAPER,10);ln(c,'3 недели',0,-210,84,INK,'center');for(let i=0;i<21;i++)blob(c,-222+(i%7)*74,-50+Math.floor(i/7)*105,56,72,i,'#fff8e8',4),T>=b+.35+i*.07&&(wob(c,-222+(i%7)*74-17,-50+Math.floor(i/7)*105-20,-222+(i%7)*74+17,-50+Math.floor(i/7)*105+20,6,R,i,1),wob(c,-222+(i%7)*74+17,-50+Math.floor(i/7)*105-20,-222+(i%7)*74-17,-50+Math.floor(i/7)*105+20,6,R,i+5,1))})});
P('у сёмы было','iris',(c,T,a,e)=>{scene(c,'bg_stol_noch',T,a,e,{z0:1.02,z1:1.05,fx:0});clock(c,520,330,150,22,59,T,a)});
P('он садится','cut',(c,T,a,e)=>{scene(c,'bg_stol_noch',T,a,e,{z0:1.2,z1:1.26,fx:1,fy:.9});clock(c,400,200,110,23,0,T,a);pose(c,'noch0',1000,1030,860,T);snd('type',at('вдруг',a),-2)});
P('он не отвлекается','L',(c,T,a)=>{room(c,'dark');pose(c,'noch1',620,1010,840,T);box(c,1450,600,pop(T,a+.3),()=>{c.rotate(.08+(T>at('телефон',a)?Math.sin(T*60)*.012:0));rr(c,-215,-300,430,600,40,'#2b2f36',12,INK);c.fillStyle='#4b5566';c.fillRect(-187,-245,374,480);rr(c,-170,-200,340,96,18,'#fff',5,INK,0);ln(c,'Рыжий: спишь?',0,-152,38,INK,'center');rr(c,-170,-84,340,96,18,'#fff',5,INK,0);ln(c,'8 новых видео',0,-36,38,INK,'center')});snd('notify',at('телефон',a),-6)});
P('к пяти','zoom',(c,T,a,e)=>{scene(c,'sc_utro5',T,a,e,{z0:1.02,z1:1.12});clock(c,320,160,100,5,2,T,a)});
P('и сёма решает','L',(c,T,a)=>{face(c,T<at('нормально',a)?'lica1':'lica2','tan',T,a)});
P('отчасти','R',(c,T,a)=>{face(c,'a_lica2','olive',T,a,{x:1200})});
P('когда срок далеко','L',(c,T,a,e)=>{room(c,'blue');pose(c,'a_nalogi2',520,1000,700,T);cal(c,1350,520,1.1,T,a,{x:2,due:22})});
P('поэтому мозг','R',(c,T,a,e)=>{scene(c,'a_sc_4chasa',T,a,e,{z0:1.02,z1:1.12,fx:.75})});
P('а когда срок завтра','cut',(c,T,a)=>{room(c,'red');pose(c,'noch0',520,1010,760,T);cal(c,1350,520,1.1,T,a,{x:20,due:22})});
P('проблема','zoom',(c,T,a,e)=>{room(c,'dark');pose(c,'noch3',W/2-60,1000,820,T)});
P('ты весь','L',(c,T,a,e)=>{const o=T>at('никакой',a)-.1?{z0:1.4,z1:1.46,fx:.75,fy:.12}:{z0:1.02,z1:1.08};scene(c,'sc_nikakoy',T,a,e,o);over(c,T,a,e,o,()=>{ln(c,'Итоги за 2026 год',1215,135,42,INK,'center');graph(c,1010,460,440,260,[.3,.5,.45,.85],[C.blue,C.blue,C.blue,Y])})});
P('и если что-то','L',(c,T,a)=>{room(c,'dark',0);app(c,W/2,530,1.05,T,a,'Презентация',()=>{slide(c,0,50,960,T,-9,(w,h)=>{ln(c,'Итоги за 2026 год',0,-h/2+90,76,INK,'center');['Продажи: 14 %','Продажи: 41 %'].forEach((s,i)=>ln(c,s,0,-20+i*110,70,i?R:INK,'center'))},{s:null})});clock(c,330,900,110,9,57,T,at('переделать',a))});
P('поэтому сёма придумал','zoom',(c,T,a)=>{face(c,'a_lica3','teal',T,a)});
P('он пишет','L',(c,T,a)=>{room(c,'ochre');pose(c,'b_telefon2',420,1000,700,T);const m=at('среду',a);chat(c,1320,540,1.04,T,a,'Рыжий',[['Как презентация?',0,a+.12],['В среду в семь приду\nи покажу половину',1,m],['Половину чего?',0,at('покажу',m)+.2]])});
P('если бы он','R',(c,T,a)=>{room(c,'mauve',0);const b=at('перенёс',a)-.25,p=eo((T-b)/.45);cal(c,W/2,545,1.35,T,a,{x:0});const cx=W/2+(-318+lerp(2,5,p)*106)*1.35,cy=545+(-125)*1.35;if(T>=b)snd('whoosh',b,0);box(c,cx,cy+Math.sin(p*3.14)*-60,pop(T,a+.4),()=>{blob(c,0,0,150,120,4,Y,8);ln(c,'сам',0,-18,36,INK,'center');ln(c,'себе',0,24,36,INK,'center')})});
P('а тут','L',(c,T,a,e)=>{scene(c,'sc_sreda',T,a,e,{z0:1.02,z1:1.1})});
P('и как-то','cut',(c,T,a,e)=>{scene(c,'sc_sreda',T,a,e,{z0:1.6,z1:1.68,fx:.9,fy:.3})});
P('можешь договориться','R',(c,T,a)=>{room(c,'sage',0);const d=at('день',a),q=at('именно',d)-.3;list(c,W/2,530,1560,800,T,a,'Договорились',[{s:'Кому: коллега или одногруппник',t:a+.25},{s:'День: среда, 19:00',t:d},{s:'Покажу: первые 5 слайдов',t:q}],{sz:72,st:170,cps:36})});
P('а если договориться','zoom',(c,T,a,e)=>{const b=at('кот-напарник',a);phoneQR(c,T,a,e+6,{z0:1,z1:1.02,});if(T>=b)text(c,'КОТ-\nНАПАРНИК',325,330,100,T,b,{color:GT})});
P('он сам пишет','cut',(c,T,a,e)=>{phoneQR(c,T,a-5,e+3,{z0:1,z1:1.02,bot:a});text(c,'ПИШЕТ\nПЕРВЫМ',325,330,106,T,at('первым',a))});
P('ссылка','cut',(c,T,a,e)=>{phoneQR(c,T,a-8,e,{z0:1,z1:1.02});text(c,'ССЫЛКА\nВ ОПИСАНИИ',320,400,90,T,a,{color:Y});arrow(c,320,540,320,680,320,850,T,a+.4)});
// ================= 4
P('четвёртую','zoom',head('4','СТРАШНО, ЧТО\nПОЛУЧИТСЯ ПЛОХО','mauve'));
P('он открывает','L',(c,T,a)=>{room(c,'blue',0);app(c,W/2,540,1.12,T,a,'Презентация',()=>{slide(c,0,50,980,T,-9,(w,h)=>{c.setLineDash([16,14]);c.lineWidth=5;c.strokeStyle='#a59b86';c.strokeRect(-w/2+80,-h/2+80,w-160,130);c.setLineDash([]);ln(c,'Заголовок слайда',0,-h/2+146,64,'#a59b86','center');if(Math.floor(T*2)%2)wob(c,-w/2+110,-h/2+105,-w/2+110,-h/2+185,6,INK,1,0)},{s:null})})});
P('смотрит на','R',(c,T,a)=>{room(c,'red');pose(c,'krossovki3',W/2,1010,900,T)});
P('закрывает','cut',(c,T,a)=>{room(c,'red');pose(c,'krossovki0',W/2,1010,900,T);snd('off',a+.3,-3)});
P('и идёт мыть','R',(c,T,a)=>{room(c,'teal');pose(c,'krossovki1',W/2+60,1010,900,T)});
P('кроссовки он вообще-то','L',(c,T,a)=>{room(c,'teal',0);pose(c,'krossovki1',900,1500,1500,T,{ground:0})});
P('так что дело','R',(c,T,a)=>{room(c,'teal');pose(c,'krossovki2',W/2,1010,860,T)});
P('просто презентацию','zoom',(c,T,a,e)=>{const o={z0:1.02,z1:1.12,fx:.8};scene(c,'sc_ocenka',T,a,e,o);over(c,T,a,e,o,()=>{ln(c,'Итоги за 2026 год',1290,125,42,INK,'center');graph(c,1090,455,400,260,[.3,.5,.45,.85],[C.blue,C.blue,C.blue,Y])})});
P('а кроссовки','L',(c,T,a)=>{room(c,'ochre');icon(c,'veshi2',W/2,640,780,T,a+.05)});
P('когда всё сделано','R',(c,T,a,e)=>{const b=at('всегда',a);if(T<b)scene(c,'sc_utro5',T,a,e,{z0:1.35,z1:1.4,fx:.7,fy:.02});else{room(c,'rose');pose(c,'b_dela1',480,1000,720,T);box(c,1300,430,pop(T,at('времени',b)-.3),()=>{blob(c,0,0,1020,300,5,'#fff8e8',9);ln(c,'Времени не было',0,0,96,INK,'center')})}});
P('а если были','L',(c,T,a)=>{room(c,'rose');pose(c,'kalendar3',480,1000,720,T);box(c,1300,430,1,()=>{blob(c,0,0,1020,300,5,'#fff8e8',9);ln(c,'Времени не было',0,0,96,INK,'center')});const s=at('уже',a);strike(c,900,430,1700,T,s);text(c,'3 НЕДЕЛИ',1300,760,150,T,at('три',a))});
P('иногда мы','R',(c,T,a)=>{face(c,'b_lica3','dark',T,a)});
P('сёме помогло','zoom',(c,T,a)=>{room(c,'sage');pose(c,'b_svoyo1',W/2,1000,740,T)});
{const file=(c,x,y,k,s,T,t,ty)=>box(c,x,y,pop(T,t)*k,()=>{blob(c,0,-70,280,340,7,'#F7F2E6',10);for(let i=0;i<3;i++)blob(c,0,-150+i*72,180,44,i,i?C.tan:C.red,5);blob(c,0,190,860,110,4,'#fff',7);ty?hw(c,s,-395,192,62,T,ty,22):ln(c,s,0,192,62,INK,'center')});
P('он так','L',(c,T,a)=>{room(c,'blue',0);file(c,W/2,480,1.4,'черновик, потом удалю',T,a,at('черновик',a))})}
P('в нём можно','R',(c,T,a)=>{room(c,'olive',0);const b=at('кривые',a);slide(c,560,520,900,T,a,(w,h)=>{hw(c,'План на весну',-w/2+70,-h/2+100,74,T,a+.2,26);hw(c,'1. узнать что с бюджитом',-w/2+70,20,56,T,a+.9,26);hw(c,'2. спросить Олю??',-w/2+70,110,56,T,a+1.7,26)},{rot:-.02});slide(c,1420,560,780,T,b-.2,(w,h)=>{c.save();c.rotate(.13);c.lineWidth=9;c.strokeStyle=INK;c.fillStyle=Y;c.beginPath();c.ellipse(-20,40,120,80,0,0,7);c.fill();c.stroke();c.beginPath();c.arc(130,-30,58,0,7);c.fill();c.stroke();wob(c,-70,112,-70,170,9,INK,1);wob(c,30,112,30,170,9,INK,2);wob(c,185,-30,225,-15,9,INK,3);c.restore();ln(c,'тут будет график',0,-h/2+70,50,'#7a7266','center')},{rot:.05,i:3})});
P('в первый же','zoom',(c,T,a)=>{room(c,'mauve',0);const b=at('четыре',a),A=['План','Бюджет','(утка)','Сроки','???','Итог'],keep=[1,1,0,1,0,1];A.forEach((s,i)=>{const x=390+(i%3)*570,y=300+Math.floor(i/3)*400,k=keep[i];c.save();if(T>=b&&!k)c.globalAlpha=.35;slide(c,x,y,480,T,a+.15+i*.3,(w,h)=>ln(c,s,0,0,72,INK,'center'),{i,rot:(rnd(i)-.5)*.06});c.restore();if(T>=b&&k){snd('good',b+i*.12);if(T>=b+i*.12){wob(c,x+130,y+70,x+165,y+110,22,G,i,2);wob(c,x+165,y+110,x+235,y+20,22,G,i+2,2)}}});});
// ================= КОНЕЦ
P('если у тебя так','iris',(c,T,a)=>{face(c,'b_lica1','dark',T,a)});
P('то лучше','L',(c,T,a)=>{room(c,'teal',0);paper(c,W/2,530,1200,760,T,a,()=>{ln(c,'Запись к специалисту',0,-270,76,INK,'center');wob(c,-500,-205,500,-205,6,INK,2);ln(c,'Когда',-480,-90,54,'#7a7266');hw(c,'четверг, 18:30',-180,-90,66,T,a+.5,24);ln(c,'С чем',-480,40,54,'#7a7266');hw(c,'сроки горят всегда,',-180,40,62,T,a+1.2,30);hw(c,'проблемы на работе',-180,130,62,T,a+2,30)})});
P('а сёма','R',(c,T,a)=>{room(c,'ochre');pose(c,'b_svoyo2',W/2,1010,800,T)});
P('последнюю презентацию','L',(c,T,a)=>{room(c,'blue',0);const v=at('вторник',a),s=at('среду',v);cal(c,W/2,545,1.4,T,a,{top:'Март',x:8,due:19,marks:[[9,'начал',v,Y],[10,'друг',s,'#E39A5B']]})});
P('её ждал','cut',(c,T,a,e)=>{scene(c,'sc_pokaz',T,a,e,{z0:1.02,z1:1.12})});
P('до настоящего','R',(c,T,a)=>{room(c,'blue',0);cal(c,W/2,440,1.15,T,-9,{s:null,top:'Март',x:9,due:19});cnt(c,'ЕЩЁ 9 ДНЕЙ',W/2,950,96,T,at('полторы',a),Y)});
P('и в ночь','L',(c,T,a,e)=>{scene(c,'sc_spit',T,a,e,{z0:1.02,z1:1.12})});
P('попробуй','zoom',(c,T,a)=>{face(c,'lica3','tan',T,a)});
P('проще всего','L',(c,T,a)=>{room(c,'sage',0);const m=at('написать',a);chat(c,W/2,540,1.06,T,a,'Кому-нибудь',[['Привет, как дела?',0,a+.12],['Привет! В среду в семь\nпокажу тебе половину',1,m],['Ок, жду',0,at('ему',m)+.4]])});
P('а на этом','zoom',(c,T,a,e)=>{phoneQR(c,T,a,e+1,{z0:1,z1:1.05});text(c,'ССЫЛКА\nВ ОПИСАНИИ',320,400,90,T,at('ссылка',a),{color:Y});const f=clamp((T-END+.6)/.55);if(f>0){c.fillStyle=`rgba(20,20,20,${f})`;c.fillRect(0,0,W,H)}});
const END=words[words.length-1][2]+1.6;
X.sort((a,b)=>a.t-b.t);X.forEach((x,i)=>x.e=(X[i+1]||{t:END}).t);
module.exports={X,END};
