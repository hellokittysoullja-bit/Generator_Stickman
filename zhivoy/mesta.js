'use strict';
// Надпись сама находит свободное место: node zhivoy/mesta.js ПАПКА '{"s5":["уведомления"], …}' — какие слова и в какой сцене стоят плохо
// (у края кадра, на рисунке, вплотную к нему), говорит proverka.py; зовёт всё это sobrat.py сам.
// Смотрим кадры сцены без букв за всё время, пока слова стоят. Занято — рисунок, другие слова и поля кадра. Белое внутри замкнутого контура (лист,
// экран, карточка, облако) — тоже занято: туда встаёт только надпись, которая там и стояла. Берём ближайшее чистое место, а если рядом его нет — чуть
// мельче. Слова на карточке, листе и экране не двигаем: они часть рисунка, остальные их обходят. Строки одного списка двигаются и уменьшаются
// вместе, начало стрелки едет за словами, конец остаётся у предмета.
// Сдвиг — в ПАПКА/mesta.json: {сцена: {слова: [x, y, доля кегля]}}, в точках самой сцены; ставит его движок (osnova.js, sdvig). Править и стирать
// можно руками. Код 0 — что-то подвинуто, 4 — двигать нечего или некуда.
const fs=require('fs'),path=require('path'),{rolik}=require('./rend.js'),SJ=require('./strazh.js');
const W=1920,H=1080,KL=8,GW=W/KL,GH=H/KL,POLE=46,DALEKO=[620,1300],DOLI=[1,.94,.88,.82,.76,.7,.64],MELKO=44;
// клетки кадра 8×8, где есть рисунок. На белом занято всё, что темнее бледной клетки листа; на столе, стене и ночью — где есть край или штрих
function zanyato(d){const n=GW*GH,tem=new Uint8Array(n),ser=new Uint8Array(n),raz=new Uint8Array(n);let bel=0;for(let y=0;y<GH;y++)for(let x=0;x<GW;x++){let t=0,s=0,a=255,b=0,v=0;for(let j=1;j<KL;j+=2)for(let i=1;i<KL;i+=2){const k=((y*KL+j)*W+x*KL+i)*4,l=d[k]*.3+d[k+1]*.59+d[k+2]*.11;v+=l;if(l<120)t++;if(l<205)s++;if(l<a)a=l;if(l>b)b=l}const q=y*GW+x;tem[q]=t;ser[q]=s;raz[q]=b-a;if(v/16>238)bel++}
 const na=bel>n*.45,Z=new Uint8Array(n);for(let q=0;q<n;q++)Z[q]=na?(tem[q]>1||ser[q]>4?1:0):raz[q]>46?1:0;return Z}
// куски чистого места: 1 — всё, куда можно попасть от края кадра, 2 и дальше — замкнутые, 0 — рисунок
function kuski_(Z){const n=GW*GH,M=new Uint16Array(n),st=new Int32Array(n);let nom=1;const zal=(q0,k)=>{let v=0;st[v++]=q0;M[q0]=k;while(v){const q=st[--v],x=q%GW;for(const [b,ok] of [[q-1,x>0],[q+1,x<GW-1],[q-GW,q>=GW],[q+GW,q<n-GW]])if(ok&&!Z[b]&&!M[b]){M[b]=k;st[v++]=b}}};
 for(let x=0;x<GW;x++)for(const q of [x,n-GW+x])if(!Z[q]&&!M[q])zal(q,1);for(let y=0;y<GH;y++)for(const q of [y*GW,y*GW+GW-1])if(!Z[q]&&!M[q])zal(q,1);for(let q=0;q<n;q++)if(!Z[q]&&!M[q])zal(q,++nom);return M}
