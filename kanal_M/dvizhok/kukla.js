// КУКЛА СЁМЫ: рисуется кодом по образцу bib/m07_ochered0 и m05_lica0. Суставы, лицо, одежда, предмет в лапе.
// kuk(c,x,y,h,T,поза,{flip,vR,vL,hat,cl}) — x,y земля между ступнями, h рост в px. igra(T,[[t,'поза'|{..},сек,'вид'],…]) — плавная смена поз.
const L=require('./lib'),D=require('./ris');const {clamp,lerp,rnd}=L;const {li,el}=D;const limb=(c,P,w,f,s=1)=>{li(c,P,w+28,s,'#141414',1);li(c,P,w,s,f,1)};
const INK='#141414';let FU='#3F3F41',OR='#F58A2B',EY='#BEC23B',PK='#D88772',VID=null;const FD='#333335',HO='#A6A29E',HD='#918D89',JE='#454E60',SH='#EDEBE6';
const jt=(x,y,i,s,a)=>{const f=Math.floor(L.TT.v*6)%3;return[x+(rnd(s+i*7+f*31)-.5)*a,y+(rnd(s+i*11+f*37)-.5)*a]};
// контур через точки; третья цифра 1 — острый угол
const kont=(c,P,cl=1,s=1,a=2.4)=>{const n=P.length,q=P.map((p,i)=>[...jt(p[0],p[1],i,s,a),p[2]]),g=i=>cl?q[(i+n)%n]:q[clamp(i,0,n-1)];c.beginPath();c.moveTo(q[0][0],q[0][1]);
 for(let i=0;i<(cl?n:n-1);i++){const A=g(i-1),b=g(i),d=g(i+1),e=g(i+2);c.bezierCurveTo(b[0]+(b[2]?0:(d[0]-A[0])/6),b[1]+(b[2]?0:(d[1]-A[1])/6),d[0]-(d[2]?0:(e[0]-b[0])/6),d[1]-(d[2]?0:(e[1]-b[1])/6),d[0],d[1])}if(cl)c.closePath()};
const fig=(c,P,f,lw=15,s=1)=>{kont(c,P,1,s);c.fillStyle=f;c.fill();if(lw){c.lineWidth=lw;c.lineJoin='round';c.strokeStyle=INK;c.stroke()}};
const lin=(c,P,lw=12,s=1,col=INK)=>{kont(c,P,0,s,1.8);c.lineWidth=lw;c.lineCap=c.lineJoin='round';c.strokeStyle=col;c.stroke()};
// двухкостный сустав: плечо S, цель H, длины a,b, в какую сторону локоть
const ik=(S,H,a,b,z)=>{let dx=H[0]-S[0],dy=H[1]-S[1],d=Math.hypot(dx,dy)||1;const m=(a+b)*.995;if(d>m){dx*=m/d;dy*=m/d;d=m}const q=clamp((a*a+d*d-b*b)/(2*a*d),-1,1),A=Math.atan2(dy,dx)+z*Math.acos(q);return[[S[0]+Math.cos(A)*a,S[1]+Math.sin(A)*a],[S[0]+dx,S[1]+dy]]};

