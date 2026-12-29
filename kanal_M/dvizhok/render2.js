// СБОРЩИК 2 — замена render.js: те же режимы и тот же story.js, старые переходы считаются тем же кодом (кадры M07 и M11 совпадают попиксельно).
// node render2.js frames out.png t...  | full out.png t | seg out.mp4 f0 f1 | sfx s.json | polosa out.png t0 n [шаг_кадров] — полоса подряд идущих кадров
// Новое у плана story.js (дописывать через Object.assign или пятым аргументом ZM/VS), всё по желанию:
//  tr  — любое имя из PER2 (perehody.js) и PERM (montazh.js) вместо L R U D zoom…; po:{…} — настройки перехода (d — своя длина, col, x, y…)
//  kam — [[t,x,y,z,вид],…] камера kamera() из perehody (время — секунды ролика), kamo:{ruch,lag,mir,tr}
//  plan — ['naezd',{…}] один из планов montazh.PLAN; f плана рисует мир без камеры
//  per — (c,T,dx)=>… передний план поверх камеры (например M1.kvart_per); dx = сдвиг камеры; размытие делает сама функция места
//  gl  — {x,y,r,a,col} или число a: плавное затемнение вокруг точки внимания (без полос)
//  zr  — [[звук, за_сколько_секунд_до_склейки, дБ],…] звук нового места раньше картинки
//  fon — 'kuhnya…' фон места для audio2 (sfx сам соберёт fon.json); tih — [[t0,t1],'vse'?] тишина (tishina.json)
//  cam:0 — без медленного дрейфа, как в старом сборщике
const fs=require('fs'),path=require('path'),Module=require('module');const cmd0=process.argv[2];
// lib.js берём как есть, но: картинки ищем во всех загруженных файлах движка и ролика, имена m0X_ и m1X_, свои картинки 'o:имя' из originals; в режиме sfx холсты пустые
{const p=require.resolve('./lib'),m=new Module(p,module);m.filename=p;m.paths=Module._nodeModulePaths(__dirname);let s=fs.readFileSync(p,'utf8');const zam=(a,b)=>{if(!s.includes(a))console.log('render2: lib.js изменился, не нашёл',a.slice(0,40));s=s.replace(a,b)};
 zam("+fs.readFileSync(D+'/story.js','utf8');const N","+fs.readFileSync(D+'/story.js','utf8')+module.exports.dopKod();const N");zam('match(/m0\\d_[a-z]+\\d/g)','match(/m[01]\\d_[a-z]+\\d/g)');
 zam("J.push(loadImage(__dirname+'/pic/qr.png')","for(const n of new Set((src.match(/o:[a-zA-Z0-9_]+/g)||[]).map(q=>q.slice(2)))){const p=__dirname+'/../originals/'+n+'.png';if(fs.existsSync(p))J.push(loadImage(p).then(i=>img['o:'+n]=i))}J.push(loadImage(__dirname+'/pic/qr.png')");
 require.cache[p]=m;m._compile(s+'\nmodule.exports.img=img;module.exports.dopKod=()=>"";',p);m.loaded=true}
