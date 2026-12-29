s=open('eng/story.js').read()
def r(a,b,n=1):
    global s
    if a not in s:print('НЕ НАЙДЕНО',a[:70]);return
    s=s.replace(a,b) if n==0 else s.replace(a,b,n)
r("text(c,'ПОДСЕЛ НА\\nСКУЧНЫЕ\\nДЕЛА',400,480,165","text(c,'ПОДСЕЛ НА\\nСКУЧНЫЕ\\nДЕЛА',385,560,132")
r("scene(c,'bg_stol',T,3.1,6,{z0:1.02,z1:1.06,fy:.9});","room(c,'red');")
r("scene(c,'bg_stol',T,b,83.3,{z0:1.02,z1:1.06,fx:0,fy:.9});","room(c,'red');")
r("blob(c,0,0,s*3.1,s*1.45,9,'#23262b',9)","blob(c,0,0,s*5.3,s*1.6,9,'#23262b',9)")
# заставка пункта: крупный номер сверху, название под ним
i=s.index("const chap=");j=s.index("\n",i)
s=s[:i]+"const chap=(c,n,s,T,t0,col)=>{room(c,col,0);const two=s.includes('\\n');text(c,n,W/2,two?250:300,two?400:460,T,t0+.02,{color:Y,s:'board'});text(c,s,W/2,two?740:740,two?170:200,T,t0+.25,{s:'hit'})};"+s[j:]
r("const im=L.get('c:schet0');if(!im)return;const w=h*im.width/im.height,mac","const im=L.get('c:schet0');if(!im)return;const w=h*im.width/im.height;c.save();c.globalAlpha=.85;c.drawImage(im,x-w/2,y-h,w,h);c.restore();const mac")
r("c.save();c.globalAlpha=.62;c.drawImage(im,x-w/2,y-h,w,h);c.restore();if(drop","c.save();c.globalAlpha=.16;c.drawImage(im,x-w/2,y-h,w,h);c.restore();if(drop")
r("text(c,'1 ДЕЛО',360,420,150,T,at('дело',75));text(c,'= 1 МАКАРОНИНА',1470,420,120,T,d-.1)","text(c,'1 ДЕЛО',430,125,125,T,at('дело',75));text(c,'= 1 МАКАРОНИНА',1190,125,125,T,d-.1)")
r("arrow(c,760,250,800,140,900,180,T,at('две',b));text(c,'2 СТРОЧКИ',480,190,130","arrow(c,400,250,560,330,740,400,T,at('две',b)+.1);text(c,'2 СТРОЧКИ',385,170,115")
r("pose(c,'posuda0',1060,1030,880,T);text(c,'ТОЛЬКО\\nУ РАКОВИНЫ',1540,420,120","pose(c,'posuda0',930,1020,800,T);text(c,'ТОЛЬКО\\nУ РАКОВИНЫ',1500,270,108")
r("'ПОЧТИ ×2',1650,560,130","'ПОЧТИ ×2',1662,520,98")
r("text(c,'УЖЕ!',1620,330,150","text(c,'УЖЕ!',W/2+330,640,190")
r("'2 ШТАМПА',1540,740,150","'2 ШТАМПА',1560,740,112")
r("const im=L.get('c:palka1');pose(c,'palka1',80,1070,1,T,{ground:0});const mv=eo((T-b-.7)/.5);c.save();","c.save();")
i=s.index("const x=lerp(230,1690,0),y=790;");j=s.index("text(c,'ГЛУПО ЖЕ'",i)
s=s[:i]+"c.restore();box(c,330,500,k,()=>{c.rotate(-.04);blob(c,0,0,500,420,4,PAPER,10);const d=L.get('sc_drakon');if(d)c.drawImage(d,830,10,520,350,-228,-188,456,307);c.lineWidth=7;c.strokeStyle=INK;c.strokeRect(-228,-188,456,307);ln(c,'БОСС',0,165,66,R,'center')});pose(c,'palka1',760,1050,330,T,{ground:0,at:b+.3});"+s[j:]
r("icon(c,'moyka2',x-370+i*106,790,120","icon(c,'moyka2',x-385+i*110,790,104")
r("text(c,'СКЛЕЙ',W/2,150,180","text(c,'СКЛЕЙ',W/2,140,150")
r("pose(c,'posuda3',1180,1010,840,T);text(c,'ПОСУДА',1580,240,150","pose(c,'posuda3',1050,1010,800,T);text(c,'ПОСУДА',1570,240,140")
r("'ССЫЛКА\\nВ ОПИСАНИИ',390,430,130","'ССЫЛКА\\nВ ОПИСАНИИ',375,430,104")
r("text(c,'ВЕЧЕР 1: СТОЛ',1290,250,115","text(c,'ВЕЧЕР 1:\\nСТОЛ',1440,300,140")
i=s.index("for(let i=0;i<4;i++)if(T>a+.5+i*.2)wob");j=s.index("text(c,'ВЕЧЕР 1",i);s=s[:i]+s[j:]
r("'ВЕЧЕР 2:\\nКАРАНДАШИ',430,300,120","'ВЕЧЕР 2:\\nКАРАНДАШИ',345,300,96")
r("text(c,v+' МИНУТ',430,230,150","text(c,v+' МИНУТ',380,210,125");r("'ГОТОВО',430,470,190","'ГОТОВО',370,430,150")
r("text(c,T<e?'БОСС ТОТ ЖЕ':'НО ТЫ НЕ ОДИН',W/2,140,135","text(c,T<e?'БОСС ТОТ ЖЕ':'НО ТЫ НЕ ОДИН',540,130,108")
r("'КОТ-\\nНАПАРНИК',390,330,140","'КОТ-\\nНАПАРНИК',365,330,118")
r("ln(c,s,me?52:-52,2,30,INK,'center')","ln(c,s,me?52:-52,2,26,INK,'center')")
r("'ДЗЫНЬ!'","'ДЗЫНЬ'",0)
r("ln(c,'Кому: Ольга, бухгалтерия'","ln(c,o.to||'Кому: Ольга, бухгалтерия'");r("lines:['Ок'],btn:0","lines:['Ок'],to:'Кому: Сёма',btn:0")
r("cnt(c,'ДЕРЕВО '+v,W/2,150,96","cnt(c,'ДЕРЕВО '+v,470,130,84")
r("v:'1',n:'остальные'","v:'×1',n:'остальные'")
r("T,b,327,{z0:1.02,z1:1.3,fx:.85,fy:.45}","T,b,327,{z0:1.02,z1:1.3,fx:.8,fy:.12}")
# экран телевизора: пиксельная игра про лес
r("const K={};","""const tv=(c,T,t0,t1,o,m='les')=>{const p=clamp((T-t0+.2)/(t1-t0+.4)),z=lerp(o.z0??1.03,o.z1??1.11,p),s=Math.max(W/1672,H/941)*z,ox=-(1672*s-W)*(o.fx??.5),oy=-(941*s-H)*(o.fy??.5);c.save();c.translate(ox,oy);c.scale(s,s);c.beginPath();c.roundRect(TVR[0],TVR[1],TVR[2],TVR[3],16);c.clip();c.translate(TVR[0],TVR[1]);const q=TVR[2]/24,px=(x,y,w,h,col)=>{c.fillStyle=col;c.fillRect(x*q,y*q,w*q+.6,h*q+.6)};const D=TVR[3]/q;px(0,0,24,D,m=='les'?'#9FC3C9':'#C98A6A');px(0,D-6,24,6,m=='les'?'#7FA05A':'#7B5238');if(m=='les'){const k=Math.floor(T*5)%6,sh=Math.floor(T*3)%12;for(let i=0;i<4;i++){const x=i*8-sh%8;px(x+2,D-12,1,6,'#6A4A36');px(x,D-16,5,5,'#4F7A45')}px(9,D-10,3,4,'#23262b');px(9,D-12,3,2,'#23262b');px(12,D-(k<3?13:9),3,1,'#C99A3F');px(15,D-(k<3?14:9),1,2,'#eee');px(1,1,2+Math.floor(T*2)%9,1,Y)}else{px(5,D-10,3,4,'#23262b');px(8,D-11,1,4,'#C99A3F');px(14,D-15,7,9,'#4B5A45');px(12,D-16,4,3,'#4B5A45')}c.fillStyle='rgba(255,255,255,.07)';for(let y=0;y<D;y+=2)c.fillRect(0,y*q,TVR[2],q*.6);c.restore()};
const TVR=[1316,424,192,184];const bgTV=(c,T,t0,t1,o,m)=>{scene(c,'bg_igra',T,t0,t1,o);tv(c,T,t0,t1,o,m)};
const K={};""")
r("scene(c,'bg_igra',T,a,34.4,","bgTV(c,T,a,34.4,");r("scene(c,'bg_igra',T,b,42.2,","bgTV(c,T,b,42.2,")
r("scene(c,'bg_igra',T,a,96.3,{z0:1.0,z1:1.12,fx:.9,fy:.6})","bgTV(c,T,a,96.3,{z0:1.0,z1:1.12,fx:.9,fy:.6},'gora')")
r("scene(c,'bg_igra',T,e,105.7,{z0:1.25,z1:1.28,fx:.95,fy:.75})","(T<at('игру',e)?bgTV:(c,T,a,b,o)=>scene(c,'bg_igra',T,a,b,o))(c,T,e,105.7,{z0:1.25,z1:1.28,fx:.95,fy:.75},'gora')")
open('eng/story.js','w').write(s)