// ЛИЦА: vl/vr верхнее веко (0 открыт…1 закрыт), nl нижнее веко, bl/br высота брови, al/ar наклон (+ злой), z зрачок, rot — рот
const LICO={
 obych:{vl:.42,vr:.42,nl:0,bl:0,br:0,al:0,ar:0,z:1,rot:'liniya'},ulyb:{vl:.36,vr:.36,nl:.1,bl:-14,br:-20,al:0,ar:0,z:1.05,rot:'ulyb'},
 radost:{vl:.04,vr:.04,nl:.3,bl:-40,br:-40,al:-.1,ar:-.1,z:1.35,rot:'smeh'},smeh:{vl:1,vr:1,nl:0,bl:-30,br:-30,al:0,ar:0,z:1,rot:'smeh',duga:1},
 hitro:{vl:.55,vr:.45,nl:.22,bl:8,br:-34,al:.22,ar:-.05,z:1,rot:'krivo'},zlo:{vl:.4,vr:.4,nl:.2,bl:26,br:26,al:.42,ar:.42,z:.8,rot:'zuby'},
 serd:{vl:.46,vr:.46,nl:.05,bl:22,br:22,al:.36,ar:.36,z:.95,rot:'dugaVniz'},grust:{vl:.4,vr:.4,nl:0,bl:-14,br:-14,al:-.42,ar:-.42,z:1.25,rot:'dugaVniz'},
 plach:{vl:.7,vr:.7,nl:.15,bl:-10,br:-10,al:-.5,ar:-.5,z:1.2,rot:'volna',slezy:1},strah:{vl:-.05,vr:-.05,nl:0,bl:-46,br:-46,al:-.3,ar:-.3,z:.5,rot:'volna',pot:1},
 shok:{vl:-.08,vr:-.08,nl:0,bl:-60,br:-60,al:0,ar:0,z:.55,rot:'o'},udiv:{vl:.02,vr:.02,nl:0,bl:-48,br:-36,al:0,ar:0,z:.95,rot:'oMal'},
 ustal:{vl:.66,vr:.66,nl:.06,bl:10,br:10,al:-.16,ar:-.16,z:1,rot:'liniya',meshki:1},son:{vl:1,vr:1,nl:0,bl:4,br:4,al:-.1,ar:-.1,z:1,rot:'oMal'},
 dumaet:{vl:.24,vr:.3,nl:0,bl:14,br:-34,al:.12,ar:-.1,z:1,rot:'nabok',lx:.5,ly:-.75},skuka:{vl:.6,vr:.6,nl:0,bl:6,br:6,al:0,ar:0,z:1,rot:'liniya',lx:-.5},
 styd:{vl:.5,vr:.5,nl:.1,bl:-12,br:-12,al:-.35,ar:-.35,z:1,rot:'krivo',lx:-.8,ly:.5,rumyan:1},gord:{vl:1,vr:1,nl:0,bl:-26,br:-26,al:0,ar:0,z:1,rot:'ulyb',duga:0},
 protiv:{vl:.62,vr:.5,nl:.3,bl:16,br:-10,al:.3,ar:-.2,z:.9,rot:'yazyk'},vlyub:{vl:.05,vr:.05,nl:.12,bl:-38,br:-38,al:-.12,ar:-.12,z:1.7,rot:'ulyb',rumyan:1},
 plyvet:{vl:.05,vr:.05,nl:0,bl:-20,br:-6,al:0,ar:0,z:1,rot:'volna',spiral:1},podozr:{vl:.62,vr:.3,nl:.25,bl:20,br:-26,al:.3,ar:-.05,z:.85,rot:'nabok'}};
const ZR={lx:.55,ly:.05};
const rot=(c,k,x,y,tk)=>{const M='#5B2A2C';if(tk>0){const o=clamp(tk);fig(c,[[x-34,y+2],[x+2,y-4],[x+34,y],[x+22,y+10+38*o],[x-4,y+16+46*o],[x-26,y+10+34*o]],M,10,80);if(o>.35)fig(c,[[x-17,y+10+30*o],[x,y+4+26*o],[x+16,y+10+28*o],[x,y+12+42*o]],PK,0,81);return}
 if(k=='liniya')lin(c,[[x-34,y+6],[x,y+9],[x+32,y+3]],10,80);else if(k=='ulyb')lin(c,[[x-48,y-8],[x-26,y+14],[x+6,y+18],[x+38,y-6]],11,80);
 else if(k=='smeh'){fig(c,[[x-62,y-12,1],[x,y+2],[x+50,y-16,1],[x+36,y+40],[x-4,y+60],[x-46,y+38]],M,11,80);fig(c,[[x-32,y+42],[x-4,y+24],[x+26,y+40],[x-4,y+54]],PK,0,81)}
 else if(k=='krivo')lin(c,[[x-34,y+10],[x+4,y+12],[x+38,y-14]],11,80);
 else if(k=='zuby'){fig(c,[[x-54,y-2],[x,y-12],[x+44,y-8],[x+46,y+26],[x-2,y+32],[x-52,y+28]],SH,11,80);for(const q of[-28,-4,20])lin(c,[[x+q,y-8],[x+q,y+29]],6,82+q);lin(c,[[x-52,y+12],[x+44,y+9]],6,85)}
 else if(k=='dugaVniz')lin(c,[[x-36,y+18],[x-12,y+2],[x+12,y],[x+34,y+14]],11,80);
 else if(k=='volna')lin(c,[-3,-2,-1,0,1,2,3].map(i=>[x+i*15,y+6+(i%2?8:-7)]),10,80);
 else if(k=='o')fig(c,[[x-26,y+16],[x,y-10],[x+26,y+16],[x+20,y+50],[x-2,y+62],[x-22,y+48]],M,11,80);
 else if(k=='oMal')fig(c,[[x-15,y+12],[x,y-2],[x+15,y+12],[x,y+27]],M,9,80);
 else if(k=='nabok')lin(c,[[x+2,y+12],[x+24,y+4],[x+42,y+8]],11,80);
 else if(k=='yazyk'){fig(c,[[x-14,y+10],[x+24,y+6],[x+26,y+42],[x+6,y+56],[x-12,y+40]],PK,9,81);lin(c,[[x-40,y+12],[x,y+4],[x+38,y+8]],11,80)}};