const L=require('./lib');const {createCanvas,W,H,clamp,io,eo}=L;const {spawn}=require('child_process');
L.dopKod=()=>{const md=path.resolve(process.env.MD),bez=new Set(['lib.js','render2.js','story.js']);return Object.keys(require.cache).filter(f=>(path.dirname(f)==__dirname||path.dirname(f).startsWith(md))&&!f.includes('node_modules')&&!bez.has(path.basename(f))&&f.endsWith('.js')).map(f=>fs.readFileSync(f,'utf8')).join('\n')};
const FPS=30,TD={L:.4,R:.4,U:.4,D:.4,zoom:.34,white:.34,iris:.34,page:.55,chas:.6,shvab:.62,skvoz:.6,pult:.36,cut:0};
// пустышка вместо холста для режима sfx: сцены прогоняются ради звуков, пиксели не нужны
const RC=createCanvas(W,H),RL=RC.getContext('2d'),NG={addColorStop(){}},NO=()=>{},EDIN={a:1,b:0,c:0,d:1,e:0,f:0,is2D:true,isIdentity:true,inverse(){return EDIN},multiply(){return EDIN},translate(){return EDIN},scale(){return EDIN},rotate(){return EDIN}};
const pustC=cn=>new Proxy({},{get:(_,k)=>k=='canvas'?cn:k=='measureText'?s=>RL.measureText(s):/^create(L|R|C)/.test(k)?()=>NG:k=='createPattern'?()=>NG:k=='getTransform'?()=>EDIN:k=='getImageData'||k=='createImageData'?(...a)=>{const w=Math.max(1,Math.abs(a.length>2?a[2]:a[0])|0),h=Math.max(1,Math.abs(a.length>2?a[3]:a[1])|0);return{width:w,height:h,data:new Uint8ClampedArray(w*h*4)}}:/^isPoint/.test(k)?()=>false:typeof RL[k]=='function'?NO:RL[k],set:(_,k,v)=>{if(k=='font')RL.font=v;return true}});
if(cmd0=='sfx')L.createCanvas=(w,h)=>{const q={width:w,height:h,toBuffer:()=>Buffer.alloc(0),data:()=>Buffer.alloc(0)};q.getContext=()=>q.c||(q.c=pustC(q));return q};
const PX=pustC(RC);
const {X,END,corner}=require(process.env.MD+'/story.js');
const PE=require('./perehody'),MO=fs.existsSync(__dirname+'/montazh.js')?require('./montazh'):{};
const PER=Object.assign({},PE.PER2,MO.PERM);const OTKL=['klyaksa','lastik','prozhog'];
const okno=x=>{const k=x.tr;if(k in TD)return TD[k]?[TD[k],.4]:null;const q=PER[k];if(!q)return null;return[(x.po&&x.po.d)||q.d,q.do]};
const A=createCanvas(W,H),B=createCanvas(W,H),O=createCanvas(W,H),M=createCanvas(W,H),O2=createCanvas(W,H);const PH=createCanvas(W*2,H),QH=createCanvas(W*2,H),PV=createCanvas(W,H*2),QV=createCanvas(W,H*2);const cv=c=>c.getContext('2d');
// кадр плана вместе с его камерой, передним планом и затемнением; e — конец плана
function plan(c,x,T,e){let s=null;const ab={x:960,y:540,z:1,r:0};
 if(x.plan&&MO.plan)s=MO.plan(c,T,x.plan[0],x.t,e,(g,t2,q)=>x.f(g,t2??T,q),x.plan[1]||{});else if(x.kam)s=PE.kamera(c,T,x.kam,(g,q)=>x.f(g,T,q),x.kamo||{});else x.f(c,T);
 s=s||ab;if(x.gl){const g=typeof x.gl=='number'?{a:x.gl}:x.gl;MO.glub(c,(( g.x??960)-s.x)*s.z+960,((g.y??540)-s.y)*s.z+540,(g.r||620)*Math.sqrt(s.z),g.a??.4,g.col)}
 if(x.per)x.per(c,T,(s.x-960)*s.z)}
function draw(cn,i,T){L.TT.v=T;const c=cv(cn);c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.filter='none';c.globalCompositeOperation='source-over';c.fillStyle='#7E8570';c.fillRect(0,0,W,H);c.save();const x=X[i],e=(X[i+1]||{t:END}).t,p=clamp((T-x.t)/Math.max(1.2,e-x.t));if(x.cam!==0&&!x.kam&&!x.plan){const z=i%3==2?1.034-.03*p:1.002+.032*p;c.translate(W/2,H/2);c.scale(z,z);c.translate(-W/2,-H/2)}plan(c,x,T,e);c.restore();L.TT.v=T}
function zblur(c,src,z,amt){let P=src,Q=M;let a=amt/2;const dr=(g,im,s)=>g.drawImage(im,W/2-W*s/2,H/2-H*s/2,W*s,H*s);let f=1;
 for(let q=0;q<6&&a>.0006;q++){const g=cv(Q);g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;dr(g,P,f);g.globalAlpha=.5;dr(g,P,f*(1+a));g.globalAlpha=1;const old=P;P=Q;Q=old===src?O2:old;a/=2}
 c.globalAlpha=1;dr(c,P,z)}
