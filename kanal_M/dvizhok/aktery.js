// АКТЁРЫ: новые позы и лица Сёмы, труппа, звери, разговор двоих. Поверх kukla.js, единицы те же: рост 1430, 0,0 — земля между ступнями.
// kot(c,x,y,h,T,поза,o) — та же kuk, но умеет: наклон всего тела (q.tilt), короткие ноги, живот, юбку, фартук, обувь, волосы, новые рты.
// При загрузке POZY2 и LICO2 добавляются в словари kukla.js, поэтому igra/poza/shag/mix понимают новые имена.
const L=require('./lib'),D=require('./ris'),K=require('./kukla');const {clamp,lerp,rnd,io,eo,back}=L,{el}=D,{fig,lin,limb,ik,kist,golova,poza,mix,shag,igra}=K;
const INK='#141414',SHE='#3F3F41',PAP='#EFE6D3',{sin,cos,PI,max,min,abs,floor,hypot,atan2}=Math;const p1=(T,a,d)=>clamp((T-a)/d);
const g=(c,x,y,k,f,r=0)=>{c.save();c.translate(x,y);c.rotate(r);c.scale(k,abs(k));f();c.restore()};
const zub=(T,f=1)=>{const p=((T*f)%1+1)%1;return p<.5?p*2:2-p*2};// 0→1→0
// резкий толчок с возвратом раз в per секунд
const tik=(T,per,d=.25)=>{const p=(((T%per)+per)%per)/d;return p>1?0:sin(p*PI)};

// ===== ЛИЦА =====  rot2 — рот, которого нет в kukla; uho — уши (плюс вниз, минус торчком); zazh/zvezdy/par/krem — добавки
const LICO2={
 oblegch:{vl:1,vr:1,nl:0,bl:-24,br:-24,al:-.16,ar:-.16,z:1,rot:'oMal',rot2:'vydoh',uho:.12},
 nelovko:{vl:.3,vr:.3,nl:.16,bl:-26,br:-4,al:-.28,ar:-.1,z:.9,rot:'krivo',rot2:'grimasa',lx:-.95,ly:.1,rumyan:1,pot:1,uho:.3},
 nezhno:{vl:.44,vr:.44,nl:.2,bl:-24,br:-24,al:-.24,ar:-.24,z:1.45,rot:'ulyb',rot2:'shirok',ly:.25,rumyan:1,uho:.08},
 osenilo:{vl:-.05,vr:-.05,nl:.1,bl:-58,br:-58,al:-.05,ar:-.05,z:1.25,rot:'oMal',rot2:'ah',lx:.35,ly:-.6,uho:-.2},
 zhuet:{vl:.5,vr:.5,nl:.1,bl:-6,br:-6,al:0,ar:0,z:1,rot:'liniya',rot2:'zhuet'},
 kamen:{vl:.5,vr:.5,nl:0,bl:16,br:16,al:0,ar:0,z:.8,rot:'liniya',rot2:'zhuet',lx:.1,ly:0},
 krichit:{vl:1,vr:1,nl:0,bl:14,br:14,al:.3,ar:.3,z:1,rot:'smeh',rot2:'krik',zazh:1,uho:.75},
 oret:{vl:-.08,vr:-.08,nl:0,bl:-56,br:-56,al:-.2,ar:-.2,z:.45,rot:'smeh',rot2:'krik',uho:.6},
 drozhit:{vl:.12,vr:.12,nl:.2,bl:-26,br:-26,al:-.4,ar:-.4,z:.55,rot:'volna',rot2:'drozh',uho:.7,mokr:1},
 zazhmur:{vl:1,vr:1,nl:0,bl:20,br:20,al:.25,ar:.25,z:1,rot:'liniya',rot2:'szhat',zazh:1,uho:.25},
 vdoh:{vl:1,vr:1,nl:0,bl:-16,br:-16,al:-.1,ar:-.1,z:1,rot:'liniya',rot2:'dut',uho:-.05},
 interes:{vl:.5,vr:.02,nl:.18,bl:16,br:-52,al:.22,ar:-.08,z:1.1,rot:'nabok',rot2:'ugol',lx:.75,ly:.15,uho:-.12},
 uyutno:{vl:.74,vr:.74,nl:.2,bl:-14,br:-14,al:-.12,ar:-.12,z:1.2,rot:'ulyb',rot2:'shirok',rumyan:1,ly:.3},
 vinovat:{vl:.3,vr:.3,nl:.1,bl:-34,br:-34,al:-.5,ar:-.5,z:1.35,rot:'krivo',rot2:'grimasa',lx:.55,ly:-.55,uho:.95,rumyan:1},
 sonno:{vl:.84,vr:.56,nl:.05,bl:-2,br:-34,al:-.08,ar:-.1,z:1,rot:'liniya',lx:.3,ly:.55,meshki:1},
 vkusno:{vl:1,vr:1,nl:0,bl:-26,br:-26,al:-.05,ar:-.05,z:1,rot:'ulyb',rot2:'oblizh',duga:1,rumyan:1,uho:-.1},
 obzheg:{vl:-.06,vr:-.06,nl:.2,bl:-50,br:-50,al:-.35,ar:-.35,z:.6,rot:'oMal',rot2:'yazyk2',slezy:1,par:1,uho:.35},
 hrapit:{vl:1,vr:1,nl:0,bl:6,br:6,al:-.08,ar:-.08,z:1,rot:'o',rot2:'hrap'},
 mechta:{vl:.3,vr:.3,nl:.14,bl:-30,br:-30,al:-.2,ar:-.2,z:1.5,rot:'ulyb',rot2:'shirok',lx:.2,ly:-.9,rumyan:1},
 vostorg:{vl:-.02,vr:-.02,nl:.1,bl:-50,br:-50,al:-.1,ar:-.1,z:0,rot:'smeh',zvezdy:1,uho:-.18},
 podmig:{vl:1,vr:.3,nl:.1,bl:12,br:-30,al:.05,ar:0,z:1,rot:'krivo',duga:1},
 sosred:{vl:.38,vr:.38,nl:.22,bl:22,br:22,al:.2,ar:.2,z:.85,rot:'yazyk',rot2:'konchik',ly:.6,lx:.6},
 dosada:{vl:.72,vr:.72,nl:.1,bl:14,br:2,al:.1,ar:-.05,z:1,rot:'nabok',rot2:'szhat',lx:-.2,ly:-.95},
 uzhas:{vl:-.08,vr:-.08,nl:0,bl:-62,br:-62,al:-.34,ar:-.34,z:.32,rot:'smeh',rot2:'krik',pot:1,uho:.5,zeleno:1},
 svistit:{vl:.4,vr:.4,nl:.05,bl:-34,br:-34,al:0,ar:0,z:1,rot:'oMal',rot2:'svist',lx:-.7,ly:-.7},
 nadutsya:{vl:.56,vr:.56,nl:.1,bl:24,br:24,al:.34,ar:.34,z:.9,rot:'dugaVniz',rot2:'dut',lx:-.7},
 pobeda:{vl:.62,vr:.62,nl:.25,bl:6,br:6,al:.12,ar:.12,z:1,rot:'ulyb',rot2:'shirok',uho:-.12},
 ne_ponyal:{vl:.16,vr:.4,nl:0,bl:-44,br:10,al:-.05,ar:.2,z:.8,rot:'krivo',rot2:'ugol',lx:.2,ly:-.1},
 chistit:{vl:.5,vr:.5,nl:.2,bl:-4,br:-24,al:-.05,ar:-.15,z:1,rot:'zuby',rot2:'zuby',lx:.1,ly:-.35},
 zavist:{vl:.55,vr:.55,nl:.28,bl:18,br:18,al:.24,ar:.24,z:.8,rot:'krivo',rot2:'szhat',lx:.98,ly:.1,zeleno:1},
 spokoy:{vl:.3,vr:.3,nl:.04,bl:-8,br:-10,al:-.03,ar:-.03,z:1.05,rot:'liniya',rot2:'liniya'},
 spit:{vl:1,vr:1,nl:0,bl:4,br:4,al:-.1,ar:-.1,z:1,rot:'oMal',rot2:'liniya'},
 dovol:{vl:.52,vr:.52,nl:.2,bl:-18,br:-18,al:-.1,ar:-.1,z:1.15,rot:'ulyb',rot2:'shirok'},
 trevoga:{vl:.02,vr:.02,nl:.05,bl:-34,br:-34,al:-.36,ar:-.36,z:.75,rot:'volna',rot2:'szhat',pot:1,uho:.2},
 bespokoy:{vl:.12,vr:.12,nl:.04,bl:-26,br:-26,al:-.3,ar:-.3,z:.9,rot:'volna',rot2:'szhat',uho:.12},
 umnyy:{vl:.46,vr:.46,nl:.1,bl:-20,br:-34,al:.02,ar:-.06,z:1,rot:'ulyb',rot2:'ugol',lx:.1,ly:-.35},
 nevinnost:{vl:.1,vr:.1,nl:0,bl:-34,br:-34,al:-.2,ar:-.2,z:1.3,rot:'oMal',rot2:'svist',lx:-.7,ly:-.8},
 prishchur:{vl:.6,vr:.6,nl:.32,bl:20,br:16,al:.16,ar:.16,z:.75,rot:'nabok',rot2:'ugol'}};
for(const s of[K.LICO,LICO2])for(const k in s){s[k].uho=s[k].uho??0;s[k].rot2=s[k].rot2||s[k].rot}
Object.assign(K.LICO,LICO2);
// другие имена тех же лиц: в сценах писали и так
for(const[n,k]of[['dovolno','dovol'],['panika','uzhas'],['ozarilo','osenilo'],['rastrogan','nezhno'],['stradanie','plach'],['slezy','plach'],['chihnul','zazhmur'],['zevaet','son'],['kositsya','podozr']])K.LICO[n]=K.LICO[n]||K.LICO[k];

// рот целиком (старые виды повторены, чтобы ложились поверх светлой мордочки); tk — говорит 0…1, v — гласная 'o'|'e'|'a'
const RM='#5B2A2C',RY='#D88772',RZ='#EDEBE6';
const kap=(c,x,y,s,a=1)=>{c.save();c.globalAlpha*=a;c.translate(x,y);c.scale(s,s);fig(c,[[0,-34,1],[20,4],[0,24],[-20,4]],'#8FC3DA',9,78);c.restore()};
const klub=(c,x,y,r,a,s=1)=>{if(a<=0)return;c.save();c.globalAlpha*=a;fig(c,[...Array(8)].map((_,i)=>[x+cos(i*.785)*r*(1+.16*(i%2)),y+sin(i*.785)*r*.8]),'#F4EEDF',8,s);c.restore()};
const rt=(c,k,x,y,tk,T,v)=>{
 if(tk>.04){const o=clamp(tk),w=v=='o'?.62:v=='e'?1.18:1,h=v=='e'?.62:v=='o'?1.1:1,q=(a,b)=>[x+a*w,y+(b>10?10+(b-10)*h:b)];fig(c,[q(-36,2),q(2,-6),q(36,0),q(25,12+40*o),q(-4,18+48*o),q(-28,12+36*o)],RM,10,80);if(o>.35)fig(c,[q(-17,12+28*o),q(0,6+24*o),q(17,12+26*o),q(0,14+42*o)],RY,0,81);if(v=='e'&&o>.3)lin(c,[q(-24,5),q(24,3)],9,82,RZ);return}
 const S=(P,l=11)=>lin(c,P.map(([a,b,z])=>[x+a,y+b,z]),l,80),Z=(P,f,l=11,s=80)=>fig(c,P.map(([a,b,z])=>[x+a,y+b,z]),f,l,s);
 ({liniya:()=>S([[-34,6],[0,9],[32,3]],10),ulyb:()=>S([[-48,-8],[-26,14],[6,18],[38,-6]]),
 smeh:()=>{Z([[-62,-12,1],[0,2],[50,-16,1],[36,40],[-4,60],[-46,38]],RM);Z([[-32,42],[-4,24],[26,40],[-4,54]],RY,0,81)},
 krivo:()=>S([[-34,10],[4,12],[38,-14]]),zuby:()=>{Z([[-54,-2],[0,-12],[44,-8],[46,26],[-2,32],[-52,28]],RZ);for(const q of[-28,-4,20])S([[q,-8],[q,29]],6);S([[-52,12],[44,9]],6)},
 dugaVniz:()=>S([[-36,18],[-12,2],[12,0],[34,14]]),volna:()=>S([-3,-2,-1,0,1,2,3].map(i=>[i*15,6+(i%2?8:-7)]),10),
 o:()=>Z([[-26,16],[0,-10],[26,16],[20,50],[-2,62],[-22,48]],RM),oMal:()=>Z([[-15,12],[0,-2],[15,12],[0,27]],RM,9),nabok:()=>S([[2,12],[24,4],[42,8]]),
 yazyk:()=>{Z([[-14,10],[24,6],[26,42],[6,56],[-12,40]],RY,9,81);S([[-40,12],[0,4],[38,8]])},
 // новые
 vydoh:()=>{Z([[-13,10],[2,-2],[17,10],[2,24]],RM,9);for(let i=0;i<3;i++){const p=(T*.55+i/3)%1;klub(c,x+60+p*170,y+26+p*30+i*6,12+p*34,(1-p)*.95,i)}},
 grimasa:()=>{Z([[-50,4],[-8,2],[46,-20],[52,4],[-4,28],[-46,26]],RZ,10);for(const[a,b]of[[-26,1],[-2,1],[22,1]])S([[a,-2-(a>0?a*.4:0)],[a+2,26-(a>0?a*.5:0)]],5);S([[-60,-4],[-50,8]],8);S([[48,-28],[58,-14]],8)},
 shirok:()=>{S([[-54,-10],[-30,14],[4,20],[36,8],[50,-16]]);S([[-62,-14],[-48,-8]],8)},
 ah:()=>{Z([[-26,4],[4,-6],[34,0],[26,32],[2,42],[-20,30]],RM);S([[-14,6],[22,3]],8)},
 zhuet:()=>{const q=T*2.1,a=sin(q*2*PI),b=cos(q*2*PI)*7;fig(c,[[x-104+a*6,y-22],[x-58+a*10,y-34+b*.4],[x-22,y-8+b],[x-40,y+34+b],[x-86+a*8,y+30]],kr(),0,83);lin(c,[[x-104+a*6,y-14],[x-112+a*7,y+12],[x-82+a*8,y+34+b*.6]],9,84);S([[-20+a*9,8+b],[6+a*12,14+b*.4],[34+a*9,4+b]],11)},
 krik:()=>{const j=sin(T*61)*3;Z([[-70,-20],[0,-32],[62,-26],[62+j,30],[0,68],[-62+j,36]],RM,12);Z([[-52,-18],[0,-27],[48,-22],[42,-4],[0,-8],[-46,-1]],RZ,6,82);Z([[-34,48],[0,26],[34,42],[0,60]],RY,0,81)},
 drozh:()=>{const j=floor(T*15)%2?4:-4;Z([[-46,-4],[0,-10],[40,-8],[44,24],[0,30],[-44,28]],RZ,10);lin(c,[-4,-3,-2,-1,0,1,2,3,4].map(i=>[x+i*10,y+10+(i%2?j:-j)*1.5,1]),7,85)},
 szhat:()=>{S([[-28,8],[0,4],[28,6]],12);S([[-40,-2],[-32,14]],8);S([[38,-4],[32,14]],8)},
 dut:()=>{S([[-14,8],[2,5],[18,7]],12);for(const s of[-1,1])S([[s*62-6*s,-18],[s*78,6],[s*60,30]],9)},
 hrap:()=>{const q=.5+.5*sin(T*2.1);Z([[-20,8],[4,-6],[28,8],[22,26+q*14],[2,34+q*18],[-16,26+q*12]],RM,10);lin(c,[[x-14,y+24],[x-20,y+44+q*10]],9,86,'#8FC3DA')},
 oblizh:()=>{S([[-54,-10],[-28,14],[6,18],[42,-6]]);const a=.5+.5*sin(T*5);Z([[14+a*12,14],[34+a*12,2],[46+a*12,8-a*14],[40+a*8,26],[22+a*8,30]],RY,9,81)},
 yazyk2:()=>{Z([[-44,-6],[2,-14],[44,-8],[34,30],[0,42],[-34,30]],RM);const j=sin(T*30)*3;Z([[-16,16],[14,12],[20+j,48],[4+j,62],[-12+j,48]],RY,9,81)},
 konchik:()=>{S([[-34,8],[4,10],[36,2]]);Z([[8,8],[30,4],[32,22],[18,28]],RY,8,81)},ugol:()=>{S([[-22,12],[10,10],[36,-4]]);S([[40,-14],[46,4]],8)},
 svist:()=>{Z([[14,6],[28,-4],[42,6],[28,18]],RM,9);S([[2,-10],[8,16]],7)}}[k]||(()=>0))()};
let FUR=SHE;const kr=()=>FUR;
// всё, что поверх лица: рот, сжатые глаза, звёзды, мокрый мех, крем
const licoNad=(c,T,F,o)=>{const dx=(o.pov||0)*46;c.save();c.translate(-1120+dx,-560+abs(o.pov||0)*2);
 if(F.zeleno){c.save();c.globalAlpha=.42;c.fillStyle='#7FA86A';for(const[a,b,r]of[[1040,486,48],[1330,464,30]]){c.beginPath();c.ellipse(a,b,r,r*.62,0,0,7);c.fill()}c.restore()}
 if(o.mord)o.mord(c,T,F);
 const Y=[[1113,386,78,82],[1280,366,54,74]];
 if(F.zazh)Y.forEach(([x,y,rx,ry],i)=>{c.fillStyle=kr();c.beginPath();c.ellipse(x,y,rx+13,ry+13,0,0,7);c.fill();const s=i?-1:1,w=rx*.62;lin(c,[[x-s*w,y-30],[x+s*w*.8,y+6,1],[x-s*w,y+38]],15,70+i);lin(c,[[x-s*(w+26),y+2],[x-s*(w+8),y+6]],8,72+i)});
 if(F.zvezdy)Y.forEach(([x,y,rx],i)=>{const r=rx*.66*(1+.12*sin(T*9+i)),P=[...Array(10)].map((_,q)=>{const a=q*PI/5-PI/2+sin(T*3)*.15,m=q%2?r*.45:r;return[x+cos(a)*m,y+4+sin(a)*m,1]});fig(c,P,'#FFF3C4',9,75+i)});
 rt(c,F.rot2||F.rot,1212,508,o.tk||0,T,o.tv);
 if(F.par)for(let i=0;i<3;i++){const p=(T*1.3+i/3)%1;klub(c,1290+p*120,500-p*80,12+p*26,1-p,i+4)}
 if(F.mokr||o.mokr){for(let i=0;i<5;i++){const p=(T*.9+i*.21)%1;kap(c,[940,1030,1150,1300,1390][i],300+p*230+(i%2)*30,.62,1-p*p*p)}}
 if(F.krem||o.krem)for(const[a,b,r]of[[1150,520,17],[1262,512,13],[1290,470,10]])el(c,a,b,r,r*.8,'#F7F0E0',7,a,8);
 c.restore()};

// ===== СБОРКА ТЕЛА =====
const ruk=(c,S,H,z,k,v,cl,T,wr,an,m,s)=>{const[E,W]=ik(S,H,205*m,190*m,z),a=atan2(W[1]-E[1],W[0]-E[0]),fu=kr(),gol=cl.rukav=='net'||cl.golyi,kor=cl.rukav=='kor',w=96*(cl.rt||1);
 const PP=[S,[lerp(S[0],E[0],.55),lerp(S[1],E[1],.55)],E,[lerp(E[0],W[0],.5),lerp(E[1],W[1],.5)],[W[0]-cos(a)*24,W[1]-sin(a)*24]];
 c.save();c.translate(W[0],W[1]);c.rotate(a+(wr||0));if(v&&an!=2)v(c,T);if(k!='net')kist(c,k,z>0?1:-1);if(v&&an==2)v(c,T);c.restore();
 if(gol||kor){const gw=72*(cl.rt||1),Q=PP.slice();Q[4]=[W[0]-cos(a)*4,W[1]-sin(a)*4];limb(c,Q,gw,fu,s);c.save();c.translate(W[0],W[1]);c.rotate(a);c.fillStyle=fu;c.fillRect(-26,-31,40,62);c.restore();if(kor){limb(c,[S,[lerp(S[0],E[0],.4),lerp(S[1],E[1],.4)],[lerp(S[0],E[0],.72),lerp(S[1],E[1],.72)]],w,cl.ho,s+1)}return[E,W]}
 limb(c,PP,w,cl.ruk||cl.ho,s);c.save();c.translate(W[0],W[1]);c.rotate(a);const cw=cl.manj==0?0:1;if(cl.pr)lin(c,[[-190*m,0],[-40,0]],16,s+7,cl.pr);if(cw)fig(c,[[-36,-52],[2,-48],[4,48],[-36,52]],cl.man||cl.hd,14,95);if(cl.rez)for(const q of[-26,0,26])lin(c,[[-28,q],[-6,q]],6,96+q);c.restore();return[E,W]};