// сумма по прямоугольнику за одно действие; k — в каком куске ищем место: всё остальное занято
const integral=(Z,M,k)=>{const I=new Int32Array((GW+1)*(GH+1));for(let y=0;y<GH;y++)for(let x=0,r=0;x<GW;x++){const q=y*GW+x;r+=Z[q]||M&&M[q]!==k?1:0;I[(y+1)*(GW+1)+x+1]=I[y*(GW+1)+x+1]+r}return I};
// в каком куске стоит надпись: где больше её чистых клеток. Замкнутый кусок меньше самой надписи — просвет в рисунке, не место
function svoy_kusok(M,x0,y0,x1,y1){const S={},V={};for(let y=Math.max(0,Math.floor(y0/KL));y<Math.min(GH,Math.ceil(y1/KL));y++)for(let x=Math.max(0,Math.floor(x0/KL));x<Math.min(GW,Math.ceil(x1/KL));x++){const k=M[y*GW+x];if(k)S[k]=(S[k]||0)+1}for(const k of M)if(S[k])V[k]=(V[k]||0)+1;const pl=(x1-x0)*(y1-y0)/KL/KL;return+(Object.keys(S).filter(k=>k=='1'||V[k]>pl*1.3).sort((a,b)=>S[b]-S[a])[0]||1)}
const suma=(I,x0,y0,x1,y1)=>{const a=Math.max(0,Math.floor(x0/KL)),b=Math.max(0,Math.floor(y0/KL)),c=Math.min(GW,Math.ceil(x1/KL)),d=Math.min(GH,Math.ceil(y1/KL)),n=GW+1;return c<=a||d<=b?0:I[d*n+c]-I[b*n+c]-I[d*n+a]+I[b*n+a]};
// надписи кадра: слова, место на экране, кегль, выравнивание, своя система координат и своя группа строк
function nadpisi(V,t){const {UCH}=V.E;Object.assign(UCH,{L:[],K:V.kadr.K});SJ.SBOR=[];try{V.kadr(t);return UCH.L.filter(q=>q.v!='ekran')}finally{Object.assign(UCH,{L:null,K:null});SJ.SBOR=null}}
function bezBukv(V,t){const {UCH}=V.E;UCH.BEZ=true;SJ.SBOR=[];try{V.kadr(t);return V.kadr.K.data()}finally{UCH.BEZ=false;SJ.SBOR=null}}
// строки, которые двигаются вместе: строки одной подписи или список с одним левым краем и одним кеглем
const vmeste=(a,b)=>a===b||a.gr&&a.gr===b.gr||a.al=='l'&&b.al=='l'&&!a.v&&!b.v&&Math.abs(a.z-b.z)<.6&&Math.abs(a.x0-b.x0)<4;
async function ishchem(V,im,slova){const f=V.dir+`/kuski/${im}.osm.json`;if(!fs.existsSync(f))return[];const O=JSON.parse(fs.readFileSync(f)).nadpisi.filter(q=>q.im==im),OT=[],gotovo=new Set();
 for(const s of slova){if(gotovo.has(s))continue;const Q=O.filter(q=>q.s===s);if(!Q.length)continue;
  // смотрим, где плохо, и ещё шесть мест по всему времени надписи
  const plo=Q.filter(q=>q.pl>120||q.tush>.01||q.tes!=null&&q.tes<18||q.kas!=null&&q.kas<5).map(q=>q.t),vyb=(L,n)=>L.length<=n?L:Array.from({length:n},(_,i)=>L[Math.round(i*(L.length-1)/(n-1))]),T=[...new Set([...vyb(plo,7),...vyb(Q.map(q=>q.t),6)])].sort((a,b)=>a-b);
  await V.zagr(T);const K=T.map(t=>({t,L:nadpisi(V,t)})).filter(k=>k.L.some(q=>q.s===s)),posl=K[K.length-1];if(!posl)continue;const g=posl.L.find(q=>q.s===s);if(g.v=='karta'||g.li)continue;const moi=posl.L.filter(q=>q.v!='karta'&&!q.li&&vmeste(q,g));moi.forEach(q=>gotovo.add(q.s));const M=new Set(moi.map(q=>q.s));
  for(const k of K){const q=k.L.find(a=>a.s===s);k.dx=q.x0-g.x0;k.dy=q.y0-g.y0;k.drug=k.L.filter(a=>!M.has(a.s))}
  // пока лист влетает, его слова далеко от своего места: эти кадры не в счёт
  const KK=K.filter(k=>Math.hypot(k.dx,k.dy)<130);for(const k of KK){k.Z=zanyato(bezBukv(V,k.t));k.M=kuski_(k.Z)}
  const zag=g.v=='zag',pol=zag?24:12,verh=zag?.78:.74,y1=moi[0].gr?moi[0].y0+verh*moi[0].z:0;
  // где окажется каждая строка, если весь набор уменьшить в k раз, не сдвигая: держим точку, от которой она написана
  const ram=k=>{const R=moi.map(q=>{const w=(q.x1-q.x0)*k,x0=q.al=='l'?q.x0:q.al=='p'?q.x1-w:(q.x0+q.x1-w)/2,b0=q.y0+verh*q.z,b=q.gr?y1+(b0-y1)*k:b0;return[x0,b-verh*q.z*k,x0+w,b+(q.y1-b0)*k]});return[Math.min(...R.map(r=>r[0])),Math.min(...R.map(r=>r[1])),Math.max(...R.map(r=>r[2])),Math.max(...R.map(r=>r[3]))]};
  const svobodno=(X,Y,w,h)=>KK.every(q=>!suma(q.I,X+q.dx-pol,Y+q.dy-pol,X+w+q.dx+pol,Y+h+q.dy+pol)&&!q.drug.some(a=>X+q.dx-16<a.x1&&X+w+q.dx+16>a.x0&&Y+q.dy-10<a.y1&&Y+h+q.dy+10>a.y0));
  let luch=null;const r1=ram(1),svoi=KK.map(k=>svoy_kusok(k.M,r1[0]+k.dx,r1[1]+k.dy,r1[2]+k.dx,r1[3]+k.dy)),vnut=svoi.filter(k=>k>1).length>KK.length/2;
  // стояла внутри листа или экрана — сначала ищем там же, потом снаружи: рядом, а не нашлось — по всему кадру
  for(const [gde,dal] of [...(vnut?[['svoy',DALEKO[1]]]:[]),...DALEKO.map(d=>['snar',d])]){if(luch)break;KK.forEach((k,i)=>{k.I=integral(k.Z,k.M,gde=='svoy'?svoi[i]:1)});if(r1[0]>=POLE&&r1[1]>=POLE-8&&r1[2]<=W-POLE&&r1[3]<=H-POLE+8&&svobodno(r1[0],r1[1],r1[2]-r1[0],r1[3]-r1[1])){luch={c:0,k:1,dx:0,dy:0};break}
   for(const k of DOLI){if(k<1&&g.z*k<MELKO)break;const sht=(1-k)*700;if(luch&&luch.c<=sht)break;const [x0,y0,x1,y1_]=ram(k),w=x1-x0,h=y1_-y0;
   for(let Y=POLE-8;Y+h<=H-POLE+8;Y+=KL)for(let X=POLE;X+w<=W-POLE;X+=KL){const dx=X-x0,dy=Y-y0,c=sht+Math.hypot(dx,dy*1.15);if(c>dal||luch&&c>=luch.c)continue;
    if(svobodno(X,Y,w,h))luch={c,k,dx,dy}}}}
  if(!luch){OT.push({im,s});continue}
  const [a,b,c,d]=g.m,D=a*d-b*c,lx=(d*luch.dx-c*luch.dy)/D,ly=(a*luch.dy-b*luch.dx)/D;OT.push({im,s,k:luch.k,dx:Math.round(luch.dx),dy:Math.round(luch.dy),lx,ly,vse:g.gr?[g.gr.split('|')[0]]:moi.map(q=>q.s)})}
 return OT}