function frame(T){let i=0;while(i+1<X.length&&X[i+1].t<=T)i++;
 let j=-1,w=null;for(const q of [i,i+1]){const x=X[q];if(!x||q==0)continue;w=okno(x);if(!w)continue;if(T>=x.t-w[0]*w[1]&&T<x.t+w[0]*(x.tr in TD?.6:1-w[1])){j=q;break}}
 const c=cv(O);c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.filter='none';
 if(j<0){draw(O,i,T);if(i==0&&T<.2){c.globalAlpha=1-T/.2;c.fillStyle='#fff';c.fillRect(0,0,W,H);c.globalAlpha=1}}
 else{const x=X[j],d=w[0],p=clamp((T-x.t+d*w[1])/d),k=x.tr;
  if(!(k in TD)){draw(A,j-1,T);draw(B,j,T);L.TT.v=T;c.save();PER[k].f(c,A,B,p,T,{...x.po,t:x.t});c.restore()}
  else if('LRUD'.includes(k)){const e=io(p),v=(io(p+.5/FPS/d)-io(p-.5/FPS/d))*.95;draw(A,j-1,T);draw(B,j,T);const hz=k=='L'||k=='R';let P=hz?PH:PV,Q=hz?QH:QV;const g=cv(P);const fwd=k=='L'||k=='U';const o1=fwd?0:1,o2=fwd?1:0;g.globalAlpha=1;g.drawImage(A,hz?W*o1:0,hz?0:H*o1);g.drawImage(B,hz?W*o2:0,hz?0:H*o2);
   let d0=v*(hz?W:H)/2;for(let q=0;q<7&&d0>.6;q++){const h=cv(Q),dd=d0/2;h.globalAlpha=1;h.drawImage(P,hz?-dd:0,hz?0:-dd);h.globalAlpha=.5;h.drawImage(P,hz?dd:0,hz?0:dd);h.globalAlpha=1;[P,Q]=[Q,P];d0/=2}
   const off=fwd?-e:e-1;c.drawImage(P,hz?off*W:0,hz?0:off*H)}
  else if(k=='page'||k=='chas'||k=='shvab'||k=='skvoz'||k=='pult')L.TRN(k,c,A,B,p,()=>{draw(A,j-1,T);draw(B,j,T)},T,x);
  else if(k=='iris'){draw(A,j-1,T);draw(B,j,T);const m=cv(M);const r=eo(p)*1150+8;c.drawImage(A,0,0);m.setTransform(1,0,0,1,0,0);m.globalCompositeOperation='source-over';m.clearRect(0,0,W,H);const g=m.createRadialGradient(W/2,H/2,Math.max(0,r-70),W/2,H/2,r);g.addColorStop(0,'#000');g.addColorStop(1,'rgba(0,0,0,0)');m.fillStyle=g;m.fillRect(0,0,W,H);m.globalCompositeOperation='source-in';m.drawImage(B,0,0);m.globalCompositeOperation='source-over';c.drawImage(M,0,0)}
  else{const h=.42,fl=k=='white';if(p<h){const u=p/h;draw(A,j-1,T);zblur(c,A,1+u*u*.55,.03+.22*u);c.globalAlpha=(fl?1:.55)*Math.pow(u,2.2);c.fillStyle='#fff';c.fillRect(0,0,W,H)}else{const u=(p-h)/(1-h);draw(B,j,T);const z=1-(1-eo(u))*.14;zblur(c,B,1.0+(1-eo(u))*.22,.10*(1-eo(u))+.0001);c.globalAlpha=(fl?1:.62)*Math.pow(1-u,1.6);c.fillStyle='#fff';c.fillRect(0,0,W,H)}c.globalAlpha=1}}
 if(corner){c.save();corner(c,T);c.restore()}
 return O}
