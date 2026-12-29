// КРУПНО: лицо анфас, глаза на весь экран, морда крупно на размытом фоне, лапа держит точку мира. Новая кукла — kukla.js.
const L=require('./lib'),K=require('./kukla');const {clamp,lerp,rnd,createCanvas,W,H}=L;const {fig,lin,LICO,CV}=K;const {FU,HO,EY,OR,PK,SH}=CV,INK='#141414';
// точка мира (X,Y) → цель лапы куклы, стоящей в x,y ростом h. dl — вылет кисти (вещь лежит в ладони, а не на запястье)
const vKuk=(X,Y,x,y,h,flip)=>{const k=h/1430;return[(X-x)/k*(flip?-1:1),(Y-y)/k]};
const derzhi=(q,lapa,X,Y,o)=>{const p=vKuk(X,Y,o.x,o.y,o.h,o.flip),S=lapa=='L'?[-78,-870]:[98,-870],dx=p[0]-S[0]-(q.hx||0),dy=p[1]-S[1]-((q.hy??-569)+569),d=Math.hypot(dx,dy)||1,u=o.dl??58;const r={...q};r['r'+lapa]=[p[0]-dx/d*u,p[1]-dy/d*u];r['k'+lapa]=o.k||'kul';if(o.z)r['l'+lapa]=o.z;return r};
// глаз: rx,ry — размер, vv верхнее веко, nl нижнее
const glaz=(c,x,y,rx,ry,f,o,s,m)=>{const vv=o.v,al=(o.al||0)*m,N=14,P=[...Array(N)].map((_,q)=>{const a=q/N*6.2832;return[x+Math.cos(a)*rx,y+Math.sin(a)*ry]}),lw=o.lw||12;c.save();fig(c,P,EY,0,s);c.save();c.clip();
 if(o.zhil){for(let i=0;i<5;i++){const a=i*1.3+m;lin(c,[[x+Math.cos(a)*rx,y+Math.sin(a)*ry],[x+Math.cos(a+.1)*rx*.78,y+Math.sin(a+.12)*ry*.78],[x+Math.cos(a)*rx*.62,y+Math.sin(a+.05)*ry*.62]],lw*.35,s+i,'#C9543F')}}
 const zx=x+(o.lx||0)*rx*.6,zy=y+(o.ly||0)*ry*.55,zr=f.z*(o.zr||1);c.fillStyle=INK;c.beginPath();c.ellipse(zx,zy,rx*.27*zr,ry*.36*zr,0,0,7);c.fill();c.fillStyle='#fff';c.beginPath();c.ellipse(zx-rx*.09*zr,zy-ry*.14*zr,rx*.07*zr,ry*.08*zr,0,0,7);c.fill();
 if(f.nl>.01&&vv<.97)fig(c,[[x-rx*1.3,y+ry*1.4],[x-rx*1.3,y+ry-ry*1.5*f.nl],[x,y+ry-ry*2.1*f.nl],[x+rx*1.3,y+ry-ry*1.5*f.nl],[x+rx*1.3,y+ry*1.4]],FU,lw*.9,s+6);
 if(vv>-.04){const yy=y-ry+ry*2*clamp(vv,0,1),t=al*rx*.9;fig(c,[[x-rx*1.25,y-ry*1.5],[x-rx*1.25,yy-t,1],[x,yy-ry*.06],[x+rx*1.25,yy+t,1],[x+rx*1.25,y-ry*1.5]],FU,lw,s+7)}c.restore();
 if(vv<.94){fig(c,P,'rgba(0,0,0,0)',lw,s)}else{c.fillStyle=FU;c.beginPath();c.ellipse(x,y,rx*1.1,ry*1.1,0,0,7);c.fill();lin(c,f.duga?[[x-rx*.9,y+ry*.2],[x,y-ry*.4],[x+rx*.9,y+ry*.2]]:[[x-rx*.9,y],[x,y+ry*.42],[x+rx*.9,y]],lw*1.15,s+8)}c.restore()};