const obuv=(c,cl,s)=>{const B=cl.ob||(cl.bos?'bos':'ked'),q=cl.obc;
 if(B=='bos'){fig(c,[[-88,-20],[-86,-80],[-40,-112],[30,-104],[76,-84],[128,-62],[148,-24],[140,-2],[-84,0]],kr(),14,s+20);for(const z of[92,116])lin(c,[[z,-46],[z+10,-14]],8,s+z)}
 else if(B=='tapki'){fig(c,[[-80,-20],[-78,-80],[-36,-108],[20,-100],[40,-20]],kr(),14,s+20);fig(c,[[-94,-22],[-90,2],[140,2],[156,-14],[60,-18]],'#D9CDB4',12,s+24);fig(c,[[6,-24,1],[14,-92],[62,-98],[126,-70],[158,-22],[150,-10]],q||'#7E8570',14,s+21);for(const z of[44,88])lin(c,[[z,-92+(z-44)*.4],[z+8,-22]],8,s+z,'#3f463a');lin(c,[[24,-54],[136,-46]],8,s+3,'#3f463a')}
 else if(B=='shlep'){fig(c,[[-88,-28],[-86,-82],[-40,-112],[30,-104],[76,-84],[128,-66],[146,-34],[140,-16],[-84,-16]],kr(),14,s+20);fig(c,[[-100,-18],[-98,4],[152,4],[158,-16]],q||'#C9584A',11,s+22);lin(c,[[10,-104],[62,-74],[86,-24]],17,s+4,q||'#C9584A')}
 else if(B=='tufli'){fig(c,[[-88,-18],[-86,-78],[-40,-106],[26,-100],[70,-70],[136,-52],[156,-20],[148,-2],[-84,0]],q||'#2E2A2C',14,s+20);lin(c,[[-86,-20],[40,-22],[152,-16]],8,s+21,'#6b6266')}
 else if(B=='kabluk'){fig(c,[[-88,-84],[-40,-112],[20,-104],[60,-66],[132,-44],[154,-14],[146,0],[70,-2],[0,-34],[-48,-44,1],[-54,0,1],[-84,0,1],[-88,-50]],q||'#6B2F3A',13,s+20)}
 else if(B=='boty'){fig(c,[[-72,-6],[-90,-46],[-74,-100],[-80,-150,1],[46,-154,1],[54,-104],[118,-74],[148,-30],[140,0],[-60,0]],q||'#4A3B32',14,s+20);lin(c,[[-80,-24],[146,-22]],9,s+21);for(const z of[-128,-100])lin(c,[[14,z],[52,z+4]],8,s-z)}
 else{fig(c,[[-88,-20],[-86,-80],[-40,-112],[30,-104],[76,-84],[128,-62],[148,-24],[140,-2],[-84,0]],q||'#EDEBE6',14,s+20);lin(c,[[-86,-32],[30,-34],[146,-28]],10,s+21);lin(c,[[14,-94],[34,-70]],9,s+22);lin(c,[[46,-88],[64,-66]],9,s+23)}};
const nog=(c,S,F,z,cl,s,m,nc)=>{const r=F[2]||0,an=[F[0]-10*cos(r),F[1]-96],dn=r>0?sin(r)*140:sin(-r)*84;if(!nc)an[1]=min(an[1],-96-dn+(1-cos(r))*60-(r>.8?(r-.8)*170:0));const[E,W]=ik(S,an,240*m,232*m,z),w=104*(cl.nt||1);
 const P=[S,[lerp(S[0],E[0],.6),lerp(S[1],E[1],.6)],E,[lerp(E[0],W[0],.5),lerp(E[1],W[1],.5)],[W[0],W[1]+4]],kor=cl.shorty;
 c.save();c.translate(W[0]+10,W[1]+96);c.rotate(r);if(!(kor||cl.bryuk==0)){obuv(c,cl,s);c.restore()}else c.restore();
 if(kor||cl.bryuk==0){limb(c,P,78,cl.chul||kr(),s);if(kor)limb(c,[S,P[1],[lerp(S[0],E[0],.94),lerp(S[1],E[1],.94)]],w+14,cl.je,s+1);c.save();c.translate(W[0]+10,W[1]+96);c.rotate(r);obuv(c,cl,s);c.restore()}
 else{limb(c,P,w,cl.je,s);c.save();c.translate(W[0]+10,W[1]+96);c.rotate(r);obuv(c,cl,s);c.restore();if(cl.pol2)lin(c,P.map(([a,b])=>[a-8,b]),18,s+5,cl.pol2)}return[E,W]};
// точка на ноге на расстоянии l от бедра
const poNoge=(S,E,W,l)=>{const a=hypot(E[0]-S[0],E[1]-S[1]);if(l<a){const p=l/a;return[lerp(S[0],E[0],p),lerp(S[1],E[1],p)]}const p=clamp((l-a)/(hypot(W[0]-E[0],W[1]-E[1])||1));return[lerp(E[0],W[0],p),lerp(E[1],W[1],p)]};
const zatylok=(c,col)=>{fig(c,[[912,400],[920,250],[1010,170],[1140,132],[1270,150],[1376,240],[1404,370],[1376,480],[1250,556],[1080,556],[950,490]],col,14,315);for(const[a,b,d]of[[1040,200,1000],[1150,180,1140],[1270,200,1300]])lin(c,[[a,b],[d,340],[d+10,470]],9,a,'rgba(0,0,0,.28)')};
const telo0={nk:1,ts:1,rk:1,kg:1,zh:0,sw:1};
// o: всё из kuk + cl{hood:0|'futb'|'rub'|'vod', rukav:'kor'|'net', ob, obc, yubka:[цвет,длина,раструб], shorty, telo:{nk ноги, ts туловище, rk лапы, kg голова, zh живот, sw плечи}}, nad/pod/posle(c,T,A), nadT(c,t,T) на туловище
const kot=(c,x,y,h,T,p,o={})=>{const b=FUR;FUR=o.per?.fu||SHE;try{return K.kak(o.per||{},()=>kot_(c,x,y,h,T,p,o))}finally{FUR=b}};
const kot_=(c,x,y,h,T,p,o)=>{const per=o.per||{},cl={ho:'#A6A29E',hd:'#918D89',je:'#454E60',...(o.cl||{})},V={...telo0,...(cl.telo||{})},q={...(p&&p.F?p:poza(p||'stoit'))},F=q.F,sp=o.sp,k=h/1430,ph=o.ph||0,w=sin(T*1.7+ph),br=sin((T+ph)*2.5)*5*(q.dysh??1),fu=kr();if(cl.golyi){cl.ho=fu;cl.hood=0}
 const st=clamp((-q.hy-200)/369),dy=473*(1-V.nk)*st,H=[q.hx,q.hy+dy+br*.4],sn=sin(q.lean),cs=cos(q.lean),at=(a,b)=>[H[0]+a*cs-b*V.ts*sn,H[1]+a*sn+b*V.ts*cs];
 const N=at(16,-405-br*.6),SL=at(-78*V.sw,-300-br*.5),SR=at(98*V.sw,-302-br*.5),pr=V.nk!=1||V.rk!=1||V.ts!=1;
 const cel=(R,i)=>{if(!pr)return R;const a=i?98:-78,S0=[q.hx+a*cs+300*sn,q.hy+a*sn-300*cs],S=i?SR:SL;return[S[0]+(R[0]-S0[0])*V.rk,S[1]+(R[1]-S0[1])*V.rk]},NG=n=>pr&&st>.5?[H[0]*(1-V.nk)+n[0]*V.nk,n[1]*V.nk,n[2]]:n;
 const rL=cel(q.rL,0),rR=cel(q.rR,1),nL=NG(q.nL),nR=NG(q.nR);
 c.save();c.translate(x,y);c.scale(k*(o.flip?-1:1),k);const s=q.sq||0;c.scale((1+s*.5)*(cl.shir||1),1-s);
 if(o.ten!==0&&(!q.nc||q.tilt)){const z=clamp(1+max(nL[1],nR[1])/500,.3,1),bl=abs(q.tilt||0)>.8;c.fillStyle=`rgba(0,0,0,${.2*z})`;c.beginPath();c.ellipse(bl?H[0]:(nL[0]+nR[0])/2+20,4,bl?640:(210+abs(nL[0]-nR[0])*.35+V.zh*40)*z,24*z,0,0,7);c.fill()}
 if(q.tilt){c.translate(H[0],H[1]);c.rotate(q.tilt);c.translate(-H[0],-H[1])}
 const A={at,N,SL,SR,H,q,rL,rR,nL,nR,dy,T,k,WL:ik(SL,rL,205*V.rk,190*V.rk,q.lL)[1],WR:ik(SR,rR,205*V.rk,190*V.rk,q.lR)[1]};if(o.pod)o.pod(c,T,A);
 const HV=()=>{if(per.hv===0)return;const tb=at(-70*V.sw,-30),hv=q.hv??1,m=per.hvd||1,X=q.hl?[tb,at(-124,70),at(-128,200),at(-118,320),at(-60+w*10,400),at(10+w*26,430)]:[tb,[tb[0]-120*m,tb[1]-10+w*8],[tb[0]-195*m-w*10,tb[1]-160*hv*m],[tb[0]-170*m-w*22,tb[1]-330*hv*m],[tb[0]-128*m-w*36,tb[1]-430*hv*m],[tb[0]-168*m-w*46,tb[1]-505*hv*m]];limb(c,X,56*(per.hvt||1),fu,40);
  if(per.kol)for(const i of[2,3,4]){const a=X[i],b=X[i-1],d=atan2(a[1]-b[1],a[0]-b[0])+PI/2,r=25*(per.hvt||1);for(const u of[.25,.8]){const m=[lerp(b[0],a[0],u),lerp(b[1],a[1],u)];lin(c,[[m[0]-cos(d)*r,m[1]-sin(d)*r],[m[0]+cos(d)*r*.3,m[1]+sin(d)*r*.3]],15,i*3+u,per.kol)}}if(per.konec)limb(c,[X[4],X[5]],42*(per.hvt||1),per.konec,41);
  const e=X[5],ff=o.og??per.og??1;if(ff>0){c.save();c.translate(e[0],e[1]-14);c.rotate(-w*.12-(q.tilt||0));c.scale(ff,ff*(1+sin(T*9)*.05));fig(c,[[0,6],[-56,-26],[-58,-78],[-36,-112,1],[-26,-86],[-4,-120],[4,-172,1],[34,-118],[42,-88],[58,-104,1],[62,-52],[44,-6]],'#F58A2B',14,41);fig(c,[[0,-6],[-24,-34],[-4,-76],[22,-44],[18,-12]],'#FFC24A',0,42);c.restore()}};if(!sp)HV();
 A.sp=sp;if(o.ryuk&&!sp)o.ryuk(c,T,A);// рюкзак за спиной
 const R=()=>ruk(c,SR,rR,q.lR,q.kR,o.vR,cl,T,q.wR,o.vRn,V.rk,3),HL=at(-52*V.sw,6),HR=at(52*V.sw,6);
 if(!q.fr&&!sp)R();if(sp)R();const zR=nog(c,HR,nR,q.kn2,cl,30,V.nk,q.nc>.5);if(o.mezh)o.mezh(c,T,A);const zL=nog(c,HL,nL,q.kn,cl,31,V.nk,q.nc>.5);A.kolL=zL[0];A.kolR=zR[0];
 const t=(a,b,z)=>{const[P,B]=at(a*V.sw,b);return[P,B,z]},Z=V.zh,tk=(a,b,z)=>{const v=clamp((b+340)/210),u=b<-130?v*v*(3-2*v):lerp(1,.66,clamp((b+130)/150));return t(a+(a>0?Z*96*u*min(1,.15+a/140):-Z*24*u*min(1,-a/120)),b,z)};
 if(cl.yubka){const[col,len,ra=1.1]=cl.yubka,l=len*V.nk,a=poNoge(HL,zL[0],zL[1],l),b=poNoge(HR,zR[0],zR[1],l),lo=a[0]<b[0]?a:b,hi=a[0]<b[0]?b:a,vx=hi[0]-lo[0],vy=hi[1]-lo[1],d=74*ra;const P=[tk(-134,-40),tk(134,-40),[hi[0]+d,hi[1]-34],[hi[0]+d*.96,hi[1]+8,1],[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2+20+w*4],[lo[0]-d*.96,lo[1]+8,1],[lo[0]-d,lo[1]-34]];fig(c,P,col,15,48);for(const u of[.3,.55,.8]){const e=[lerp(P[5][0],P[3][0],u),lerp(P[5][1],P[3][1],u)+8],n=tk(lerp(-90,90,u),20);lin(c,[[lerp(n[0],e[0],.45),lerp(n[1],e[1],.45)],e],8,49+u*9)}if(cl.yuzor)cl.yuzor(c,P)}
 // туловище
 fig(c,[t(-70,-392-br),t(30,-398-br),t(98,-352-br),tk(132,-190),tk(140,14,1),tk(60,34),tk(-60,36),tk(-138,18,1),tk(-140,-180),t(-118,-330-br)],cl.ho,15,43);
 if(cl.pol)for(const z of[-250,-160,-70])lin(c,[tk(-132,z),tk(0,z+14),tk(130,z)],cl.polw||26,z+400,cl.pol);
 const hd=cl.hood===undefined?(cl.fut?0:1):cl.hood;
 if(!cl.golyi){lin(c,[tk(-134,-18),tk(0,2),tk(136,-20)],10,44);if(cl.rez)for(let i=-5;i<=5;i++)lin(c,[tk(i*24,-12+abs(i)*-1.5),tk(i*24,24)],7,60+i)}
 if(hd===1&&!sp)fig(c,[tk(-20,-150,1),tk(92,-152,1),tk(116,-100),tk(110,-42,1),tk(-50,-40,1),tk(-32,-96)],cl.ho,11,45);
 if(cl.golyi&&!sp)for(const[a,b]of[[-6,-250],[30,-236],[60,-252]])lin(c,[t(a,b),t(a+8,b+34)],8,a+300,'#26262A');if(cl.nadT&&!sp)cl.nadT(c,tk,T,A,sp);if(sp&&cl.zavyazki){for(const z of[-1,1])fig(c,[t(6,-40),t(z*60,-74),t(z*66,-24)],'#F4EEDF',10,z+310);lin(c,[tk(-134,-46),t(0,-40),tk(134,-46)],14,312,'#F4EEDF');lin(c,[t(0,-40),t(-22,50)],12,313);lin(c,[t(6,-40),t(36,44)],12,314)};if(o.nadT)o.nadT(c,tk,T,A,sp);
 if(hd===1){fig(c,[t(-96,-446-br),t(-30,-420-br),t(20,-372-br,1),t(74,-430-br),t(118,-404-br),t(96,-336-br),t(24,-304-br),t(-80,-318-br),t(-140,-372-br)],cl.ho,14,46);if(cl.myat)fig(c,[t(-150,-430),t(-196,-360),t(-150,-300),t(-96,-330),t(-90,-420)],cl.ho,13,47);if(!sp)for(const z of cl.myat?[-14,40]:[-6,56])limb(c,[t(z,-332-br),t(z+2+w*3+(cl.myat&&z>0?26:0),(cl.myat&&z>0?-180:-236)-br)],11,'#D8D3CB',47+z)}
 else if(hd=='vod')fig(c,[t(-78,-440-br),t(20,-420-br),t(98,-440-br),t(104,-380-br),t(16,-350-br),t(-82,-376-br)],cl.hd,13,46);
 else if(hd=='rub'&&sp)fig(c,[t(-90,-430),t(20,-412),t(112,-430),t(104,-360),t(14,-344),t(-88,-364)],cl.vor||cl.ho,12,46);
 else if(hd=='rub'){fig(c,[t(-84,-430),t(-30,-404),t(20,-364,1),t(-30,-300,1),t(-108,-370)],cl.vor||cl.ho,12,46);fig(c,[t(20,-364,1),t(66,-404),t(104,-430),t(122,-366),t(66,-300,1)],cl.vor||cl.ho,12,47)}
 else if(hd=='futb'||(cl.fut&&!cl.golyi&&hd!==0))fig(c,[t(-70,-410-br),t(20,-372-br),t(90,-410-br),t(80,-366-br),t(16,-342-br),t(-66,-366-br)],cl.hd,12,46);
 // голова
 const ug=q.lean*.55+q.gol+sin(T*1.3+ph)*.012*(q.dysh??1);c.save();c.translate(N[0]+q.gx,N[1]+q.gy+16*V.ts);c.rotate(ug);c.scale(.92*V.kg,.92*V.kg);
 if(per.szadi&&!sp)per.szadi(c,T,{dx:q.pov*46,w});golova(c,T,{...F,rot:'_'},{sp,pov:q.pov,tk:0,ph,uho:(q.uho||0)+(F.uho||0),lx:o.lx,ly:o.ly});
 if(!sp)licoNad(c,T,F,{pov:q.pov,tk:o.tk,tv:o.tv,mord:per.mord,mokr:o.mokr,krem:o.krem});const hi={dx:q.pov*46,w,F,sp,tk:o.tk||0};if(sp){if(per.zat){c.save();c.translate(-1120,-560);typeof per.zat=='string'?zatylok(c,per.zat):per.zat(c,T,hi);c.restore()}if(per.szadi)per.szadi(c,T,hi)}else if(per.volosy)per.volosy(c,T,hi);if(o.hat)o.hat(c,T,hi);c.restore();
 if(cl.nadG&&!sp)cl.nadG(c,tk,T,A);if(o.nad)o.nad(c,T,A);
 if(q.fr&&!sp)R();if(!q.zaL)ruk(c,SL,rL,q.lL,q.kL,o.vL,cl,T,q.wL,o.vLn,V.rk,5);if(sp){if(o.ryuk)o.ryuk(c,T,A);HV()}if(o.posle)o.posle(c,T,A);c.restore();return A};