// проверка сюжета до рендера: незнакомый переход — остановка, остальное — предупреждение
function proverka(){const bad=X.filter((x,i)=>i&&x.tr&&!(x.tr in TD)&&!PER[x.tr]);if(bad.length){console.log('НЕТ ТАКОГО ПЕРЕХОДА:',bad.map(x=>x.t.toFixed(2)+' '+x.tr).join(', '),'\nесть:',Object.keys(TD).join(' '),Object.keys(PER).join(' '));process.exit(1)}
 X.forEach((x,i)=>{if(!i)return;const w=okno(x),e=(X[i+1]||{t:END}).t,s=x.t.toFixed(2);if(OTKL.includes(x.tr))console.log(`${s}: ${x.tr} отклонён на пробах`);
  if(!(x.tr in TD)&&X[i-1].tr==x.tr)console.log(`${s}: ${x.tr} второй раз подряд`);if(x.plan&&!(MO.PLAN||{})[x.plan[0]]){console.log(`${s}: нет плана ${x.plan[0]}; есть:`,Object.keys(MO.PLAN||{}).join(' '));process.exit(1)}
  if(!w)return;const n=X[i+1]&&okno(X[i+1]),k1=x.t+w[0]*(1-w[1]),k2=n?e-n[0]*n[1]:e;if(k1>k2+.02&&!(x.tr in TD&&X[i+1]&&X[i+1].tr in TD))console.log(`${s}: переход ${x.tr} налезает на следующий на ${(k1-k2).toFixed(2)} с — план короткий`);
  const b=X[i-1].t+(okno(X[i-1])?okno(X[i-1])[0]*(1-okno(X[i-1])[1]):0);if(!(x.tr in TD)&&x.t-w[0]*w[1]<b-.02&&i>1)console.log(`${s}: ${x.tr} начинается раньше, чем кончился прошлый переход`)})}