// голова: начало координат — шея; f — лицо, o.pov поворот -1…1, o.tk говорит 0…1
// o.per — другой персонаж: {fu,or,ey,pk — цвета (or:0 — без полосок), ushi:'oba'|'malye'|'vis2', vih:0 — без вихра, og:0 — без огонька, usy:0}
const kak=(p,f)=>{if(!p)return f();const s=[FU,OR,EY,PK,VID];FU=p.fu||FU;OR=p.or===undefined?OR:p.or;EY=p.ey||EY;PK=p.pk||PK;VID=p;try{return f()}finally{[FU,OR,EY,PK,VID]=s}};
const golova=(c,T,f,o={})=>o.per&&o.per!==VID?kak(o.per,()=>golova_(c,T,f,o)):golova_(c,T,f,o);
const uhoL=(c)=>{fig(c,[[1112,196,1],[1080,250],[1030,308],[980,320],[974,338,1],[940,322],[890,316],[866,282],[884,240],[930,190],[948,160,1],[1020,132],[1080,128],[1128,152]],FU,16,63)};
const uhoT=(c,sp,m=1)=>{fig(c,[[1205,200,1],[1262,lerp(196,100,m)],[1326,lerp(196,30,m),1],[1360,lerp(196,70,m)],[1374,lerp(200,160,m)],[1362,300,1]],FU,16,60);if(!sp)fig(c,[[1254,196,1],[1290,lerp(196,128,m)],[1322,lerp(196,82,m),1],[1342,lerp(200,150,m)],[1338,246,1],[1296,214]],PK,8,61)};
const golova_=(c,T,f,o={})=>{const us=VID?.ushi,sp=o.sp;const v=(o.pov||0),dx=v*46,bl=(T+(o.ph||0))%3.3,mig=(bl<.13||(bl>.34&&bl<.44&&rnd(Math.floor(T/3.3))>.6))?1:0,uh=(o.uho||0)+Math.sin(T*2.1)*.02+((T+1.1)%4.7<.12?.12:0);
 c.save();c.translate(-1120,-560);
 // стоячее ухо
 c.save();c.translate(1300-dx*.5,230);c.rotate(uh);c.translate(-1300,-230);if(us!='vis2')uhoT(c,sp,us=='malye'?.55:1);else{c.translate(2300,20);c.scale(-1,1);uhoL(c)}c.restore();if(us=='oba'||us=='malye'){c.save();c.translate(2262,26);c.scale(-1,1);c.translate(1300,230);c.rotate(uh);c.translate(-1300,-230);uhoT(c,sp,us=='malye'?.55:1);c.restore()}
 // череп с вихрами
 fig(c,[[925,330],[918,400],[928,440,1],[884,416,1],[916,470],[946,492],[1010,545],[1100,574],[1196,580],[1290,552],[1346,500],[1372,430],[1374,372,1],[1398,382,1],[1392,330],[1424,292,1],[1364,300,1],[1318,226],[1262,192,1],[1210,186,1],...(VID?.vih===0?[]:[[1200,142],[1160,122,1],[1176,150],[1172,184,1]]),[1140,VID?.vih===0?170:160],[1100,164],[1010,190],[948,250]],FU,16,62);
 // висячее ухо
 c.save();c.translate(1080-dx*.4,180);c.rotate(-uh*1.4);c.translate(-1080,-180);if(!us||us=='vis2')uhoL(c);c.restore();if(sp){lin(c,[[1180,196],[1160,250],[1178,300]],9,86,'#2C2C2E');lin(c,[[1130,210],[1120,250]],8,87,'#2C2C2E');c.restore();return}
 c.save();c.translate(dx,Math.abs(v)*2+(o.niz||0));
 const X=[[1113,386,78,82],[1280,366,54*(1-Math.max(0,v)*.35)+Math.max(0,-v)*16,74]];
 // мешки, румянец, полоски
 if(f.rumyan){c.fillStyle='rgba(226,96,84,.42)';for(const[a,b,r]of[[1040,482,44],[1330,462,34]]){c.beginPath();c.ellipse(a,b,r,r*.6,0,0,7);c.fill()}}
 if(OR)for(const P of[[[985,482],[1060,477]],[[1003,514],[1072,496]],[[1032,540],[1088,520]],[[1330,452],[1356,440]],[[1326,476],[1356,470]],[[1324,498],[1346,504]]])lin(c,P,13,P[0][0],OR);
 X.forEach(([x,y,rx,ry],i)=>{const vv=Math.max((i?f.vr:f.vl)<.03?0:mig,i?f.vr:f.vl),b=i?f.br:f.bl,al=(i?f.ar:f.al)*(i?-1:1),lx=(o.lx??f.lx??ZR.lx),ly=(o.ly??f.ly??ZR.ly);
  c.save();kont(c,[...Array(10)].map((_,q)=>{const a=q/10*6.2832;return[x+Math.cos(a)*rx,y+Math.sin(a)*ry]}),1,64+i,1.6);c.fillStyle=EY;c.fill();c.save();c.clip();
  if(f.spiral){c.beginPath();for(let q=0;q<60;q++){const a=q*.32+T*5,r=q*1.15;c.lineTo(x+Math.cos(a)*r,y+Math.sin(a)*r)}c.lineWidth=9;c.strokeStyle=INK;c.stroke()}
  else{c.fillStyle=INK;c.beginPath();c.ellipse(x+lx*rx*.72,y+ly*ry*.62+ry*.12,20*f.z*(i?.86:1),28*f.z,0,0,7);c.fill();if(f.z>1.2){c.fillStyle='#fff';c.beginPath();c.arc(x+lx*rx*.72-7*f.z,y+ly*ry*.62-6*f.z,6*f.z,0,7);c.fill()}}
  // нижнее и верхнее веко
  if(f.nl>.01&&vv<.97){fig(c,[[x-rx-20,y+ry+30],[x-rx-20,y+ry-ry*1.5*f.nl],[x,y+ry-ry*2.1*f.nl],[x+rx+20,y+ry-ry*1.5*f.nl],[x+rx+20,y+ry+30]],FU,10,66+i)}
  if(vv>-.04){const yy=y-ry+ry*2*clamp(vv,0,1),t=al*rx*.9*(vv<.95?1:0);kont(c,[[x-rx-16,y-ry-40],[x-rx-16,yy-t+4,1],[x,yy-(vv>.9?-8:6)],[x+rx+16,yy+t+4,1],[x+rx+16,y-ry-40]],1,68+i,1.5);c.fillStyle=FU;c.fill();c.lineWidth=12;c.strokeStyle=INK;c.stroke()}
  c.restore();if(vv<.9||mig&&0){kont(c,[...Array(10)].map((_,q)=>{const a=q/10*6.2832;return[x+Math.cos(a)*rx,y+Math.sin(a)*ry]}),1,64+i,1.6);c.lineWidth=11;c.strokeStyle=INK;c.stroke()}
  else{c.fillStyle=FU;c.beginPath();c.ellipse(x,y,rx+8,ry+8,0,0,7);c.fill();lin(c,f.duga?[[x-rx*.9,y+16],[x,y-ry*.42],[x+rx*.9,y+12]]:[[x-rx*.9,y+10],[x,y+ry*.5],[x+rx*.9,y+6]],14,70+i)}
  c.restore();if(f.meshki)lin(c,[[x-rx*.7,y+ry+14],[x,y+ry+24],[x+rx*.7,y+ry+10]],8,72+i,'#6A6470');
  // бровь
  const by=y-ry-20+b,w=i?46:58;lin(c,[[x-w,by-al*w+7],[x-w*.1,by-9],[x+w,by+al*w+7]],13,74+i)});
 fig(c,[[1216,456],[1240,450],[1262,456],[1242,478]],'#8A8078',8,76);lin(c,[[1242,480],[1243,494]],8,77);rot(c,f.rot,1212,508,o.tk||0);
 c.restore();
 if(VID?.usy!==0)for(const P of[[[890,478],[968,482]],[[894,530],[972,508]],[[1378,444],[1425,432],[1466,430]],[[1376,472],[1420,474],[1464,486]],[[1370,496],[1410,512],[1442,538]]])lin(c,P,8,P[0][1]);
 if(f.pot){const p=(T*1.1)%1;c.save();c.globalAlpha=1-p*p;c.translate(960,250+p*120);fig(c,[[0,-34,1],[20,4],[0,24],[-20,4]],'#8FC3DA',9,78);c.restore()}
 if(f.slezy)for(const[a,q]of[[1070,0],[1304,.45]]){const p=(T*1.3+q)%1;c.save();c.globalAlpha=1-p*p*p;c.translate(a+dx,455+p*110);fig(c,[[0,-26,1],[17,6],[0,22],[-17,6]],'#8FC3DA',8,79);c.restore()}
 c.restore()};

