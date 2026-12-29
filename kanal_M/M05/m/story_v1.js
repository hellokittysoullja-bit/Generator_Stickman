const Z=require('/home/user/library_M/dvizhok/shapka.js'),L=Z.L;const {W,H,clamp,lerp,io,eo,back,pop,scene,pose,icon,text,rr,box,snd,fam,rnd,words}=L;
const G='#5BB36A',R='#E2503A',Y='#F2C84B',GT='#8FE39B',RT='#FF9A86',INK='#141414',PAPER='#EFE6D3';
const X=Z.X,M=Z.M;M.END=typeof END_=="undefined"?+require("fs").readFileSync(process.env.MD+"/dur.txt","utf8"):END_;const S=(t,tr,f)=>X.push({t,tr,f});
// момент слова: at('рубит',33) — первое слово с таким началом не раньше 33-й секунды
const at=(p,a=0)=>{const q=words.find(w=>w[1]>=a-.02&&w[0].toLowerCase().startsWith(p));if(!q){console.log('НЕТ',p,a);return a}return q[1]};
const C={olive:'#7E8570',red:'#B4665A',teal:'#71857E',mauve:'#9A8698',tan:'#C4A674',blue:'#6C8696',dark:'#4C566B',ochre:'#B0925C',rose:'#A0787C',sage:'#7E9278'};
const wob=(c,x0,y0,x1,y1,lw,col,seed=1,am=2.2)=>{const n=Math.max(3,Math.round(Math.hypot(x1-x0,y1-y0)/70)),f=Math.floor(L.TT.v*6);c.strokeStyle=col;c.lineWidth=lw;c.lineCap=c.lineJoin='round';c.beginPath();for(let i=0;i<=n;i++){const p=i/n,j=(rnd(seed*13+i)-.5)*am*2+(rnd(seed+i*7+f%3*31)-.5)*am*.7;const a=Math.atan2(y1-y0,x1-x0)+1.57;const x=lerp(x0,x1,p)+Math.cos(a)*j,y=lerp(y0,y1,p)+Math.sin(a)*j;i?c.lineTo(x,y):c.moveTo(x,y)}c.stroke()};
const room=Z.room;
const blob=(c,x,y,w,h,seed,fill,lw=8)=>{const f=Math.floor(L.TT.v*6)%3;c.save();c.beginPath();const P=[];const nx=Math.max(2,Math.round(w/130)),ny=Math.max(2,Math.round(h/130));const j=i=>(rnd(seed*17+i)-.5)*8+(rnd(seed+i*5+f*37)-.5)*2;for(let i=0;i<nx;i++)P.push([x-w/2+w*i/nx,y-h/2]);for(let i=0;i<ny;i++)P.push([x+w/2,y-h/2+h*i/ny]);for(let i=0;i<nx;i++)P.push([x+w/2-w*i/nx,y+h/2]);for(let i=0;i<ny;i++)P.push([x-w/2,y+h/2-h*i/ny]);P.forEach((p,i)=>{const a=p[0]+j(i),b=p[1]+j(i+50);i?c.lineTo(a,b):c.moveTo(a,b)});c.closePath();c.fillStyle=fill;c.fill();c.lineJoin='round';c.lineWidth=lw;c.strokeStyle=INK;if(lw)c.stroke();c.restore()};
const ln=(c,s,x,y,sz,col=INK,al='left',f='Sh')=>{c.fillStyle=col;c.font=`${sz}px ${fam(f)}`;c.textAlign=al;c.textBaseline='middle';c.fillText(s,x,y)};
const hw=(c,s,x,y,sz,T,t0,cps=20,col=INK)=>{const n=Math.floor(clamp((T-t0)*cps/s.length)*s.length);if(n>0){snd('marker',t0,-6);ln(c,s.slice(0,n),x,y,sz,col)}};
const strike=(c,x0,y,x1,T,t0,col=R)=>{const p=eo((T-t0)/.22);if(T<t0)return;snd('marker',t0,-2);wob(c,x0,y+4,lerp(x0,x1,p),lerp(y+4,y-6,p),13,col,7,3)};
const cross=(c,x,y,r,T,t0)=>{if(T<t0)return;snd('hit',t0,-4);const p=clamp((T-t0)/.18);wob(c,x-r,y-r,x-r+2*r*clamp(p*2),y-r+2*r*clamp(p*2),22,R,2,4);if(p>.5)wob(c,x+r,y-r,x+r-2*r*(p*2-1),y-r+2*r*(p*2-1),22,R,5,4)};
const arrow=(c,x0,y0,cx,cy,x1,y1,T,t0,col=INK)=>{const p=clamp((T-t0)/.25);if(p<=0)return;snd('whoosh',t0,-9);const B=q=>[(1-q)**2*x0+2*q*(1-q)*cx+q*q*x1,(1-q)**2*y0+2*q*(1-q)*cy+q*q*y1];for(const [lw,cl] of [[26,INK],[13,'#fff']]){c.strokeStyle=cl;c.lineWidth=lw;c.lineCap=c.lineJoin='round';c.beginPath();for(let i=0;i<=20;i++){const b=B(p*i/20);i?c.lineTo(...b):c.moveTo(...b)}if(p>=1){const a=B(.9),an=Math.atan2(y1-a[1],x1-a[0]);for(const d of [2.5,-2.5]){c.moveTo(x1,y1);c.lineTo(x1+Math.cos(an+d)*46,y1+Math.sin(an+d)*46)}}c.stroke()}};
const paper=(c,x,y,w,h,T,t0,f,rot=0)=>box(c,x,y,pop(T,t0,.28,'paper',-2),()=>{c.rotate(rot);c.fillStyle='rgba(15,15,15,.3)';c.fillRect(-w/2+9,-h/2+12,w,h);blob(c,0,0,w,h,w+h,PAPER,8);f&&f()});
// письмо: настоящее окно почты, а не пустой лист
const mail=(c,x,y,k,T,t0,o={})=>box(c,x,y,pop(T,t0,.28,o.s===undefined?'pop':o.s)*k,()=>{c.fillStyle='rgba(15,15,15,.3)';c.fillRect(-440+9,-290+12,880,580);blob(c,0,0,880,580,5,'#F3EEE2',8);c.fillStyle='#6C8696';c.fillRect(-434,-284,868,78);wob(c,-436,-204,436,-204,6,INK,4);ln(c,o.top||'Новое письмо',-400,-244,40,'#fff');['#E2503A','#F2C84B'].forEach((q,i)=>{c.fillStyle=q;c.beginPath();c.arc(395-i*46,-244,15,0,7);c.fill();c.lineWidth=5;c.strokeStyle=INK;c.stroke()});ln(c,o.to||'Кому: Ольга, бухгалтерия',-400,-160,36,'#7a7266');wob(c,-400,-125,400,-125,3,'#b9ae98',6,1);const B=o.lines||['Ольга, добрый день!','Справку получил, спасибо.'];B.forEach((s,i)=>o.type?hw(c,s,-400,-60+i*66,46,T,o.type+i*.45,48):ln(c,s,-400,-60+i*66,46));if(o.btn!==0){rr(c,120,160,280,92,18,o.sent&&T>=o.sent?G:Y,7,INK,0);ln(c,o.sent&&T>=o.sent?'Ушло':'Отправить',260,207,42,INK,'center')}});
const jar=(c,x,y,h,n,T,drop)=>{const im=L.get('c:schet0');if(!im)return;const w=h*im.width/im.height;c.save();c.globalAlpha=.85;c.drawImage(im,x-w/2,y-h,w,h);c.restore();const mac=L.get('c:schet2');const put=(i,fy=0)=>{const col=i%4,row=Math.floor(i/4),s=h*.22;c.save();c.translate(x-w*.27+col*w*.18+(row%2)*w*.05,y-h*.13-row*h*.115-fy);c.rotate((rnd(i+3)-.5)*1.6);c.drawImage(mac,-s/2,-s*.39,s,s*mac.height/mac.width);c.restore()};for(let i=0;i<n;i++)put(i);if(drop!==undefined&&T>=drop-.28){const p=clamp((T-drop+.28)/.28);put(n,(1-p*p)*h*1.5);if(p>=1)snd('dzyn',drop,0)}c.save();c.globalAlpha=.16;c.drawImage(im,x-w/2,y-h,w,h);c.restore();if(drop!==undefined&&T>=drop&&T<drop+.35){const p=(T-drop)/.35;for(let i=0;i<7;i++){const a=-2.8+i*.42,r=h*(.55+.25*p);wob(c,x+Math.cos(a)*r,y-h*.55+Math.sin(a)*r,x+Math.cos(a)*(r+h*.12*(1-p)),y-h*.55+Math.sin(a)*(r+h*.12*(1-p)),9,Y,i,0)}}};
const table=(c,y=850,col='#C99A3F')=>{c.fillStyle=col;c.fillRect(0,y,W,H-y);wob(c,-10,y,W+10,y,9,INK,8,3);c.fillStyle='rgba(0,0,0,.12)';c.fillRect(0,y+46,W,H);wob(c,-10,y+48,W+10,y+48,6,INK,9,3)};
// клубная карта: n кружков, k штампов
const card=(c,x,y,k,n,T,t0,st,o={})=>box(c,x,y,(o.k??pop(T,t0,.28))*k,()=>{c.rotate(o.rot||0);c.fillStyle='rgba(15,15,15,.3)';c.fillRect(-391,-228,800,480);blob(c,0,0,800,480,n,PAPER,9);ln(c,'АВТОМОЙКА',0,-175,56,INK,'center');const cl=n/2;for(let i=0;i<n;i++){const cx=(i%cl-(cl-1)/2)*(700/cl),cy=-35+Math.floor(i/cl)*145;c.beginPath();c.arc(cx,cy,56,0,7);c.fillStyle='#fff8e8';c.fill();c.lineWidth=6;c.strokeStyle=INK;c.setLineDash([14,11]);c.stroke();c.setLineDash([]);const s=st&&st[i];if(s!==undefined&&T>=s){snd('stamp',s,0);const q=1+.7*(1-eo((T-s)/.12));c.save();c.translate(cx,cy);c.rotate((rnd(i+n)-.5)*.5);c.scale(q,q);c.globalAlpha=.92;c.lineWidth=10;c.strokeStyle=R;c.beginPath();c.arc(0,0,47,0,7);c.stroke();wob(c,-20,2,-5,20,12,R,1,1);wob(c,-5,20,24,-20,12,R,2,1);c.restore()}}});
const stampTool=(c,x,y,s,T,t0)=>{const p=clamp((T-t0+.22)/.44);if(p<=0||p>=1)return;const d=Math.abs(p-.5)*2;icon(c,'moyka1',x,y-d*d*330-s*.4,s,T,-9,{s:null})};
const list=(c,x,y,w,h,T,t0,title,it,o={})=>paper(c,x,y,w,h,T,t0,()=>{ln(c,title,-w/2+60,-h/2+80,58);wob(c,-w/2+60,-h/2+122,w/2-60,-h/2+122,5,INK,3,2);it.forEach((q,i)=>{const yy=-h/2+200+i*(o.st||100),xx=-w/2+130;if(T<q.t)return;blob(c,-w/2+84,yy,44,44,i+3,'#fff8e8',6);q.t<=t0+.01?ln(c,q.s,xx,yy,o.sz||54):hw(c,q.s,xx,yy,o.sz||54,T,q.t,o.cps||26);if(q.x&&T>=q.x){c.font=`${o.sz||54}px ${fam('Sh')}`;strike(c,xx-14,yy,xx+c.measureText(q.s).width+14,T,q.x)}if(q.v&&T>=q.v){snd('good',q.v,-2);wob(c,-w/2+70,yy,-w/2+82,yy+16,11,G,1,1);wob(c,-w/2+82,yy+16,-w/2+112,yy-22,11,G,2,1)}if(q.o&&T>=q.o){const p=clamp((T-q.o)/.35);snd('marker',q.o,0);const ww=c.measureText(q.s).width;c.lineWidth=11;c.strokeStyle=R;c.beginPath();c.ellipse(xx+ww/2,yy,ww/2+50,58,-.02,-2,-2+6.7*p);c.stroke()}})},o.rot||0);
const clock=(c,x,y,s,h,m,T,t0)=>box(c,x,y,pop(T,t0),()=>{blob(c,0,0,s*5.3,s*1.6,9,'#23262b',9);ln(c,String(h).padStart(2,'0')+':'+String(m).padStart(2,'0'),0,6,s,Y,'center','Pix')});
const cnt=(c,s,x,y,sz,T,t0,col='#fff')=>box(c,x,y,pop(T,t0),()=>{c.font=`${sz}px ${fam('Pix')}`;c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';c.lineWidth=sz*.34;c.strokeStyle=INK;c.strokeText(s,0,0);c.fillStyle=col;c.fillText(s,0,0)});
const face=Z.face;
const chap=(c,n,s,T,t0,col)=>Z.chap(c,n,s,T,t0,col,M['ch'+n]);
const chop=(c,x,y,h,T,t0,per=.62)=>{const q=((T-t0)%per)/per;pose(c,q<.45?'topor0':'topor1',x,y,h*(q<.45?1:.876),T);if(q>=.45){const p=(q-.45)/.55;snd('chop',t0+Math.floor((T-t0)/per)*per+per*.45,-3);for(let i=0;i<6;i++){const a=-.3-i*.45;c.save();c.translate(x+h*.55+Math.cos(a)*p*150,y-h*.12+Math.sin(a)*p*170+p*p*150);c.rotate(p*6+i);c.fillStyle='#D9B27A';c.fillRect(-11,-6,22,12);c.lineWidth=4;c.strokeStyle=INK;c.strokeRect(-11,-6,22,12);c.restore()}}};
const tree=(c,x,y,s,T,fall)=>{c.save();c.translate(x,y);if(fall&&T>fall){const p=clamp((T-fall)/.4);c.rotate(p*p*1.5);if(p>=1)c.globalAlpha=clamp(1-(T-fall-.4)/.2)}c.lineWidth=9;c.strokeStyle=INK;c.fillStyle='#6A4A36';c.fillRect(-s*.09,-s*.5,s*.18,s*.5);c.strokeRect(-s*.09,-s*.5,s*.18,s*.5);c.fillStyle='#7C8451';c.beginPath();for(let i=0;i<=72;i++){const a=i/72*6.2832,f=Math.floor(T*6)%3,r=s*.33*(1+.022*Math.sin(5*a+1)+.014*Math.sin(9*a+f*.7)+.012*Math.sin(14*a+2));c.lineTo(Math.cos(a)*r,-s*.76+Math.sin(a)*r)}c.closePath();c.fill();c.stroke();c.restore()};
const batt=(c,x,y,k,T,t0,v)=>box(c,x,y,pop(T,t0)*k,()=>{blob(c,0,0,500,240,3,'#F3EEE2',11);blob(c,272,0,40,96,4,'#F3EEE2',11);const w=430*clamp(v);if(w>6){c.fillStyle=v>.5?G:v>.2?Y:R;c.fillRect(-215,-86,w,172)}});
const bars=(c,T,t0,A)=>A.forEach((b,i)=>{const x=b.x,h=b.h*eo((T-b.t)/.5);if(T<b.t)return;snd('whoosh',b.t,-7);blob(c,x,860-h/2,260,Math.max(8,h),i+2,b.c,10);if(h>b.h*.5)text(c,b.v,x,860-h-85,130,T,b.t+.15,{color:b.tc||'#fff'});ln(c,b.n,x,930,50,'#fff','center')});
const sc=(n,T,t0,t1,o)=>c=>scene(c,n,T,t0,t1,o);
const panel=(c,x,w,T,t0,f)=>{const p=eo((T-t0)/.28);if(p<=0)return;c.save();c.translate(0,(1-p)*H);c.beginPath();c.rect(x,0,w,H);c.clip();f();c.restore();if(x>0)wob(c,x,(1-p)*H-10,x,H+10,16,INK,6,3)};
const wave=(c,x,y,w,T,on)=>{for(let i=0;i<22;i++){const h=on?16+Math.abs(Math.sin(T*7+i*1.7)*Math.sin(T*3+i))*70:14;c.fillStyle=Y;c.fillRect(x-w/2+i*w/22,y-h/2,w/36,h)}};
const player=(c,x,y,k,T,t0,left,o={})=>box(c,x,y,pop(T,t0)*k,()=>{c.fillStyle='rgba(15,15,15,.3)';c.fillRect(-191,-338,400,700);rr(c,-200,-350,400,700,46,'#2b2f36',13,INK,0);blob(c,0,-150,290,260,7,C.red,7);ln(c,'КТО УКРАЛ',0,-180,42,'#fff','center');ln(c,'БОРЩ',0,-120,66,Y,'center');wave(c,0,60,290,T,!o.stop);ln(c,'Серия '+(o.ep||1),0,145,38,'#fff','center');ln(c,left,0,200,34,'#b9b9b9','center');c.fillStyle='#fff';c.beginPath();if(o.stop){c.moveTo(-18,245);c.lineTo(26,272);c.lineTo(-18,299)}else{c.rect(-24,245,16,54);c.rect(8,245,16,54)}c.fill()});
const phoneQR=(c,T,t0,t1,o={})=>{const z0=o.z0??1.0,z1=o.z1??1.03;scene(c,'sc_telegram',T,t0,t1,{z0,z1,fx:.9,fy:.5});const p=clamp((T-t0+.2)/(t1-t0+.4)),z=lerp(z0,z1,p),s=Math.max(W/1672,H/941)*z,ox=-(1672*s-W)*.9,oy=-(941*s-H)*.5;c.save();c.translate(ox,oy);c.scale(s,s);const q=L.get('qr');if(o.bot&&T>=o.bot){c.fillStyle='#dfe6e2';c.fillRect(1206,137,363,634);rr(c,1206,137,363,64,0,C.blue,0,INK,0);ln(c,'Кот-напарник',1387,170,36,'#fff','center');const m=(s,y,t,me)=>{if(T<t)return;snd('good',t,-6);const k=pop(T,t,.2,null);box(c,1387,y,k,()=>{rr(c,me?-130:-170,-40,300,80,24,me?'#CFE8C6':'#fff',5,INK,0);ln(c,s,me?20:-20,2,35,INK,'center')})};m('Ты где?',260,o.bot+.1);m('Не могу начать',365,o.bot+.7,1);m('Я рядом',470,o.bot+1.4);m('Давай 2 мин',575,o.bot+2)}else if(q){c.imageSmoothingEnabled=true;c.drawImage(q,1204,240,366,366);ln(c,'@RU_ADHD',1387,672,52,INK,'center')}c.restore()};
const tv=(c,T,t0,t1,o,m='les')=>{const p=clamp((T-t0+.2)/(t1-t0+.4)),z=lerp(o.z0??1.03,o.z1??1.11,p),s=Math.max(W/1672,H/941)*z,ox=-(1672*s-W)*(o.fx??.5),oy=-(941*s-H)*(o.fy??.5);c.save();c.translate(ox,oy);c.scale(s,s);c.beginPath();c.roundRect(TVR[0],TVR[1],TVR[2],TVR[3],16);c.clip();c.translate(TVR[0],TVR[1]);const q=TVR[2]/24,px=(x,y,w,h,col)=>{c.fillStyle=col;c.fillRect(x*q,y*q,w*q+.6,h*q+.6)};const D=TVR[3]/q;px(0,0,24,D,m=='les'?'#9FC3C9':'#C98A6A');px(0,D-6,24,6,m=='les'?'#7FA05A':'#7B5238');if(m=='les'){const k=Math.floor(T*5)%6,sh=Math.floor(T*3)%12;for(let i=0;i<4;i++){const x=i*8-sh%8;px(x+2,D-12,1,6,'#6A4A36');px(x,D-16,5,5,'#4F7A45')}px(9,D-10,3,4,'#23262b');px(9,D-12,3,2,'#23262b');px(12,D-(k<3?13:9),3,1,'#C99A3F');px(15,D-(k<3?14:9),1,2,'#eee');px(1,1,2+Math.floor(T*2)%9,1,Y)}else{px(5,D-10,3,4,'#23262b');px(8,D-11,1,4,'#C99A3F');px(14,D-15,7,9,'#4B5A45');px(12,D-16,4,3,'#4B5A45')}c.fillStyle='rgba(255,255,255,.07)';for(let y=0;y<D;y+=2)c.fillRect(0,y*q,TVR[2],q*.6);c.restore()};
const TVR=[1325,425,193,181];const bgTV=(c,T,t0,t1,o,m)=>{scene(c,'bg_igra',T,t0,t1,o);tv(c,T,t0,t1,o,m)};
const K={};
// ================= М05
const END=266.6,T1=157.0,T2=187.0;
const Mn=v=>{v=Math.max(0,Math.ceil(v-1e-6));return Math.floor(v/60)+':'+String(v%60).padStart(2,'0')};
// настоящие часы в углу: 5:00 минус время ролика; рисуются поверх всех планов (render.js)
const corner=(c,T)=>{const e=(T>25&&T<27)?1+.25*Math.abs(Math.sin((T-25)*6)):1;c.save();c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.translate(150,72);c.scale(e,e);c.fillStyle='#23262b';c.beginPath();c.roundRect(-118,-46,236,92,16);c.fill();c.lineWidth=7;c.strokeStyle=INK;c.stroke();ln(c,Mn(300-T),0,4,50,'#F2EAD6','center','Pix');c.restore()};
const big=(c,x,y,s,v,T,t0,col=Y)=>box(c,x,y,t0===undefined?1:pop(T,t0,.28,'pop',-4),()=>{s*=.68;blob(c,0,0,s*4.5,s*1.75,9,'#23262b',10);ln(c,Mn(v),0,6,s,col,'center','Pix')});
const ticks=(a,b,g=-8)=>{for(let t=a;t<b-.01;t+=1)snd('tick',t,g)};
const TM=(c,T,x,y,s)=>{const v=T2-T;big(c,x,y,s,Math.min(30,v),T,undefined,v<=10?RT:Y)};
// резюме: настоящий документ
const cur=(c,x,y,h,T)=>{if(T%1<.55){c.fillStyle=INK;c.fillRect(x,y-h/2,6,h)}};
const doc=(c,x,y,k,T,t0,f,o={})=>box(c,x,y,(t0===undefined?1:pop(T,t0,.28,'paper',-2))*k,()=>{c.rotate(o.rot||0);c.fillStyle='rgba(15,15,15,.3)';c.fillRect(-391,-488,800,1000);blob(c,0,0,800,1000,7,'#F3EEE2',8);ln(c,'Сёма',-340,-415,76);ln(c,'Резюме',-340,-345,44,'#7a7266');wob(c,-340,-300,o.ph?90:340,-300,5,INK,4,2);f&&f()});
const letter=(c,x,y,s,T,t0)=>{if(T<t0)return;const k=s/500;c.save();c.translate(x,y);c.scale(k,k);ln(c,'Уважаемый жилец!',4,-114,24,INK,'center');for(let i=0;i<3;i++)wob(c,-110+i*8,-84+i*28,110-i*22,-84+i*28,4,'#8d8576',i,1);c.restore()};
const photo=(c,T,t)=>{if(T>=t)icon(c,'veshi5',235,-330,270,T,t,{s:'paper',rot:.04})};
const HALF=(c,o={})=>{ln(c,'Опыт работы',-340,-225,52);ln(c,'Одна и та же контора, 3 года',-340,-155,42,'#4a463f');ln(c,'Навыки',-340,-55,52);ln(c,'Word',-340,15,42,'#4a463f');if(!o.noDisk)ln(c,'Умею пользоваться дискетой',-340,80,42,'#4a463f')};
const people=(c,n,x,h,T,at)=>pose(c,'lyudi'+n,x,1000,h,T,{at});
const note=(c,x,y,w,h,s,T,t,o={})=>box(c,x,y,pop(T,t,.24,o.s===undefined?'paper':o.s,-3),()=>{c.rotate(o.rot||0);c.fillStyle='rgba(15,15,15,.3)';c.fillRect(-w/2+8,-h/2+11,w,h);blob(c,0,0,w,h,s.length+3,o.col||PAPER,8);s.split('\n').forEach((q,i,a)=>ln(c,q,0,(i-(a.length-1)/2)*(o.sz||60)*1.15,o.sz||60,INK,'center'))});
const phone=(c,x,y,k,T,t0,f)=>box(c,x,y,(t0===undefined?1:pop(T,t0))*k,()=>{rr(c,-250,-450,500,900,60,'#2b2e33',10,INK);c.save();c.beginPath();c.roundRect(-222,-400,444,790,24);c.fillStyle='#F3EEE2';c.fill();c.clip();f();c.restore()});
const Sc=(t,tr,n,t1,o,g)=>S(t,tr,(c,T)=>{scene(c,n,T,t,t1,o||{});g&&g(c,T)});
const STEPS=['Понять','Открыть','Начать','Записать'];
const steps=(c,T,ts,y,upto=4)=>STEPS.forEach((s,i)=>{if(i<upto)box(c,330+i*420,y,pop(T,ts[i],.24,'pop',-2),()=>{c.rotate((i%2?1:-1)*.02);blob(c,0,0,360,400,i+2,PAPER,9);ln(c,''+(i+1),0,-60,190,INK,'center','Com');ln(c,s,0,115,62,INK,'center')})});

// --- начало
S(0,'white',(c,T)=>{room(c,'ochre');pose(c,'spor0',1230,1010,900,T);text(c,'ЭТО СЁМА',470,470,155,T,-.3)});
Sc(1.35,'zoom','sc_spor',3.1,{z0:1.02,z1:1.12,fx:.8,fy:.5},(c,T)=>text(c,'СПОРИМ?',370,470,145,T,2.1,{color:Y,s:'hit'}));
S(3.08,'L',(c,T)=>{room(c,'mauve');people(c,0,400,760,T,3.0);people(c,1,980,720,T,4.3);people(c,3,1530,770,T,5.2);[['К врачу',400,3.7],['Сессия',980,4.6],['Ответить тёте',1530,5.5]].forEach(([s,x,t],i)=>note(c,x,170,i==2?460:330,100,s,T,t,{sz:48,s:null}))});
S(6.68,'cut',(c,T)=>{face(c,'lica0','tan',T,6.7,{x:1280});big(c,470,520,230,300,T,7.9)});
S(9.85,'R',(c,T)=>{room(c,'rose');pose(c,'spor1',1300,1010,880,T);text(c,'ПАЧКА\nПЕЛЬМЕНЕЙ',530,500,140,T,10.8)});
Sc(12.12,'iris','sc_chetyre_mesyaca',14.7,{z0:1.02,z1:1.12,fx:.9,fy:.5},(c,T)=>text(c,'4 МЕСЯЦА',370,470,125,T,12.6,{s:'hit'}));
S(14.65,'L',(c,T)=>{face(c,'lica1','teal',T,14.7,{x:1400,h:900});phone(c,520,560,.98,T,14.85,()=>{ln(c,'Банк',0,-345,46,'#7a7266','center');ln(c,'На карте',0,-150,50,'#7a7266','center');ln(c,'312 ₽',0,-50,130,INK,'center');ln(c,'Аренда через 6 дней',0,95,33,R,'center')})});
S(16.35,'L',(c,T)=>{room(c,'dark');panel(c,0,W/2,T,16.3,()=>{room(c,'red');pose(c,'rabota0',470,1000,720,T);text(c,'СЁМА',470,200,110,T,16.7)});panel(c,W/2,W/2,T,17.3,()=>{c.fillStyle=C.sage;c.fillRect(W/2,0,W,H);wob(c,W/2,905,W+10,905,8,INK,3,3);pose(c,'lyudi3',1440,1000,720,T);text(c,'ТЫ',1440,180,110,T,18.6)})});
Sc(18.95,'zoom','sc_rezume_gotovo',20.9,{z0:1.02,z1:1.1,fx:.9},(c,T)=>text(c,'2 ДНЯ',360,470,160,T,19.9,{color:GT,s:'good'}));
S(20.88,'U',(c,T)=>{room(c,'sage',0);steps(c,T,[20.9,21.4,22.1,22.45],560)});
S(24.65,'R',(c,T)=>{room(c,'blue');pose(c,'spor3',1330,1010,880,T);arrow(c,640,560,330,520,190,170,T,25.1);big(c,760,640,170,300-T,T,24.7)});
// --- выбор
S(28.05,'zoom',(c,T)=>{room(c,'red',0);text(c,'ВЫБЕРИ ДЕЛО',W/2,540,230,T,28.03,{s:'board'})});
{const A=['Позвонить врачу','Диплом','Налоги','Ответить тёте','Балкон','Загранпаспорт','Лампочка в коридоре','Страховка','Шкаф','Письмо в ЖЭК'],B=['Резюме','Зубной','Вернуть дрель','Фото разобрать','Стирка','Английский','Кран капает','Отписки','Ключи сделать','Коту к ветеринару'];
S(30.0,'L',(c,T)=>{room(c,'teal',0);const z=1+clamp((T-30)/2.8)*.05;c.save();c.translate(W/2,H/2);c.scale(z,z);paper(c,110,10,1400,960,T,30.0,()=>{A.forEach((s,i)=>ln(c,s,-640,-400+i*88,54));B.forEach((s,i)=>ln(c,s,90,-400+i*88,54));if(T>=30.5){snd('marker',30.5,0);const p=clamp((T-30.5)/.4);c.strokeStyle=R;c.lineWidth=13;c.lineCap='round';c.beginPath();for(let i=0;i<=40*p;i++){const a=-2+i/40*6.6;c.lineTo(-430+Math.cos(a)*(285+i*.4),-400+Math.sin(a)*(50+i*.2))}c.stroke()}});c.restore()})}
S(32.75,'cut',(c,T)=>{face(c,'lica1','mauve',T,32.8,{x:1240});text(c,'НЕПРИЯТНО\nВСПОМИНАТЬ',440,520,100,T,34.7)});
S(36.25,'L',(c,T)=>{room(c,'tan');pose(c,'spor2',1380,1010,880,T);text(c,'СКАЖИ\nВСЛУХ',560,500,210,T,36.35)});
S(39.6,'cut',(c,T)=>{room(c,'tan');const z=1.6+clamp((T-39.6)/2.7)*.12;c.save();c.translate(W/2,320);c.scale(z,z);pose(c,'spor3',60,760,880,T,{ground:0});c.restore();ticks(39.6,42.2,-6)});
// --- 1
S(42.33,'zoom',(c,T)=>chap(c,'1','ЧТО ТЕБЕ\nМЕШАЕТ',T,42.33,'dark'));
S(45.0,'L',(c,T)=>{face(c,'lica2','sage',T,45,{x:1250});text(c,'ПОЧЕМУ?',450,520,150,T,46.1)});
S(47.98,'R',(c,T)=>{room(c,'teal');pose(c,'zavtra3',W/2,1010,860,T)});
S(50.2,'cut',(c,T)=>{room(c,'ochre');pose(c,'boitsya3',860,1010,880,T);text(c,'ТАК, А ЧТО\nУ НАС С…',1500,250,100,T,51.0)});
Sc(52.05,'L','sc_holod',53.8,{z0:1.02,z1:1.12,fx:.9,fy:.6});
S(53.75,'R',(c,T)=>{scene(c,'bg_kuhnya_holod',T,53.75,55.1,{z0:1.05,z1:1.08,fx:1});pose(c,'otvlek2',840,1010,800,T)});
S(55.05,'cut',(c,T)=>{face(c,'lica3','teal',T,55,{x:1250});text(c,'ЛЕНЬ?',500,520,210,T,55.9)});
S(56.88,'zoom',(c,T)=>{room(c,'rose');pose(c,'boitsya0',1180,1010,880,T);text(c,'БОИТСЯ',420,480,140,T,58.1,{s:'hit'})});
Sc(59.08,'L','sc_ofis',61.5,{z0:1.02,z1:1.12,fx:.8},(c,T)=>text(c,'3 ГОДА',330,470,140,T,59.4));
S(61.48,'R',(c,T)=>{room(c,'red',0);doc(c,W/2,690,1.3,T,61.5,()=>{ln(c,'Опыт работы',-340,-225,52);const s='Работал.',t=62.5;hw(c,s,-340,-150,46,T,t,9);cur(c,-340+(T>t?clamp((T-t)*9/8)*205:0)+10,-150,50,T)})});
S(64.47,'U',(c,T)=>{room(c,'mauve',0);icon(c,'dela0',380,380,360,T,64.6);icon(c,'dela2',950,380,390,T,64.95);icon(c,'dela4',1540,390,370,T,65.3);icon(c,'dela5',640,800,380,T,65.65);icon(c,'veshi4',1270,800,380,T,66.0);if(T>66.2){wob(c,1270,802,1270,742,9,INK,2,.5);wob(c,1270,802,1312,822,9,INK,3,.5)}});
Sc(66.88,'L','sc_vrach',68.9,{z0:1.02,z1:1.1,fx:.8});
S(68.85,'cut',(c,T)=>{room(c,'blue');people(c,0,1430,850,T);phone(c,640,560,1,T,68.85,()=>{ln(c,'Поликлиника',0,-330,56,INK,'center');ln(c,'регистратура',0,-268,38,'#7a7266','center');c.fillStyle=G;c.beginPath();c.arc(0,210,92,0,7);c.fill();c.lineWidth=8;c.strokeStyle=INK;c.stroke();ln(c,'Вызов',0,212,46,'#fff','center');ln(c,'набрано 9 раз,',0,-110,36,'#7a7266','center');ln(c,'ни разу не нажато',0,-55,36,'#7a7266','center')})});
Sc(70.75,'R','sc_uchebnik',72.4,{z0:1.02,z1:1.08,fx:.8});
S(72.35,'cut',(c,T)=>{room(c,'sage',0);paper(c,W/2,550,1300,860,T,72.35,()=>{ln(c,'Лекции',-560,-340,76);for(let i=0;i<14;i++){const x=-500+(i%7)*167,y=-130+Math.floor(i/7)*260;blob(c,x,y,135,150,i,'#fff8e8',6);ln(c,''+(i+1),x,y-35,46,'#7a7266','center');if(i<3){wob(c,x-28,y+28,x-6,y+50,13,G,i,1);wob(c,x-6,y+50,x+34,y+4,13,G,i+3,1)}else{const t=72.6+(i-3)*.09;if(T>=t){snd('tick',t,-4);wob(c,x-26,y+4,x+26,y+50,13,R,i,1);wob(c,x+26,y+4,x-26,y+50,13,R,i+3,1)}}}})});
Sc(74.35,'L','sc_lezhit',77.8,{z0:1.02,z1:1.12,fx:.8},(c,T)=>text(c,'ВРОДЕ ЛЕНЬ',330,420,100,T,76.0));
const FR=(c,T,z)=>{const s='Я не начинаю, потому что боюсь, что…';c.save();c.translate(W/2,H/2);c.scale(z,z);c.translate(-W/2,-H/2);paper(c,W/2,560,1560,620,T,78.0,()=>{const wt=[['Я ',80.2],['не ',80.3],['начинаю, ',80.5],['потому ',81.2],['что',81.5]],w2=[['боюсь, ',81.7],['что… ',82.4]];c.font=`92px ${fam('Sh')}`;let x=-700;for(const [q,t] of wt){if(T>=t)ln(c,q,x,-150,92);c.font=`92px ${fam('Sh')}`;x+=c.measureText(q).width}x=-700;for(const [q,t] of w2){if(T>=t)ln(c,q,x,-20,92);c.font=`92px ${fam('Sh')}`;if(T>=t)x+=c.measureText(q).width}wob(c,-700,160,700,160,5,'#b9ae98',5,2);if(T>78.2&&T<80.2)cur(c,-696,-150,96,T);if(T>82.4)cur(c,x+8,-20,96,T)});c.restore()};
S(77.8,'zoom',(c,T)=>{room(c,'dark',0);if(T<80.1)text(c,'ЗАКОНЧИ ФРАЗУ',W/2,150,130,T,77.75);FR(c,T,1)});
S(84.6,'cut',(c,T)=>{room(c,'dark',0);FR(c,T,1.06+clamp((T-84.6)/4)*.05);ticks(84.6,88,-9);[['…не получится',400,890,85.0],['…будут ругать',980,960,86.0],['…уже поздно',1540,890,87.0]].forEach(([s,x,y,t],i)=>note(c,x,y,480,110,s,T,t,{sz:56,s:null,rot:(i-1)*.03,col:'#d9cfb9'}))});
S(89.05,'L',(c,T)=>{room(c,'teal',0);[['Страшно',88.95],['Неприятно',90.3],['Скучно',91.2]].forEach(([s,t],i)=>{const x=360+i*600;note(c,x,500,500,420,s,T,t,{sz:80,rot:(i-1)*.03});const q=92.2+i*.12;if(T>=q){snd('good',q,-4);const p=clamp((T-q)/.2);wob(c,x-70,640,x-25,680,20,G,i,2);if(p>.4)wob(c,x-25,680,x+75,590,20,G,i+4,2)}})});
// --- 2
S(93.15,'zoom',(c,T)=>chap(c,'2','ОТКРОЙ',T,93.15,'rose'));
S(95.05,'L',(c,T)=>{room(c,'blue',0);icon(c,T<95.6?'dela0':'dela1',W/2,560,T<95.6?620:760,T,95.0,{s:null});letter(c,W/2,560,760,T,95.7);snd('paper',95.6,3)});
S(96.72,'R',(c,T)=>{scene(c,'bg_stol_utro',T,96.7,99.5,{z0:1.02,z1:1.02});const p=(T-96.7)/2.8;pose(c,'zavtra2',lerp(120,1050,p),1015-Math.abs(Math.sin(T*6))*9,640,T);if(T>98.4)text(c,'НЕ СЕГОДНЯ',900,240,110,T,98.5)});
S(99.45,'cut',(c,T)=>{face(c,'lica1','mauve',T,99.5,{x:460,h:900});doc(c,1330,590,.95,T,99.8,()=>{const L=['Ничего не умеет','Нигде не работал','Просьба не звонить'];L.forEach((s,i)=>{const t=100.3+i*.35;if(T>=t)ln(c,s,-340,-200+i*110,62,R)})},{rot:.04})});
S(101.88,'L',(c,T)=>{room(c,'ochre');pose(c,'boitsya1',W/2,1010,880,T)});
S(102.78,'cut',(c,T)=>{room(c,'dark',0);const z=1+clamp((T-102.8)/3)*.06;c.save();c.translate(W/2,540);c.scale(z,z);doc(c,0,80,1.12,T,102.8,()=>{HALF(c);photo(c,T,104.3)},{ph:1});c.restore();if(T>104.9)arrow(c,1640,640,1620,420,1385,330,T,104.95)});
Sc(105.95,'R','sc_otkryl',109.6,{z0:1.02,z1:1.14,fx:.8},(c,T)=>text(c,'РАБОТЫ МНОГО',380,420,82,T,106.4),0);
S(109.55,'L',(c,T)=>{face(c,'lica3','sage',T,109.6)});
S(111.4,'cut',(c,T)=>{room(c,'red',0);icon(c,'dela0',W/2,560,560,T,111.4,{s:null});[['штраф?',400,300,112.0],['суд?',1520,300,112.4],['выселяют?',420,850,112.75],['тётя умерла?',1500,850,113.1]].slice(0,3).forEach(([s,x,y,t],i)=>text(c,s.toUpperCase(),x,y,110,T,t,{color:i==1?Y:'#fff'}))});
S(114.1,'zoom',(c,T)=>{room(c,'mauve',0);c.save();c.translate(360,560);c.scale(.62,.62);doc(c,0,0,1,T,114.05,()=>{HALF(c);photo(c,99,0)},{ph:1});c.restore();icon(c,'dela1',960,560,500,T,115.5);letter(c,960,560,500,T,115.75);icon(c,'dela3',1550,570,560,T,116.2)});
Sc(118.45,'L','sc_komnata',121,{z0:1.02,z1:1.12,fx:.8});
S(120.95,'cut',(c,T)=>{room(c,'tan');pose(c,'boitsya2',1250,1010,900,T);text(c,'ПРОСТО\nСМОТРИШЬ',480,490,140,T,121.7)});
S(123.05,'R',(c,T)=>{room(c,'teal');people(c,3,1420,870,T);phone(c,640,560,1,T,123.7,()=>{c.fillStyle='#23262b';c.fillRect(-222,-400,444,790);const on=T<125.3;c.fillStyle=C.ochre;c.fillRect(-222,-190,444,250);if(on){c.fillStyle='#fff';c.beginPath();c.moveTo(-40,-120);c.lineTo(60,-65);c.lineTo(-40,-10);c.fill()}else{snd('tick',125.3,0);c.fillStyle='#fff';c.fillRect(-50,-120,34,110);c.fillRect(16,-120,34,110)}ln(c,'Спорим, ты перестанешь',-200,100,25,'#fff');ln(c,'откладывать за 5 минут?',-200,136,25,'#fff')})});
const CD=(c,T,x=1500)=>{const v=139.0-T,n=Math.min(10,Math.ceil(v));const q=clamp((Math.ceil(v)-v)/.18);text(c,''+n,x,500,520,T,0,{k:1.12-.12*q,color:n<=3?RT:Y,rot:0,s:null})};
S(127.65,'L',(c,T)=>{room(c,'dark');pose(c,'boitsya0',620,1010,880,T);text(c,T<128.97?'10 СЕКУНД':'',1430,480,150,T,128.2);if(T>=128.97)CD(c,T);ticks(129,139,-3)});
S(132.3,'cut',(c,T)=>{room(c,'dark');pose(c,'boitsya1',620,1010,880,T);CD(c,T);snd('paper',132.3,2)});
S(135.7,'cut',(c,T)=>{room(c,'dark');pose(c,'boitsya2',620,1010,900,T);CD(c,T)});
// --- 3
S(138.98,'zoom',(c,T)=>chap(c,'3','НАЧНИ',T,138.98,'red'));
Sc(140.9,'L','sc_lapy',142.7,{z0:1.02,z1:1.1,fx:.9,fy:.6});
S(142.68,'cut',(c,T)=>{room(c,'dark',0);const z=1+clamp((T-143.4)/2)*.06;c.save();c.translate(W/2,540);c.scale(z,z);big(c,0,0,360,30,T,142.7);c.restore()});
S(145.05,'L',(c,T)=>{room(c,'sage');pose(c,'rabota3',1250,1010,820,T);text(c,'ДОДЕЛЫВАТЬ\nНЕ НАДО',430,490,105,T,146.0)});
S(148.35,'R',(c,T)=>{room(c,'mauve',0);paper(c,W/2,560,1500,460,T,148.35,()=>{ln(c,'Диплом. Введение',-680,-150,50,'#7a7266');hw(c,'В этой работе мы рассмотрим',-680,-10,82,T,148.55,30);})});
S(149.95,'cut',(c,T)=>{room(c,'blue',0);paper(c,W/2,560,1300,560,T,149.95,()=>{ln(c,'Регистратура',-570,-150,84);ln(c,'пн–пт с 8 до 20',-570,-50,56,'#7a7266');ln(c,'доб. 104',-570,90,110,INK);wob(c,-570,165,-110,165,12,R,3,2)})});
S(151.2,'cut',(c,T)=>{room(c,'ochre');people(c,2,W/2+((T-151.2)*90),880,T)});
S(153.25,'L',(c,T)=>{room(c,'teal',0);paper(c,W/2,560,1500,460,T,153.25,()=>{ln(c,'отвечал за отчоты',-640,-60,110);if(T>=154.6){c.font=`110px ${fam('Sh')}`;const a=-640+c.measureText('отвечал за ').width,b=a+c.measureText('отчоты').width;strike(c,a-8,-60,b+8,T,154.6);hw(c,'отчёты',a,90,110,T,154.75,22,'#3E7F55')}})});
const RB=(z0,z1,a,b)=>(c,T)=>{scene(c,'sc_rabota',T,a,b,{z0,z1,fx:0,fy:.7});TM(c,T,1360,430,230)};
S(155.75,'R',(c,T)=>{scene(c,'sc_rabota',T,155.8,161.4,{z0:1.02,z1:1.1,fx:0,fy:.7});TM(c,T,1360,430,230);ticks(T1,T2,-7)});
S(161.4,'cut',(c,T)=>{room(c,'dark',0);doc(c,750,640,1.12,T,undefined,()=>{HALF(c,{noDisk:1});const s='Умею пользоваться дискетой',n=Math.round(s.length*(1-clamp((T-163.0)/1.5)));if(n>0)ln(c,s.slice(0,n),-340,80,42,'#4a463f');c.font=`42px ${fam('Sh')}`;cur(c,-336+c.measureText(s.slice(0,n)).width,80,46,T);photo(c,99,0);if(T>163&&T<164.6)snd('type',163.0,-3)},{ph:1});TM(c,T,1555,330,190);icon(c,'veshi1',1555,780,360,T,163.9)});
S(165.6,'cut',(c,T)=>{scene(c,'sc_lapy',T,165.6,169,{z0:1.02,z1:1.08,fx:1,fy:.4});TM(c,T,480,480,190)});
S(168.8,'cut',(c,T)=>{room(c,'sage');people(c,2,1350,870,T);TM(c,T,560,480,220)});
S(171.95,'cut',(c,T)=>{room(c,'rose');pose(c,'rabota1',1330,1010,840,T);TM(c,T,560,430,230);text(c,'ПОЛОВИНА',560,730,130,T,172.1)});
S(174.35,'cut',(c,T)=>{room(c,'ochre');pose(c,'rabota2',1330,1010,820,T);TM(c,T,560,480,230)});
S(177.2,'cut',(c,T)=>{room(c,'dark',0);doc(c,750,640,1.12,T,undefined,()=>{HALF(c,{noDisk:1});hw(c,'Делаю отчёты вовремя',-340,80,42,T,177.7,9);hw(c,'(почти)',-340,145,42,T,180.3,9,'#7a7266');photo(c,99,0)},{ph:1});TM(c,T,1555,430,190)});
S(181.6,'cut',(c,T)=>{scene(c,'sc_rabota',T,181.6,184.4,{z0:1.2,z1:1.26,fx:0,fy:.6});TM(c,T,1490,430,220)});
S(184.3,'cut',(c,T)=>{room(c,'blue');pose(c,'rabota0',1330,1010,840,T);TM(c,T,560,480,260)});
S(187.0,'white',(c,T)=>{room(c,'tan');pose(c,'rabota3',1300,1010,840,T);text(c,'ВСЁ',520,480,330,T,187.05,{color:GT,s:null});snd('dzyn',187.02,2);snd('dzyn',187.35,0)});
// --- телеграм
S(189.68,'L',(c,T)=>{room(c,'mauve');pose(c,'boitsya3',1100,1010,880,T);text(c,'ЗА ЧТО\nВЗЯТЬСЯ?',420,480,130,T,192.6)});
S(193.95,'zoom',(c,T)=>{room(c,'red');const k=pop(T,194.05,.3,'hit');box(c,1180,470,k,()=>{blob(c,0,0,1280,840,4,PAPER,12);ln(c,'РЕМОНТ',0,0,230,INK,'center','Com')});pose(c,'spor2',250,1010,430,T)});
{const Q=['Замерить стену','Выбрать цвет','Купить валик','Снять обои','Позвать друга','Проветрить'];S(196.35,'cut',(c,T)=>{room(c,'red');pose(c,'spor2',250,1010,430,T);const p=eo((T-196.6)/.4);if(T>=196.6)snd('chop',196.6,2);Q.forEach((s,i)=>{const x=1180+((i%2)-.5)*(640+60*p),y=470+(Math.floor(i/3+.01),Math.floor(i/2)-1)*(280+26*p);c.save();c.translate(x,y);c.rotate((rnd(i+4)-.5)*.06*p);blob(c,0,0,640,280,i+2,PAPER,10);if(p>.3)ln(c,s,0,0,70,INK,'center');c.restore()})})}
const PH=(c,T,t0,t1,chat)=>{const z0=1,z1=1.03;scene(c,'sc_telegram',T,t0,t1,{z0,z1,fx:.9,fy:.5});const p=clamp((T-t0+.2)/(t1-t0+.4)),z=lerp(z0,z1,p),s=Math.max(W/1672,H/941)*z;c.save();c.translate(-(1672*s-W)*.9,-(941*s-H)*.5);c.scale(s,s);if(chat){c.fillStyle='#dfe6e2';c.fillRect(1206,137,363,634);c.fillStyle=C.blue;c.fillRect(1206,137,363,64);ln(c,'Кот Напарник',1387,170,36,'#fff','center');chat.forEach(([q,y,t,me])=>{if(T<t)return;snd('good',t,-7);box(c,1387,y,pop(T,t,.2,null),()=>{rr(c,me?-130:-170,-40,300,80,24,me?'#CFE8C6':'#fff',5,INK,0);ln(c,q,me?20:-20,2,33,INK,'center')})})}else{const q=L.get('qr');if(q)c.drawImage(q,1204,240,366,366);ln(c,'@RU_ADHD',1387,672,52,INK,'center')}c.restore()};
S(198.05,'L',(c,T)=>{PH(c,T,198,200.7);text(c,'БОТ\nВ TELEGRAM',330,330,84,T,199.9)});
S(200.65,'cut',(c,T)=>PH(c,T,200.7,204.6,[['Что висит?',270,200.75],['Диплом',375,201.5,1],['Открой файл',500,202.7],['Впиши тему',605,203.6]]));
S(204.55,'cut',(c,T)=>{PH(c,T,204.6,207.1);text(c,'ССЫЛКА\nВ ОПИСАНИИ',320,330,84,T,204.7)});
// --- 4
S(207.05,'zoom',(c,T)=>chap(c,'4','ЗАПИШИ,\nЧТО ДАЛЬШЕ',T,207.05,'sage'));
S(209.0,'L',(c,T)=>{room(c,'ochre',0);paper(c,W/2,560,1200,880,T,209,()=>{ln(c,'Январь',0,-350,84,INK,'center');for(let i=0;i<31;i++){const x=-480+(i%7)*160,y=-215+Math.floor(i/7)*130;ln(c,''+(i+1),x,y,56,'#7a7266','center');const t=209.25+i*.035;if(T>=t){if(i%4==0)snd('tick',t,-6);wob(c,x-42,y+30,x+42,y-30,9,R,i,2)}}})});
S(210.88,'R',(c,T)=>{room(c,'teal');pose(c,'zavtra0',W/2,1010,880,T)});
S(212.75,'cut',(c,T)=>{scene(c,'bg_stol_utro',T,212.8,215.6,{z0:1.05,z1:1.05,fy:1});pose(c,'zavtra2',860,1015,680,T);text(c,'И ЧТО Я ХОТЕЛ?',1000,220,120,T,214.0)});
Sc(215.55,'L','sc_snova_chitaet',219.6,{z0:1.02,z1:1.16,fx:.9},(c,T)=>text(c,'ЧИТАЕТ\nЗАНОВО',340,440,115,T,216.3));
S(219.55,'zoom',(c,T)=>{room(c,'blue');pose(c,'zavtra1',1330,1010,900,T);text(c,'1 СТРОЧКА',500,480,150,T,221.2)});
S(222.05,'cut',(c,T)=>{room(c,'mauve',0);paper(c,W/2,560,1500,480,T,222.05,()=>{ln(c,'Дальше:',-660,-120,92,'#7a7266');hw(c,'вспомнить год, когда',-660,10,92,T,223.2,26);hw(c,'устроился на первую работу',-660,130,84,T,224.1,26)})});
Sc(226.4,'cut','sc_pervaya_rabota',228,{z0:1.05,z1:1.15,fx:.6,fy:.4});
S(227.9,'L',(c,T)=>{room(c,'ochre');pose(c,'zavtra3',620,1010,840,T);note(c,1370,430,880,270,'вспомнить год, когда\nустроился',T,229.4,{sz:64,rot:.03})});
S(231.85,'R',(c,T)=>{room(c,'rose');people(c,3,1300,880,T);text(c,'ТВОЯ\nСТРОЧКА',500,490,170,T,232.7)});
S(234.55,'zoom',(c,T)=>{room(c,'dark',0);const z=1+clamp((T-234.6)/6.4)*.08;c.save();c.translate(W/2,540);c.scale(z,z);phone(c,0,20,1.12,T,234.6,()=>{ln(c,'Заметки',-190,-340,44,'#7a7266');wob(c,-190,-300,190,-300,4,'#b9ae98',3,1);hw(c,'Дальше я…',-190,-220,62,T,235.3,14);if(T>236.1){c.font=`62px ${fam('Sh')}`;cur(c,-184+c.measureText('Дальше я…').width,-220,64,T)}ln(c,'вчера',-190,-60,34,'#a59c8c');ln(c,'хлеб, батарейки',-190,-5,36,'#7a7266');wob(c,-190,45,190,45,3,'#cfc6b6',4,1);ln(c,'12 декабря',-190,100,34,'#a59c8c');ln(c,'код домофона 45',-190,155,36,'#7a7266');wob(c,-190,205,190,205,3,'#cfc6b6',5,1)});c.restore();ticks(237,241,-9)});
// --- конец
S(241.02,'L',(c,T)=>{room(c,'sage',0);doc(c,W/2,680,1.25,T,241.05,()=>{HALF(c,{noDisk:1});ln(c,'Делаю отчёты вовремя',-340,80,42,'#4a463f');ln(c,'(почти)',-340,145,42,'#7a7266');photo(c,99,0)},{ph:1});});
S(244.55,'R',(c,T)=>{room(c,'red',0);wob(c,-10,210,W+10,250,9,INK,3,3);const a=Math.sin(T*2.2)*.09;[[420,'Резюме'],[980,'Диплом'],[1530,'Врач']].forEach(([x,s],i)=>{c.save();c.translate(x,212+x*.02);c.rotate(a*(i%2?-1:1));blob(c,0,210,360,380,i+3,PAPER,9);ln(c,s,0,215,76,INK,'center');c.fillStyle='#B0925C';c.fillRect(-14,-30,28,80);c.lineWidth=6;c.strokeStyle=INK;c.strokeRect(-14,-30,28,80);c.restore()});text(c,'ПРОСТО ВИСЕЛО',W/2,860,130,T,245.6)});
S(246.8,'cut',(c,T)=>{face(c,'lica3','tan',T,246.8,{x:1260});text(c,'НАВСЕГДА\nНЕ ВЫЙДЕТ',430,500,110,T,248.6)});
Sc(250.25,'L','sc_utro',252.7,{z0:1.02,z1:1.1,fx:.7},(c,T)=>text(c,'ЗАВТРА',420,330,150,T,250.4));
S(252.65,'R',(c,T)=>{room(c,'sage',0);steps(c,T,[252.8,253.1,253.4,253.7],520);text(c,'ЕЩЁ РАЗ',W/2,900,150,T,254.5)});
Sc(255.4,'cut','sc_rezume_gotovo',257.9,{z0:1.2,z1:1.28,fx:1,fy:.7});
S(257.85,'L',(c,T)=>{room(c,'blue',0);paper(c,W/2,560,1500,480,T,257.9,()=>{c.fillStyle=C.mauve;c.beginPath();c.arc(-630,-120,62,0,7);c.fill();c.lineWidth=7;c.strokeStyle=INK;c.stroke();ln(c,'Т',-630,-117,64,'#fff','center');ln(c,'Ты',-540,-150,48,'#7a7266');hw(c,'Записаться к зубному',-540,-50,88,T,258.2,24);if(T>259.2)hw(c,'с октября',-540,70,88,T,259.25,22)})});
Sc(260.25,'R','sc_prosporil',END,{z0:1.02,z1:1.22,fx:.85,fy:.4},(c,T)=>{if(T>262.8)text(c,'СЁМА ПРОСПОРИЛ',390,600,76,T,263.4);const f=clamp((T-(END-.6))/.6);if(f>0){c.fillStyle=`rgba(20,20,20,${f})`;c.fillRect(0,0,W,H)}});
X.sort((a,b)=>a.t-b.t);
module.exports={X,END,corner};