(async()=>{const [,,cmd,out,...a]=process.argv;proverka();await L.load();
 const metka=(g,t,x,y)=>{g.fillStyle='#e00';g.font='20px IntL';g.fillText(t,x,y)};
 if(cmd=='frames'){const n=a.length,cols=Math.min(4,n),tw=480,th=270;const G=createCanvas(cols*tw,Math.ceil(n/cols)*th),g=G.getContext('2d');a.forEach((t,i)=>{g.drawImage(frame(+t),(i%cols)*tw,Math.floor(i/cols)*th,tw-4,th-4);metka(g,t,(i%cols)*tw+6,Math.floor(i/cols)*th+260)});fs.writeFileSync(out,G.toBuffer('image/png'));if(L.miss.size)console.log('нет картинок:',[...L.miss].join(' '))}
 else if(cmd=='polosa'){const t0=+a[0],n=+a[1]||12,sh=+a[2]||1,cols=4,tw=480,th=270;const G=createCanvas(cols*tw,Math.ceil(n/cols)*th),g=G.getContext('2d');for(let i=0;i<n;i++){const t=t0+i*sh/FPS;g.drawImage(frame(t),(i%cols)*tw,Math.floor(i/cols)*th,tw-4,th-4);metka(g,t.toFixed(3),(i%cols)*tw+6,Math.floor(i/cols)*th+260)}fs.writeFileSync(out,G.toBuffer('image/png'));if(L.miss.size)console.log('нет картинок:',[...L.miss].join(' '))}
 else if(cmd=='full'){fs.writeFileSync(out,frame(+a[0]).toBuffer('image/png'))}
 else if(cmd=='md5'){for(const t of a)console.log(t,require('crypto').createHash('md5').update(Buffer.from(frame(+t).data())).digest('hex'))}
 else if(cmd=='seg'){const f0=+a[0],f1=+a[1];const ff=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',`${W}x${H}`,'-r',''+FPS,'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','medium','-crf','16','-threads','2',out],{stdio:['pipe','inherit','inherit']});const t0=Date.now();
  for(let f=f0;f<f1;f++){const im=frame(f/FPS).data();if(!ff.stdin.write(Buffer.from(im)))await new Promise(r=>ff.stdin.once('drain',r));if((f-f0)%300==299)console.log(out.split('/').pop(),f-f0+1,((Date.now()-t0)/(f-f0+1)).toFixed(0)+' мс/кадр')}
  ff.stdin.end();const kod=await new Promise(r=>ff.on('close',r));if(L.miss.size)console.log('нет картинок:',[...L.miss].join(' '));if(kod)process.exit(1);console.log('ok',out,((Date.now()-t0)/Math.max(1,f1-f0)).toFixed(0)+' мс/кадр')}
 else if(cmd=='sfx'){const osh=[];const c=PX;for(let i=0;i<X.length;i++){const e=(X[i+1]||{t:END}).t;const odin=q=>{L.TT.v=q;c.setTransform(1,0,0,1,0,0);try{plan(c,X[i],q,e)}catch(er){if(osh.length<8&&!osh.some(o=>o[0]==i))osh.push([i,X[i].t.toFixed(2),er.stack.split('\n').slice(0,3).join(' | ')])}};for(let q=X[i].t;q<e-.02;q+=.07)odin(q);odin(e-.02)}
  if(osh.length){osh.forEach(o=>console.log('СЦЕНА ПАДАЕТ',...o));process.exit(1)}
  const s=[...L.sfx.values()];X.forEach((x,i)=>{if(!i)return;if(x.zr)for(const[k,dt,g]of x.zr)s.push({k,t:+Math.max(0,x.t-dt).toFixed(3),g:g||0});if(!x.tr||x.tr=='cut')return;if(x.tr in TD)s.push({k:'tr_'+({L:'push',R:'push',U:'push',D:'push'}[x.tr]||x.tr),t:x.t,g:0});else{const q=PER[x.tr],u=((x.po&&x.po.d)||q.d)/q.d;for(const[k,dt,g]of(x.po&&x.po.zv)||q.zv)s.push({k,t:+Math.max(0,x.t+dt*u).toFixed(3),g:g||0})}});
  s.sort((a,b)=>a.t-b.t);fs.writeFileSync(out,JSON.stringify(s));const n={};s.forEach(q=>n[q.k]=(n[q.k]||0)+1);console.log(n);
  // фон мест и тишина: только если сюжет их задаёт — написанное руками не трогаем
  const pap=path.dirname(path.resolve(out));if(X.some(x=>x.fon)){const F=[];X.forEach((x,i)=>{const e=(X[i+1]||{t:END}).t,p=F[F.length-1];if(!x.fon)return;const[im,u]=[].concat(x.fon);if(p&&p[2]==im&&(p[3]||0)==(u||0)&&Math.abs(p[1]-x.t)<.05)p[1]=e;else F.push(u?[x.t,e,im,u]:[x.t,e,im])});fs.writeFileSync(pap+'/fon.json',JSON.stringify(F));console.log('фон мест:',F.length)}
  if(X.some(x=>x.tih)){const Q=X.filter(x=>x.tih).flatMap(x=>Array.isArray(x.tih[0])?x.tih:[x.tih]).sort((a,b)=>a[0]-b[0]);fs.writeFileSync(pap+'/tishina.json',JSON.stringify(Q));console.log('тишин:',Q.length)}}
 else console.log('режимы: frames full polosa md5 seg sfx')
})();