// кисть: k — вид, a — угол предплечья, начало координат — запястье, пальцы вдоль +x
const kist=(c,k,z)=>{const F=(P)=>limb(c,P,22,FU,90);c.save();c.scale(1,z);
 if(k=='otkr'){for(const[a,l]of[[-.62,70],[-.2,86],[.2,84],[.6,68]])F([[34,Math.sin(a)*26],[34+Math.cos(a)*l,Math.sin(a)*(l+16)]]);F([[16,-28],[26,-66]])}
 else if(k=='ukaz'){F([[40,-16],[118,-20]]);F([[16,-28],[52,-52]])}else if(k=='klass'){F([[26,-20],[22,-92]])}
 fig(c,[[-14,-34],[30,-44],[k=='rest'?84:66,-36],[k=='rest'?104:80,-2],[k=='rest'?84:66,34],[30,44],[-14,34]],FU,15,91);
 if(k=='rest'){for(const q of[-12,12])lin(c,[[66,q],[96,q*.9]],9,92+q)}else if(k!='otkr')for(const q of[-16,4,22])lin(c,[[46,q],[74,q]],9,92+q);
 c.restore()};
const ruka=(c,S,H,z,k,v,cl,T,wr,an)=>{const[E,W]=ik(S,H,205,190,z),a=Math.atan2(W[1]-E[1],W[0]-E[0]);
 c.save();c.translate(W[0],W[1]);c.rotate(a+(wr||0));if(v&&an!=2)v(c,T);kist(c,k,z>0?1:-1);if(v&&an==2)v(c,T);c.restore();
 limb(c,[S,[lerp(S[0],E[0],.55),lerp(S[1],E[1],.55)],E,[lerp(E[0],W[0],.5),lerp(E[1],W[1],.5)],[W[0]-Math.cos(a)*24,W[1]-Math.sin(a)*24]],96,cl.ruk||cl.ho,3);
 c.save();c.translate(W[0],W[1]);c.rotate(a);fig(c,[[-36,-52],[2,-48],[4,48],[-36,52]],cl.man||cl.hd,14,95);c.restore()};
