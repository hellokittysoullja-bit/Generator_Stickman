// ПЕРЕХОДЫ, КАМЕРА, ТЕКСТ, ПРИЁМЫ. Всё кодом, тушь и плоский цвет.
// PER2[имя]={d — секунды, do — какая доля ДО склейки, zv:[[звук, сдвиг от склейки, дБ]], opis, f(c,A,B,p,T,o)}. A и B — готовые холсты 1920x1080.
// p=0 — ровно A, p=1 — ровно B (проверено попиксельно). Пробы: urok/sborka/perehody.
const L=require('./lib'),D=require('./ris'),K=require('./kukla');
const {W,H,clamp,lerp,io,eo,back,rnd,snd,fam,createCanvas}=L,{li,pl,bx,el,limb,sh}=D,{fig,lin,kist}=K;
const INK='#141414',PAPER='#EFE6D3',PI=Math.PI,{sin,cos,abs,min,max,floor,hypot,exp}=Math;
const sm=p=>{p=clamp(p);return p*p*(3-2*p)},ei=p=>{p=clamp(p);return p*p*p},ss=(a,b,x)=>sm((x-a)/(b-a)),e2=p=>{p=clamp(p);return p*p};
const sh1=(t,s=1)=>{const i=floor(t),f=t-i,r=n=>rnd(n*1.37+s*31.7)*2-1,u=f*f*(3-2*f);return lerp(r(i),r(i+1),u)};// плавный шум −1…1
// запас холстов: hol(ключ) отдаёт чистый
const HL={};const hol=(k,w=W,h=H)=>{k+=w+'x'+h;const q=HL[k]||(HL[k]=createCanvas(w,h)),g=q.getContext('2d');g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';g.globalCompositeOperation='source-over';g.clearRect(0,0,w,h);return[q,g]};
// рисунок, который делается один раз
const KE=new Map();const kesh=(k,w,h,f)=>{let q=KE.get(k);if(!q){q=createCanvas(Math.ceil(w),Math.ceil(h));const g=q.getContext('2d');f(g,q);if(KE.size>40)KE.delete(KE.keys().next().value)}else KE.delete(k);KE.set(k,q);return q};
const put=(c,P,z=1)=>{c.beginPath();P.forEach((p,i)=>i?c.lineTo(p[0],p[1]):c.moveTo(p[0],p[1]));if(z)c.closePath()};
const tush=(c,P,lw=14,z=1,col=INK)=>{put(c,P,z);c.lineWidth=lw;c.lineCap=c.lineJoin='round';c.strokeStyle=col;c.stroke()};
const zal=(c,P,f)=>{put(c,P);c.fillStyle=f;c.fill()};
const okn=(c,im,P,dx=0,dy=0)=>{c.save();put(c,P);c.clip();c.drawImage(im,dx,dy);c.restore()};
// настоящий смаз вдоль оси: половинное сложение, без ступенек; f(g) рисует кадр, v — путь за кадр в px
const smaz2=(a,g,b,f,d,y)=>{for(;d>.6;d/=2){f.globalCompositeOperation='copy';f.globalAlpha=.5;f.drawImage(a,y?0:-d,y?-d:0);f.globalCompositeOperation='lighter';f.drawImage(a,y?0:d,y?d:0);[a,b]=[b,a];[g,f]=[f,g]}return a};
const smazOs=(c,draw,v,y)=>{if(v<14){draw(c);return}const q=v>90?4:1,PD=Math.ceil((v/2+24)/8)*8,w=y?W:(W+2*PD)/q,h=y?(H+2*PD)/q:H,[a,g]=hol('sma',w,h),[b,f]=hol('smb',w,h);g.save();y?g.scale(1,1/q):g.scale(1/q,1);y?g.translate(0,PD):g.translate(PD,0);draw(g);g.restore();const m=smaz2(a,g,b,f,v/4/q,y);y?c.drawImage(m,0,PD/q,W,H/q,0,0,W,H):c.drawImage(m,PD/q,0,W/q,H,0,0,W,H)};
const f6=T=>floor(T*6)%3;const dal=(x,y)=>max(hypot(x,y),hypot(W-x,y),hypot(x,H-y),hypot(W-x,H-y));
// живое пятно: крупные мягкие лопасти
const pyatno=(x,y,R,s=1,am=.2,t=0,n=84)=>[...Array(n)].map((_,i)=>{const a=i/n*2*PI,r=R*(1+am*(.5*sin(3*a+s)+.34*sin(5*a+s*2.3+t)+.22*sin(8*a-s*1.7)+.12*sin(13*a+s*5)));return[x+cos(a)*r,y+sin(a)*r]});
const ogon=(c,x,y,k,T,r=0)=>{c.save();c.translate(x,y);c.rotate(r+sin(T*13+x)*.12);c.scale(k,k*(1+.14*sin(T*17+x)));fig(c,[[-40,0],[-54,-40],[-30,-84,1],[-14,-62],[6,-128,1],[30,-72],[46,-92,1],[54,-38],[40,0],[0,14]],'#F58A2B',11,41);fig(c,[[-18,-4],[-20,-34],[2,-66],[20,-32],[16,-4]],'#FFC24A',0,42);c.restore()};
// лапа Сёмы из-за края кадра: кончик пальцев/предмета в x,y; S — откуда рука; pr(c) рисует предмет в лапе (ось +x — вдоль пальцев)
const ruchka=(c,x,y,o={})=>{const k=o.k||1,S=o.S||[x+500,H+260],a=o.a??Math.atan2(y-S[1],x-S[0]),wx=x-cos(a)*(o.dl??120)*k,wy=y-sin(a)*(o.dl??120)*k,ho=o.ho||'#A6A29E';const mx=(S[0]+wx)/2-sin(a)*(o.lok??60)*k,my=(S[1]+wy)/2+cos(a)*(o.lok??60)*k;
 limb(c,[S,[mx,my],[wx-cos(a)*34*k,wy-sin(a)*34*k]],100*k,ho,7);c.save();c.translate(wx,wy);c.rotate(a);c.scale(k,k);fig(c,[[-44,-54],[0,-50],[2,50],[-44,54]],o.hd||'#918D89',14,95);if(o.pr&&!o.sv)o.pr(c);kist(c,o.kist||'kul',o.z||1);if(o.pr&&o.sv)o.pr(c);c.restore()};

const Q2={};// имя → функция
// ОДЕЯЛО: падает серединой вперёд, накрывает, его сдёргивают за правый край — дальние углы отстают
Q2.odeyalo=(c,A,B,p,T,o={})=>{c.drawImage(p<.46?A:B,0,0);const v=clamp((p-.46)/.54),C=o.col||['#5E7FA3','#EFE6D3','#B4665A'],NX=9,NY=6;
 const M=(a,b)=>{let x=-230+a*2380,y=-290+b*1620;const u=1-Math.pow(1-clamp(p/.44*1.3-.3*abs(a-.42)*2),2.2);y-=(1-u)*1760;const zh=(1-abs(p-.47)*1.6);y+=34*sin(a*12+p*9)*b*max(0,zh)+20*sin(a*23-p*7)*b;x+=22*sin(b*8+a*5+p*6);if(v>0){const d=min(1,(1-a)*.75+abs(b-.42)*.75),q=Math.pow(clamp((v-.34*d)/(1-.34*d)),1.55);x+=q*2820+26*sin(b*13+v*6)*ss(0,.3,v);y+=-q*300*(1-b)+q*140*sin(a*9+v*8)}return[x,y]};
 const kr=[];for(let i=0;i<=30;i++)kr.push(M(i/30,0));for(let i=1;i<=20;i++)kr.push(M(1,i/20));for(let i=29;i>=0;i--)kr.push(M(i/30,1));for(let i=19;i>0;i--)kr.push(M(0,i/20));
 c.save();c.translate(-14*(v>0?1:0),34);zal(c,kr,'rgba(10,10,20,.28)');c.restore();c.save();put(c,kr);c.fillStyle=C[0];c.fill();c.clip();
 for(let i=0;i<NX;i++)for(let j=0;j<NY;j++){const q=(i+j)%2?((i*3+j*5)%7==0?2:0):1;if(!q)continue;const a=i/NX,b=j/NY,a1=(i+1)/NX,b1=(j+1)/NY,P=[];for(let k=0;k<4;k++)P.push(M(lerp(a,a1,k/4),b));for(let k=0;k<4;k++)P.push(M(a1,lerp(b,b1,k/4)));for(let k=0;k<4;k++)P.push(M(lerp(a1,a,k/4),b1));for(let k=0;k<4;k++)P.push(M(a,lerp(b1,b,k/4)));zal(c,P,C[q])}
 c.setLineDash([22,20]);for(let i=1;i<NX;i++)tush(c,[...Array(13)].map((_,k)=>M(i/NX,k/12)),5,0,'rgba(20,20,20,.55)');for(let j=1;j<NY;j++)tush(c,[...Array(25)].map((_,k)=>M(k/24,j/NY)),5,0,'rgba(20,20,20,.55)');c.setLineDash([]);
 for(let k=0;k<7;k++){const b=.12+k*.14,a=.08+rnd(k)*.22;tush(c,[...Array(14)].map((_,i)=>{const q=i/13;return M(a+q*(.42+rnd(k+4)*.3),b+.05*sin(q*5+k*2)+(v>0?(.6-b)*q*.3:q*.04))}),i5(k),0,'rgba(20,20,40,.42)')}
 c.restore();tush(c,kr,18)};
const i5=k=>9+k%3*3;
// ВОДА: масса воды проходит снизу вверх, под ней уже новое место; пузыри, брызги на гребне
Q2.voda=(c,A,B,p,T,o={})=>{const HB=1240,Y=lerp(H+130,-HB-170,lerp(p,sm(p),.55)),C=o.col||['#4E9DB8','#3B86A3','#8CCAD8'],n=48;
 const v1=x=>Y+38*sin(x*.0062+p*13)+18*sin(x*.016-p*19),v2=x=>Y+HB+46*sin(x*.005-p*11+2)+20*sin(x*.013+p*15);
 const X=i=>-20+i*(W+40)/n,up=[...Array(n+1)].map((_,i)=>[X(i),v1(X(i))]),dn=[...Array(n+1)].map((_,i)=>[X(i),v2(X(i))]);
 c.drawImage(A,0,0);// низ: новое место дрожит, как под водой
 if(Y+HB<H+80){const a=22*(1-p)*1.6;c.save();put(c,[...dn,[W+20,H+20],[-20,H+20]]);c.clip();if(a>.6)for(let y=0;y<H;y+=6){const s=a*sin(y*.021+p*20);c.drawImage(B,0,y,W,6,s-a,y,W+2*a,6.6)}else c.drawImage(B,0,0);c.fillStyle=C[0];c.globalAlpha=.42*clamp((1-p)*2.2);c.fillRect(0,0,W,H);c.restore()}
 if(p<=0||p>=1)return;
 c.save();put(c,[...up,...dn.slice().reverse()]);c.fillStyle=C[0];c.fill();c.clip();
 for(let k=0;k<6;k++){const y0=Y+150+k*190;put(c,[...Array(n+1)].map((_,i)=>[X(i),y0+30*sin(X(i)*.007+k*1.9+p*(k%2?-12:10))]).concat([...Array(n+1)].map((_,i)=>{const x=X(n-i);return[x,y0+52+34*sin(x*.007+k*1.9+.5+p*(k%2?-12:10))]})));c.fillStyle=C[1];c.fill()}
 for(let i=0;i<34;i++){const r=9+rnd(i)*34,x=rnd(i+40)*W+sin(p*9+i)*26,y=Y+190+rnd(i+9)*(HB-240)-p*150*rnd(i+3);c.beginPath();c.arc(x,y,r,0,7);c.fillStyle=C[2];c.globalAlpha=.55;c.fill();c.globalAlpha=1;c.lineWidth=6;c.strokeStyle=INK;c.stroke();c.beginPath();c.arc(x-r*.3,y-r*.3,r*.42,3.4,4.9);c.lineWidth=5;c.strokeStyle='#fff';c.stroke()}
 c.restore();// пена двойной волной и тушь
 put(c,[...up,...up.slice().reverse().map(([x,y],i)=>[x,y+44+20*abs(sin(x*.021+p*6))])]);c.fillStyle='#F1F8F7';c.fill();tush(c,up.slice().reverse().map(([x,y])=>[x,y+44+20*abs(sin(x*.021+p*6))]),7,0);tush(c,up,16,0);tush(c,dn,12,0);
 if(o.utka!==0){const x=W*.72-p*260,y=v1(x)+6,a=(v1(x+40)-v1(x-40))/80;c.save();c.translate(x,y);c.rotate(a);c.scale(1.25,1.25);sh(c,[[-96,-58],[-60,-14],[0,4],[62,-8],[84,-50],[40,-62],[-20,-60],[-70,-56]],'#F2C84B',11,5);el(c,52,-104,46,44,'#F2C84B',11,6,12);pl(c,[[90,-116],[136,-104],[90,-90]],'#E9702A',9,7);el(c,64,-114,7,9,INK,0,1);li(c,[[-46,-44],[-14,-26],[22,-36]],8,8);c.restore()}
 for(let i=0;i<11;i++){const x=(i+.5)*W/11+rnd(i)*70,q=(p*2.6+rnd(i+7))%1,y=v1(x)-30-230*q*(1-q)*2.2*(.5+rnd(i+2));c.save();c.translate(x+q*40,y);sh(c,[[0,-20],[13,4],[0,17],[-13,4]],C[2],7,i,.6);c.restore()}};
// КЛЯКСА: из точки (или из буквы o.s) растёт чернильное пятно, в нём открывается новое место
Q2.klyaksa=(c,A,B,p,T,o={})=>{const x=o.x??W/2,y=o.y??560,R=dal(x,y)*1.34,C=o.col||'#17171C';c.drawImage(A,0,0);if(p<=0)return;if(p>=1){c.drawImage(B,0,0);return}
 let r1=ei(clamp(p/.80))*R+eo(clamp(p/.2))*(o.r||120),r2=e2(clamp((p-.36)/.64))*R;
 if(o.s&&p<.3){const s=o.sz||240;c.save();c.font=`${s}px ${fam('Com')}`;c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';c.strokeStyle=c.fillStyle=C;c.lineWidth=8+ei(p/.3)*260;c.strokeText(o.s,x,y);c.fillText(o.s,x,y);c.restore()}
 if(o.s)r1=lerp(0,r1,ss(.10,.26,p));zal(c,pyatno(x,y,r1,1.3,.10,0,110),C);c.fillStyle=c.strokeStyle=C;c.lineCap='round';
 for(let i=0;i<15;i++){const a=i*.4189+rnd(i)*.34,dl=[1.08,1.5,1.14,1.26,1.1,1.62,1.2,1.05,1.36,1.12,1.55,1.09,1.3,1.16,1.42][i],l=r1*dl,w=r1*(dl>1.25?.055+.05*rnd(i+3):.10+.05*rnd(i+3)),X=x+cos(a)*l,Y=y+sin(a)*l,nx=-sin(a),ny=cos(a),b0=r1*.84,q=w*.42;c.beginPath();c.moveTo(x+cos(a)*b0+nx*w*1.7,y+sin(a)*b0+ny*w*1.7);c.quadraticCurveTo(x+cos(a)*r1*1.02+nx*q*.9,y+sin(a)*r1*1.02+ny*q*.9,X+nx*q,Y+ny*q);c.lineTo(X-nx*q,Y-ny*q);c.quadraticCurveTo(x+cos(a)*r1*1.02-nx*q*.9,y+sin(a)*r1*1.02-ny*q*.9,x+cos(a)*b0-nx*w*1.7,y+sin(a)*b0-ny*w*1.7);c.fill();c.beginPath();c.arc(X,Y,w,0,7);c.fill();if(i%2){c.beginPath();c.arc(x+cos(a+.05)*(l+w*2.6),y+sin(a+.05)*(l+w*2.6),w*.42,0,7);c.fill()}}
 if(r1-r2>160)for(const[a,q]of[[3.5,.62],[4.25,.14]]){c.lineWidth=min(40,(r1-r2)*.09);c.strokeStyle=C=='#17171C'?'#3B3D4B':'rgba(255,255,255,.22)';c.beginPath();c.arc(x,y,lerp(r2,r1,.72),a,a+q);c.stroke()}
 if(r2>2){const q=pyatno(x,y,r2,4.1,.2,-p*3,110);okn(c,B,q);tush(c,q,13)}};
// ЛАСТИК: лапа с ластиком трёт зигзагом, под ластиком новое место; полоски не дотёрты, крошки падают
Q2.lastik=(c,A,B,p,T,o={})=>{c.drawImage(A,0,0);if(p<=0)return;if(p>=1){c.drawImage(B,0,0);return}const N=5,X0=-270,X1=W+270,Z=430,pos=s=>{s=clamp(s)*N;const i=min(N-1,floor(s)),f=s-i,u=.5-.5*cos(f*PI),e=lerp(f,u,.6),a=i%2?X1:X0,b=i%2?X0:X1;return[lerp(a,b,e),-52+(i+e)*(H+110)/N]};
 const s=p/.97,G=[],rn=(q,i)=>[q[0],q[1]+13*sh1(i*.31,9)];for(let i=0;i<=160*s;i++)G.push(rn(pos(i/160),i));G.push(pos(s));const[M,m]=hol('las');tush(m,G,Z,0,'#000');
 m.globalCompositeOperation='destination-out';for(let k=0;k<5;k++){const dy=[-196,-172,-40,120,190][k],P=G.map((q,i)=>[q[0],q[1]+dy+9*sh1(i*.21,k)]);const w=[15,7,0,7,13][k]*clamp((.93-p)*6);if(w<.6)continue;m.setLineDash([150+k*90,170+k*130]);m.lineDashOffset=k*211;tush(m,P,w,0,'#000')}m.setLineDash([]);
 m.globalCompositeOperation='source-in';m.drawImage(B,0,0);m.globalCompositeOperation='source-over';c.drawImage(M,0,0);
 for(let i=0;i<46;i++){const u=(i+.5)/46;if(u>s)break;const q=pos(u),t=(s-u)*5.2,x=q[0]+(rnd(i)-.5)*260+t*50*(rnd(i+4)-.5),y=q[1]+150*(rnd(i+8)-.2)+t*t*260;if(y>H+30)continue;c.save();c.translate(x,y);c.rotate(i+t*3);c.lineCap='round';for(const[w,h]of[[25,INK],[13,'#D88772']]){c.lineWidth=w;c.strokeStyle=h;c.beginPath();c.moveTo(-15,0);c.quadraticCurveTo(0,8,15,-3);c.stroke()}c.restore()}
 const e=pos(s),q=pos(s-.01),n=clamp((e[0]-q[0])/60,-1,1);c.save();c.translate(e[0],e[1]);c.rotate(-.12-n*.14);c.fillStyle='rgba(0,0,0,.24)';c.fillRect(-214,-140,460,330);pl(c,[[-230,-170],[230,-170],[230,170],[-230,170]],'#E8959D',16,3);pl(c,[[-20,-170],[230,-170],[230,170],[-20,170]],'#5E7FA3',16,6);c.fillStyle=PAPER;c.fillRect(-20,-162,26,324);c.save();c.translate(-128,0);c.rotate(-PI/2);c.fillStyle='#8E3F4C';c.font=`82px ${fam('Com')}`;c.textAlign='center';c.textBaseline='middle';c.fillText(o.s||'СОТРУ',0,0);c.restore();c.restore();
 ruchka(c,e[0]+90,e[1]+20,{k:1.7,S:[e[0]+760,e[1]+1250],kist:'kul',dl:60})};
// ГЛАЗА В ТЕМНОТЕ: щёлк — темно, видно глаза и огонёк; моргнул — щёлк — новое место. o.a, o.b — где глаза [x,y,r] в старом и новом плане
Q2.glaza=(c,A,B,p,T,o={})=>{const a=o.a||[W/2,430,44],b=o.b||a;if(p<.14||p>=.88){c.drawImage(p<.5?A:B,0,0);return}const st=p<.5?A:B,dk=p<.18?.45:p>.80&&p<.835?.35:p>=.835&&p<.855?.9:p>=.855?.12:.93;c.drawImage(st,0,0);c.fillStyle=`rgba(17,19,27,${dk})`;c.fillRect(0,0,W,H);if(dk<.9)return;
 const q=p<.5?a:b,m=p<.24?1-(p-.18)/.06:p>.47&&p<.53?1:p>.79?.4:p>.62&&p<.65?.9:.1,z=(...a)=>{let v=a[0];for(let i=1;i<a.length;i+=2)v=lerp(v,a[i+1],clamp((p-a[i])/.035));return v},lx=z(0,.33,-.85,.41,.8,.56,-.3,.68,.4),ly=z(.1,.33,.25,.41,0,.68,-.75),r=q[2]||44;
 for(const s of[-1,1]){const x=q[0]+s*r*1.06,R=s<0?r:r*.84;c.save();c.beginPath();c.ellipse(x,q[1],R,R*1.04,0,0,7);c.clip();c.fillStyle='#D3D046';c.fillRect(x-R,q[1]-R*1.1,2*R,2.2*R);c.fillStyle=INK;c.beginPath();c.ellipse(x+lx*R*.5,q[1]+ly*R*.45,R*.27,R*.4,0,0,7);c.fill();c.fillStyle='#14161D';c.fillRect(x-R-2,q[1]-R*1.1,2*R+4,2.2*R*clamp(m));c.restore()}
 const g=p<.5?o.oa:o.ob;if(g)ogon(c,g[0],g[1],(g[2]||1)*.62,T)};
// ПРОЖЖЁННЫЙ КАДР: дырки с тлеющим краем растут и сливаются
Q2.prozhog=(c,A,B,p,T,o={})=>{c.drawImage(A,0,0);if(p<=0)return;if(p>=1){c.drawImage(B,0,0);return}const x=o.x??820,y=o.y??520,R=dal(x,y)*1.25,O=(o.t||[[0,0,1,0],[.27,-.24,.5,.14],[-.30,.2,.52,.2],[.36,.26,.45,.3]]).map((q,i)=>{const u=clamp((p-q[3])/(1-q[3]));return u>0?[x+q[0]*W,y+q[1]*H,(Math.pow(u,2.7)*R*1.12*q[2]+40*eo(u*5)),i]:0}).filter(Boolean);
 const vse=(d,m,s)=>{c.beginPath();for(const[a,b,r,i]of O){const P=pyatno(a,b,r*m+d,i*2.1+1+s,.17,0,120);P.forEach((q,j)=>{const z=1+(rnd(j+i*31)-.5)*.035;const X=a+(q[0]-a)*z,Y=b+(q[1]-b)*z;j?c.lineTo(X,Y):c.moveTo(X,Y)});c.closePath()}};
 c.fillStyle='rgba(96,58,26,.38)';vse(130,1.05,.2);c.fill();c.fillStyle='rgba(60,34,18,.62)';vse(78,1.03,.1);c.fill();c.fillStyle='#19120F';vse(44,1.01,0);c.fill();const f=.5+.5*sin(T*31);c.fillStyle=f>.5?'#F58A2B':'#E9702A';vse(17,1,0);c.fill();c.fillStyle='#FFD056';vse(6,1,0);c.fill();
 c.save();vse(0,1,0);c.clip();c.drawImage(B,0,0);c.restore();
 for(const[a,b,r,i]of O){const n=7+floor(r/130);for(let j=0;j<n;j++){const g=j/n*2*PI+i,P=pyatno(a,b,r,i*2.1+1,.17,0,120)[floor(g/(2*PI)*120)%120];if(P[1]>b+r*.35)continue;if(O.some(q=>q[3]!=i&&hypot(P[0]-q[0],P[1]-q[1])<q[2]*1.02))continue;ogon(c,P[0],P[1]+12,(.34+.62*rnd(j*3+i))*(p<.12?p/.12:1),T+j,0)}}
 for(let i=0;i<16;i++){const q=(p*2.4+rnd(i))%1,a=O[i%O.length];c.fillStyle=i%2?'#FFC24A':'#19120F';c.save();c.translate(a[0]+(rnd(i+3)-.5)*2*(a[2]+120)+sin(q*9+i)*30,a[1]-a[2]*.4-q*420);c.rotate(q*9);c.fillRect(-7,-5,14,10);c.restore()}};
// РВАНАЯ БУМАГА: разрыв бежит сверху вниз, половины расходятся клином
const RV={};const linR=s=>RV[s]||(RV[s]=[...Array(61)].map((_,i)=>{const y=-40+i*(H+90)/60;return[W/2+130*sh1(i*.11,s)+46*sh1(i*.42,s+2)+15*(rnd(i+s*7)-.5)*2,y,16+22*rnd(i*3+s)+9*sh1(i*.5,s+5)]}));
Q2.rvan=(c,A,B,p,T,o={})=>{c.drawImage(B,0,0);if(p>=1)return;if(p<=0){c.drawImage(A,0,0);return}const R=linR(o.sid||3),dx=(o.x??W/2)-W/2,tip=p<.34?lerp(-60,H+60,p/.34):H+60+Math.pow((p-.34)/.66,1.8)*5200,k=.05+.16*ss(0,.6,p),of=y=>k*max(0,tip-y);
 for(const z of[-1,1]){const kr=R.map(q=>[q[0]+dx+z*of(q[1]),q[1]]),fib=R.map((q,i)=>[q[0]+dx+z*of(q[1])-(z>0?1:-.35)*z*min(q[2],max(0,tip-q[1])*.2),q[1]]);const ug=z<0?[[-9000,H+60],[-9000,-60]]:[[9000,H+60],[9000,-60]];
  c.save();c.beginPath();c.rect(0,0,W,min(H,tip));c.clip();c.translate(z*10,16);zal(c,[...fib,...ug],'rgba(10,10,20,.30)');c.restore();
  // сама половина: сдвиг строк клином
  const[M,m]=hol('rv');m.save();if(tip<H){put(m,[...kr.filter(q=>q[1]>=tip-24).map(q=>[q[0],q[1]]),...ug]);}
  m.restore();m.save();m.beginPath();m.rect(0,0,W,min(H,tip));m.clip();m.transform(1,0,-z*k,1,z*k*tip,0);m.drawImage(A,0,0);m.restore();if(tip<H){m.save();m.beginPath();m.rect(0,tip,W,H);m.clip();m.drawImage(A,0,0);m.restore()}
  c.save();put(c,[...fib,...ug]);c.clip();c.fillStyle='#FBF7EC';c.fillRect(0,0,W,H);c.restore();
  c.save();put(c,[...kr,...ug]);c.clip();c.drawImage(M,0,0);c.restore();const vid=fib.filter(q=>q[1]<tip);if(vid.length>1){tush(c,vid,9,0);tush(c,kr.filter(q=>q[1]<tip),4,0,'rgba(20,20,20,.55)')}}
 if(tip<H){c.save();c.beginPath();c.rect(0,max(0,tip),W,H);c.clip();c.drawImage(A,0,0);c.restore()}
 for(let i=0;i<14;i++){const u=p*1.5-rnd(i)*.35;if(u<0||u>1.2)continue;const q=R[4+i*4],x=q[0]+dx+(rnd(i+5)-.5)*900*u,y=q[1]-160*u+900*u*u;c.save();c.translate(x,y);c.rotate(u*7+i);pl(c,[[-16,-9],[14,-13],[18,10],[-12,12]],'#FBF7EC',6,i);c.restore()}};
// ДВЕРЬ: створка захлопывается перед камерой, рез на самом быстром угле, с другой стороны она уже открывается
const tekD=(col,n,z)=>kesh('dv'+col+n+z,1100,650,g=>{g.scale(.5,.5);if(z){g.translate(2200,0);g.scale(-1,1)}g.fillStyle=col;g.fillRect(0,0,2200,1300);g.fillStyle='rgba(0,0,0,.10)';for(let i=0;i<16;i++)li(g,[...Array(9)].map((_,j)=>[j*275,40+i*80+14*sin(j*1.3+i)]),7,i,'rgba(0,0,0,.13)');for(const[x,y,w,h]of[[170,110,820,470],[1130,110,620,470],[170,720,820,470],[1130,720,620,470]]){bx(g,x,y,w,h,'rgba(0,0,0,.13)',14,x);bx(g,x+34,y+34,w-68,h-68,col,10,y)}bx(g,1880,470,130,330,'#C49A44',13,5);el(g,1945,740,20,28,INK,0,2);li(g,[[1945,560],[1840,560],[1730,572]],60,3);li(g,[[1945,560],[1840,560],[1730,572]],36,3,'#E2BC62');if(n){el(g,1060,330,120,120,'#C49A44',13,7,14);g.save();if(z){g.translate(1060,340);g.scale(-1,1);g.translate(-1060,-340)}g.font=`150px ${fam('Com')}`;g.textAlign='center';g.textBaseline='middle';g.fillStyle=INK;g.fillText(n,1060,340);g.restore()}g.lineWidth=26;g.strokeStyle=INK;g.strokeRect(0,0,2200,1300)});
// створка в перспективе: петля hx, угол th (0 — лицом), z=1 растёт вправо; >0 — край к нам, <0 — от нас
const stvor=(c,im,hx,y0,w,h,th,z=1,gl=.55)=>{const N=70,co=cos(th),si=sin(th);let px=hx;const f=u=>1/(1-si*u*gl);const cy=y0+h/2;for(let i=0;i<N;i++){const u1=(i+1)/N,X=hx+z*w*u1*co*f(u1),k=(f(i/N)+f(u1))/2;const x0=min(px,X),ww=abs(X-px)+1.6;c.drawImage(im,(z>0?i:N-1-i)*im.width/N,0,im.width/N,im.height,x0-.8,cy-h/2*k,ww,h*k);px=X}if(th){const k=f(1);c.save();c.fillStyle=`rgba(16,14,24,${.38*abs(si)})`;put(c,[[hx,y0],[px,cy-h/2*k],[px,cy+h/2*k],[hx,y0+h]]);c.fill();c.lineWidth=15;c.lineJoin='round';c.strokeStyle=INK;c.stroke();c.restore()}return px};
Q2.dveri=(c,A,B,p,T,o={})=>{c.drawImage(p<.5?A:B,0,0);if(p<=0||p>=1)return;const e=lerp(p,sm(p),.7),th=(1-2*e)*PI/2,col=o.col||'#9A5B3C',n=o.n||'';const g=abs(th)/(PI/2);c.fillStyle=`rgba(12,12,22,${.34*(1-g)})`;c.fillRect(0,0,W,H);
 if(p<.5)stvor(c,tekD(col,n,0),-150,-130,2230,1340,min(1.52,th),1,.62);else stvor(c,tekD(o.col2||col,n,1),W+150,-130,2230,1340,max(-1.55,th),-1,.62)};
// ХОЛОДИЛЬНИК ИЗНУТРИ: камера отъезжает на полку, дверца закрылась — погас свет — открылась уже в другом месте
const nutro=(c,T,sv,s=0)=>{const A=sv?'#E3EDEC':'#1B2430',Bq=sv?'#C2D3D6':'#151C26',x0=280,y0=150,x1=1640,y1=915,P=-400,Qx=W+400;
 for(const[p,f,i]of[[[[P,-300],[Qx,-300],[x1,y0],[x0,y0]],Bq,1],[[[P,-300],[x0,y0],[x0,y1],[P,H+300]],A,2],[[[Qx,-300],[x1,y0],[x1,y1],[Qx,H+300]],A,3],[[[P,H+300],[x0,y1],[x1,y1],[Qx,H+300]],Bq,4]])pl(c,p,f,13,i);
 el(c,960,72,120,26,sv?'#FFF0B8':'#2A3340',10,5,12);for(const q of[-1,1])for(const y of[330,640])li(c,[[960+q*700,y],[960+q*840,y+(y-532)*.35]],13,q+y,sv?'#93A9AE':'#2A3340');
 for(let i=0;i<9;i++)li(c,[[x0+40+i*160,y1+14],[x0-250+i*232,H+150]],7,20+i,sv?'#9DB2B6':'#242E3B')};
const eda=c=>{pl(c,[[90,1010],[400,1040],[330,800]],'#F2C84B',13,8);pl(c,[[90,1010],[330,800],[290,776],[60,960]],'#E0AE35',11,18);for(const[x,y,r]of[[300,960,24],[340,1000,15],[250,1000,14]])el(c,x,y,r,r,'#CB9A2B',6,x,9);
 pl(c,[[1500,1046],[1500,770],[1690,770],[1690,1046]],'#F4F1E6',13,9);pl(c,[[1500,770],[1540,690],[1650,690],[1690,770]],'#6C8696',12,10);c.fillStyle='#6C8696';c.fillRect(1508,850,174,70);c.fillStyle='#fff';c.font=`42px ${fam('Sh')}`;c.textAlign='center';c.textBaseline='middle';c.fillText('МОЛОКО',1595,886);
 sh(c,[[1220,1030],[1230,940],[1330,920],[1420,950],[1430,1030]],'#C9D66B',12,11);li(c,[[1290,960],[1310,985]],8,12);sh(c,[[540,1048],[520,960],[560,920],[660,920],[700,960],[680,1048]],'rgba(214,232,232,.92)',12,13);for(const[x,y]of[[570,1000],[612,980],[650,1008],[600,1024]])sh(c,[[x-20,y],[x,y-14],[x+20,y],[x,y+14]],'#7C8451',7,x);bx(c,528,890,164,36,'#B4665A',11,14)};
Q2.holodil=(c,A,B,p,T,o={})=>{if(p<=0||p>=1){c.drawImage(p<=0?A:B,0,0);return}const e=p<.5?sm(p/.22):1-sm((p-.78)/.22),k=exp(lerp(Math.log(W/1360),0,e)),th=p<.5?lerp(1.5,0,Math.pow(clamp((p-.12)/.33),1.7)):lerp(0,1.5,1-Math.pow(1-clamp((p-.56)/.34),1.8)),zak=th<.02,sv=!zak;
 c.save();c.translate(W/2,H/2);c.scale(k,k);c.translate(-960,-lerp(532.5,540,e));c.drawImage(p<.5?A:B,280,150,1360,765);const dv=(1.5-th)/1.5;c.fillStyle=`rgba(14,18,28,${.5*dv})`;c.fillRect(280,150,1360,765);
 if(th<1.49){const im=kesh('hdv',760,430,g=>{g.fillStyle='#D7E2E1';g.fillRect(0,0,760,430);for(const y of[40,170,300]){bx(g,40,y+66,680,46,'#A9C2C9',7,y);for(let i=0;i<6;i++){const n=(y-40)/130,q=n==0?3:(i*3+n*2)%4,x=70+i*108;if(q<3)bx(g,x,y+66-60-q*9,46,62+q*9,['#B4665A','#C49A44','#7C8451'][q],6,x+y),bx(g,x+12,y+66-60-q*9-14,22,16,'#4C566B',5,x);else el(g,x+24,y+44,25,31,i==4?'#D9A982':PAPER,6,x+y,9)}bx(g,40,y+88,680,26,'#C6D6D8',7,y+1)}g.lineWidth=16;g.strokeStyle=INK;g.strokeRect(0,0,760,430)});c.save();c.beginPath();c.rect(280-(280+400),150-450,1360+1360,765+900);c.clip();stvor(c,im,1640,150,1360,765,-th,-1,.42);c.restore();if(zak){c.fillStyle='rgba(12,15,24,.86)';c.fillRect(280,150,1360,765);c.fillStyle='#8FA4A8';c.fillRect(278,150,5,765)}}
 nutro(c,T,sv);c.save();c.translate(0,(1-e)*330);eda(c);c.restore();if(zak){c.save();c.fillStyle='rgba(12,15,24,.80)';c.fillRect(-400,-300,W+800,H+600);c.restore()}c.restore()};