const migT=(T,ph=0)=>{const q=(T+ph)%3.4;return q<.1?1:q<.17?.5:0};
// лицо анфас: центр x,y, r — полуширина головы; F — из LICO; o: lx,ly взгляд, tk рот 0…1, plechi 1 — с худи
const anfas=(c,x,y,r,T,F,o={})=>{const f=typeof F=='string'?LICO[F]:F,k=r/250,mg=f.vl<.03?0:migT(T,o.ph),uh=Math.sin(T*2.1)*.02+((T+1.1)%4.7<.12?.1:0),br=Math.sin(T*2.4)*4;c.save();c.translate(x,y);c.scale(k,k);c.rotate((o.rot||0)+Math.sin(T*1.2)*.01);
 if(o.plechi!==0){fig(c,[[-330,560,1],[-300,380],[-190,268],[0,300],[190,268],[300,380],[330,560,1]],HO,16,1);fig(c,[[-210,300],[-140,190],[0,250],[140,190],[210,300],[90,372],[0,392],[-90,372]],HO,15,2);for(const s of[-1,1])lin(c,[[s*48,370],[s*50+Math.sin(T*1.7)*3,500]],26,3+s),lin(c,[[s*48,370],[s*50+Math.sin(T*1.7)*3,500]],12,3+s,'#D8D3CB')}
 if(o.plechi!==0){c.fillStyle=FU;c.beginPath();c.ellipse(0,205,120,62,0,0,7);c.fill()}
 c.translate(0,br);
 c.save();c.translate(150,-170);c.rotate(uh);fig(c,[[-52,24,1],[0,-120],[46,-196,1],[84,-150],[100,-40],[86,76,1]],FU,16,5);fig(c,[[0,2,1],[24,-90],[46,-140,1],[68,-60],[62,34,1]],PK,8,6);c.restore();
 fig(c,[[-250,0],[-244,-90],[-200,-168],[-120,-212],[-60,-222,1],[-64,-262],[-26,-240,1],[-8,-282,1],[14,-236],[30,-224,1],[120,-206],[204,-160],[246,-80],[250,0],[282,16,1],[250,48],[236,104],[176,170],[80,210],[-80,210],[-176,170],[-236,104],[-250,48],[-282,16,1]],FU,17,7);
 c.save();c.translate(-130,-176);c.rotate(-uh*1.5);fig(c,[[60,-30,1],[40,30],[-10,92],[-64,112],[-72,128,1],[-112,110],[-160,96],[-170,50],[-140,-6],[-86,-50],[-10,-62]],FU,16,8);c.restore();
 if(f.rumyan){c.fillStyle='rgba(226,96,84,.42)';for(const s of[-1,1]){c.beginPath();c.ellipse(s*168,86,52,30,0,0,7);c.fill()}}
 for(const s of[-1,1])[[196,62,142,66],[200,94,146,92],[186,126,140,116]].forEach(([a,b,d,e],i)=>lin(c,[[s*a,b],[s*d,e]],14,20+i+s*5,OR));
 const A=[[-96,-14],[96,-14]];A.forEach(([ex,ey],i)=>{const v=Math.max(mg,i?f.vr:f.vl);glaz(c,ex,ey,74,80,f,{v,al:i?f.ar:f.al,lx:o.lx||0,ly:o.ly??.05,zr:o.zr},30+i*10,i?-1:1);const b=i?f.br:f.bl,al=(i?f.ar:f.al)*(i?-1:1),by=ey-104+b;lin(c,[[ex-54,by-al*54+7],[ex,by-8],[ex+54,by+al*54+7]],14,50+i);if(f.meshki)lin(c,[[ex-50,ey+94],[ex,ey+104],[ex+50,ey+94]],9,55+i,'#6A6470')});
 fig(c,[[-28,62],[0,55],[28,62],[2,88]],'#8A8078',9,60);lin(c,[[1,90],[1,106]],9,61);K.rot(c,f.rot,0,120,o.tk||0);
 for(const s of[-1,1])[[210,60,330,40],[214,92,344,92],[206,122,326,146]].forEach(([a,b,d,e],i)=>lin(c,[[s*a,b],[s*(a+d)/2,(b+e)/2-4],[s*d,e]],8,64+i+s*4));
 if(f.pot){const p=(T*1.1)%1;c.globalAlpha=1-p*p;fig(c,[[196,-150+p*110,1],[218,-108+p*110],[196,-88+p*110],[174,-108+p*110]],'#8FC3DA',9,70);c.globalAlpha=1}
 if(f.slezy)for(const s of[-1,1]){const p=(T*1.2+(s>0?.4:0))%1;c.globalAlpha=1-p*p*p;fig(c,[[s*110,70+p*110,1],[s*110+18,104+p*110],[s*110,122+p*110],[s*110-18,104+p*110]],'#8FC3DA',9,71+s);c.globalAlpha=1}
 if(o.hat)o.hat(c,T);c.restore()};
// глаза на весь экран: F — лицо, zr — зрачок (0.3 испуг … 2 темнота), otr(c,x,y,rx,ry) — отражение в глазу
const glaza=(c,T,F,o={})=>{const f=typeof F=='string'?LICO[F]:F;c.fillStyle=FU;c.fillRect(0,0,W,H);for(let i=0;i<9;i++)lin(c,[[960+(i-4)*34,-20],[960+(i-4)*30,40+rnd(i)*60]],8,i,'#2E2E30');const mg=f.vl<.03&&!o.mig?0:migT(T,o.ph);[[500,560],[1420,560]].forEach(([x,y],i)=>{const v=Math.max(mg,i?f.vr:f.vl),dr=o.drozh?Math.sin(T*70+i)*o.drozh:0;glaz(c,x+dr,y,360,350,f,{v,al:i?f.ar:f.al,lx:o.lx||0,ly:o.ly??0,zr:(o.zr||1)*.9,lw:26,zhil:o.zhil},80+i*10,i?-1:1);if(o.otr&&v<.7){c.save();c.beginPath();c.ellipse(x,y,350,340,0,0,7);c.clip();o.otr(c,x+(o.lx||0)*216,y+(o.ly||0)*190,360,350);c.restore()}const b=i?f.br:f.bl,al=(i?f.ar:f.al)*(i?-1:1),by=112+b*1.6;lin(c,[[x-250,by-al*220+20],[x,by-22],[x+250,by+al*220+20]],44,96+i)});fig(c,[[880,1000],[960,975],[1040,1000],[962,1075]],'#8A8078',22,99)};
// размытый неподвижный фон: считается один раз на ключ
const RF={};const razmyt=(c,key,f,s=9)=>{let q=RF[key];if(!q){const a=createCanvas(W,H),g=a.getContext('2d');f(g);q=RF[key]=createCanvas(W/4,H/4);const h=q.getContext('2d');h.filter=`blur(${s/4*2}px)`;h.drawImage(a,0,0,W/4,H/4)}c.drawImage(q,-W*.025,-H*.025,W*1.05,H*1.05)};
module.exports={derzhi,vKuk,anfas,glaza,razmyt,migT};