const noga=(c,S,F,z,cl,s)=>{const an=[F[0]-10*Math.cos(F[2]||0),F[1]-96],r=F[2]||0,dn=r>0?Math.sin(r)*140:Math.sin(-r)*84;an[1]=Math.min(an[1],-96-dn+(1-Math.cos(r))*60);const[E,W]=ik(S,an,240,232,z);
 limb(c,[S,[lerp(S[0],E[0],.6),lerp(S[1],E[1],.6)],E,[lerp(E[0],W[0],.5),lerp(E[1],W[1],.5)],[W[0],W[1]+4]],104,cl.je,s);
 c.save();c.translate(W[0]+10,W[1]+96);c.rotate(r);const B=cl.bos;fig(c,[[-88,-20],[-86,-80],[-40,-112],[30,-104],[76,-84],[128,-62],[148,-24],[140,-2],[-84,0]],B?FU:SH,14,s+20);
 if(!B){lin(c,[[-86,-32],[30,-34],[146,-28]],10,s+21);lin(c,[[14,-94],[34,-70]],9,s+22);lin(c,[[46,-88],[64,-66]],9,s+23)}else for(const q of[92,116])lin(c,[[q,-46],[q+10,-14]],8,s+q);c.restore()};
// ПОЗЫ: hx,hy — таз; lean — наклон; gol — наклон головы; rL/rR — цель лап (ближняя/дальняя); nL/nR — ступни [x,y,угол]; zL.. — куда гнётся
const B0={hx:0,hy:-569,lean:0,gol:0,gx:0,gy:0,sq:0,rL:[-95,-440],rR:[125,-450],nL:[-55,0,0],nR:[70,-12,0],lL:1,lR:-1,kL:'rest',kR:'rest',kn:-1,kn2:-1,wL:0,wR:0,hv:1,lico:'obych',fr:0,pov:0};
const POZY={stoit:{},
 mashet:{rR:[370,-1120],kR:'otkr',lR:1,wR:-.2,lico:'ulyb',gol:-.05},ukaz:{rR:[440,-850],kR:'ukaz',lR:1,gol:.05,lico:'ulyb',lean:.05},
 plechi:{rL:[-330,-700],kL:'otkr',lL:-1,wL:-.5,rR:[350,-700],kR:'otkr',lR:1,wR:.4,gol:.1,gy:22,lico:'styd'},bokа:{},
 vboki:{rL:[-120,-600],rR:[130,-600],lL:1,lR:-1,kL:'kul',kR:'kul',lico:'gord',lean:-.05,wL:-1.6,wR:1.6},
 ruki_vverh:{rL:[-260,-1330],rR:[300,-1330],lL:-1,lR:1,kL:'otkr',kR:'otkr',lico:'radost',hy:-580,gol:-.08},
 pryzhok:{hy:-690,rL:[-330,-1180],rR:[360,-1180],lL:-1,lR:1,kL:'otkr',kR:'otkr',nL:[-150,-150,.5],nR:[160,-190,-.3],lico:'radost',gol:-.08},
 dumaet:{rR:[150,-905],lR:1,kR:'ukaz',fr:1,rL:[70,-690],lL:1,kL:'kul',lico:'dumaet',gol:-.06,wR:-.6},
 za_golovu:{rL:[-262,-1190],rR:[292,-1200],lL:-1,lR:1,kL:'otkr',kR:'otkr',lico:'shok',gy:14,wL:.7,wR:-.7},
 facepalm:{rR:[150,-1090],lR:1,kR:'otkr',wR:-.5,fr:1,lico:'son',gol:.18,gy:16,lean:.06},
 shok:{lean:-.2,rL:[-330,-860],rR:[330,-930],lL:-1,lR:1,kL:'otkr',kR:'otkr',nL:[-70,0,0],nR:[150,-60,-.5],lico:'shok',gol:-.12,hx:-20},
 kradetsya:{hy:-470,lean:.34,rL:[180,-760],rR:[330,-740],lL:1,lR:1,kL:'otkr',kR:'otkr',wL:.9,wR:.9,nL:[-190,-10,.35],nR:[210,-10,-.1],lico:'hitro',gol:-.18,gx:20},
 bezhit:{lean:.3,hy:-540,rL:[210,-720],rR:[-210,-720],lL:-1,lR:-1,kL:'kul',kR:'kul',nL:[-320,-170,.9],nR:[230,-60,-.25],lico:'strah',gol:-.16},
 idet1:{rL:[60,-460],rR:[10,-470],nL:[-160,-20,.3],nR:[180,0,-.2]},idet2:{rL:[-190,-470],rR:[220,-490],nL:[170,-10,-.2],nR:[-130,-26,.3]},
 sidit:{hy:-330,nL:[260,0,0],nR:[330,-14,0],rL:[180,-430],rR:[250,-440],lL:1,lR:1,lico:'obych'},
 pishet:{hy:-330,nL:[230,0,0],nR:[320,-14,0],rL:[270,-520],rR:[330,-540],lL:1,lR:1,kL:'kul',kR:'kul',lean:.2,gol:.12,lico:'serd',fr:0},
 na_polu:{hy:-110,nL:[330,0,0],nR:[390,-14,0],rL:[-190,-90],rR:[290,-330],lL:1,lR:1,lean:-.16,lico:'ustal',gol:.1,kL:'rest'},
 upal:{hy:-120,hx:0,lean:1.28,nL:[-430,0,1.2],nR:[-400,-26,1.2],rL:[300,-60],rR:[640,-40],lL:1,lR:1,kL:'rest',lico:'plyvet',gol:.1,gy:30,hv:.4},
 kolени:{},prosit:{hy:-330,nL:[-250,-20,1.2],nR:[110,0,0],kn:-1,kn2:-1,rL:[330,-800],rR:[362,-812],lL:1,lR:1,kL:'kul',kR:'kul',lico:'grust',gol:-.1,wL:-.9,wR:-.9},
 tyanet:{lean:-.42,hx:-60,hy:-500,rL:[330,-640],rR:[380,-650],lL:1,lR:1,kL:'kul',kR:'kul',nL:[-10,0,-.1],nR:[190,-10,-.3],lico:'zlo',gol:.16},
 tolkaet:{lean:.52,hx:-120,hy:-490,rL:[380,-760],rR:[410,-840],lL:1,lR:1,kL:'otkr',kR:'otkr',wL:-1.2,wR:-1.2,nL:[-430,-10,.4],nR:[-120,0,0],lico:'zlo',gol:-.2},
 neset:{rL:[210,-690],rR:[240,-700],lL:1,lR:1,kL:'kul',kR:'kul',lean:-.12,lico:'ustal'},
 smotrit_vniz:{gol:.3,gy:18,gx:16,lean:.12,lico:'grust'},klass:{rR:[330,-820],lR:1,kR:'klass',lico:'ulyb',wR:.1},
 obnyal:{rL:[120,-790],rR:[-40,-740],lL:1,lR:1,lico:'gord',kL:'rest',kR:'rest'},zevaet:{rR:[190,-1010],lR:1,kR:'rest',wR:-.6,fr:1,lico:'son',gol:-.2,gy:-6},
 kulak:{rR:[380,-1130],lR:1,kR:'kul',lico:'zlo',lean:.08},chitaet:{rL:[210,-730],rR:[260,-740],lL:1,lR:1,kL:'kul',kR:'kul',gol:.12,gy:10,lico:'obych'},
 kachaet:{hy:-505,lean:.1,rL:[-250,-760],rR:[300,-760],lL:-1,lR:1,kL:'otkr',kR:'otkr',nL:[-120,0,0],nR:[150,-10,0],lico:'strah',gol:-.05}};