module.exports={ishchem,zanyato,kuski_,integral,svoy_kusok,suma};
if(require.main===module)(async()=>{const dir=path.resolve(process.argv[2]),CHTO=JSON.parse(process.argv[3]||'{}'),V=rolik(dir),f=dir+'/mesta.json',J=fs.existsSync(f)?JSON.parse(fs.readFileSync(f)):{};let n=0;
 for(const im of Object.keys(CHTO))for(const q of await ishchem(V,im,CHTO[im])){if(!q.k){console.log(`места рядом нет: «${q.s}» (сцена ${im}) — переставь или укороти`);continue}if(q.k==1&&!q.dx&&!q.dy)continue;
  for(const s of q.vse){const [x,y,k]=(J[im]=J[im]||{})[s]||[0,0,1];J[im][s]=[Math.round(x+q.lx),Math.round(y+q.ly),+(k*q.k).toFixed(3)]}n++;console.log(`подвинул сам: «${q.vse.join(' / ')}» (сцена ${im})${q.dx?` ${q.dx<0?'влево':'вправо'} на ${Math.abs(q.dx)}`:''}${q.dy?` ${q.dy<0?'вверх':'вниз'} на ${Math.abs(q.dy)}`:''}${q.k<1?`, мельче в ${(1/q.k).toFixed(2)} раза`:''}`)}
 if(n)fs.writeFileSync(f,'{\n'+Object.keys(J).sort((a,b)=>a.localeCompare(b,'en',{numeric:true})).map(s=>` ${JSON.stringify(s)}: ${JSON.stringify(J[s])}`).join(',\n')+'\n}\n');process.exit(n?0:4)})().catch(e=>{console.log('✗ '+e.stack.split('\n').slice(0,2).join(' '));process.exit(1)});