// ===== ПОЗЫ =====  новые поля: tilt — поворот всего тела вокруг таза (лежит, плывёт), nc:1 — ступни могут быть ниже земли, zaL:1 — ближнюю лапу не рисовать
const ST={nL:[230,0,0],nR:[320,-14,0],hy:-330,lL:1,lR:1};// сидит
const POZY2={
 sidit_rovno:{...ST,nL:[260,0,0],rL:[210,-420],rR:[290,-430]},
 poruchen:{rR:[262,-1235],lR:1,kR:'kul',rL:[230,-700],lL:1,kL:'kul',lean:.05,gol:.12,nL:[-100,0,0],nR:[130,-12,0]},
 spit_rot:{...ST,lean:-.2,gol:-.34,gy:8,nL:[330,0,0],nR:[430,-14,-.25],rL:[-120,-300],rR:[230,-400],lico:'hrapit'},
 palets_zamer:{rR:[300,-700],kR:'kul',lR:1,rL:[196,-800],lL:1,kL:'ukaz',gol:.12,gx:8,lico:'dumaet'},
 uvelichivaet:{rR:[300,-700],kR:'kul',lR:1,rL:[210,-820],lL:1,kL:'otkr',gol:.16,gx:22,gy:8,lico:'interes'},
 vdoh:{rR:[300,-700],kR:'kul',lR:1,rL:[170,-850],lL:1,kL:'ukaz',lean:-.1,gol:-.1,gy:-12,hy:-580,lico:'vdoh',dysh:2},
 otpustil_plechi:{lean:.04,gy:30,gol:.1,hy:-552,rL:[-110,-428],rR:[136,-432],kL:'rest',kR:'rest',lico:'oblegch'},
 pryachetsya:{hy:-430,lean:.16,gx:26,gy:30,gol:-.02,rL:[210,-700],rR:[262,-690],lL:1,lR:1,kL:'otkr',kR:'otkr',wL:-.7,wR:-.7,nL:[-150,0,0],nR:[90,-12,0],lico:'strah',uho:.5},
 volnuetsya:{rL:[160,-690],rR:[214,-716],lL:1,lR:1,kL:'kul',kR:'kul',gol:.07,gy:10,lico:'nelovko',nL:[-24,0,.0],nR:[62,-12,0]},
 hlop_karmany:{rL:[-96,-560],rR:[142,-560],lL:1,lR:-1,wL:-1.1,wR:1.1,gol:.2,gy:12,lean:.06,lico:'ne_ponyal'},
 tel_plechom:{gol:.34,gx:20,gy:14,rL:[230,-560],rR:[286,-560],lL:1,lR:1,kL:'kul',kR:'otkr',lico:'dumaet'},
 v_holodilnik:{hy:-540,lean:.62,gol:-.2,rL:[330,-560],rR:[470,-760],lL:1,lR:1,kL:'kul',kR:'rest',nL:[-150,0,0],nR:[60,-12,0]},
 zabyl_zachem:{rR:[176,-560],lR:-1,rL:[-120,-450],kR:'ukaz',wR:-.5,gol:-.03,lico:'ne_ponyal'},
 shchelkaet:{rR:[300,-960],lR:1,kR:'ukaz',wR:.4,gol:-.08,lico:'dosada',rL:[-120,-600],lL:1,kL:'kul',wL:-1.5},
 osenilo:{rR:[230,-1210],lR:1,kR:'ukaz',wR:.35,rL:[-150,-620],lL:1,kL:'kul',wL:-1.2,hy:-584,gol:-.06,lico:'osenilo'},
 moet_golovu:{rL:[-190,-1290],rR:[232,-1300],lL:-1,lR:1,kL:'otkr',kR:'otkr',wL:1,wR:-1,lico:'zazhmur',gol:.03,lean:.03},
 lezhit:{hy:-150,tilt:-1.53,nc:1,hl:1,gol:.36,gx:14,nL:[-46,419,-.1],nR:[60,410,.1],rL:[96,-270],rR:[120,-300],lL:1,lR:-1,kL:'rest',kR:'rest',lico:'obych'},
 pryachet:{rL:[-190,-560],lL:-1,kL:'kul',rR:[150,-450],pov:-1,gol:-.06,lean:.1,gx:10,hy:-552,nL:[-90,0,0],nR:[96,-12,0],lico:'podozr'},
 vinovat:{rL:[-170,-540],lL:-1,kL:'kul',rR:[-60,-560],lR:1,gol:.16,gy:22,lean:.05,lico:'vinovat',nL:[-30,0,0],nR:[60,-12,.0]},
 sachok:{rL:[120,-690],rR:[250,-860],lL:1,lR:1,kL:'kul',kR:'kul',lean:-.12,nL:[-130,0,0],nR:[150,-12,-.1],hy:-540,gol:-.1,lico:'sosred'},
 mechtaet:{hx:-150,hy:-134,lean:1.13,gol:-.74,gx:30,gy:-22,rL:[330,-248],rR:[430,-88],lL:1,lR:1,kL:'otkr',wL:-.3,kR:'rest',nL:[-440,-240,1.6],nR:[-380,-300,1.4],kn:1,kn2:1,hv:.8,lico:'mechta'},
 krol:{nc:1,hx:-200,hy:20,lean:1.36,gol:-.8,gx:16,gy:-16,rL:[360,-220],rR:[400,80],lL:-1,lR:-1,kL:'rest',kR:'rest',nL:[-680,150,1.3],nR:[-680,90,1.3],hv:.5,lico:'sosred'},
 po_sobachi:{nc:1,hx:-160,hy:170,lean:.98,gol:-.58,gx:10,gy:-10,rL:[260,60],rR:[340,20],lL:1,lR:1,kL:'rest',kR:'rest',wL:.6,wR:.6,nL:[-540,430,1.1],nR:[-460,480,1.0],hv:.7,lico:'nadutsya'},
 bortik:{nc:1,hx:-60,hy:330,lean:.2,gol:.06,rL:[270,-40],rR:[330,-46],lL:-1,lR:-1,kL:'rest',kR:'rest',wL:.2,wR:.2,nL:[-160,800,.6],nR:[-40,820,.5],lico:'ustal',gy:16},
 probuet_vodu:{nc:0,hy:-560,hx:-30,lean:-.16,gol:.24,gx:20,nL:[-60,0,0],nR:[230,-40,.7],rL:[-300,-760],rR:[300,-880],lL:-1,lR:1,kL:'otkr',kR:'otkr',lico:'podozr'},
 v_shtanine:{hy:-520,hx:20,lean:.5,gol:-.02,gx:12,nL:[10,0,0],nR:[250,-250,.15],rL:[250,-560],rR:[330,-560],lL:1,lR:1,kL:'kul',kR:'kul',lico:'zlo',kn2:-1},
 drozhit:{hy:-550,rL:[130,-770],rR:[40,-740],lL:1,lR:1,kL:'kul',kR:'kul',gy:4,gol:.05,nL:[-6,0,0],nR:[56,-12,0],kn:-1,kn2:-1,lico:'drozhit'},
 na_tsypochkah:{hy:-636,nL:[-50,0,.52],nR:[60,-12,.52],rL:[-150,-1330],rR:[214,-1345],lL:-1,lR:1,kL:'otkr',kR:'otkr',gol:-.2,lean:.05,lico:'sosred',lx:.5},
 shataetsya:{hy:-530,lean:.2,rL:[-380,-960],rR:[380,-1010],lL:-1,lR:1,kL:'otkr',kR:'otkr',nL:[-60,0,0],nR:[90,-40,-.25],gol:-.12,lico:'uzhas'},
 est:{rR:[262,-860],lR:1,kR:'kul',fr:1,wR:-.5,rL:[110,-660],lL:1,kL:'kul',lico:'zhuet',gol:.02},
 obzheg:{rR:[400,-740],lR:1,kR:'kul',rL:[262,-880],lL:1,kL:'otkr',wL:-1,lean:-.12,gol:-.12,lico:'obzheg'},
 gord_shapka:{rL:[-120,-600],rR:[130,-600],lL:1,lR:-1,kL:'kul',kR:'kul',wL:-1.6,wR:1.6,lico:'pobeda',lean:-.08,gol:-.1,hy:-578,pov:.5},
 s_fonarikom:{hy:-110,nL:[190,-20,.2],nR:[250,-14,0],kn:-1,rL:[214,-250],rR:[350,-450],lL:1,lR:1,kL:'rest',kR:'kul',wR:1.75,gol:.2,gx:10,lean:.12,lico:'interes'},
 kniga_na_spine:{hy:-150,tilt:-1.53,nc:1,hl:1,gol:.4,gx:14,nL:[-46,419,-.1],nR:[60,410,.1],rL:[286,-610],rR:[330,-560],lL:1,lR:1,kL:'kul',kR:'kul',lico:'sonno'},
 chitaet_stoya:{rL:[214,-760],lL:1,kL:'kul',rR:[268,-1230],lR:1,kR:'kul',gol:.2,gx:16,gy:10,lico:'sosred',nL:[-90,0,0],nR:[110,-12,0]},
 lozhka_mimo:{...ST,rR:[160,-770],lR:1,kR:'kul',fr:1,wR:-.3,rL:[260,-520],lean:.1,gol:.22,gx:14,gy:8,lico:'interes'},
 palcem_po_stroke:{...ST,rL:[300,-500],kL:'ukaz',wL:.25,rR:[400,-470],kR:'rest',lean:.2,gol:.2,gx:14,lico:'sosred'},
 prizhal_knigu:{rL:[20,-640],rR:[190,-740],lL:1,lR:1,kL:'net',kR:'net',wL:-.5,wR:.1,gol:-.14,gy:-4,lean:-.07,hy:-576,lico:'mechta'},
 podglyad:{rL:[200,-890],rR:[250,-900],lL:1,lR:1,kL:'kul',kR:'kul',gol:.07,gx:4,lico:'podmig'},
 pryachet_oblozhku:{rL:[104,-716],rR:[180,-700],lL:1,lR:1,kL:'otkr',kR:'net',wL:-.25,wR:.2,pov:-.9,gol:-.04,lean:-.06,lico:'nelovko'},
 gladit:{hy:-300,hx:-60,nL:[-250,-52,1.1],nR:[80,0,0],rL:[380,-430],lL:1,kL:'rest',wL:.2,rR:[210,-330],lR:1,kR:'rest',lean:.42,gol:-.1,gx:14,lico:'nezhno'},
 krichit_dush:{hy:-520,rL:[130,-800],rR:[-10,-790],lL:1,lR:1,kL:'kul',kR:'kul',gol:-.24,gy:12,nL:[-10,0,.0],nR:[96,-90,.4],lico:'krichit'},
 prised:{hy:-330,hx:-70,lean:.42,nL:[-60,0,0],nR:[80,-12,0],rL:[400,-690],rR:[440,-700],lL:1,lR:1,kL:'rest',kR:'rest',gol:-.16,lico:'zlo'},
 naklon:{hy:-545,hx:-70,lean:2.05,gol:-.5,rL:[230,-190],rR:[290,-180],lL:1,lR:1,kL:'rest',kR:'rest',nL:[-50,0,0],nR:[60,-12,0],lico:'zazhmur',hv:.8},
 planka:{hx:-60,hy:-250,lean:1.36,gol:-.74,gx:10,rL:[330,-46],rR:[420,-50],lL:1,lR:1,kL:'rest',kR:'rest',nL:[-520,0,.95],nR:[-490,-12,.95],lico:'zlo',hv:.7},
 est_kashu:{...ST,rR:[250,-660],lR:1,kR:'kul',fr:1,wR:-.35,rL:[220,-520],kL:'kul',lean:.03,gol:.04,lico:'kamen'},
 na_klave:{...ST,hx:-20,lean:1.02,gol:.3,gx:8,gy:-6,rL:[250,-430],rR:[600,-470],kL:'rest',kR:'rest',lico:'hrapit',hv:.9},
 schitaet:{rL:[190,-660],lL:1,kL:'kul',rR:[300,-740],lR:1,kR:'kul',gol:.2,gx:12,gy:8,lico:'sosred'},
 tort:{hy:-120,nL:[170,-16,.1],nR:[270,-10,0],rL:[200,-300],rR:[184,-580],lL:1,lR:1,kL:'kul',kR:'kul',fr:1,wR:-.4,gol:.05,gy:20,lico:'vkusno'},
 zahlopnul_spinoy:{lean:-.3,hx:40,hy:-530,rL:[-300,-640],rR:[-190,-700],lL:-1,lR:-1,kL:'rest',kR:'rest',wL:.5,wR:.5,nL:[190,0,0],nR:[310,-12,-.12],gol:.12,lico:'svistit'},
 zuby:{rR:[300,-930],lR:1,kR:'kul',wR:-.1,rL:[-120,-600],lL:1,kL:'kul',wL:-1.5,lico:'chistit',gol:-.02},
 zuby_tyanetsya:{rR:[320,-930],lR:1,kR:'kul',wR:-.1,rL:[-190,-1300],lL:-1,kL:'otkr',lean:.16,gol:.06,hx:-30,hy:-586,nL:[-90,0,.2],nR:[96,-12,0],lico:'uyutno'},
 v_karmanah:{rL:[-24,-560],rR:[150,-566],lL:1,lR:-1,kL:'net',kR:'net',gol:-.03,lean:-.03,lico:'uyutno'},
 obnimaet:{rL:[330,-790],rR:[350,-880],lL:1,lR:1,kL:'rest',kR:'rest',wL:.5,wR:.3,lean:.12,gol:.14,gx:16,lico:'uyutno',nL:[-60,0,0],nR:[80,-12,0]},
 syplet:{rR:[360,-700],lR:1,kR:'rest',wR:.5,rL:[130,-600],lL:1,kL:'kul',lean:.12,gol:.16,gx:10,lico:'nezhno'},
 zastegivaet:{lean:.26,rL:[130,-640],lL:1,kL:'kul',rR:[60,-560],lR:-1,kR:'kul',lico:'strah',gol:-.12},
 sidit_na_polu:{hy:-104,nL:[330,0,-.9],nR:[400,-14,-.8],rL:[-210,-90],rR:[260,-330],lL:1,lR:1,lean:-.14,lico:'uyutno',kL:'rest',kR:'rest'},
 podperev:{...ST,lean:.3,rL:[214,-610],lL:1,kL:'otkr',wL:-.8,rR:[380,-470],kR:'rest',gol:-.24,gx:20,gy:16,lico:'mechta'},
 hrust:{rL:[-60,-700],rR:[120,-1240],lL:1,lR:1,hy:-560,lico:'ne_ponyal',kR:'otkr',wR:-.8,gol:.08},
 krutit_pedali:{nc:1,hx:-40,hy:-700,lean:.42,gol:-.2,rL:[290,-812],rR:[326,-820],lL:1,lR:1,kL:'kul',kR:'kul',nL:[30,-176,0],nR:[30,-348,0],lico:'ulyb'},
 kachaet_nasos:{hy:-470,hx:-60,lean:.62,gol:-.26,rL:[290,-520],rR:[330,-520],lL:1,lR:1,kL:'kul',kR:'kul',nL:[-140,0,0],nR:[150,-12,0],lico:'sosred'},
 pechataet:{...ST,lean:.12,rL:[330,-520],rR:[400,-524],kL:'rest',kR:'rest',gol:.08,gx:10,lico:'sosred'},
 listaet:{...ST,rL:[230,-600],rR:[330,-600],kL:'kul',kR:'rest',gol:.18,gx:10,lico:'obych'},
 slushaet:{rL:[-20,-680],rR:[60,-640],lL:1,lR:1,kL:'rest',kR:'rest',gol:.08,gx:8,lico:'obych'},
 obyasnyaet:{rR:[330,-800],lR:1,kR:'otkr',wR:-.3,rL:[150,-700],lL:1,kL:'otkr',lean:.06,lico:'obych'},
 v_nos:{rR:[190,-960],lR:1,kR:'ukaz',fr:1,gol:-.06,lico:'podozr'}};
delete POZY2.v_nos;delete POZY2.hrust;
Object.assign(K.POZY,Object.fromEntries(Object.entries(POZY2).filter(([k])=>!K.POZY[k]||k=='drozhit')));

// ===== ШАПКИ, ВОЛОСЫ, ОЧКИ (в координатах головы kukla) =====
const gl=f=>(c,T,i)=>{const n=i||{dx:0,w:0,F:{},tk:0};c.save();c.translate(-1120,-560);f(c,T,n);c.restore()};
// резиновая шапочка до бровей
const plav=(c,col,s=88)=>fig(c,[[908,348,1],[930,240],[1000,136],[1130,92],[1262,120],[1364,210],[1408,322,1],[1330,286],[1200,262],[1050,280]],col,16,s);
const SHAP={
 akula:gl((c,T,i)=>{const w=sin(T*3)*5;fig(c,[[1068,118,1],[1070,40],[1010+w,-52,1],[1130,-10],[1220,108,1]],'#6E93A8',15,87);plav(c,'#6E93A8');fig(c,[[912,344,1],[1050,280],[1200,262],[1330,286],[1406,320,1],[1398,282],[1330,242],[1200,218],[1048,236],[922,292]],'#EDEBE6',9,89);
  lin(c,[...Array(17)].map((_,q)=>{const u=q/16,x=lerp(916,1402,u),y=lerp(342,320,u)-sin(u*PI)*76;return[x,y-(q%2?30:0),1]}),8,90);for(const x of[1010,1300]){el(c,x,x<1100?186:172,20,22,'#F4EEDF',8,x,8);c.fillStyle=INK;c.beginPath();c.arc(x+6,x<1100?190:176,9,0,7);c.fill()}for(const q of[0,18,36])lin(c,[[1090+q,150],[1082+q,186]],7,91+q)}),
 cvety:gl((c,T)=>{lin(c,[[934,330],[960,470],[1090,574]],16,86,'#C76A86');lin(c,[[1390,320],[1370,470],[1250,570]],16,87,'#C76A86');plav(c,'#D98BA0');for(const[x,y,r,q]of[[1000,230,40,'#F4EEDF'],[1110,150,44,'#E8C04A'],[1230,190,42,'#F4EEDF'],[1330,250,34,'#E8C04A'],[1130,250,28,'#B9D6D2'],[1050,130,24,'#B9D6D2'],[1290,134,26,'#C9584A']]){for(let i=0;i<5;i++){const a=i*1.257+x;el(c,x+cos(a)*r*.62,y+sin(a)*r*.62,r*.46,r*.46,q,6,x+i,7)}el(c,x,y,r*.3,r*.3,'#8A5F36',5,x+9,7)}}),
 kepka:gl((c,T)=>{fig(c,[[930,318],[950,190],[1050,112],[1200,102],[1330,170],[1378,296],[1200,270]],'#B4453A',15,88);fig(c,[[1180,286],[1370,262],[1540,300],[1560,338],[1400,336],[1190,326]],'#933429',14,89);el(c,1160,104,20,13,'#933429',9,90,8);lin(c,[[1130,120],[1100,200],[1090,284]],8,91);ln_(c,'ТРЕНЕР',1230,222,54,'#F4EEDF')}),
 kolpak:gl((c,T,i)=>{fig(c,[[958,300,1],[944,150],[880,70],[930,-30],[1060,-50],[1130,-110],[1250,-60],[1370,-60],[1410,50],[1352,140],[1352,286,1],[1160,250]],'#F4EEDF',15,88);fig(c,[[952,304,1],[956,222,1],[1160,176],[1352,210,1],[1354,292,1],[1160,254]],'#E4DBC6',12,89);for(const[a,b]of[[1050,0],[1180,-30],[1290,10]])lin(c,[[a,b],[a+(a-1160)*-.06,b+130]],8,a)}),
 pilotka:gl((c,T)=>{fig(c,[[920,268],[1000,80],[1180,24],[1380,90],[1420,228],[1190,196]],'#2F4A6B',15,88);fig(c,[[914,284],[1010,170],[1190,136],[1420,236,1],[1424,262],[1190,216]],'#263C57',13,89);el(c,1260,120,30,30,'#E8C04A',9,90,8);lin(c,[[1246,120],[1274,120]],8,91)}),
 beret:gl((c,T)=>{fig(c,[[880,250],[900,130],[1040,60],[1220,64],[1350,130],[1372,226],[1180,204]],'#A8483F',15,88);lin(c,[[1130,62],[1140,26]],14,89);lin(c,[[960,160],[1040,110]],8,90,'#C96B5E')}),
 shapka_vyaz:gl((c,T)=>{fig(c,[[932,300],[940,170],[1050,70],[1210,62],[1340,140],[1376,282],[1160,240]],'#C99A3F',15,88);fig(c,[[916,324],[924,236],[1160,184],[1382,220],[1392,306],[1160,262]],'#B4822C',13,89);for(let q=0;q<7;q++)lin(c,[[960+q*62,220-sin(q/6*PI)*30],[958+q*63,296-sin(q/6*PI)*32]],7,q+90);klub(c,1130,40,46,1,3)}),
 pena:gl((c,T)=>{for(let i=0;i<11;i++){const a=i/10,x=lerp(890,1400,a),y=250-sin(a*PI)*170+sin(T*5+i)*7;el(c,x,y,56+rnd(i)*26,48+rnd(i+4)*20,'#F4F7F6',9,i+60,9)}for(let i=0;i<4;i++){const p=(T*.5+i/4)%1;el(c,960+i*130,300+p*160,20*(1-p)+5,18*(1-p)+5,'#F4F7F6',7,i,7)}}),
 polotentse:gl((c,T)=>{fig(c,[[900,330],[900,190],[990,80],[1130,34],[1290,70],[1390,190],[1400,320],[1290,250],[1130,222],[1000,262]],'#D7E3E0',15,88);fig(c,[[1040,90],[1010,-40],[1130,-90],[1250,-30],[1250,84],[1150,40]],'#D7E3E0',14,89);lin(c,[[1090,-40],[1140,60],[1220,-20]],9,90);for(const q of[0,1])lin(c,[[930+q*430,290-q*20],[960+q*390,200]],9,91,'#7FA9A6')}),
 naushniki:gl((c,T,i)=>{lin(c,[[956,410],[940,180],[1140,70],[1330,170],[1384,390]],34,88);lin(c,[[956,410],[940,180],[1140,70],[1330,170],[1384,390]],16,88,'#C9584A');fig(c,[[912,330],[976,330],[990,470],[920,470]],'#C9584A',13,89)}),
 bigudi:gl((c,T)=>{for(const[x,y,r]of[[960,190,.5],[1070,110,.2],[1190,90,0],[1300,150,-.4]])g(c,x,y,1,()=>{fig(c,[[-50,-34],[50,-34],[56,34],[-50,34]],'#E3A6B4',11,x);for(const q of[-24,0,24])lin(c,[[q,-32],[q+4,32]],6,x+q)},r)})};
const shr=(c,z,k)=>{c.font=`${z}px ${L.fam(k)}`};
function ln_(c,s,x,y,z,col,k='Rus'){c.save();shr(c,z,k);c.textAlign='center';c.textBaseline='middle';c.fillStyle=col;c.fillText(s,x,y);c.restore()}
const ochki=(c,dx,v,col=INK)=>{const O=v=='kv'?(x,y,a,b)=>fig(c,[[x-a,y-b,1],[x+a,y-b+4,1],[x+a-6,y+b,1],[x-a+8,y+b,1]],'rgba(255,255,255,.10)',0,x):null;c.save();
 if(v=='kv'){for(const[x,y,a,b]of[[1113+dx,388,98,82],[1284+dx,370,72,80]]){O(x,y,a,b);lin(c,[[x-a,y-b,1],[x+a,y-b+4,1],[x+a-6,y+b,1],[x-a+8,y+b,1],[x-a,y-b,1]],16,x,col)}}
 else if(v=='solnce'){fig(c,[[1004+dx,330,1],[1200+dx,326,1],[1192+dx,420],[1110+dx,462],[1024+dx,430]],'#20262E',12,71);fig(c,[[1226+dx,322,1],[1356+dx,318,1],[1350+dx,404],[1290+dx,436],[1234+dx,406]],'#20262E',12,72);lin(c,[[1034+dx,354],[1070+dx,404]],12,73,'#6E93A8');lin(c,[[1250+dx,346],[1272+dx,390]],10,74,'#6E93A8')}
 else for(const[x,y,a,b]of[[1113+dx,390,96,98],[1284+dx,370,70,92]]){c.beginPath();c.ellipse(x,y,a,b,0,0,7);c.fillStyle='rgba(255,255,255,.08)';c.fill();c.lineWidth=15;c.strokeStyle=col;c.stroke()}
 lin(c,[[1206+dx,376],[1216+dx,368]],14,75,col);lin(c,[[1016+dx,374],[936,352]],13,76,col);c.restore()};
const usy=(c,dx,col,w=1)=>{fig(c,[[1240+dx,478],[1290+dx,470],[1330+dx,492],[1376+dx*w,520*1,1],[1326+dx,536],[1262+dx,524],[1238+dx,510,1],[1200+dx,532],[1130+dx,548],[1066+dx,540,1],[1112+dx,506],[1176+dx,478]],col,12,92)};
const resn=(c,dx,F)=>{if(F.vl>.9&&!F.duga)return;for(const[x,y,s]of[[1036,326,-1],[1052,306,-1],[1334,314,1],[1322,294,1]])lin(c,[[x+dx,y],[x+dx+s*30,y-20]],11,x)};
// светлая мордочка: пятно под глазами, нос и подбородок
const pyatno=(col,b=0)=>(c,T,F)=>{fig(c,[[1086,500],[1140,474],[1216,462],[1260,456],[1320,462],[1334,506],[1290,546],[1210,568-b],[1120,556-b]],col,0,93);fig(c,[[1216,456],[1240,450],[1262,456],[1242,478]],'#8A5A55',8,76);lin(c,[[1242,480],[1243,494]],8,77)};
const polosy=(col)=>(c,T)=>{for(const P of[[[1100,196],[1112,248]],[[1160,184],[1164,252]],[[1222,192],[1214,244]]])lin(c,P,18,P[0][0],col);for(const P of[[[930,420],[1000,412]],[[938,456],[1004,452]]])lin(c,P,16,P[0][1],col)};
// ===== ОДЕЖДА =====
const galstuk=(col)=>(c,t)=>{fig(c,[t(0,-350,1),t(48,-350,1),t(40,-308,1),t(12,-308,1)],col,11,101);fig(c,[t(12,-308,1),t(40,-308,1),t(64,-110,1),t(30,-56,1),t(-6,-110,1)],col,12,102)};
const pugov=(c,t,x=26,A=[-250,-180,-110,-44],col='#4a4a4a')=>{for(const y of A){const[a,b]=t(x,y);c.fillStyle=col;c.beginPath();c.arc(a,b,9,0,7);c.fill()}};
const beydzh=(c,t,s,x=60,y=-250)=>{const[a,b]=t(x,y);g(c,a,b,1,()=>{fig(c,[[-46,-24,1],[46,-24,1],[46,24,1],[-46,24,1]],PAP,9,103);ln_(c,s,0,2,26,INK,'Int')})};
const fartuk=(col,k2)=>(c,t,T)=>{lin(c,[t(-50,-380),t(-44,-270)],14,104);lin(c,[t(84,-380),t(76,-270)],14,105);fig(c,[t(-56,-280,1),t(86,-280,1),t(100,-160),t(124,-100),t(122,60),t(100,140),t(-84,144),t(-104,60),t(-110,-100),t(-74,-150)],col,13,106);fig(c,[t(-40,-60,1),t(76,-60,1),t(70,30),t(-34,30)],k2||col,10,107)};
const svistok=(c,t,T)=>{lin(c,[t(-50,-390),t(26,-250),t(80,-390)],10,108,'#C9584A');const[a,b]=t(26,-238);g(c,a,b,1,()=>{el(c,0,6,24,22,'#C6CACC',9,109,9);fig(c,[[0,-16,1],[46,-16,1],[46,4,1],[16,6]],'#C6CACC',9,110)})};
const lampas=(c,t)=>{lin(c,[t(26,-360),t(30,10)],10,111);for(const s of[-96,112])lin(c,[t(s,-300),t(s+(s>0?14:-14),-20)],18,112+s,'#F4EEDF')};