delete POZY['bokа'];delete POZY['kolени'];
const poza=p=>{const q=typeof p=='string'?{...B0,...POZY[p]}:{...B0,...(p.ot?POZY[p.ot]:{}),...p};q.F=typeof q.lico=='string'?{...(LICO[q.lico]||(globalThis.__netl&&globalThis.__netl(q.lico),LICO.obych))}:{...LICO.obych,...q.lico};return q};
const mix=(a,b,p)=>{const o={};for(const k of new Set([...Object.keys(a),...Object.keys(b)])){const u=a[k],v=b[k];if(k=='F'){o.F=mix({lx:ZR.lx,ly:ZR.ly,...u},{lx:ZR.lx,ly:ZR.ly,...v},clamp(p));continue}if(typeof u=='number'&&typeof v=='number')o[k]=lerp(u,v,p);else if(Array.isArray(u)&&Array.isArray(v))o[k]=u.map((q,i)=>lerp(q,v[i],p));else o[k]=clamp(p)<.5?u:v}
 // сторона сгиба меняется скачком, в середине рука почти прямая
 for(const k of['lL','lR','kn','kn2'])o[k]=p<.5?a[k]:b[k];return o};
// перелёт с затуханием и замах в начале
const hod=(p,v)=>{p=clamp(p);if(v=='rezko'){return p<.22?-.10*Math.sin(p/.22*1.571):-.10+(1.10)*(1-Math.pow(1-(p-.22)/.78,3))*(1+.16*Math.sin((p-.22)/.78*3.1416))}if(v=='lin')return p;if(v=='myagko')return p*p*(3-2*p);return 1-Math.pow(1-p,3)*Math.cos(p*4.4)};
// каждая часть тела идёт со своим сдвигом (кадры), лапы — по дуге вокруг плеча, на смене позы моргает
const ZAD={hx:0,hy:0,sq:0,lean:1,gol:3,gx:3,gy:3,pov:-2,rL:2,rR:3,wL:5,wR:6,hv:5};
const duga=(S,a,b,p,z)=>{const A=Math.atan2(a[1]-S[1],a[0]-S[0]);let d=Math.atan2(b[1]-S[1],b[0]-S[0])-A;while(d>3.1416)d-=6.2832;while(d<-3.1416)d+=6.2832;if(Math.abs(d)>2.3){const m=Math.cos(A+d/2)*z;if(m<0)d-=Math.sign(d)*6.2832}const R=lerp(Math.hypot(a[0]-S[0],a[1]-S[1]),Math.hypot(b[0]-S[0],b[1]-S[1]),p);return[S[0]+Math.cos(A+d*p)*R,S[1]+Math.sin(A+d*p)*R]};
const VEK=[.5,1,1,.75,.45,.2];
const igra=(T,S)=>{let q=poza(S[0][1]);for(let i=1;i<S.length;i++){const[t,n,d=.32,v]=S[i];if(T<t-.12)break;const b=poza(n);if(T>=t+d+.24){q=b;continue}const p=k=>hod((T-t-(ZAD[k]||0)/30)/d,v);const o=mix(q,b,p('hx'));for(const k in ZAD)if(typeof q[k]=='number'&&typeof b[k]=='number')o[k]=lerp(q[k],b[k],p(k));
 o.rL=duga([-78,-870],q.rL,b.rL,p('rL'),-1);o.rR=duga([98,-870],q.rR,b.rR,p('rR'),1);o.lL=p('rL')<.5?q.lL:b.lL;o.lR=p('rR')<.5?q.lR:b.lR;o.kL=p('rL')<.5?q.kL:b.kL;o.kR=p('rR')<.5?q.kR:b.kR;o.F=mix({F:q.F},{F:b.F},clamp((T-t+.03)/.12)).F;
 const f=Math.floor((T-t+.1)*30);if(f>=0&&f<6&&q.lico!=b.lico&&b.F.vl<.95){o.F.vl=Math.max(o.F.vl,VEK[f]);o.F.vr=Math.max(o.F.vr,VEK[f])}q=o}return q};
