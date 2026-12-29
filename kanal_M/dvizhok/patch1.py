p='dvizhok/pom.js';t=open(p).read()
old=t[t.index("const room=(c,col"):t.index("const blob=")]
new='''const RC={};
// комната со светом: стена светлее в центре, пол темнее, мягкая виньетка; без пола — круг света и медленные лучи
const room=(c,col,fy=905)=>{const q=C[col]||col,key=q+fy;let r=RC[key];if(!r){r=RC[key]=L.createCanvas(W,H);const b=r.getContext('2d');b.fillStyle=q;b.fillRect(0,0,W,H);let g=b.createRadialGradient(W*.52,H*.4,80,W*.52,H*.45,1080);g.addColorStop(0,'rgba(255,240,205,.23)');g.addColorStop(.55,'rgba(255,240,205,.04)');g.addColorStop(1,'rgba(22,20,40,.27)');b.fillStyle=g;b.fillRect(0,0,W,H);
 if(fy){g=b.createLinearGradient(0,fy,0,H);g.addColorStop(0,'rgba(26,20,34,.26)');g.addColorStop(1,'rgba(26,20,34,.12)');b.fillStyle=g;b.fillRect(0,fy,W,H-fy);b.fillStyle='rgba(255,245,220,.10)';b.fillRect(0,fy-26,W,26)}}
 c.drawImage(r,0,0);if(!fy){c.save();c.translate(W/2,H*.47);c.rotate(L.TT.v*.05);c.fillStyle='rgba(255,246,222,.045)';for(let i=0;i<9;i++){const a=i/9*6.283;c.beginPath();c.moveTo(0,0);c.lineTo(Math.cos(a)*1400,Math.sin(a)*1400);c.lineTo(Math.cos(a+.34)*1400,Math.sin(a+.34)*1400);c.fill()}c.restore()}else{wob(c,-10,fy-26,W+10,fy-26,3,'rgba(20,20,20,.35)',4,2);wob(c,-10,fy,W+10,fy,8,INK,3,3)}};
'''
t=t.replace(old,new)
# окно светит: полоса света на стену и пол, пылинки
t=t.replace("wob(c,x,y-h/2+30,x,y+h/2-30,16,INK,5,1)};\nconst run","""wob(c,x,y-h/2+30,x,y+h/2-30,16,INK,5,1);
 const n_=parseInt(sky.slice(1,3),16)<90,col=n_?'150,180,255':'255,226,160',A=n_?.13:.2;c.save();const g=c.createLinearGradient(x,y,x-w*1.3,H);g.addColorStop(0,`rgba(${col},${A})`);g.addColorStop(1,`rgba(${col},0)`);c.fillStyle=g;c.globalCompositeOperation='screen';c.beginPath();c.moveTo(x-w/2+34,y-h/2+34);c.lineTo(x+w/2-34,y-h/2+34);c.lineTo(x-w*.75,H);c.lineTo(x-w*2.1,H);c.lineTo(x-w/2+34,y+h/2-34);c.fill();
 for(let i=0;i<14;i++){const T=L.TT.v,q=(rnd(i)+T*.035*(1+rnd(i+5)))%1,u=rnd(i+20);c.globalAlpha=.55*Math.sin(q*3.14);c.fillStyle=`rgb(${col})`;c.beginPath();c.arc(x-q*w*1.5+(u-.5)*w*.6+Math.sin(T*.8+i)*14,y+q*(H-y-60)+(u-.5)*90,2+rnd(i+9)*3.4,0,7);c.fill()}c.restore()};
const run""")
t=t.replace("const z=1+clamp((T-t0)/3)*.07;c.save();c.translate(o.x||W/2,H)","const z=1+clamp((T-t0)/3.2)*.12;c.save();c.translate(o.x||W/2,H)")
# карточка главы: огромная цифра за спиной Сёмы, буквы падают по одной
a=t.index("const chap=(c,n,s");b=t.index("const chop=")
t=t[:a]+'''const padT=(c,s,x,y,sz,T,t0,col='#fff')=>{const Ls=s.split('\\n');c.font=`${sz}px ${fam('Com')}`;let j=0;Ls.forEach((l,li)=>{const ch=[...l],m=ch.map(a=>c.measureText(a).width*.84+sz*.03),tw=m.reduce((a,b)=>a+b,0);let px=x-tw/2;ch.forEach((a,i)=>{const t=t0+j*.028;j++;if(a!=' '&&T>=t){c.font=`${sz}px ${fam('Com')}`;const p=clamp((T-t)/.2),q=back(p);text(c,a,px+m[i]/2,y+(li-(Ls.length-1)/2)*sz*1.08-(1-q)*150,sz,T,t,{k:.4+.6*q,rot:(rnd(i+li*9)-.5)*.13,color:col})}px+=m[i]})});L.snd('hit',t0+.05,-1)};
// n за спиной, f рисует героя и вещи, надпись внизу
const chap=(c,n,s,T,t0,col,f)=>{room(c,col,0);const two=s.includes('\\n');const p=back(clamp((T-t0)/.3)),z=1+clamp((T-t0)/4)*.06;L.snd('board',t0+.02,0);c.save();c.globalAlpha=.95;text(c,n,f?1370:W/2,f?400:two?270:310,(f?640:two?320:380),T,t0,{k:Math.max(.01,p)*z,color:Y,rot:f?.04+Math.sin(T*1.3)*.015:undefined});c.restore();if(f)f(c,T,t0);const mx=Math.max(...s.split('\\n').map(q=>q.length));padT(c,s,f?760:W/2,f?(two?800:860):740,Math.min(two?165:190,(f?1500:1780)/mx/.62),T,t0+.3)};
'''+t[b:]
t=t.replace("const CH=(t,n,s,col)=>Q(t,'zoom',(c,T,a)=>chap(c,''+n,s,T,a,col));","const CH=(t,n,s,col,f,tr)=>Q(t,tr||'zoom',(c,T,a)=>chap(c,''+n,s,T,a,col,f));")
t=t.replace('"pz", "q"','"pz", "padT", "q"')
open(p,'w').write(t)
p='dvizhok/render.js';t=open(p).read()
t=t.replace("iris:.34,cut:0}","iris:.34,page:.55,chas:.6,shvab:.62,cut:0}")
# каждый план медленно живёт камерой
t=t.replace("c.save();X[i].f(c,T);c.restore()}","c.save();const x=X[i],e=(X[i+1]||{t:END}).t,p=clamp((T-x.t)/Math.max(1.2,e-x.t));if(x.cam!==0){const z=i%3==2?1.034-.03*p:1.002+.032*p;c.translate(W/2,H/2);c.scale(z,z);c.translate(-W/2,-H/2)}x.f(c,T);c.restore()}")
t=t.replace("else if(k=='iris'){","else if(k=='page'||k=='chas'||k=='shvab')L.TRN(k,c,A,B,p,()=>{draw(A,j-1,T);draw(B,j,T)},T);\n  else if(k=='iris'){")
open(p,'w').write(t)
p='dvizhok/lib.js';t=open(p).read()
t=t.replace("module.exports={createCanvas","""// переходы из предметов: страница (М10), стрелка часов (М09), швабра (М08)
function TRN(k,c,A,B,p,dr,T){dr();const e=io(p);if(k=='page'){c.drawImage(B,0,0);const x=W*(1-e);if(x>2){c.save();c.beginPath();c.rect(0,0,x,H);c.clip();c.drawImage(A,0,0);c.restore();const w=Math.min(x,W*.34*Math.sin(Math.min(1,p*1.05)*3.14)+30);let g=c.createLinearGradient(x,0,x+90,0);g.addColorStop(0,'rgba(0,0,0,.42)');g.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=g;c.fillRect(x,0,90,H);g=c.createLinearGradient(x-w,0,x,0);g.addColorStop(0,'#CFC4AB');g.addColorStop(.25,'#F6EFDF');g.addColorStop(.75,'#EFE6D3');g.addColorStop(1,'#B9AD92');c.fillStyle=g;c.beginPath();c.moveTo(x,-5);c.lineTo(x-w,40*Math.sin(p*3.14)-5);c.lineTo(x-w,H+5);c.lineTo(x,H+5);c.fill();c.lineWidth=9;c.strokeStyle='#141414';c.stroke();for(let i=0;i<13;i++){c.lineWidth=5;c.strokeStyle='rgba(110,100,80,.45)';c.beginPath();c.moveTo(x-w*.82,110+i*74);c.lineTo(x-w*(.2+.1*(i%3)),108+i*74);c.stroke()}}}
 else if(k=='chas'){c.drawImage(A,0,0);const a=e*6.283;c.save();c.beginPath();c.moveTo(W/2,H/2);c.arc(W/2,H/2,1300,-1.571,-1.571+a);c.closePath();c.clip();c.drawImage(B,0,0);c.restore();if(p<.985){c.save();c.translate(W/2,H/2);for(const[an,l,w]of[[0,1150,16],[a,1150,30]]){c.save();c.rotate(an);c.fillStyle='#141414';c.fillRect(-w/2-5,-l,w+10,l);c.fillStyle=an?'#F2C84B':'#EFE6D3';c.fillRect(-w/2+2,-l,w-4,l);c.restore()}c.fillStyle='#141414';c.beginPath();c.arc(0,0,46,0,7);c.fill();c.fillStyle='#E2503A';c.beginPath();c.arc(0,0,30,0,7);c.fill();c.restore()}}
 else{const x=lerp(-420,W+420,e);c.drawImage(A,0,0);c.save();c.beginPath();c.moveTo(-10,-10);for(let i=0;i<=18;i++)c.lineTo(x+Math.sin(i*1.7)*26-60,i*62-10);c.lineTo(-10,H+10);c.closePath();c.clip();c.drawImage(B,0,0);const g=c.createLinearGradient(x-420,0,x-60,0);g.addColorStop(0,'rgba(255,255,255,0)');g.addColorStop(1,'rgba(225,244,250,.55)');c.fillStyle=g;c.fillRect(x-420,0,420,H);c.restore();c.save();c.translate(x,H/2);c.rotate(.06*Math.sin(p*22));c.lineJoin='round';c.fillStyle='#EFE6D3';c.strokeStyle='#141414';c.lineWidth=11;c.beginPath();for(let i=0;i<=20;i++)c.lineTo(-70-Math.abs(Math.sin(i*1.57+p*9))*46,-600+i*60);for(let i=20;i>=0;i--)c.lineTo(70+(i%2)*14,-600+i*60);c.closePath();c.fill();c.stroke();c.lineWidth=6;c.strokeStyle='#A89F8A';for(let i=0;i<21;i++){c.beginPath();c.moveTo(-86,-590+i*60);c.quadraticCurveTo(0,-575+i*60,64,-592+i*60);c.stroke()}c.fillStyle='#6C8696';c.strokeStyle='#141414';c.lineWidth=11;c.beginPath();c.roundRect(62,-150,60,300,14);c.fill();c.stroke();c.fillStyle='#B98545';c.fillRect(118,-20,900,40);c.strokeRect(118,-20,900,40);c.restore();for(let i=0;i<9;i++){const q=(p*3+i/9)%1;c.globalAlpha=(1-q)*.8;c.fillStyle='#E4F5FA';c.beginPath();c.arc(x-120-q*240,rnd(i)*H+q*60,10+rnd(i+3)*16,0,7);c.fill();c.globalAlpha=1}}}
module.exports={TRN,createCanvas""")
t=t.replace("['kv.js','kv2.js','kv3.js','ris.js']","['kv.js','kv2.js','kv3.js','kv4.js','ris.js']")
open(p,'w').write(t)