// ===== ТРУППА =====  каждый: {per,cl,hat,rost — рост к Сёме, golos — кто}
const PER={
 syoma:{rost:1},
 levyy:{rost:1,cl:{ho:'#A6A29E',hd:'#918D89',je:'#5A5F68',ob:'tapki',obc:'#7E8570',myat:1,nadT:(c,t)=>{lin(c,[t(-90,-230),t(-40,-210)],8,113);lin(c,[t(-100,-190),t(-60,-182)],8,114);fig(c,[t(70,-236),t(98,-250),t(110,-222),t(86,-206)],'#C08F45',0,115)}}},
 pravyy:{rost:1,cl:{ho:'#A6A29E',hd:'#918D89',je:'#454E60'},ryuk:1},
 ryzhiy:{rost:.86,per:{fu:'#D9823A',or:0,ey:'#D6D25A',ushi:'oba',og:0,kol:'#B4602A',hvt:1.15,vih:1,mord:polosy('#B4602A')},cl:{ho:'#6F8558',hd:'#5F7449',je:'#574A4C',hood:'futb',rez:1,nt:1.25,telo:{nk:.78,zh:1,sw:1.12,kg:1.1,ts:.95}}},
 mama:{rost:.9,per:{zat:'#8E7763',fu:'#B9A28C',or:0,ey:'#8FB08A',pk:'#C98A80',ushi:'malye',vih:0,og:0,konec:'#8E7763',mord:pyatno('#E3D6C2'),szadi:gl((c,T,i)=>{fig(c,[[1010,120],[1000,20],[1090,-50],[1200,-30],[1240,60],[1190,140]],'#8E7763',15,96);lin(c,[[1040,20],[1120,70],[1200,20]],9,97)}),volosy:gl((c,T,i)=>{fig(c,[[930,320],[930,200],[1030,130],[1190,120],[1330,190],[1376,320],[1300,240],[1190,222],[1060,262]],'#8E7763',14,98);ochki(c,i.dx,'kr','#7A3E48')})},cl:{zavyazki:1,ho:'#C98A6E',hd:'#B4775C',je:'#5E5A66',hood:'rub',vor:'#E3D6C2',yubka:['#6C6F92',330,1.15],bryuk:0,ob:'tapki',obc:'#C98A9A',nadT:fartuk('#E8D9A8','#D9C48A'),telo:{nk:.86,zh:.5,sw:.95}}},
 sestra:{rost:.84,per:{zat:'#2E2A33',fu:'#5C5860',or:0,ey:'#D9A646',ushi:'oba',vih:0,og:0,mord:pyatno('#D8D0C8'),szadi:gl((c,T,i)=>{const w=i.w*24;fig(c,[[960,200],[830,120],[730,190],[690+w,360],[730+w*1.5,520],[790+w,440],[850,330],[960,300]],'#2E2A33',15,96);fig(c,[[936,170],[900,240],[960,290],[996,230]],'#E8C04A',12,97)}),volosy:gl((c,T,i)=>{fig(c,[[920,320],[950,190],[1070,130],[1230,130],[1350,210],[1392,330,1],[1330,280],[1280,300,1],[1230,236],[1150,300,1],[1080,250],[1000,330,1],[980,280]],'#2E2A33',14,98);resn(c,i.dx,i.F)})},cl:{ho:'#E0B53F',hd:'#C99A2C',je:'#4E6E7E',hood:1,telo:{nk:.96,sw:.86,rk:.95},nt:.86,rt:.88,ob:'ked',obc:'#C9584A'}},
 nachalnik:{rost:.98,per:{fu:'#8E8C92',or:0,ey:'#E3D27A',ushi:'vis2',vih:0,og:0,usy:0,hvd:.8,volosy:gl((c,T,i)=>{for(const[x,s]of[[1110,58],[1280,46]])lin(c,[[x+i.dx-s,x<1200?282:272],[x+i.dx,x<1200?262:256],[x+i.dx+s,x<1200?286:270]],30,x,'#33323A');usy(c,i.dx,'#33323A');lin(c,[[1130,176],[1180,130],[1230,170]],13,99,'#5F5D66')})},cl:{ho:'#E9E2E4',hd:'#D8CDD0',je:'#3E424E',hood:'rub',ob:'tufli',nadT:(c,t,T)=>{galstuk('#A8393C')(c,t);lin(c,[t(-140,4),t(0,26),t(142,4)],22,116,'#2E2A2C')},nt:1.2,telo:{nk:.84,zh:1.5,sw:1.15,kg:1.04}}},
 kollega:{rost:1.1,per:{fu:'#D9D2C4',or:0,ey:'#7FA9C4',ushi:0,vih:1,og:0,volosy:gl((c,T,i)=>{ochki(c,i.dx,'kv')})},cl:{ho:'#4F7A78',hd:'#416866',je:'#8A7A5E',hood:'vod',ob:'boty',nt:.86,rt:.86,telo:{sw:.82,ts:1.04,nk:1.05},nadT:(c,t)=>{lin(c,[t(-60,-370),t(30,-190)],10,117,'#C9584A');lin(c,[t(90,-370),t(34,-190)],10,118,'#C9584A');const[a,b]=t(32,-150);g(c,a,b,1,()=>{fig(c,[[-34,-44,1],[34,-44,1],[34,44,1],[-34,44,1]],PAP,9,119);el(c,0,-14,14,14,'#D9D2C4',6,120,7);lin(c,[[-18,22],[18,22]],7,121)})}}},
 kassirsha:{rost:.94,per:{zat:(c)=>{zatylok(c,'#A8483F');for(let i=0;i<34;i++){const a=i*2.4,r=34+Math.sqrt(i/34)*236,x=1156+cos(a)*r,y=300+sin(a)*r*1.04-20;el(c,x,y,56,52,'#A8483F',12,i+316,10);lin(c,[[x-22,y+6],[x,y-20],[x+22,y]],8,i,'#7E322B')}},fu:'#E3C9A0',or:0,ey:'#8FB06A',ushi:'malye',vih:0,og:0,volosy:gl((c,T,i)=>{for(const[x,y,r]of[[906,440,44],[884,360,56],[900,266,60],[930,170,64],[1000,80,66],[1100,30,70],[1210,24,70],[1310,76,64],[1376,160,60],[1410,250,50],[1416,340,42],[1410,410,34],[1030,170,66],[1140,120,74],[1256,136,68],[1000,250,50],[1090,226,48],[1190,214,48],[1286,226,40]]){el(c,x,y,r,r*.94,'#A8483F',12,x+y,10);lin(c,[[x-r*.4,y+r*.1],[x,y-r*.4],[x+r*.38,y],[x+r*.05,y+r*.3]],8,x-y,'#7E322B')}resn(c,i.dx,i.F);for(const x of[930,1392])el(c,x,x<1000?528:486,20,28,'#E8C04A',10,x,8);fig(c,[[1168+i.dx,522],[1212+i.dx,512],[1258+i.dx,518],[1212+i.dx,530]],i.tk>.04?'rgba(0,0,0,0)':'#C23B4A',0,99)})},cl:{ho:'#E9E2D4',hd:'#D6CCB8',je:'#4A4652',hood:'rub',rukav:'kor',ob:'tufli',telo:{nk:.88,zh:.7,sw:1.02},nadT:(c,t)=>{fig(c,[t(-126,-330),t(-60,-380),t(10,-250,1),t(24,20,1),t(-138,16,1),t(-140,-170)],'#4F8A5B',13,122);fig(c,[t(44,-250,1),t(80,-380),t(122,-330),t(138,-170),t(142,14,1),t(44,22,1)],'#4F8A5B',13,123);beydzh(c,t,'ТАНЯ',-70,-190)}}},
 vrach:{rost:1.04,per:{fu:'#EFE9DE',or:0,ey:'#6FA8B0',pk:'#D8A0A0',ushi:'oba',vih:0,og:0,volosy:gl((c,T,i)=>{lin(c,[[930,300],[1140,206],[1376,280]],20,98,'#5B6B75');el(c,1190,196,62,60,'#C9D6DA',14,99,12);el(c,1190,196,16,16,'#5B6B75',8,100,7)})},cl:{ho:'#F4F1EA',hd:'#DEDAD0',je:'#6FA8A0',hood:'rub',ob:'tufli',obc:'#F4F1EA',telo:{sw:.94},yubka:['#F4F1EA',250,.95],nadT:(c,t,T)=>{lin(c,[t(24,-300),t(30,30)],10,124);pugov(c,t,46,[-180,-90]);fig(c,[t(-110,-110,1),t(-30,-112,1),t(-34,-20),t(-104,-20)],'#F4F1EA',10,125)},nadG:(c,t)=>{lin(c,[t(-70,-400),t(-60,-270),t(20,-210),t(84,-270),t(92,-400)],15,126,'#3E4A58');lin(c,[t(20,-210),t(20,-140)],15,127,'#3E4A58');const[a,b]=t(20,-126);el(c,a,b,26,26,'#C6CACC',10,128,9)}}},
 trener:{rost:1.0,per:{fu:'#7A5A44',or:0,ey:'#D9B84A',ushi:'oba',vih:0,og:0,usy:0,volosy:gl((c,T,i)=>usy(c,i.dx,'#33261F',1))},hat:SHAP.kepka,cl:{ho:'#3F6FA0',hd:'#34608C',je:'#3F6FA0',pol2:'#F4EEDF',pr:'#F4EEDF',hood:'vod',ob:'ked',nadT:(c,t,T)=>{lampas(c,t);svistok(c,t,T)},telo:{sw:1.22,zh:.55,nk:.92},rt:1.12}},
 spasatel:{rost:1.12,per:{fu:'#C9A46C',or:0,ey:'#7FB0A0',ushi:'oba',vih:1,og:0,volosy:gl((c,T,i)=>{ochki(c,i.dx,'solnce')})},cl:{ho:'#D24A3A',hd:'#B83C2E',je:'#D24A3A',hood:'futb',rukav:'net',shorty:1,ob:'shlep',telo:{sw:1.34,ts:1.02},rt:1.5,nadT:(c,t,T)=>{svistok(c,t,T);const[a,b]=t(24,-120);g(c,a,b,1,()=>{fig(c,[[-16,-52,1],[16,-52,1],[16,-16,1],[52,-16,1],[52,16,1],[16,16,1],[16,52,1],[-16,52,1],[-16,16,1],[-52,16,1],[-52,-16,1],[-16,-16,1]],'#F4EEDF',9,129)})}}},
 babushka:{rost:.76,per:{fu:'#CFC8C2',or:0,ey:'#8FA8C4',ushi:'malye',vih:0,og:0,konec:'#A9A099',mord:(c,T,F)=>{for(const P of[[[1020,486],[1050,500]],[[1014,506],[1046,518]],[[1330,466],[1352,474]]])lin(c,P,8,P[0][0],'#8d8680')}},hat:(c,T,i)=>{gl((c,T,i)=>{const d=i.dx;for(const[x,y,a,b]of[[1113+d,390,98,96],[1284+d,370,72,90]]){c.beginPath();c.ellipse(x,y,a,b,0,0,7);c.fillStyle='rgba(120,190,215,.25)';c.fill();c.lineWidth=20;c.strokeStyle='#3F8FA8';c.stroke()}lin(c,[[1206+d,376],[1216+d,368]],16,75,'#3F8FA8')})(c,T,i);SHAP.cvety(c,T,i)},cl:{ho:'#7A4E86',hd:'#7A4E86',je:'#7A4E86',hood:0,rukav:'net',bryuk:0,ob:'bos',telo:{nk:.72,zh:1.35,sw:1.05,kg:1.12,rk:.92},nt:1,nadT:(c,t,T)=>{fig(c,[t(-66,-400),t(20,-300),t(92,-400),t(60,-410),t(20,-400),t(-40,-412)],kr(),0,130);lin(c,[t(-76,-392),t(20,-292),t(100,-386)],12,131);for(const[x,y]of[[-90,-200],[-10,-160],[80,-210],[30,-70],[-70,-80],[110,-100]]){const[a,b]=t(x,y);for(let i=0;i<5;i++){const u=i*1.257+x;c.fillStyle='#F0C9D2';c.beginPath();c.arc(a+cos(u)*15,b+sin(u)*15,11,0,7);c.fill()}c.fillStyle='#E8C04A';c.beginPath();c.arc(a,b,8,0,7);c.fill()}},yubka:['#7A4E86',74,1.25]}},
 chebureki:{rost:.95,per:{fu:'#4E4038',or:0,ey:'#C9B04A',ushi:'malye',vih:0,og:0,usy:0,volosy:gl((c,T,i)=>{for(const[x,s]of[[1110,56],[1282,44]])lin(c,[[x+i.dx-s,x<1200?290:276],[x+i.dx,x<1200?272:262],[x+i.dx+s,x<1200?294:276]],24,x,'#1E1815');fig(c,[[1240+i.dx,480],[1310+i.dx,474],[1372+i.dx,452],[1420+i.dx*.8,402,1],[1408+i.dx,482],[1340+i.dx,530],[1240+i.dx,514,1],[1130+i.dx,548],[1040+i.dx,520],[1000+i.dx*.8,440,1],[1066+i.dx,478],[1160+i.dx,482]],'#1E1815',12,92)})},hat:SHAP.kolpak,cl:{zavyazki:1,ho:'#C9584A',hd:'#A94639',je:'#4B4A52',hood:'futb',rukav:'kor',ob:'boty',pol:'#E9C9A8',polw:16,nadT:(c,t,T)=>{fartuk('#F4EEDF','#E4DBC6')(c,t,T);for(const[x,y,r]of[[-40,-190,18],[70,-120,24],[10,60,20]]){const[a,b]=t(x,y);el(c,a,b,r,r*.7,'#C98A3A',0,x,8)}},nt:1.15,rt:1.15,telo:{nk:.82,zh:1.7,sw:1.16}}},
 provodnitsa:{rost:.98,per:{zat:'#3A2A26',fu:'#8A6A5A',or:0,ey:'#C9C46A',ushi:'malye',vih:0,og:0,szadi:gl((c,T)=>{fig(c,[[900,300],[850,380],[880,470],[960,480],[980,340]],'#3A2A26',14,96)}),volosy:gl((c,T,i)=>{fig(c,[[920,350],[930,230],[1060,170],[1230,170],[1380,250],[1392,340],[1290,262],[1150,250],[1010,310]],'#3A2A26',14,98);resn(c,i.dx,i.F)}),mord:pyatno('#D9BFA6')},hat:SHAP.pilotka,cl:{ho:'#2F4A6B',hd:'#263C57',je:'#2F4A6B',hood:'rub',vor:'#F4EEDF',ob:'kabluk',obc:'#22232A',bryuk:0,yubka:['#2F4A6B',290,.8],telo:{sw:.92},rt:.92,nadT:(c,t,T)=>{pugov(c,t,26,[-230,-150,-70],'#E8C04A');beydzh(c,t,'РЖД*',-74,-220)},nadG:(c,t)=>{fig(c,[t(-70,-398),t(20,-420),t(100,-396),t(60,-340),t(-20,-340)],'#C9584A',12,132);fig(c,[t(6,-346,1),t(-50,-270),t(10,-250,1),t(28,-320)],'#C9584A',12,133)}}},
 vera:{rost:.92,per:{zat:'#8A4A32',fu:'#EADBC4',or:0,ey:'#6FA080',pk:'#E0A090',ushi:'oba',vih:0,og:0,konec:'#C98A5A',szadi:gl((c,T,i)=>{fig(c,[[940,200],[870,330],[850+i.w*14,520],[880+i.w*18,690],[990+i.w*10,680],[1060,560],[1000,300]],'#8A4A32',15,96)}),volosy:gl((c,T,i)=>{fig(c,[[920,440,1],[910,300],[960,180],[1090,124],[1240,128],[1350,200],[1400,330],[1396,430,1],[1350,300],[1260,230],[1190,290,1],[1100,250],[1000,310],[956,390]],'#8A4A32',14,98);resn(c,i.dx,i.F)})},hat:SHAP.beret,cl:{ho:'#3F6E62',hd:'#335A50',je:'#6B4A3E',hood:0,yubka:['#3F6E62',250,1.05],ob:'boty',obc:'#6B3A2E',telo:{sw:.84,nk:.97},rt:.88,nt:.8,nadT:(c,t)=>{lin(c,[t(26,-320),t(34,20)],10,134);pugov(c,t,60,[-220,-140,-60],'#E8C04A')},nadG:(c,t,T)=>{fig(c,[t(-96,-430),t(20,-446),t(112,-426),t(108,-350),t(16,-330),t(-94,-352)],'#E8C04A',13,135);const s=sin(T*2)*10;fig(c,[t(50,-360),t(100,-352),t(110+s,-150),t(48+s,-146)],'#E8C04A',12,136);for(const y of[-300,-250,-200])lin(c,[t(56,y),t(102,y)],9,y,'#C9584A')}}},
 malysh:{rost:.62,per:{hvd:1.45,og:1},cl:{ho:'#6C8FB4',hd:'#5C7C9E',je:'#6C8FB4',hood:0,ob:'bos',pol2:0,rt:1.05,nt:1.05,telo:{nk:.7,ts:.84,rk:.8,kg:1.42,sw:.92},nadT:(c,t,T)=>{for(const[x,y,q]of[[-84,-270,0],[70,-240,1],[-30,-160,1],[90,-90,0],[-90,-70,1]]){const[a,b]=t(x,y);g(c,a,b,q?1.25:1,()=>q?fig(c,[0,1,2,3,4,5,6,7,8,9].map(i=>{const u=i*PI/5-PI/2,r=i%2?12:28;return[cos(u)*r,sin(u)*r,1]}),'#F0D56A',0,x):fig(c,[[0,-42,1],[18,-10],[18,26,1],[-18,26,1],[-18,-10]],'#E9E2D4',7,x))}pugov(c,t,26,[-200,-110],'#E9E2D4')}}},
 sosed:{rost:1.0,per:{fu:'#9A8F7E',or:'#6E6454',ey:'#C9C46A',ushi:0,vih:1,og:0,kol:'#6E6454',volosy:gl((c,T,i)=>{for(const[x,y,a]of[[1060,150,-.7],[1110,130,-.2],[1230,150,.3],[1290,190,.7]])g(c,x,y,1,()=>fig(c,[[-24,20,1],[-8,-20],[4,-70,1],[20,-14],[28,20,1]],'#9A8F7E',12,x),a);for(let q=0;q<9;q++)lin(c,[[1110+q*22+i.dx,548+(q%2)*8-abs(q-4)*3],[1112+q*22+i.dx,560+(q%2)*8-abs(q-4)*3]],7,q+140,'#6E6454')})},cl:{ho:'#E9E6DC',hd:'#D8D3C6',je:'#3E5A86',pol2:'#F4EEDF',hood:0,rukav:'net',ob:'tapki',obc:'#8A5F36',telo:{zh:1.15,nk:.94,sw:.98},nadT:(c,t)=>{fig(c,[t(-60,-420),t(20,-270),t(90,-420),t(60,-430),t(20,-420),t(-40,-430)],kr(),0,141);lin(c,[t(-62,-400),t(-10,-290),t(30,-280),t(92,-396)],12,142);for(const s of[-124,112])lin(c,[t(s,-330),t(s*.92,-230)],10,143+s);for(const z of[-60,0,60,120])lin(c,[t(z-20,-230),t(z-14,-20)],5,z,'#CFCABC');const[a,b]=t(70,-90);el(c,a,b,22,16,'#C98A3A',0,144,8)}}},
 soseda:{rost:.86,per:{fu:'#C9B8A8',or:0,ey:'#9AB06A',ushi:'malye',vih:0,og:0,volosy:gl((c,T,i)=>resn(c,i.dx,i.F))},hat:SHAP.bigudi,cl:{ho:'#B4788F',hd:'#E3CBD2',je:'#8A6A74',hood:'rub',vor:'#E3CBD2',bryuk:0,ob:'tapki',obc:'#C98A9A',yubka:['#B4788F',330,1.1],telo:{nk:.84,zh:.9},nadT:(c,t)=>{fig(c,[t(-138,-90),t(0,-66),t(112,-92),t(110,-54),t(0,-26),t(-140,-52)],'#E3CBD2',11,145);fig(c,[t(50,-60),t(90,-56),t(96,70),t(56,60)],'#E3CBD2',10,146)}}},
 nevesta:{rost:.94,per:{fu:'#F0E8DC',or:0,ey:'#8FB08A',pk:'#E0A8A0',ushi:'oba',vih:0,og:0,szadi:gl((c,T,i)=>{fig(c,[[980,120],[860,240],[790+i.w*16,560],[770+i.w*24,900],[1000+i.w*16,930],[1180,600],[1120,160]],'rgba(255,255,255,.82)',12,96)}),volosy:gl((c,T,i)=>{resn(c,i.dx,i.F);for(let q=0;q<6;q++){const x=980+q*66,y=206-sin(q/5*PI)*64;for(let k=0;k<5;k++)el(c,x+cos(k*1.257)*20,y+sin(k*1.257)*20,16,16,q%2?'#F4EEDF':'#E3A6B4',6,x+k,7);el(c,x,y,9,9,'#E8C04A',5,x,6)}})},cl:{ho:'#F7F3EA',hd:'#F7F3EA',je:'#F7F3EA',hood:0,bryuk:0,ob:'kabluk',obc:'#F7F3EA',yubka:['#F7F3EA',430,1.9],telo:{sw:.82},rt:.84,nadT:(c,t)=>{lin(c,[t(-134,-16),t(0,6),t(136,-18)],20,147,'#E3A6B4')}}},
 zhenih:{rost:1.04,per:{fu:'#5A6470',or:0,ey:'#D9C46A',ushi:'oba',vih:1,og:0,mord:pyatno('#C9CED2')},cl:{ho:'#2B2D36',hd:'#F4EEDF',je:'#2B2D36',hood:0,ob:'tufli',telo:{sw:1.02},nadT:(c,t)=>{fig(c,[t(-40,-400),t(20,-360),t(84,-400),t(34,-170,1)],'#F4EEDF',12,148);fig(c,[t(22,-350,1),t(-34,-384),t(-30,-320)],'#A8393C',10,149);fig(c,[t(22,-350,1),t(76,-384),t(74,-320)],'#A8393C',10,150);fig(c,[t(80,-250),t(120,-262),t(116,-222),t(88,-216)],'#F0C9D2',9,151);pugov(c,t,36,[-130,-70],'#F4EEDF')}}}};