// шаги: fz — фаза в шагах; k — длина шага
const shag=(fz,o={})=>{const k=o.k||190,up=o.up||90,q={...poza(o.ot||'stoit')},n=f=>{f=((f%1)+1)%1;return f<.5?[k*(1-4*f),0,f<.08?-.3*(1-f/.08):f>.4?(f-.4)*3:0]:[k*(-1+4*(f-.5)),-Math.sin((f-.5)*6.283)*up,.3-(f-.5)*1.2]};const u=((fz*2)%1+1)%1,s=Math.cos((fz-.05)*6.2832);
 q.nL=n(fz);q.nR=n(fz+.5);q.nR[1]-=12;q.hy=B0.hy+20+20*Math.cos((u-.2)*6.2832)+(o.hy||0);if(!o.ruki){const w=k*1.1;q.rL=[-20-s*w,-470-Math.abs(s)*w*.33];q.rR=[60+s*w,-470-Math.abs(s)*w*.33];q.lL=-1;q.lR=-1}q.lean=(o.lean??.07)+.03*Math.cos((u-.2)*6.2832);q.gy=8*Math.cos((u-.36)*6.2832);q.gol=(q.gol||0)+.03*Math.sin((u-.1)*6.2832);if(o.lico){q.lico=o.lico;q.F={...LICO[o.lico]}}return q};