// рюкзак правого Сёмы
const ryukzak=(c,T,A)=>{const[a,b]=A.at(A.sp?16:-150,-210);g(c,a,b,1,()=>{fig(c,[[-110,150],[-122,-40],[-90,-150],[10,-168],[80,-130],[90,150]],'#3F6E62',14,160);fig(c,[[-104,60],[-106,-20],[0,-30],[40,-20],[40,70]],'#4F8577',11,161);lin(c,[[-70,-150],[-50,-190],[-10,-170]],16,162)},A.q.lean)};
const lyamki=(c,t)=>{for(const x of[-74,92])lin(c,[t(x,-380),t(x*1.12,-260),t(x*1.15,-130)],24,163+x,'#2f554b')};
PER.pravyy.ryuk=ryukzak;PER.pravyy.nadT=lyamki;
const oper=(im,o={})=>{const P=typeof im=='string'?PER[im]||{}:im||{};const cl={...(P.cl||{}),...(o.cl||{})};return{...P,...o,per:o.per||P.per,cl}};
// кто-то из труппы: kto(c,'mama',x,y,h Сёмы,T,поза,o) — сам берёт цвета, рост, шапку
const kto=(c,im,x,y,h,T,p,o={})=>kot(c,x,y,h*((typeof im=='string'?PER[im]:im)?.rost||1),T,p,oper(im,o));

// ===== ВЕЩИ В ЛАПАХ ===== (единицы куклы)
const tlf=(c,x,y,r=0,k=1,ek)=>g(c,x,y,k,()=>{fig(c,[[-46,-92],[40,-96],[52,-80],[52,80],[40,94],[-44,94],[-54,80],[-54,-80]],'#33363E',12,170);if(ek)fig(c,[[-38,-76,1],[36,-78,1],[36,74,1],[-38,76,1]],ek,7,171);else{el(c,-22,-60,15,15,'#6E93A8',7,172,8);el(c,14,-62,9,9,'#8FC3DA',5,173,7)}},r);
const kng=(c,x,y,r=0,k=1,col='#B4453A',o=1,zn)=>g(c,x,y,k,()=>{const w=150*o+16;fig(c,[[-w+14,-108,1],[0,-88,1],[w-14,-108,1],[w-14,96,1],[0,116,1],[-w+14,96,1]],PAP,10,174);fig(c,[[-w,-104,1],[-w+30,-110],[0,-80,1],[0,122,1],[-w,102,1]],col,13,175);fig(c,[[w,-104,1],[w-30,-110],[0,-80,1],[0,122,1],[w,102,1]],col,13,176);lin(c,[[0,-80],[0,122]],10,177);
 if(o>.5){(zn||(()=>{el(c,72,-14,30,30,'#F0D56A',9,178,9);fig(c,[[64,-12],[80,-12],[86,46,1],[58,46,1]],INK,0,179)}))();lin(c,[[-112,-30],[-40,-14]],9,180,'#F4EEDF');lin(c,[[-112,2],[-56,14]],9,181,'#F4EEDF')}},r);
const palcy=(c,x,y,r=0,n=3)=>g(c,x,y,1,()=>{fig(c,[[-36,-28],[30,-32],[40,18],[0,36],[-38,24]],kr(),13,317);for(let i=0;i<n;i++)lin(c,[[-16+i*17,2],[-15+i*17,28]],8,i+318)},r);
// закрытая книга обложкой к нам; zn(c) — картинка на обложке
const knz=(c,x,y,r=0,k=1,col='#B4453A',zn)=>g(c,x,y,k,()=>{fig(c,[[-96,-128,1],[108,-134,1],[112,120,1],[-94,126,1]],PAP,11,300);for(const q of[-1,8])lin(c,[[104+q*.6,-122],[106+q*.6,112]],4,q+301,'#8b8375');fig(c,[[-104,-136,1],[92,-140,1],[96,124,1],[-102,132,1]],col,14,303);lin(c,[[-74,-132],[-72,126]],9,304);(zn||(c=>{el(c,12,-34,38,38,'#F0D56A',10,305,9);fig(c,[[4,-34],[20,-34],[28,6,1],[-4,6,1]],INK,0,306)}))(c);lin(c,[[-36,50],[66,48]],11,307,'#F4EEDF');lin(c,[[-14,82],[46,80]],9,308,'#F4EEDF')},r);
const serdce=c=>fig(c,[[12,30,1],[-46,-30],[-34,-78],[12,-54,1],[58,-78],[70,-30]],'#B4303A',10,309);
// книга лежит раскрытая, fl 0…1 перелистывается страница справа налево
const knr=(c,x,y,k,fl=0,o={})=>g(c,x,y,k,()=>{fig(c,[[-190,16,1],[-160,-60],[0,-44],[160,-60],[190,16,1],[0,34]],o.col||'#B4453A',13,182);fig(c,[[-172,2,1],[-148,-72],[-60,-78],[0,-50,1],[60,-78],[148,-72],[172,2,1],[80,-6],[0,18],[-80,-6]],'#F7F1E2',11,183);lin(c,[[0,-50],[0,18]],8,184);
 for(const s of[-1,1])for(let i=0;i<4;i++)lin(c,[[s*(28+i*3),-46+i*13],[s*(136+i*5),-60+i*15]],6,i+s*8+190,'#8b8375');if(fl>0&&fl<1){const a=cos(fl*PI),h=sin(fl*PI);fig(c,[[0,-50,1],[a*90,-78-h*70],[a*156,-68-h*80,1],[a*176,2-h*66,1],[a*90,-6-h*50],[0,18,1]],'#FFFBEF',10,186)}},o.r||0);
const podar=(c,x,y,k,r=0)=>g(c,x,y,k,()=>{fig(c,[[-80,-70,1],[80,-70,1],[80,80,1],[-80,80,1]],'#C9584A',13,187);lin(c,[[0,-70],[0,80]],26,188,'#E8C04A');lin(c,[[-80,-10],[80,-10]],22,189,'#E8C04A');fig(c,[[0,-74],[-60,-128],[-78,-80]],'#E8C04A',11,190);fig(c,[[0,-74],[60,-128],[78,-80]],'#E8C04A',11,191)},r);
const loz=(c,x,y,r,kash)=>g(c,x,y,1,()=>{lin(c,[[-10,0],[110,-6]],17,192);lin(c,[[-10,0],[110,-6]],8,192,'#C6CACC');el(c,142,-8,36,22,'#C6CACC',10,193,10);if(kash)fig(c,[[112,-14],[124,-40],[152,-44],[172,-14]],kash,8,194)},r);
const cheb=(c,x,y,r,uk=0)=>g(c,x,y,1,()=>{const P=[[-120,40,1],[-110,-30],[-60,-84],[10,-100],[80,-80],[118,-24],[124,40,1],[0,56]];if(uk){P.splice(1,2,[-70,30,1],[-84,4],[-46,-6,1],[-54,-40],[-18,-50,1])}fig(c,P,'#D9A24A',14,195);for(let i=0;i<6;i++)lin(c,[[-70+i*34,46],[-62+i*34,30]],7,i+196,'#8A5F2A');for(const[a,b]of[[10,-50],[60,-20],[0,0]])el(c,a,b,12,7,'#B97A2A',0,a+197,7);if(uk)fig(c,[[-70,28],[-46,2],[-20,-44],[-10,-10],[-30,30]],'#7A4430',8,198)},r);
// одеяло шалашом: зад и полы спереди
const shal=(c,A,col='#6C8696',t2='#567080')=>{fig(c,[[-440,6,1],[-400,-320],[-320,-660],[-190,-920],[50,-1010],[290,-940],[440,-700],[540,-330],[610,6,1]],col,16,200);lin(c,[[-250,-560],[-300,-240]],9,201,t2);lin(c,[[400,-560],[480,-200]],9,202,t2)};
const poly=(c,col='#6C8696',t2='#567080')=>{fig(c,[[-440,6,1],[-404,-320],[-322,-650],[-190,-912,1],[-250,-580],[-260,-280],[-200,6,1]],col,15,203);fig(c,[[610,6,1],[540,-330],[440,-694],[290,-934,1],[390,-600],[460,-300],[490,6,1]],col,15,204);lin(c,[[-300,-420],[-330,-90]],9,205,t2);lin(c,[[490,-340],[540,-60]],9,206,t2)};
const bryzgi=(c,x,y,T,s=1,n=6,t=.5)=>{for(let i=0;i<n;i++){const p=(T/t+i/n)%1,a=-PI/2+(i/(n-1)-.5)*2;kap(c,x+cos(a)*p*150*s,y+sin(a)*p*190*s+p*p*170*s,.5*s*(1.3-p),1-p*p)}};
const telek=(T,o)=>tlf;

// ===== ДЕЛА ===== движущаяся поза + вещь. (T)=>{p:поза, o:{хуки}, dx,dy сдвиг, cl}. Вещь убрать: o.vesh:0
const P_=(ot,x={})=>poza({ot,...x});const plavki={golyi:1,shorty:1,je:'#C9584A',ob:'bos'};
const DELA={
 // телефон
 palets:T=>{const d=tik(T,1.6,.5);return{p:P_('palets_zamer',{rL:[196+d*26,-800+sin(T*9)*3],lico:d>.4?'zazhmur':'dumaet'}),o:{nad:(c,_,A)=>tlf(c,A.WR[0]+36,A.WR[1]-60,.12)}}},
 uvelichivaet:T=>{const d=.5+.5*sin(T*2.6);return{p:P_('uvelichivaet',{rL:[206-d*16,-820-d*14],wL:-.2+d*.3,gx:18+d*14}),o:{nad:(c,_,A)=>tlf(c,A.WR[0]+36,A.WR[1]-60,.12)}}},
 // вдох перед «отправить»: 0…1,4 вдох, нажал, выдох и плечи вниз
 otpravil:(T,o)=>{const t=T%4.2,q=igra(t,[[0,'vdoh'],[1.35,{ot:'vdoh',rL:[232,-820],lico:'zazhmur'},.14,'rezko'],[2.0,{ot:'otpustil_plechi',rR:[250,-620],lR:1,kR:'kul'},.6]]);if(t<1.35){q.gy-=18*eo(t/1.2);q.hy-=10*eo(t/1.2)}return{p:q,o:{nad:(c,_,A)=>tlf(c,A.WR[0]+36,A.WR[1]-60,.12)}}},
 poruchen:T=>{const s=sin(T*2.2);return{p:P_('poruchen',{hx:s*16,lean:.05+s*.05,gy:abs(sin(T*4.4))*6,rL:[230+s*10,-700+abs(sin(T*7))*8]}),o:{pod:c=>{lin(c,[[300,-1700],[300,20]],34,210);lin(c,[[300,-1700],[300,20]],20,210,'#D9A646')},nad:(c,_,A)=>{},posle:(c,_,A)=>tlf(c,A.WL[0]+62,A.WL[1]-58,.2,.94)}}},
 volnuetsya:T=>({p:P_('volnuetsya',{rL:[160+sin(T*31)*4,-690],rR:[214+sin(T*29+1)*4,-716],pov:sin(T*1.1)*.4}),o:{posle:(c,_,A)=>{const x=A.WR[0]+56,y=A.WR[1]-8;fig(c,[[x-66,y+34],[x-70,y],[x-40,y-20],[x+40,y-20],[x+70,y],[x+66,y+34],[x,y+48]],'#8E3B4A',12,211);for(const s of[-22,22]){c.beginPath();c.ellipse(x+s,y-30,20,20,0,0,7);c.lineWidth=20;c.strokeStyle=INK;c.stroke();c.lineWidth=9;c.strokeStyle='#E8C04A';c.stroke()}}}}),
 spit_rot:T=>({p:P_('spit_rot',{gol:-.34+sin(T*1.6)*.05,gy:8+sin(T*1.6)*6,dysh:2})}),
 // забывает
 karmany:T=>{const q=['hlop'],n=floor(T/.34)%4,h=[[-96,-560],[142,-560],[40,-700],[150,-720]],u=clamp((T%.34)/.12),k=1-abs(sin(u*PI))*.0,d=u<1?100*(1-u)*(1-u):0,L1=n==0?[-96-d,-560]:n==2?[40,-690+d*.5]:[-130,-600],R1=n==1?[142+d,-560]:n==3?[86,-600]:[176,-600];return{p:P_('hlop_karmany',{rL:L1,rR:R1,lL:1,wL:n==2?0:-1.1,pov:sin(T*3)*.5,gy:12+(u<1?6:0)})}},
 tel_plechom:(T,o)=>({p:P_('tel_plechom',{rL:[230+sin(T*2.6)*36,-560+cos(T*2.6)*22],rR:[290+sin(T*2.6+2)*30,-570]}),o:{nad:(c,_,A)=>{const[x,y]=A.N;tlf(c,x-74,y-104,.62,.95)}}}),
 v_holodilnik:T=>({p:P_('v_holodilnik',{rR:[470+sin(T*2)*20,-760],gol:-.2+sin(T*1.7)*.08,hx:sin(T*3.1)*6}),o:{sp:1}}),
 zabyl:T=>{const q=igra(T%4.4,[[0,{ot:'zabyl_zachem',pov:-.6}],[1.1,{ot:'zabyl_zachem',pov:.9,rR:[210,-640]},.5,'myagko'],[2.3,{ot:'zabyl_zachem',pov:-.9,rR:[170,-540],gol:.05},.6,'myagko'],[3.4,{ot:'zabyl_zachem',pov:0,rR:[150,-470],kR:'rest',gy:20,lico:'dosada'},.4]]);return{p:q}},
 shchelkaet:T=>{const d=tik(T,.62,.16);return{p:P_('shchelkaet',{rR:[300,-960+d*26],wR:.4-d*.7,kR:d>.2?'kul':'ukaz',gol:-.08-d*.05}),o:{posle:(c,_,A)=>{if(d>.25)for(const a of[-2,-1.4,-.8])lin(c,[[A.WR[0]+30+cos(a)*90,A.WR[1]-20+sin(a)*90],[A.WR[0]+30+cos(a)*140,A.WR[1]-20+sin(a)*140]],12,212+a)}}}},
 osenilo:T=>{const t=T%3,q=igra(t,[[0,{ot:'dumaet'}],[.7,'osenilo',.2,'rezko']]);return{p:q,o:{nad:(c,_,A)=>{const p=back((t-.86)/.22);if(t>.86)g(c,A.WR[0]+50,A.WR[1]-250,1.1*p,()=>{fig(c,[[-38,46,1],[-66,-10],[-58,-66],[0,-100],[58,-66],[66,-10],[38,46,1]],'#F0D56A',13,213);fig(c,[[-34,48,1],[34,48,1],[26,88],[-26,88]],'#8C9296',11,214);for(let i=0;i<7;i++){const a=-PI+i*PI/6;lin(c,[[cos(a)*110,-24+sin(a)*110],[cos(a)*(150+sin(T*9)*8),-24+sin(a)*150]],12,215+i,'#E8C04A')}})}}}},
 moet_golovu:T=>{const a=T*7;return{p:P_('moet_golovu',{rL:[-160+cos(a)*30,-1310+sin(a)*24],rR:[222-cos(a)*30,-1320+sin(a+2)*24],gol:sin(a)*.03}),cl:{golyi:1,shorty:1,je:'#6C8696',ob:'bos'},o:{hat:SHAP.pena,mokr:1}}},
 pryachet:T=>{const s=sin(T*1.8)>0?-1:1;return{p:P_('pryachet',{pov:clamp(sin(T*1.8)*3,-1,1),lean:.1+tik(T,1.75,.2)*.03}),o:{lx:s*.9,pod:(c,_,A)=>podar(c,-250,-560,.95,-.12)}}},
 vinovat:T=>({p:P_('vinovat',{nR:[60+sin(T*3)*8,-12,sin(T*3)*.1],pov:sin(T*.9)*.3}),o:{pod:(c,_,A)=>podar(c,-232,-540,.95,.1)}}),
 sachok:T=>{const t=T%1.7,a=t<.5?lerp(-.95,-1.5,io(t/.5)):t<.72?lerp(-1.5,.35,eo((t-.5)/.22)):lerp(.35,-.95,io((t-.9)/.6));const d=[cos(a),sin(a)],B=[190+d[0]*20,-740+d[1]*20];return{p:P_('sachok',{rL:[B[0]-d[0]*70,B[1]-d[1]*70],rR:[B[0]+d[0]*110,B[1]+d[1]*110],lean:lerp(-.16,.2,(a+1.5)/1.85),hy:-540+(t>.5&&t<.9?20:0)}),o:{nad:(c,_,A)=>{const S=[(A.WL[0]+A.WR[0])/2,(A.WL[1]+A.WR[1])/2],b=atan2(A.WR[1]-A.WL[1],A.WR[0]-A.WL[0]);g(c,S[0],S[1],1,()=>{const f=t>.5&&t<.8?-1:.4;fig(c,[[470,-90,1],[520,20*f-20],[600,190*f],[690,200*f],[720,40*f],[690,-90,1]],'rgba(244,238,223,.75)',10,216);for(const q of[520,580,640])lin(c,[[q,-80],[q+36,140*f]],5,q,'#8b8375');lin(c,[[-190,0],[470,0]],30,217);lin(c,[[-190,0],[470,0]],16,217,'#C08F45');c.beginPath();c.ellipse(590,-40,126,50,0,0,7);c.lineWidth=26;c.strokeStyle=INK;c.stroke();c.lineWidth=12;c.strokeStyle='#8C9296';c.stroke()},b)}}}},
 // бассейн: y — поверхность воды, рисует воду вокруг себя сам (o.voda)
 krol:(T,o)=>{const u=T*(o.temp||.85)*2*PI,b=sin(u)*.05,q=P_('krol',{lean:1.36+b,gol:-.8-b*.5+(sin(u/2)>.6?-.12:0),lico:sin(u/2)>.5?'vdoh':'sosred'}),cs=cos(q.lean),sn=sin(q.lean),S=[q.hx-78*cs+300*sn,q.hy-78*sn-300*cs],S2=[q.hx+98*cs+302*sn,q.hy+98*sn-302*cs],R=a=>[cos(a)*(sin(a)<0?360:370),sin(a)*(sin(a)<0?384:360)],a=R(u),d=R(u+PI);q.rL=[S[0]+a[0],S[1]+a[1]];q.rR=[S2[0]+d[0],S2[1]+d[1]];q.nL=[-680,150+sin(u*3)*60,1.3];q.nR=[-680,110-sin(u*3)*60,1.3];return{p:q,voda:1,cl:plavki,o:{hat:SHAP.akula},brz:[[-700,1],[sin(u)>0&&sin(u)<.5&&cos(u)>0?460:-9999,.8]]}},
 sobachkoy:T=>{const u=T*2*PI*1.7,m=(a)=>[cos(a)*70,sin(a)*50];const a=m(u),b=m(u+PI);return{p:P_('po_sobachi',{rL:[280+a[0],50+a[1]],rR:[350+b[0],30+b[1]],nL:[-540+a[0],430+a[1],1.1],nR:[-460+b[0],480+b[1],1],gy:-10+sin(u*2)*5,hy:170+sin(u)*8}),voda:1,cl:plavki,o:{hat:SHAP.akula},brz:[[300,.6]]}},
 bortik:T=>({p:P_('bortik',{hy:330+sin(T*2.4)*14,gy:16+sin(T*2.4+1)*8,nL:[-160+sin(T*3)*60,800,.6],nR:[-40-sin(T*3)*60,820,.5],dysh:3,lico:sin(T*2.4)>0?'oblegch':'ustal'}),voda:1,cl:plavki,o:{hat:SHAP.akula,mokr:1}}),
 probuet_vodu:T=>{const t=T%2.6,p=t<1.1?io(t/1.1):t<1.25?1-eo((t-1.1)/.15)*1.5:lerp(-.5,0,eo((t-1.25)/.9));return{p:P_('probuet_vodu',{nc:1,nR:[230+p*20,-110+p*150,.55+p*.35],hx:-30-(p<0?30:0),lean:-.16-(p<0?.14:0),lico:p<0?'oret':'podozr',rL:[-300,-760-(p<0?160:0)],rR:[300,-880-(p<0?160:0)]}),cl:plavki,o:{hat:SHAP.akula,ten:0,posle:c=>{if(t>1.05&&t<1.6)bryzgi(c,300,40,t-1.05,.7,5,.55)}}}},
 shtanina:T=>{const u=(T*1.9)%1,y=-sin(u*PI)*110,s=(u<.1||u>.93)?.05:0;return{p:P_('v_shtanine',{hy:-505+y,nL:[10,y,y<-20?.2:0],nR:[250,-250+y*.7,.15],rL:[250,-540+y],rR:[330,-545+y],lean:.42+sin(T*1.9*PI)*.12,sq:s,rL_:0,gol:-.02+sin(T*5)*.05}),cl:{shorty:1,je:'#C9584A',ob:'bos'},o:{nad:(c,_,A)=>{const w=[(A.WL[0]+A.WR[0])/2+24,(A.WL[1]+A.WR[1])/2],F=A.nR,m=sin(T*9)*14;fig(c,[[w[0]+20,w[1]+40],[w[0]+90,w[1]+130],[w[0]+130+m,w[1]+300],[w[0]+140+m*1.4,w[1]+400,1],[w[0]+30+m*1.4,w[1]+410,1],[w[0]+20+m,w[1]+260]],'#3B4552',14,218);fig(c,[[w[0]-120,w[1]-16,1],[w[0]+110,w[1]-20,1],[w[0]+120,w[1]+70],[F[0]+90,F[1]-150],[F[0]+62,F[1]-60,1],[F[0]-70,F[1]-66,1],[F[0]-60,F[1]-180],[w[0]-110,w[1]+80]],'#454E60',14,219);lin(c,[[w[0]-114,w[1]+14],[w[0]+108,w[1]+10]],8,220)}}}},
 polotentse:T=>{const j=()=>(rnd(floor(T*24)*1.7)-.5)*12;return{p:P_('drozhit',{hx:j(),gx:j(),gol:.05+j()*.004}),cl:plavki,o:{mokr:1,posle:(c,_,A)=>{const t=A.at,w=sin(T*47)*4;fig(c,[t(-150,-310),t(-70,-368),t(30,-330),t(104,-362),t(160,-290),t(176,-120),t(186+w,60),t(196+w,250,1),t(20,276),t(-196+w,250,1),t(-184,40),t(-176,-140)],'#D7E3E0',15,221);for(const z of[150,190])lin(c,[t(-190,z),t(0,z+22),t(192,z)],16,z,'#7FA9A6');lin(c,[t(30,-330),t(64,-200),t(40,40),t(70,262)],11,222);lin(c,[t(-90,-200),t(-104,80)],8,223);lin(c,[t(126,-180),t(134,60)],8,224);for(const q of[0,1]){const[a,b]=t(18+q*62,-286+q*10);fig(c,[[a-32,b-26],[a+30,b-28],[a+36,b+20],[a,b+34],[a-34,b+22]],kr(),12,225+q);for(const z of[-10,10])lin(c,[[a+z,b-2],[a+z,b+24]],7,z+226+q)}}}}},
 taburet:T=>{const a=sin(T*2.7)*.07+sin(T*4.3)*.03,b=-a*2.4;return{dy:-330,rot:a,p:P_('shataetsya',{lean:b*1.2+.02,hx:b*110,gol:-b*.7,rL:[-380,-960+sin(T*7)*120],rR:[380,-1010+cos(T*7)*120],nR:[80,b>.05?-34:-12,b>.05?-.25:0],lico:abs(b)>.13?'uzhas':'drozhit'}),o:{ten:0,pod:c=>{fig(c,[[-190,4,1],[210,4,1],[206,52,1],[-186,52,1]],'#A97B52',14,227);for(const[x,d]of[[-140,-40],[160,40],[-60,-14],[84,14]])fig(c,[[x-20,52,1],[x+20,52,1],[x+16+d,330,1],[x-16+d,330,1]],x==-60||x==84?'#7A5638':'#97693F',12,x);lin(c,[[-150,200],[176,200]],14,228)}}}},
 // ест
 est:(T,o)=>{const t=T%1.5,b=t<.32?io(t/.32):t<.62?1:1-io((t-.62)/.3);return{p:P_('est',{rR:[lerp(300,210,b),lerp(-800,-905,b)],wR:lerp(-.2,-.75,b),gol:.02+b*.06,gx:b*10,lico:t<.3?'vkusno':t<.6?'radost':'zhuet'}),o:{nad:(c,_,A)=>{},posle:null,vR:c=>cheb(c,96,-34,.5+b*.5,1),vRn:2}}},
 obzheg:T=>({p:P_('obzheg',{rL:[262+sin(T*17)*30,-880],wL:-1+sin(T*17+1)*.4,rR:[400,-740+sin(T*3)*10],hy:-569-abs(sin(T*9))*14}),o:{vR:c=>cheb(c,96,-30,.35,1),vRn:2,posle:(c,_,A)=>{for(let i=0;i<3;i++){const p=(T*.7+i/3)%1;c.save();c.globalAlpha=1-p;lin(c,[[A.WR[0]+60+i*40,A.WR[1]-110-p*90],[A.WR[0]+80+i*40,A.WR[1]-150-p*90],[A.WR[0]+56+i*40,A.WR[1]-190-p*90]],11,229+i,'#F4EEDF');c.restore()}}}}),
 kasha:T=>{const t=T%2.6,b=t<.5?io(t/.5):t<.8?1:1-io((t-.8)/.5);return{p:P_('est_kashu',{rR:[lerp(300,236,b),lerp(-560,-716,b)],wR:lerp(.5,-1.05,b),lico:t<.75&&t>.3?'protiv':'kamen'}),o:{nad:(c,_,A)=>{},posle:(c,_,A)=>{const x=A.WL[0]+110,y=A.WL[1]-18;fig(c,[[x-124,y-40,1],[x+124,y-44,1],[x+96,y+44],[x+50,y+72],[x-46,y+72],[x-96,y+46]],'#6C8FB4',14,231);fig(c,[[x-112,y-40],[x-50,y-66],[x+40,y-70],[x+112,y-42],[x,y-26]],'#D9C9A0',10,232);for(const[a,b]of[[-60,-48],[-10,-56],[40,-50],[76,-46],[10,-40]])el(c,x+a,y+b,12,6,'#3B352E',0,a+99,7,.4)},vR:c=>loz(c,40,-14,0,b>.5&&t<.7?'#D9C9A0':null),vRn:2}}},
 lozhka_mimo:T=>{const t=T%2.4,b=t<.8?io(t/.8):t<1.5?1:1-io((t-1.5)/.5);return{p:P_('lozhka_mimo',{rR:[lerp(290,190,b),lerp(-540,-660,b)],wR:lerp(.4,-.9,b),lico:t>1&&t<1.6?'ne_ponyal':'interes'}),o:{ly:.4,vR:c=>loz(c,40,-14,0,'#D9C9A0'),vRn:2,krem:t>.8,posle:(c,_,A)=>{kng(c,A.WL[0]+96,A.WL[1]-96,.1,.86,'#6C5B8A')}}}},
 tort:T=>{const t=T%1.9,b=t<.4?io(t/.4):t<.7?1:1-io((t-.7)/.4);return{p:P_('tort',{rR:[lerp(290,210,b),lerp(-370,-520,b)],wR:lerp(.2,-.8,b),lico:t<.7?'vkusno':'zhuet'}),o:{og:0,pod:(c,_,A)=>shal(c,A,'#A86A76','#8a5561'),krem:1,vR:c=>loz(c,40,-14,0,'#F7E3D0'),vRn:2,posle:(c,_,A)=>{const x=A.WL[0]+120,y=A.WL[1]+16;fig(c,[[x-110,y-20,1],[x+90,y-90,1],[x+116,y-10,1],[x+110,y+50,1],[x-104,y+50,1]],'#F7E3D0',13,233);fig(c,[[x-110,y-20,1],[x+90,y-90,1],[x+116,y-10,1],[x-20,y-2]],'#C9584A',11,234);lin(c,[[x-104,y+18],[x+110,y+22]],12,235,'#C9584A');el(c,x+60,y-100,22,22,'#B4303A',9,236,8);poly(c,'#A86A76','#8a5561')}}}},
 // быт
 zuby:T=>{const s=sin(T*22);return{p:P_('zuby',{rR:[296+s*20,-936-s*6],gol:-.02+s*.012}),o:{posle:null,nad:(c,_,A)=>{const M=[A.N[0]+86+s*20,A.N[1]-26],B=[A.WR[0]+30,A.WR[1]-20];lin(c,[[B[0]+46,B[1]+18],M],28,237);lin(c,[[B[0]+46,B[1]+18],M],14,237,'#6FA8C4');g(c,M[0],M[1],1,()=>fig(c,[[-30,-30,1],[26,-30,1],[26,2,1],[-30,2,1]],'#F4EEDF',9,238),atan2(B[1]-M[1],B[0]-M[0]));fig(c,[[B[0]-28,B[1]-26],[B[0]+34,B[1]-30],[B[0]+40,B[1]+26],[B[0]-22,B[1]+34]],kr(),13,239);for(const q of[-10,8])lin(c,[[B[0]-24,B[1]+q],[B[0]+2,B[1]+q]],8,q+240)},hat:gl((c,_,i)=>{for(let k=0;k<5;k++)el(c,1166+i.dx+k*24,532+rnd(k+floor(T*8))*14,17+rnd(k)*9,15,'#F4F7F6',7,k+240,8)})}}},
 zuby_tyanetsya:T=>{const s=sin(T*20),u=.5+.5*sin(T*1.5);const z=DELA.zuby(T);return{p:P_('zuby_tyanetsya',{rR:[316+s*18,-930-u*20],lean:.04+u*.16,rL:[-190+u*70,-1290-u*40],hy:-572-u*22,nL:[-90,0,u*.35],nR:[96,-12,u*.35]}),o:z.o}},
 pechataet:T=>{const a=floor(T*9),j=k=>rnd(a+k)>.5?-22:0;return{p:P_('pechataet',{rL:[330+rnd(a)*26,-524+j(1)],rR:[404+rnd(a+3)*22,-526+j(5)],gy:abs(sin(T*4.5))*4}),o:{nad:c=>{fig(c,[[330,-480,1],[600,-484,1],[612,-460,1],[322,-456,1]],'#5B6B75',12,241);fig(c,[[590,-484,1],[690,-690,1],[708,-684,1],[612,-460,1]],'#4A5862',12,242)}}}},
 na_klave:T=>({p:P_('na_klave',{gy:-6+sin(T*1.8)*5,dysh:2}),o:{pod:c=>{},nad:c=>{},posle:(c,_,A)=>{fig(c,[[330,-316,1],[760,-316,1],[770,-286,1],[322,-286,1]],'#5B6B75',12,243);for(let i=0;i<9;i++)fig(c,[[346+i*45,-334,1],[380+i*45,-334,1],[380+i*45,-316,1],[346+i*45,-316,1]],'#D7DDD8',7,i+244)}}}),
 schitaet:T=>{const t=T%4.5,q=igra(t,[[0,'schitaet'],[1.6,{ot:'schitaet',lico:'udiv',gol:.16},.2],[2.8,{ot:'schitaet',lico:'shok',gol:.02,gx:-10,lean:-.08},.2,'rezko']]);if(t<2.7)q.rR=[300+sin(T*13)*16,-740+cos(T*9)*10];return{p:q,o:{vR:c=>{lin(c,[[20,30],[-70,76]],22,253);lin(c,[[20,30],[-70,76]],11,253,'#E8C04A')},posle:(c,_,A)=>{const x=A.WL[0]+82,y=A.WL[1]-90;fig(c,[[x-90,y-120,1],[x+92,y-130,1],[x+100,y+110,1],[x-84,y+116,1]],'#F7F1E2',12,254);for(let i=0;i<5;i++){lin(c,[[x-66,y-88+i*36],[x+16-rnd(i)*20,y-90+i*36]],8,i+255,'#4C566B');lin(c,[[x+44,y-90+i*36],[x+76,y-90+i*36]],8,i+260,'#C9584A')}lin(c,[[x-66,y+86],[x+76,y+82]],10,265)}}}},
 // книги
 listaet:T=>{const t=T%2.2,f=t>1.3?(t-1.3)/.6:0;return{p:P_('listaet',{hy:-330,rR:f>0&&f<1?[lerp(400,250,f),-590-sin(f*PI)*60]:[400,-560],gol:.18-(f>0&&f<1?.03:0)}),o:{lx:lerp(.2,.9,(t%1.3)/1.3),ly:.55,nad:(c,_,A)=>knr(c,320,-520,1,f)}}},
 palcem:T=>{const t=(T*.55)%1,l=floor(T*.55)%3;return{p:P_('palcem_po_stroke',{rL:[lerp(130,300,t),-548+l*14],wL:.5,lico:'sosred'}),o:{lx:lerp(-.1,.95,t),ly:.62,nad:(c,_,A)=>knr(c,330,-470,1.12)}}},
 kniga_stoya:T=>{const t=T%3,n=t>2.2?sin((t-2.2)/.8*PI):0,s=sin(T*2.2);return{p:P_('chitaet_stoya',{hx:s*12,lean:s*.04,gol:.2+n*.1,gx:16+n*34,rL:[226,-740-n*30]}),o:{ly:.4,lx:.6,pod:c=>{lin(c,[[-500,-1290],[700,-1290]],34,266);lin(c,[[-500,-1290],[700,-1290]],20,266,'#D9A646')},posle:(c,_,A)=>kng(c,A.WL[0]+92,A.WL[1]-84,.16,.92,'#B4453A',.75)}}},
 na_nos:T=>{const t=T%3.6,f=clamp((t-1.6)/.22),up=clamp((t-3.1)/.5),q=igra(t,[[0,'kniga_na_spine'],[1.0,{ot:'kniga_na_spine',lico:'son',rL:[270,-600],rR:[310,-560]},.5],[1.62,{ot:'kniga_na_spine',lico:'zazhmur',rL:[190,-560],rR:[230,-520]},.1,'lin'],[3.1,'kniga_na_spine',.4]]);return{p:q,o:{posle:(c,_,A)=>{const p=f*f*(1-io(up)),h=[(A.WL[0]+A.WR[0])/2+34,(A.WL[1]+A.WR[1])/2-40];g(c,lerp(h[0],168,p),lerp(h[1],-700,p),1,()=>kng(c,0,0,0,.9,'#6C5B8A',lerp(.35,.9,p)),lerp(1.5,1.56,p)+(f==1&&!up?sin(T*60)*.05*max(0,1-(t-1.82)*6):0))}}}},
 prizhal:T=>({p:P_('prizhal_knigu',{lean:-.07+sin(T*1.7)*.05,gol:-.14+sin(T*1.7+.6)*.05}),o:{posle:(c,_,A)=>{const[x,y]=A.at(74,-206),a=.12+sin(T*1.7)*.05;knz(c,x,y,a,1.12);palcy(c,x-92,y+76,1.2);palcy(c,x+112,y+20,-1.4)}}}),
 podglyad:T=>{const o=.25+.75*clamp(sin(T*2.2)*1.6,0,1),w=lerp(150,60,o);return{p:P_('podglyad',{rL:[150,-740],rR:[250,-730],kR:'net',gx:4+o*16,gy:o*10,gol:.1+o*.08}),o:{nad:(c,_,A)=>{const x=A.WR[0]+30,y=A.WR[1]-20;g(c,x,y,1,()=>{fig(c,[[-104,-130,1],[116,-134,1],[118,126,1],[-104,130,1]],'#6E4526',14,330);fig(c,[[-92,-118,1],[104,-122,1],[106,114,1],[-92,118,1]],mixc('#EFE2BE','#FFF3B8',o),10,331);if(o>.4){c.globalAlpha=clamp((o-.4)*2);for(const a of[-2.2,-1.75,-1.3,-.85])lin(c,[[cos(a)*160+10,sin(a)*170],[cos(a)*214+10,sin(a)*224]],12,a+332,'#F0D56A');c.globalAlpha=1}
  fig(c,[[104,-126,1],[104-w*1.36,-126-o*34,1],[104-w*1.36,126+o*34,1],[104,120,1]],'#8A5F36',14,336);el(c,104-w*.72,2,w*.24,30,'#E8C04A',10,337,9);lin(c,[[104-w*1.1,-96-o*24],[104-w*.4,-98-o*10]],9,338,'#E8C04A')},.08);palcy(c,x+116,y+40,-1.4)}}}},
 oblozhka:T=>({p:P_('pryachet_oblozhku',{pov:-.9+tik(T,2.6,.5)*1.8,gx:sin(T*2)*4}),o:{nad:(c,_,A)=>{const[x,y]=A.at(104,-184);knz(c,x,y,.06,1.16,'#D98BA0',serdce);palcy(c,x+116,y+44,-1.4)}}}),
 fonarik:(T,o)=>{const s=sin(T*.9)*.06;return{p:P_('s_fonarikom',{hy:-110}),o:{lx:sin(T*2.2)*.5+.4,ly:.6,og:0,pod:(c,_,A)=>{shal(c,A);fig(c,[[-230,0,1],[-290,-300],[-280,-600],[-170,-880],[50,-950],[270,-890],[390,-640],[470,-300],[500,0,1]],'#F2DC9A',0,207);fig(c,[[300,-600,1],[-250,-60,1],[-210,0,1],[440,0,1],[420,-180,1]],'#FFF0BE',0,208)},nad:(c,_,A)=>{knr(c,270,-150,.98,0,{col:'#6C5B8A'});c.fillStyle='rgba(255,244,190,.5)';c.beginPath();c.moveTo(A.WR[0]-66,A.WR[1]+140);c.lineTo(A.WR[0]+26,A.WR[1]+150);c.lineTo(450,-150);c.lineTo(90,-150);c.fill();const X=A.WR[0]-10,Y=A.WR[1]+30;g(c,X,Y,1,()=>{fig(c,[[-28,-60,1],[28,-60,1],[28,50,1],[52,78,1],[52,110,1],[-52,110,1],[-52,78,1],[-28,50,1]],'#C9584A',12,320);lin(c,[[-46,108],[46,108]],12,321,'#FFF6CE')},.06);palcy(c,X+4,Y,1.5)},posle:c=>poly(c)}}},
 // спорт и утро
 dush:T=>{const j=k=>(rnd(floor(T*26)*1.3+k)-.5)*16;return{p:P_('krichit_dush',{hx:j(0),gx:j(1),gol:-.24+j(2)*.004,nR:[96,-70-abs(sin(T*13))*60,.4],hy:-520-abs(sin(T*13))*26}),cl:{golyi:1,shorty:1,je:'#6C8696',ob:'bos'},o:{mokr:1,posle:c=>{c.save();for(let i=0;i<30;i++){const p=(T*2.6+rnd(i))%1,x=-330+rnd(i+7)*700,y=-1560+p*1540;c.globalAlpha=.85;lin(c,[[x+p*20,y],[x+4+p*20,y+70]],11,i,'#BFE0EC')}for(let i=0;i<7;i++){const p=(T*3+i/7)%1;c.globalAlpha=1-p;kap(c,-160+i*62+(i-3)*p*50,-1290-p*90+p*p*90,.5,1)}c.restore()}}}},
 prised:T=>{const u=.5-.5*cos(T*4.4),q=mix(P_('stoit',{rL:[250,-820],rR:[300,-826],lL:1,lR:1,lico:'sosred'}),P_('prised'),u);return{p:q}},
 naklon:T=>{const u=.5-.5*cos(T*3.4),q=mix(P_('ruki_vverh',{lico:'vdoh'}),P_('naklon'),u);q.rL=K.duga([-78,-870],[-120,-1255],[230,-190],u,1);q.rR=K.duga([98,-870],[200,-1260],[290,-180],u,1);const cs=cos(q.lean),sn=sin(q.lean),S=[q.hx-78*cs+300*sn,q.hy-78*sn-300*cs];const a=lerp(-1.75,1.45,u);q.rL=[S[0]+cos(a)*385,S[1]+sin(a)*385];q.rR=[S[0]+cos(a+.12)*380+40,S[1]+sin(a+.12)*380];q.lL=q.lR=1;q.kn=q.kn2=-1;return{p:q}},
 planka:T=>{const j=sin(T*37)*(3+4*zub(T,.2));return{p:P_('planka',{hy:-250+j+zub(T,.25)*20,gy:j,lico:'zazhmur'}),o:{posle:(c,_,A)=>{for(let i=0;i<3;i++){const p=(T*1.4+i/3)%1;kap(c,A.N[0]+40+i*50,A.N[1]-170+p*260-i*20,.5,1-p)}}}}},
 bezhit_zastegivaet:T=>{const q=shag(T*1.25,{k:260,up:150,lean:.24,lico:'strah'});const z=tik(T,.5,.4);q.rL=[96,-640-z*90];q.lL=1;q.kL='kul';q.gol=-.02;return{p:q,o:{nadT:(c,t)=>{lin(c,[t(10,-340),t(14,30)],11,273);fig(c,[t(10,-340,1),t(-12,-20-z*110,1),t(40,-20-z*110,1)],'#C9584A',9,274)},nad:(c,_,A)=>{const[x,y]=A.WR;g(c,x+20,y+20,1,()=>{lin(c,[[-60,60],[-30,-6],[40,-6],[70,60]],18,275);fig(c,[[-110,50,1],[120,50,1],[130,200],[110,220],[-104,220],[-120,190]],'#6B4A3E',14,276);lin(c,[[-112,110],[124,110]],9,277);fig(c,[[60,40,1],[110,-30,1],[140,-14,1],[104,50,1]],'#F7F1E2',10,278)},sin(T*8)*.2)}}}},
 gulyaet:T=>{const q=shag(T*.62,{k:150,up:60,lean:-.02,ruki:1,lico:'uyutno',ot:'v_karmanah'});q.rL=[-24+cos(T*3.9)*8,-560];q.rR=[150,-566];q.kL=q.kR='net';return{p:q}},
 zahlopnul:T=>{const t=T%3,q=igra(t,[[0,{ot:'zahlopnul_spinoy',hx:120,lean:-.1,lico:'podozr'}],[.5,'zahlopnul_spinoy',.18,'rezko'],[1.4,{ot:'zahlopnul_spinoy',pov:-.6},.3],[2.1,{ot:'zahlopnul_spinoy',pov:.6},.3]]);return{p:q}},
 potolok:T=>({p:P_('lezhit',{lico:{...LICO2.dosada,vl:.02,vr:.02,z:.9,lx:.3,ly:-.1},gy:0})}),
 semechki:T=>{const a=sin(T*8);return{p:P_('syplet',{rR:[360+a*24,-700+abs(a)*10],wR:.5+a*.25}),o:{posle:(c,_,A)=>{const x=A.WL[0]+60,y=A.WL[1]-10;fig(c,[[x-62,y-74,1],[x+54,y-84,1],[x+66,y+56],[x-54,y+64]],'#C98A3A',13,279);el(c,x,y,26,26,'#F0D56A',9,280,9);el(c,x,y,10,10,'#3B352E',0,281,7);for(let i=0;i<14;i++){const p=(T*1.5+rnd(i))%1,X=A.WR[0]+80+rnd(i+3)*60+p*60*(rnd(i+5)-.2),Yy=A.WR[1]+20+p*p*(-A.WR[1]-20);el(c,X,Yy,12,7,'#3B352E',0,i,7,p*6+i)}}}}},
 // велосипед и насос
 pedali:(T,o)=>{const a=T*(o.temp||1)*5.2,C=[60,-262],R=86,n=u=>[C[0]+cos(u)*R-26,C[1]+sin(u)*R,sin(u-1.2)*.22];return{p:P_('krutit_pedali',{nL:n(a),nR:n(a+PI),gy:sin(a*2)*4,hy:-690+sin(a*2)*4}),o:{ten:0,pod:(c)=>{c.fillStyle='rgba(0,0,0,.2)';c.beginPath();c.ellipse(80,4,560,24,0,0,7);c.fill();for(const x of[-270,420])g(c,x,-225,1,()=>{c.beginPath();c.arc(0,0,206,0,7);c.lineWidth=40;c.strokeStyle=INK;c.stroke();c.lineWidth=9;c.strokeStyle='#6c6f76';c.stroke();for(let i=0;i<7;i++){const u=a*.8+i*PI/3.5;lin(c,[[0,0],[cos(u)*188,sin(u)*188]],6,0,'#8C9296')}el(c,0,0,24,24,'#C6CACC',11,282,8)});lin(c,[C,[C[0]+cos(a+PI)*R,C[1]+sin(a+PI)*R]],22,283)},mezh:c=>{const F=(A,B,s)=>{lin(c,[A,B],38,s);lin(c,[A,B],20,s,o.vel||'#4F8A7A')};F([-270,-225],[-60,-600],284);F([-270,-225],C,285);F([-50,-580],C,286);F(C,[330,-600],287);F([-50,-560],[322,-610],288);F([420,-225],[310,-690],289);lin(c,[[310,-690],[296,-790],[356,-800]],24,290);fig(c,[[-160,-656],[-150,-690],[-40,-684],[40,-660],[30,-640],[-80,-630]],'#3A2E2A',12,291);el(c,C[0],C[1],46,46,'#C6CACC',12,292,10)},nad:c=>{const P=[C[0]+cos(a)*R,C[1]+sin(a)*R]}}}},
 nasos:(T,o)=>{const u=.5-.5*cos(T*6.4),y=lerp(-610,-430,u);return{p:P_('kachaet_nasos',{rL:[270,y],rR:[330,y],hy:-505+u*60,lean:.5+u*.22,gol:-.2-u*.1,lico:u>.7?'zlo':'sosred'}),o:{nad:c=>{lin(c,[[340,-30],[430,-60],[520,-10],[620,-60]],16,293);fig(c,[[230,-6,1],[450,-6,1],[440,-34,1],[240,-34,1]],'#5B6B75',12,294);lin(c,[[340,y],[340,-300]],22,295);lin(c,[[340,y],[340,-300]],9,295,'#C6CACC');fig(c,[[312,-330,1],[368,-330,1],[366,-30,1],[314,-30,1]],'#C9584A',13,296);lin(c,[[250,y-4],[430,y-4]],38,297);lin(c,[[250,y-4],[430,y-4]],20,297,'#3A2E2A')}}}},
 gladit:(T,o)=>{const s=sin(T*2.2);return{p:P_('gladit',{rL:[390+s*70,-450-abs(cos(T*2.2))*16],gx:14+s*8,lean:.42+s*.03})}},
 kivaet:T=>({p:P_('slushaet',{gol:.06+.12*max(0,sin(T*6))*clamp(sin(T*1.3)*3)})}),
 mechtaet:T=>({p:P_('mechtaet',{nL:[-440+sin(T*2)*60,-240,1.6],nR:[-380-sin(T*2)*70,-300,1.4],gol:-.74+sin(T*1.1)*.04})}),
 spit_sidya:T=>DELA.spit_rot(T)};