// путь в px за один полный цикл шага: фаза = пройдено / put(k,h) — стопа не скользит
const put=(k,h)=>4*k*h/1430;
const kuk=(c,x,y,h,T,p,o={})=>o.per&&o.per!==VID?kak(o.per,()=>kuk_(c,x,y,h,T,p,o)):kuk_(c,x,y,h,T,p,o);
const kuk_=(c,x,y,h,T,p,o={})=>{const w=Math.sin(T*1.7+(o.ph||0)),q=p&&p.F?p:poza(p||'stoit'),sp=o.sp,k=h/1430,cl={ho:HO,hd:HD,je:JE,...(o.cl||{})},ph=o.ph||0,br=Math.sin((T+ph)*2.5)*5,H=[q.hx,q.hy+br*.4],sn=Math.sin(q.lean),cs=Math.cos(q.lean);
 const at=(a,b)=>[H[0]+a*cs-b*sn,H[1]+a*sn+b*cs];const N=at(16,-405-br*.6),SL=at(-78,-300-br*.5),SR=at(98,-302-br*.5);
 c.save();c.translate(x,y);c.scale(k*(o.flip?-1:1),k);const s=q.sq||0;c.scale(1+s*.5,1-s);
 if(o.ten!==0){const z=clamp(1+(Math.max(q.nL[1],q.nR[1]))/500,.3,1);c.fillStyle=`rgba(0,0,0,${.2*z})`;c.beginPath();c.ellipse((q.nL[0]+q.nR[0])/2+20,4,(210+Math.abs(q.nL[0]-q.nR[0])*.35)*z,24*z,0,0,7);c.fill()}
 const HV=()=>{const tb=at(-70,-30),hv=q.hv??1,P=[tb,[tb[0]-120,tb[1]-10+w*8],[tb[0]-195-w*10,tb[1]-160*hv],[tb[0]-170-w*22,tb[1]-330*hv],[tb[0]-128-w*36,tb[1]-430*hv],[tb[0]-168-w*46,tb[1]-505*hv]];limb(c,P,56,FU,40);
 const e=P[5],ff=o.og??VID?.og??1;if(ff>0){c.save();c.translate(e[0],e[1]-14);c.rotate(-w*.12);c.scale(ff,ff*(1+Math.sin(T*9)*.05));fig(c,[[0,6],[-56,-26],[-58,-78],[-36,-112,1],[-26,-86],[-4,-120],[4,-172,1],[34,-118],[42,-88],[58,-104,1],[62,-52],[44,-6]],OR,14,41);fig(c,[[0,-6],[-24,-34],[-4,-76],[22,-44],[18,-12]],'#FFC24A',0,42);c.restore()}};if(!sp)HV();
 const R=()=>ruka(c,SR,q.rR,q.lR,q.kR,o.vR,cl,T,q.wR,o.vRn),HL=at(-52,6),HR=at(52,6);
 if(!q.fr)R();noga(c,HR,q.nR,q.kn2,cl,30);noga(c,HL,q.nL,q.kn,cl,31);
 // худи
 const t=(a,b,z)=>{const[A,B]=at(a,b);return[A,B,z]};fig(c,[t(-70,-392-br),t(30,-398-br),t(98,-352-br),t(132,-190),t(140,14,1),t(60,34),t(-60,36),t(-138,18,1),t(-140,-180),t(-118,-330-br)],cl.ho,15,43);
 if(cl.pol)for(const z of[-250,-160,-70])lin(c,[t(-134,z),t(0,z+14),t(130,z)],26,z+400,cl.pol);
 lin(c,[t(-134,-18),t(0,2),t(136,-20)],10,44);if(!cl.fut&&!sp){fig(c,[t(-20,-150,1),t(92,-152,1),t(116,-100),t(110,-42,1),t(-50,-40,1),t(-32,-96)],cl.ho,11,45)}
 // капюшон, шнурки
 if(!cl.fut){fig(c,[t(-96,-446-br),t(-30,-420-br),t(20,-372-br,1),t(74,-430-br),t(118,-404-br),t(96,-336-br),t(24,-304-br),t(-80,-318-br),t(-140,-372-br)],cl.ho,14,46);if(!sp)for(const z of[-6,56])limb(c,[t(z,-332-br),t(z+2+w*3,-236-br)],11,'#D8D3CB',47+z)}else fig(c,[t(-70,-410-br),t(20,-372-br),t(90,-410-br),t(80,-366-br),t(16,-342-br),t(-66,-366-br)],cl.hd,12,46);
 // голова
 c.save();c.translate(N[0]+q.gx,N[1]+q.gy+16);c.rotate(q.lean*.55+q.gol+Math.sin(T*1.3+ph)*.012);const hs=.92;c.scale(hs,hs);golova(c,T,q.F,{sp,pov:q.pov,tk:o.tk,ph,uho:q.uho,lx:o.lx,ly:o.ly});if(o.hat){c.save();c.translate(-1120+1120,0);o.hat(c,T);c.restore()}c.restore();
 if(q.fr)R();ruka(c,SL,q.rL,q.lL,q.kL,o.vL,cl,T,q.wL,o.vLn);if(sp)HV();c.restore()};
module.exports={rot,put,kak,uhoT,uhoL,limb,ik,kist,ruka,duga,kuk,igra,poza,mix,shag,golova,LICO,POZY,fig,lin,hod,CV:{FU:'#3F3F41',HO,HD,JE,EY:'#BEC23B',OR:'#F58A2B',PK:'#D88772',SH}};