// отдельный слой: рисует f на прозрачном холсте с той же камерой
let SL_=null;const sloy=(c,f)=>{const{createCanvas}=require('@napi-rs/canvas'),w=c.canvas.width,h=c.canvas.height;if(!SL_||SL_.width!=w||SL_.height!=h)SL_=createCanvas(w,h);const s=SL_.getContext('2d');s.setTransform(1,0,0,1,0,0);s.clearRect(0,0,w,h);s.setTransform(c.getTransform());f(s);return SL_};
// delo(c,'zuby',x,y,h,T,{kto:'mama',flip,ph,cl,…}) — кто угодно делает дело; для плавания y — поверхность воды
const delo=(c,n,x,y,h,T,o={})=>{const t=T+(o.ph||0),d=DELA[n](t,o),b=oper(o.kto||{}),H=h*(b.rost||1),k=H/1430,f=o.flip?-1:1,O={...(d.o||{})};if(o.vesh===0)for(const q of['nad','pod','posle','vR','vL','mezh'])delete O[q];
 const opt={...b,...O,...o,per:o.per||b.per,hat:o.hat||(o.kto&&PER[o.kto]?.hat)||O.hat||b.hat,cl:{...b.cl,...(o.kto&&d.voda?{}:d.cl),...(o.cl||{})}};if(o.kto&&d.cl&&!d.voda)opt.cl={...b.cl,...d.cl,...(o.cl||{})};
 const ris=s=>{s.save();s.translate(x+(d.dx||0)*k*f,y);if(d.rot)s.rotate(d.rot*f);s.translate(0,(d.dy||0)*k);const A=kot(s,0,0,H,T,o.pp?{...d.p,...o.pp}:d.p,opt);s.restore();return A};
 if(!d.voda)return ris(c);
 // над водой — как есть, под водой — бледно
 const W0=1100*k,wv=X=>y+sin((X-x)/k*.011+T*3)*9*k,put_=(s,dn)=>{s.beginPath();s.moveTo(x-W0,wv(x-W0));for(let i=1;i<=30;i++){const X=x-W0+i/30*2*W0;s.lineTo(X,wv(X))}s.lineTo(x+W0,y+dn*3000*k);s.lineTo(x-W0,y+dn*3000*k);s.closePath()};const im=sloy(c,ris);
 for(const[dn,a]of[[-1,1],[1,o.podv??.34]]){c.save();put_(c,dn);c.clip();c.globalAlpha*=a;c.setTransform(1,0,0,1,0,0);c.drawImage(im,0,0);c.restore()}
 g(c,x,y,k,()=>{for(const[a,b,s]of[[-330,-90,1],[150,430,2],[-560,-420,3]]){const P=[0,1,2,3].map(i=>{const X=lerp(a,b,i/3);return[X,sin(X*.011+T*3)*9+4]});lin(c,P,12,s,'#E6F3F2')}for(const[X,s]of d.brz||[])if(X>-5000)bryzgi(c,X,0,T,s,6,.5)});if(o.flip&&0)return};

// ===== ЗВЕРИ =====
// Борис: обычный огромный кот, спит калачиком. k=1 — длина ~960. o:{son 1 спит…0, glaz 0…1 открыт один глаз, golova 0…1 приподнял голову, hrap, zapiska}
const boris=(c,x,y,k,T,o={})=>{const R='#D9823A',R2='#AE5A28',B='#F0D9B4',br=sin(T*1.5)*.5+.5,gz=o.glaz||0,up=o.golova||0;g(c,x,y,k,()=>{
 if(o.ten!==0){c.fillStyle='rgba(0,0,0,.22)';c.beginPath();c.ellipse(0,2,500,26,0,0,7);c.fill()}
 const h=b=>-b-br*16*(b/360);
 fig(c,[[-380,-8],[-400,h(150)],[-300,h(290)],[-120,h(372)],[90,h(392)],[290,h(330)],[430,h(190)],[466,-60],[420,-4],[0,2],[-300,4]],R,16,1);
 for(const P of[[[-70,h(372)],[-60,h(300)],[-84,h(240)]],[[40,h(392)],[56,h(312)],[30,h(244)]],[[150,h(384)],[170,h(304)],[146,h(240)]],[[256,h(346)],[282,h(276)],[262,h(214)]]])lin(c,P,30,P[0][0],R2);
 // бедро
 lin(c,[[150,-16],[128,-120],[190,h(210)],[300,h(212)],[386,-150]],13,6);for(const P of[[[300,h(170)],[340,-100]],[[232,h(170)],[256,-104]]])lin(c,P,24,P[0][0],R2);
 fig(c,[[70,0],[76,-46],[130,-66],[210,-56],[236,-24],[226,0]],B,13,7);for(const q of[104,136])lin(c,[[q,-34],[q-4,-8]],8,q);
 // хвост обнимает спереди
 const tw=tik(T,5.2,.5)*46+sin(T*1.1)*6,X=[[436,-60],[390,-26],[250,-26],[60,-30],[-70,-40-tw*.4],[-150,-66-tw]];limb(c,X,64,R,8);for(const[a,b]of[[330,-24],[220,-24],[110,-28],[10,-34]])lin(c,[[a,b-28],[a+8,b+26]],24,a+9,R2);limb(c,[X[4],X[5]],52,B,9);
 // передние лапы
 fig(c,[[-250,4],[-240,-52],[-160,-74],[-90,-52],[-76,-10],[-100,4]],B,13,10);for(const q of[-196,-160])lin(c,[[q,-38],[q-2,-8]],8,q);
 fig(c,[[-470,4],[-462,-40],[-400,-64],[-330,-50],[-316,-8],[-340,4]],B,13,11);for(const q of[-424,-390])lin(c,[[q,-32],[q-2,-6]],8,q);
 // ошейник
 const O=[[-150+up*10,h(352)+6],[-84-up*10,-262],[-62-up*10,-160-up*20],[lerp(-92,-150,up),lerp(-62,-104,up)]];lin(c,O,38,34);lin(c,O,22,34,'#3F6E8E');
 // голова
 g(c,-300,-150-up*120-br*5,1,()=>{const uh=tik(T+1,3.7,.16)*.3;
  for(const s of[-1,1])g(c,s*112,-96,1,()=>{fig(c,[[-56,26,1],[s*20-8,-96,1],[60,30,1]],R,15,12+s);fig(c,[[-26,18,1],[s*16-6,-54,1],[30,20,1]],'#C9735E',8,14+s)},s*.18+(s>0?uh:0));
  fig(c,[[0,-142],[110,-120],[190,-40],[212,50],[160,122],[60,146],[-60,146],[-160,122],[-212,50],[-190,-40],[-110,-120]],R,16,16);
  for(const P of[[[-44,-132],[-34,-70]],[[0,-138],[0,-64]],[[44,-132],[34,-70]]])lin(c,P,24,P[0][0]+17,R2);for(const s of[-1,1]){lin(c,[[s*200,10],[s*136,16]],22,s+18,R2);lin(c,[[s*196,58],[s*144,52]],20,s+19,R2)}
  fig(c,[[0,40],[60,34],[106,72],[92,122],[0,142],[-92,122],[-106,72],[-60,34]],B,0,20);
  for(const s of[-1,1]){const e=s<0?gz:gz*(o.oba?1:0);if(e>.08){const H=46*e;fig(c,[[s*84-56,2],[s*84-28,-H*.8],[s*84+28,-H*.8],[s*84+56,2],[s*84,H*.5]],'#C9CC4A',12,21+s);c.fillStyle=INK;c.beginPath();c.ellipse(s*84+(o.lx||0)*20,-H*.14,13*min(1,e+.2),H*.52,0,0,7);c.fill();lin(c,[[s*84-62,4],[s*84-28,-H*.86],[s*84+28,-H*.86],[s*84+62,4]],15,21+s)}else lin(c,[[s*84-56,-8],[s*84,20],[s*84+56,-8]],15,21+s)}
  fig(c,[[-28,40],[0,34],[28,40],[0,66]],'#C9735E',11,24);lin(c,[[0,66],[0,84]],10,25);lin(c,[[-54,86],[-26,104],[0,84],[26,104],[54,86]],11,26);
  if(o.hrap!==0&&gz<.1){const q=.4+.6*br;fig(c,[[-16,100],[0,94],[16,100],[0,100+26*q]],RM,8,27)}
  for(const s of[-1,1])for(const q of[0,1,2])lin(c,[[s*96,66+q*18],[s*(210+q*6),48+q*30+sin(T*2+q)*3]],8,q+s*4+30)});
 if(o.zapiska!==0)g(c,lerp(-88,-140,up),lerp(-80,-112,up),1,()=>{lin(c,[[0,-6],[10,26]],9,35);fig(c,[[-46,22,1],[70,16,1],[76,102,1],[-40,108,1]],'#F7F1E2',12,36);ln_(c,'БОРИС',16,46,27,INK,'Sh');lin(c,[[-22,68],[52,64]],6,37);lin(c,[[-22,86],[36,83]],6,38)},sin(T*1.5)*.05);
 if(o.zzz&&gz<.1)for(let i=0;i<3;i++){const p=(T*.4+i/3)%1;c.save();c.globalAlpha=sin(p*PI);ln_(c,'Z',-330+p*110+sin(p*6)*20,-320-p*220,60+p*50,'#F4EEDF');c.restore()}},o.r||0)};
// одеяло, под которым кто-то дышит: p 0…1 сползает (показывает Бориса)
const pod_odeyalom=(c,x,y,k,T,p=0,o={})=>{boris(c,x,y,k,T,{...o,zapiska:p<.25?0:o.zapiska});const b=(sin(T*1.5)*.5+.5)*22;if(p>=1)return;g(c,x+p*760*k,y,k,()=>{const u=1-p*.45;fig(c,[[-540*u,4,1],[-520*u,-170],[-420*u,-310-b],[-300*u,-350-b],[-120*u,-390-b],[100,-420-b],[320,-360-b*.8],[480,-200],[520,4,1]],o.col||'#8E4B52',16,40);for(const P of[[[-380*u,-300],[-400*u,-150],[-380*u,-20]],[[-120*u,-370-b],[-150*u,-200],[-110*u,-20]],[[180,-390-b],[210,-200],[180,-20]],[[390,-290],[430,-150],[410,-20]]])lin(c,P,10,P[0][0]+41,'#6E363D');lin(c,[[-534*u,-60],[-200*u,-44],[200,-48],[514,-60]],20,42,'#E3CBA8')})};

// голубь: rezhim 'idet'|'klyuet'|'letit'|'stoit'; f — фаза; k=1 — длина ~230. Смотрит вправо
const GOL=[['#8C9AA6','#6E7C89','#5E8A72'],['#D8D4CC','#B6B1A7','#9A8AA0'],['#8A6F60','#6E5548','#7A8A6A'],['#5F6974','#484F59','#7A5E86']];
const golubok=(c,x,y,k,T,rezhim='stoit',o={})=>{const[A,B,N]=GOL[(o.cvet||0)%4],ph=o.ph||0,t=T+ph;g(c,x,y,k,()=>{if(o.flip)c.scale(-1,1);
 const let_=rezhim=='letit',kl=rezhim=='klyuet'?clamp(sin(t*7)*1.6,0,1):0,fz=(t*2.4)%1,go=rezhim=='idet',hx=go?(fz<.35?lerp(-14,26,eo(fz/.35)):lerp(26,-14,(fz-.35)/.65)):0,wn=let_?sin(t*21):0;
 if(!let_&&o.ten!==0){c.fillStyle='rgba(0,0,0,.2)';c.beginPath();c.ellipse(0,2,88,9,0,0,7);c.fill()}
 // дальнее крыло
 if(let_)fig(c,[[10,-120],[-16,-146-wn*90],[-80,-164-wn*136],[-134,-136-wn*146,1],[-90,-110-wn*70],[-50,-100]],B,9,50);
 // лапки
 if(!let_)for(const i of[0,1]){const u=go?sin((t*1.2+i*.5)*2*PI):0,yy=go?max(0,cos((t*1.2+i*.5)*2*PI))*16:0,X=i*24-10+u*22;lin(c,[[i*18-4,-56],[X,-8-yy]],11,51+i,'#141414');lin(c,[[i*18-4,-56],[X,-8-yy]],5,51+i,'#D07A62');for(const q of[-16,6,22])lin(c,[[X,-6-yy],[X+q,-1-yy]],7,53+q,'#B45E48')}else for(const i of[0,1])lin(c,[[-20-i*10,-80],[-56-i*10,-62]],8,51+i,'#B45E48');
 c.save();c.translate(0,-80);c.rotate(kl*.5+(let_?-.22:0));c.translate(0,80);
 // хвост, тело
 fig(c,[[-70,-104],[-150,-86-(let_?16:0),1],[-162,-62-(let_?0:0),1],[-90,-62]],B,9,55);lin(c,[[-140,-70],[-104,-76]],10,56,'#3A4048');
 fig(c,[[-96,-92],[-40,-138],[30,-144],[84,-112],[78,-70],[24,-42],[-50,-48]],A,11,57);
 // шея и голова
 const H=[92+hx+kl*30,-186+kl*96+(let_?26:0)];fig(c,[[40,-132],[62,-168+kl*50],[H[0]-26,H[1]+8],[H[0]+20,H[1]+18],[88,-116],[72,-92]],N,0,58);lin(c,[[40,-134],[62,-168+kl*50],[H[0]-26,H[1]+4]],11,59);lin(c,[[H[0]+20,H[1]+20],[96+hx*.4,-128+kl*20],[84,-104]],11,60);lin(c,[[66,-134+kl*20],[92,-130+kl*20]],7,61,'#A47AA8');
 el(c,H[0],H[1],33,30,A,11,62,9);fig(c,[[H[0]+28,H[1]-6],[H[0]+62,H[1]+8,1],[H[0]+26,H[1]+14]],'#4A4038',8,63);el(c,H[0]+26,H[1]-6,8,6,'#EDEBE6',0,64,6);
 const m=((t+1.3)%2.9<.12);if(m)lin(c,[[H[0],H[1]-4],[H[0]+16,H[1]-4]],7,65);else{el(c,H[0]+8,H[1]-6,11,11,'#E88A3A',6,65,8);c.fillStyle=INK;c.beginPath();c.arc(H[0]+10,H[1]-6,4.5,0,7);c.fill()}
 // ближнее крыло
 if(let_)fig(c,[[34,-126],[14,-144-wn*92],[-40,-166-wn*146],[-104,-140-wn*156,1],[-96,-112-wn*76],[-60,-88],[0,-90]],A,11,66);else{fig(c,[[46,-122],[6,-134],[-60,-112],[-118,-78,1],[-50,-66],[20,-72],[52,-96]],B,10,67);lin(c,[[-18,-124],[-34,-74]],12,68,'#3A4048');lin(c,[[14,-124],[-2,-74]],12,69,'#3A4048')}
 c.restore()},rezhim=='letit'?-.12:0)};
// стая: x0…x1 — где ходят, y — земля; tv — когда взлетают; kr — точка с кормом (сходятся к ней)
const staya=(c,T,o={})=>{const n=o.n||9,x0=o.x0??200,x1=o.x1??1700,y=o.y??1000,tv=o.tv??1e9,k0=o.k||.8;[...Array(n)].map((_,i)=>({i,d:rnd(i*3+1)})).sort((a,b)=>a.d-b.d).forEach(({i,d})=>{const k=k0*(.72+d*.45),yy=y-90+d*110,sp=(rnd(i+7)>.5?1:-1),per=3.4+rnd(i)*2.4,q=((T+i*1.37)%per)/per,kl=q>.45;let X=lerp(x0,x1,(i+.5)/n)+(rnd(i+11)-.5)*110;const go=min(q/.45,1);let f=sp;if(o.kr!==undefined){const p=io((T-(o.tk||0)-i*.12)/1.6);f=o.kr>X?1:-1;X=lerp(X,o.kr+(i-n/2)*74*k,p);X+=f*-0}X+=f*(go*60-30)*(o.kr!==undefined&&T>(o.tk||0)+2?0:1);
 const t=T-tv-rnd(i+20)*.22;if(t>0){const a=-.5-rnd(i+4)*.7,v=900+rnd(i+6)*500,ff=rnd(i+15)>.5?1:-1;golubok(c,X+ff*cos(a)*v*t,yy+sin(a)*v*t*(1+t*.4),k*(1+t*.2),T,'letit',{cvet:i,ph:i*.37,flip:ff<0})}else golubok(c,X,yy,k,T,kl?'klyuet':'idet',{cvet:i,ph:i*.37,flip:f<0})})};

// белка-внимание: 'bezhit'|'zamer'|'sidit'|'pryach'(o.p 0…1 спряталась). k=1 — рост сидя ~260. o.povodok:[X,Y] мировая точка лапы Сёмы, o.nat 0…1 натяг
const belka=(c,x,y,k,T,rezhim='sidit',o={})=>{const R='#B5552E',R2='#8E3F22',B='#F0D9B4',f=o.flip?-1:1,t=T+(o.ph||0),be=rezhim=='bezhit',u=(t*2.9)%1,s=sin(u*2*PI),yy=be?-max(0,sin(u*2*PI))*44:0;
 const PV=(X,Yy)=>{if(!o.povodok)return;const[a,b]=o.povodok,n=o.nat??(be?.9:.25),mx=(X+a)/2,my=(Yy+b)/2+(1-n)*150*k+sin(T*9)*6*n;c.save();li2(c,[[X,Yy],[lerp(X,mx,.5),lerp(Yy,my,.62)],[mx,my],[lerp(mx,a,.5),lerp(my,b,.38)],[a,b]],15*k+5,INK);li2(c,[[X,Yy],[lerp(X,mx,.5),lerp(Yy,my,.62)],[mx,my],[lerp(mx,a,.5),lerp(my,b,.38)],[a,b]],7*k+1,'#C9584A');c.restore()};
 const golv=(X,Yy,r,vz)=>g(c,X,Yy,1,()=>{const em=o.lico;for(const q of[0,1]){fig(c,[[-34+q*42,-34,1],[-44+q*46,-86],[-30+q*46,-124,1],[-14+q*46,-84],[0+q*36,-40,1]],R,10,70+q)}
  fig(c,[[-56,-6],[-46,-46],[0,-62],[50,-44],[74,-8],[92,12],[70,34],[10,44],[-40,32]],R,12,72);fig(c,[[30,18],[60,2],[90,12],[70,32],[26,38]],B,0,73);el(c,90,8,9,8,INK,0,74,7);
  const mg=(t%2.7)<.1;if(mg||rezhim=='spit')lin(c,[[14,-14],[44,-14]],9,75);else{el(c,28,-16,22,25,'#F4EEDF',9,75,9);c.fillStyle=INK;c.beginPath();c.arc(34+(vz||0)*6,-16,em=='shok'?7:14,0,7);c.fill();if(em!='shok'){c.fillStyle='#fff';c.beginPath();c.arc(39,-22,5,0,7);c.fill()}}
  lin(c,[[56,30],[66,36],[80,28]],8,76);for(const q of[0,1])lin(c,[[62,18+q*8],[112,14+q*18]],5,77+q)},r);
 if(rezhim=='pryach'){const p=o.p??1;c.save();c.beginPath();c.rect(x-400*k,y-900*k,800*k,900*k);c.clip();belka(c,x,y+lerp(0,196,io(p))*k,k,T,'zamer',{...o,povodok:null,ten:0});c.restore();return}
 if(be){PV(x+f*10*k,y+(yy-116)*k);g(c,x,y,k,()=>{c.scale(f,1);if(o.ten!==0){c.fillStyle='rgba(0,0,0,.18)';c.beginPath();c.ellipse(0,2,130+yy*.8,10,0,0,7);c.fill()}
  c.translate(0,yy);c.rotate(-s*.1);const z=s*52;
  // хвост стелется волной
  const h=i=>sin(u*2*PI-i*.9)*22;fig(c,[[-96,-74],[-160,-120+h(1)],[-240,-150+h(2)],[-330,-126+h(3)],[-362,-86+h(3.4),1],[-300,-60+h(2.6)],[-210,-58+h(1.6)],[-120,-46]],R,12,80);lin(c,[[-130,-82+h(1)*.6],[-220,-104+h(2)],[-310,-96+h(3)]],14,81,R2);
  for(const q of[0,1]){limb(c,[[-70+q*14,-58],[-60-z*1.3+q*20,-30],[-84-z*1.9+q*26,-6-yy*.2]],20,q?R:R2,82+q);limb(c,[[66+q*14,-62],[70+z*1.2+q*20,-32],[100+z*1.8+q*20,-6-yy*.2]],18,q?R:R2,84+q)}
  fig(c,[[-104,-66],[-70,-112],[0,-116+abs(s)*8],[74,-108],[104,-76],[60,-44],[-60,-34]],R,12,86);fig(c,[[-40,-42],[40,-52],[80,-66],[40,-46]],B,0,87);lin(c,[[24,-118],[36,-46]],17,88,'#3F6E8E');lin(c,[[24,-118],[36,-46]],5,89);el(c,18,-118,10,10,'#C6CACC',7,90,7);
  golv(124,-124,.05+s*.08,1)});return}
 // сидит столбиком; 'zamer' — вытянулась, лапки у груди, нос дрожит
 const z=rezhim=='zamer',w=z?0:sin(t*2)*4,H=z?1.12:1,nj=z?sin(t*40)*1.6:0;g(c,x,y,k,()=>{c.scale(f,1);if(o.ten!==0){c.fillStyle='rgba(0,0,0,.2)';c.beginPath();c.ellipse(-20,2,110,11,0,0,7);c.fill()}
  const tz=z?tik(t,1.1,.18)*18:w*2;fig(c,[[-40,-8],[-110,-20],[-156,-90],[-150,-190],[-176-tz,-270],[-130-tz,-330],[-60-tz,-318],[-30-tz,-262],[-66-tz,-250,1],[-70,-210],[-46,-150],[-34,-80]],R,13,91);lin(c,[[-76,-40],[-116,-100],[-108,-190],[-128-tz,-262],[-100-tz,-296]],15,92,R2)});
 PV(x-f*4*k,y-120*H*k);g(c,x,y,k,()=>{c.scale(f,1);c.save();c.scale(1,H);
  fig(c,[[-46,-6],[-60,-60],[-40,-130],[4,-162],[46,-140],[58,-80],[50,-10]],R,13,93);fig(c,[[6,-20],[4,-90],[26,-136],[50,-90],[46,-24]],B,0,94);lin(c,[[-44,-118],[4,-104],[52,-118]],17,95,'#3F6E8E');lin(c,[[-44,-118],[4,-104],[52,-118]],4,96);el(c,-34,-116,10,10,'#C6CACC',7,97,7);
  fig(c,[[-50,-4],[-46,-52],[-6,-62],[24,-34],[20,-4]],R,12,98);limb(c,[[-10,-10],[46,-8]],16,R,99);
  const ar=o.lapy=='oreh'?-104:-96;limb(c,[[-6,-122],[24,-96],[54,ar+nj]],17,R,100);if(o.lapy=='oreh')fig(c,[[52,-128],[80,-130],[88,-104],[70,-84],[50,-98]],'#8A5F36',10,101);limb(c,[[34,-124],[56,-102],[66,ar+nj]],15,R,102);c.restore();
  golv(16,-196*H+nj,z?-.08:sin(t*1.3)*.08,o.vz)})};
const mixc=(a,b,p)=>{const h=x=>[1,3,5].map(i=>parseInt(x.slice(i,i+2),16)),A=h(a),B=h(b);return`rgb(${A.map((v,i)=>Math.round(lerp(v,B[i],clamp(p)))).join()})`};
const li2=(c,P,w,col)=>{c.beginPath();c.moveTo(...P[0]);for(let i=1;i<P.length-1;i++){const m=i==P.length-2?P[i+1]:[(P[i][0]+P[i+1][0])/2,(P[i][1]+P[i+1][1])/2];c.quadraticCurveTo(P[i][0],P[i][1],m[0],m[1])}c.lineWidth=w;c.lineCap=c.lineJoin='round';c.strokeStyle=col;c.stroke()};

// зверь «неловкость»: p 0…1 — от ладони (~90 px) до полкомнаты (~820 px). Смотрит в сторону, теребит лапки, краснеет. o.sp — отвернулся к Сёме; o.hv — ширина
const nelovkost=(c,x,y,k,T,p=0,o={})=>{p=clamp(p,0,1.2);const V=lerp(95,840,p)/1000,q=clamp(p),t=T+(o.ph||0),C='#8DA596',C2='#6E877A',b=sin(t*2)*8,ez=lerp(1.75,.95,q),W_=lerp(330,560,q);g(c,x,y,k*V,()=>{const lw=lerp(44,17,Math.sqrt(q)),J=lerp(1,.6,q);
 if(o.ten!==0){c.fillStyle='rgba(0,0,0,.22)';c.beginPath();c.ellipse(0,4,W_*1.04,34,0,0,7);c.fill()}
 // лохматое тело: шерсть торчит, внизу расплывается
 const n=26,P=[];for(let i=0;i<=n;i++){const u=i/n,a=PI+u*PI,wd=W_*(1-.26*pow_(abs(sin(a)),3)),X=cos(a)*wd,Yy=-60+sin(a)*(860+b);const nx=cos(a),ny=sin(a),sp=i%2?0:lerp(18,46,q)*(1+.35*sin(t*3+i));P.push([X+nx*sp,Yy+ny*sp,i%2?0:1])}
 P.push([W_*1.06,-6],[W_*.5,6],[0,-10],[-W_*.5,6],[-W_*1.06,-6]);fig(c,P,C,lw,1);
 // живот складками
 if(q>.25){c.globalAlpha=clamp((q-.25)*4);lin(c,[[-W_*.62,-230],[0,-170+b],[W_*.62,-230]],lw*.8,3,C2);lin(c,[[-W_*.5,-350],[0,-300+b],[W_*.5,-350]],lw*.7,4,C2);c.globalAlpha=1}
 for(const s of[-1,1])fig(c,[[s*W_*.3-90,8],[s*W_*.3-80,-56],[s*W_*.3,-80],[s*W_*.3+80,-56],[s*W_*.3+90,8]],C2,lw,5+s);
 // лицо: глаза в сторону, румянец, кривая улыбка
 const fy=-600+b,lk=o.lx??(-.9+.3*sin(t*.8)+(sin(t*.9)>.93?1.7:0));c.save();c.translate(0,fy);
 c.fillStyle='rgba(222,110,100,.5)';for(const s of[-1,1]){c.beginPath();c.ellipse(s*210*lerp(1,1.1,q),110,74,42,0,0,7);c.fill()}
 for(const s of[-1,1]){const X=s*112*ez*.8,r=74*ez;const mg=((t+.4)%3.1)<.12;if(mg)lin(c,[[X-r,0],[X,14],[X+r,0]],lw,8+s);else{el(c,X,0,r,r*1.08,'#F4EEDF',lw,8+s,11);c.fillStyle=INK;c.beginPath();c.arc(X+lk*r*.5,r*.14,r*.42,0,7);c.fill();c.fillStyle='#fff';c.beginPath();c.arc(X+lk*r*.5-r*.12,0,r*.12,0,7);c.fill();c.save();c.beginPath();c.ellipse(X,0,r,r*1.08,0,0,7);c.clip();fig(c,[[X-r-22,-r-40],[X-r-22,-r*.3+s*-14],[X,-r*.62],[X+r+22,-r*.3+s*14],[X+r+22,-r-40]],C2,0,10+s);c.restore();lin(c,[[X-r,-r*.3+s*-14],[X,-r*.6],[X+r,-r*.3+s*14]],lw,10+s)}
  lin(c,[[X-r*.7,-r*1.5-s*20],[X,-r*1.72],[X+r*.7,-r*1.5+s*20]],lw,12+s)}
 fig(c,[[-96,150],[0,162],[104,128],[110,160],[4,206],[-90,186]],RZ,lw*.8,14);for(const z of[-44,6,56])lin(c,[[z,158-(z>0?z*.24:0)],[z,196-(z>0?z*.2:0)]],lw*.5,z+15);lin(c,[[96,116],[124,132]],lw*.8,16);c.restore();
 for(let i=0;i<2;i++){const u=(t*.8+i*.5)%1;kap(c,(i?1:-1)*W_*.62,-840+u*240,1.9*J,1-u*u)}
 // лапки теребят друг друга
 const m=sin(t*7)*16;for(const s of[-1,1]){const a=[s*W_*.8,-420],b2=[s*W_*.62,-240],d=[s*60+m*s*.4,-330+m*s],hw=lerp(31,28,q),Q=[...Array(9)].map((_,i)=>{const u=i/8,v=1-u;return[v*v*a[0]+2*u*v*b2[0]+u*u*d[0],v*v*a[1]+2*u*v*b2[1]+u*u*d[1]]}),of=z=>Q.map((e,i)=>{const n=Q[min(8,i+1)],p=Q[max(0,i-1)],l=hypot(n[0]-p[0],n[1]-p[1])||1;return[e[0]-(n[1]-p[1])/l*hw*z,e[1]+(n[0]-p[0])/l*hw*z]});const U=of(1),D=of(-1);c.fillStyle=C;c.beginPath();U.concat([...D].reverse()).forEach((e,i)=>i?c.lineTo(...e):c.moveTo(...e));c.fill();lin(c,U,lw,17+s);lin(c,D.slice(1),lw,18+s);el(c,s*52+m*s*.4,-336+m*s,54,48,C,lw,19+s,9)}
 },o.r||0)};
const pow_=Math.pow;

// ===== РАЗГОВОР ДВОИХ =====
// рот без звука: слоги с паузами; с озвучкой — o.rot={T,V} из rot.js (кадры) и o.t0 (секунда начала плана в ролике)
const rech=(T,ph=0)=>{const a=T*5.2+ph*3,s=abs(sin(a*PI)),q=.55+.45*sin(T*1.7+ph),sl=rnd(floor(a)+ph*17);return sl<.14?0:clamp(s*q*(.5+sl*.7))};
// A,B: {kto,x,y,h,poza,flip?} ; o.rep=[[t0,t1,'a'|'b',лицо?,жест?],…] ; кто слушает — смотрит, моргает, кивает
const razgovor=(c,T,A,B,o={})=>{const rep=o.rep||[],N=[A,B],cur=rep.find(r=>T>=r[0]&&T<r[1]),R=[0,0];const dr=[(B.x>=A.x),(A.x>=B.x)];
 N.forEach((P,i)=>{const im='ab'[i],my=cur&&cur[2]==im,last=[...rep].reverse().find(r=>r[2]==im&&T>=r[0]),oth=cur&&!my;const S=[[-99,P.poza||'stoit']];
  for(const r of rep){if(r[2]==im){S.push([r[0]-.12,{ot:r[4]||'obyasnyaet',...(r[3]?{lico:r[3]}:{})},.3,'rezko'],[r[1]+.05,{ot:P.poza||'stoit',...(r[3]?{lico:r[3]}:{})},.4])}else if(r[3]&&r[5])S.push([r[0]+.5,{ot:P.poza||'stoit',lico:r[5]},.2])}
  S.sort((a,b)=>a[0]-b[0]);const q={...igra(T,S)};let tk=0,tv;
  if(my){const e=(T-cur[0]);if(o.rot){const f=max(0,floor((T+(o.t0||0))*30));tk=o.rot.T[min(f,o.rot.T.length-1)]||0;tv=o.rot.V[min(f,o.rot.V.length-1)]}else tk=rech(T,i+1);
   // говорит: корпус вперёд, на ударных слогах — толчок головой и лапой
   const ud=pow_(max(0,sin(T*6.3+i)),4);q.lean+=.05*clamp(e/.3);q.gol+=ud*.07;q.gy+=ud*10;q.rR=[q.rR[0]+ud*26,q.rR[1]+ud*40]}
  else if(oth){const e=T-cur[0],kv=e>.8&&(e%2.3)<.62?sin((e%2.3)/.62*2*PI):0;q.gol+=.05+max(0,kv)*.12;q.gx+=6;q.gy+=max(0,kv)*10;q.lean-=.02}
  // взгляд: слушающий держит, говорящий иногда отводит вверх
  const otv=my&&((T-cur[0])%2.9)>2.2;const o2={...P,flip:P.flip??!dr[i],ph:i*1.3,tk,tv,...(q.F.lx===undefined||my||oth?{lx:otv?-.2:.85,ly:otv?-.6:(N[1-i].h*(PER[N[1-i].kto]?.rost||1)<P.h*(PER[P.kto]?.rost||1)*.85?.45:N[1-i].h*(PER[N[1-i].kto]?.rost||1)>P.h*(PER[P.kto]?.rost||1)*1.18?-.45:.05)}:{})};R[i]=kto(c,P.kto||'syoma',P.x,P.y,P.h||760,T,q,o2)});return R};
// обнялись: a слева, b справа (a спереди), p 0…1 сходятся
const obnyalis=(c,x,y,h,T,a='syoma',b='ryzhiy',p=1)=>{const e=eo(p),k=h/1430,w=sin(T*2.4)*.03*e,d=lerp(420,118,e)*k,q=u=>mix(poza({ot:'ruki_vverh',rL:[230,-900],rR:[300,-880],lL:1,lR:1,lico:'radost'}),poza({ot:'obnimaet',gol:.2+w}),u);kto(c,b,x+d,y,h,T,{...q(e),lean:.12*e-w},{flip:1,ph:1});kto(c,a,x-d,y,h,T,{...q(e),lean:.12*e+w},{})};
// в темноте видны только глаза: лицо из LICO/LICO2
const glaza_t=(c,x,y,k,T,l='obych',o={})=>{const F={...(K.LICO[l]||K.LICO.obych)},m=(T%3.1)<.12?1:0;g(c,x,y,k,()=>{for(const[X,rx,ry,vl,i]of[[-76,78,82,F.vl,0],[90,56,74,F.vr,1]]){const v=max(m,vl),py=max((o.ly??F.ly??0)*.6,v*2-1+.18);if(v>.93){lin(c,[[X-rx,6],[X,22],[X+rx,6]],10,i,'#5d6076');continue}c.save();c.beginPath();c.ellipse(X,0,rx,ry,0,0,7);c.clip();c.fillStyle='#C9CE4A';c.fillRect(X-rx,-ry+ry*2*max(0,v),rx*2,ry*2);c.fillStyle='#0c0d14';c.beginPath();c.ellipse(X+(o.lx??F.lx??.3)*rx*.7,py*ry,24*max(.4,F.z),34*max(.4,F.z),0,0,7);c.fill();c.fillStyle='#fff';c.beginPath();c.arc(X+(o.lx??F.lx??.3)*rx*.7-8,py*ry-12,7,0,7);c.fill();c.fillStyle=o.fon||'#1B1E2E';if(v>0)c.fillRect(X-rx-4,-ry-4,rx*2+8,ry*2*v+4);c.restore()}})};
// ===== КАТАЛОГ =====
const KAT={
 kot:{opis:'сборщик тела для любого кота: всё, что умеет kuk, плюс новые лица, наклон всего тела, телосложение, обувь, юбка, вид сзади (sp:1). Ставить вместо kuk, когда нужны POZY2, LICO2 или чужая одежда',sig:"kot(c,x,y,h,T,поза,{per,cl,hat,flip,sp,lx,ly,tk,tv,mokr,krem,ten,og,pod,nad,posle}) → A{WL,WR,at,N}",roliki:'M12,M13,M14,M15,M16'},
 kto:{opis:'персонаж труппы по имени из PER: '+Object.keys(PER).join(', '),sig:"kto(c,'mama',x,y,рост_Сёмы,T,поза|igra|shag,{flip,sp,…})",roliki:'M12,M13,M14,M15,M16'},
 delo:{opis:'готовое действие с вещью в лапах, движется само: '+Object.keys(DELA).join(', '),sig:"delo(c,'zuby',x,y,h,T,{kto:'mama',flip,ph,vesh:0 — без вещи,pp:{поправки позы},cl,temp}); у krol, sobachkoy, bortik y — поверхность воды",roliki:'M12,M13,M14,M15,M16'},
 DELA:{opis:'словарь действий (T)=>{p,o,cl}; своё действие добавляется строкой',sig:"DELA.zuby(T).p — только поза",roliki:'M12,M13,M14,M15,M16'},
 POZY2:{opis:'новые позы, уже добавлены в POZY куклы: '+Object.keys(POZY2).join(', '),sig:"igra(T,[[0,'vdoh'],[1.2,'otpustil_plechi',.5,'myagko']])",roliki:'M12,M13,M14,M15,M16'},
 LICO2:{opis:'новые лица, уже добавлены в LICO: '+Object.keys(LICO2).join(', ')+'. Рты новых лиц рисует только kot/kto/delo, не kuk',sig:"{ot:'stoit',lico:'nelovko'}",roliki:'M12,M13,M14,M15,M16'},
 PER:{opis:'труппа {rost,per,cl,hat}; rost уже учтён в kto и delo',sig:'PER.vrach',roliki:'M12,M13,M14,M15,M16'},
 SHAP:{opis:'шапки: '+Object.keys(SHAP).join(', '),sig:'{hat:SHAP.akula}',roliki:'M14,M15,M16'},
 rt:{opis:'рот нового лица отдельно (внутреннее)',sig:'rt(c,вид,x,y,tk,T,v)',roliki:''},
 rech:{opis:'громкость речи 0…1 без звука: слоги и паузы',sig:'rech(T,ph) → tk',roliki:'M12,M13,M14,M15,M16'},
 razgovor:{opis:'двое говорят: рот по громкости, толчки головой, жесты, кивки и взгляд слушающего. Общий план разговора',sig:"razgovor(c,T,{kto,x,y,h,poza},{…},{rep:[[0,1.4,'a','nelovko','obyasnyaet','podozr'],[1.6,3,'b','zlo','ukaz']],rot:require('./rot')(wav,words),t0}); реплика: начало, конец, кто, лицо, жест, лицо слушающего",roliki:'M12,M13,M14,M15,M16'},
 obnyalis:{opis:'двое идут навстречу и обнимаются, p 0…1',sig:"obnyalis(c,x,y,h,T,'syoma','ryzhiy',p)",roliki:'M12,M13,M15'},
 boris:{opis:'огромный рыжий кот Борис лежит калачиком: дышит, храпит, открывает один глаз, поднимает голову; записка на ошейнике. k=1 — длина ~960',sig:'boris(c,x,y,k,T,{glaz:0…1,oba:1,golova:0…1,zzz:1,zapiska:0,lx})',roliki:'M15'},
 pod_odeyalom:{opis:'под одеялом кто-то огромный дышит; p 0…1 одеяло сползает и показывает Бориса',sig:'pod_odeyalom(c,x,y,k,T,p,{col,glaz})',roliki:'M15'},
 golubok:{opis:'голубь: идёт (голова толчками), клюёт, стоит, летит; 4 окраски. k=1 — длина ~250',sig:"golubok(c,x,y,k,T,'idet|klyuet|stoit|letit',{cvet:0…3,ph,flip})",roliki:'M16'},
 staya:{opis:'стая голубей с глубиной: ходят, сходятся к корму, разом взлетают',sig:'staya(c,T,{n,x0,x1,y,k,kr:x_корма,tk:когда_сошлись,tv:когда_взлетели})',roliki:'M16'},
 belka:{opis:'белка-внимание на поводке: бежит, замерла, сидит, прячется (p). k=1 — рост сидя ~290',sig:"belka(c,x,y,k,T,'bezhit|zamer|sidit|pryach',{povodok:[X,Y] лапа Сёмы,nat:0…1,flip,p,lapy:'oreh',lico:'shok'})",roliki:'M15,M16'},
 nelovkost:{opis:'зверь «неловкость»: растёт от ладони до полкомнаты, отводит глаза, теребит лапки, краснеет',sig:'nelovkost(c,x,y,k,T,p 0…1,{lx:-1…1 куда смотрит})',roliki:'M12'},
 glaza_t:{opis:'в темноте видны только глаза, моргают',sig:"glaza_t(c,x,y,k,T,'dosada',{lx,ly,fon:'#цвет темноты'})",roliki:'M12,M15'},
 sloy:{opis:'нарисовать на отдельном прозрачном холсте с той же камерой (внутреннее, для воды)',sig:'sloy(c,f) → холст',roliki:''},
 tlf:{opis:'телефон спинкой к нам (ek — цвет экрана, если экраном)',sig:'tlf(c,x,y,поворот,k,ek)',roliki:'M12,M13,M16'},
 kng:{opis:'книга раскрыта, обложкой к нам',sig:'kng(c,x,y,поворот,k,цвет,раскрыта 0…1,картинка)',roliki:'M15'},
 knr:{opis:'книга лежит раскрытая, fl 0…1 — перелистывается страница',sig:'knr(c,x,y,k,fl,{col})',roliki:'M15'},
 knz:{opis:'книга закрыта, обложкой к нам',sig:'knz(c,x,y,поворот,k,цвет,картинка(c))',roliki:'M15'},
 podar:{opis:'подарок с бантом',sig:'podar(c,x,y,k,r)',roliki:'M13'},
 cheb:{opis:'чебурек (uk=1 — откушен)',sig:'cheb(c,x,y,r,uk)',roliki:'M14'},
 loz:{opis:'ложка (kash — цвет того, что в ней)',sig:'loz(c,x,y,r,kash)',roliki:'M15,M16'}};
module.exports={kot,kto,delo,DELA,POZY2,LICO2,PER,SHAP,rt,rech,razgovor,obnyalis,boris,pod_odeyalom,golubok,staya,belka,nelovkost,glaza_t,sloy,tlf,kng,knr,knz,podar,cheb,loz,KAT};
