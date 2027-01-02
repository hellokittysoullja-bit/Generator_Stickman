'use strict';
// Подмена: готовая сцена рисуется своим кодом — кот, камера, движение, — а слова и вещи в ней другие. Включает её gotovye.js на время одной
// сцены; пока она выключена, движок рисует как обычно. Слова меняют bukvy, zag, plashka и любая строка на холсте (strazh.js), вещи и позы
// кота — pic и kot (kot.js). Длинное слово становится мельче само, чтобы встать на место прежнего.
const {NABOR,IMG,POZ,GLAZ}=require('./sloy.js'),{createCanvas}=require('./holst.js'),SLS=JSON.parse(require('fs').readFileSync(__dirname+'/slova_sloev.json','utf8'));
// t — {что написано в L05: что написать}; sl — {слой: слой, 0 — не рисовать}; vr(секунда здесь) → секунда L05; ost — что осталось без замены;
// st — глубина «не трогать»: внутри большой надписи слова уже заменены, а в чужой ленте менять нечего
const Z={t:null,sl:null,vr:null,ost:null,st:0};
const est=s=>Z.t&&!Z.st&&typeof s=='string';
// годится любому ролику: значки на экране телефона, кнопки «Да» и «Нет», числа календаря и времени в плеере. Об остальном напомнит страж
const OBSHCH=new Set('Календарь Фото Камера Погода Часы Почта Заметки Настройки Музыка Браузер Здоровье Калькулятор TikTok YouTube Instagram Telegram Да Нет'.split(' ')),znak=(s,nad)=>!OBSHCH.has(s)&&(nad?/[а-яёa-z]{2}|\d/i:/[а-яёa-z]{2}|\d{4}|\d.*[–%]|\+\d/i).test(s);
// чем заменить строку: undefined — не менять, '' — не рисовать
const chem=(s,nad)=>{const q=Z.t[s];if(q===undefined){if(Z.ost&&znak(s,nad)&&!Z.t['*'])Z.ost(s);return undefined}return q===1?undefined:q};
// строка от руки: [строка, кегль]; mer(s, z) — ширина
const stroka=(s,z,mer)=>{if(!est(s))return[s,z];const q=chem(s,1);if(q===undefined||q===s)return[s,z];if(q==='')return['',z];const n=String(q);return[n,z*Math.min(1,mer(s,z)*1.08/Math.max(1,mer(n,z)))]};
// большая надпись: строки слов с секундами [[['СЛОВО', сек], …], …]. Новая — 'СЛОВА|ВТОРАЯ СТРОКА' или [[слово, секунда здесь], …], строки через '|'
const nadpis=(S,z,mer)=>{if(!Z.t||Z.st)return[S,z];const L=Array.isArray(S[0][0])?S:[S],key=L.map(l=>l.map(p=>p[0]).join(' ')).join('|'),q=chem(key,1);if(q===undefined)return[S,z];if(q==='')return[null,z];
 const T=L.flatMap(l=>l.map(p=>p[1]));let N;if(Array.isArray(q)){N=[[]];for(const [s,t] of q){if(s=='|')N.push([]);else N[N.length-1].push([s,Z.vr?Z.vr(t):t])}}else{const W=String(q).split('|').map(l=>l.trim().split(/\s+/)),n=W.reduce((s,l)=>s+l.length,0);let i=0;N=W.map(l=>l.map(s=>[s,T[n>1?Math.round(i++*(T.length-1)/(n-1)):0]]))}
 return[N,z*Math.min(1,mer(L,z)*1.08/Math.max(1,mer(N,z)))]};
const tiho=f=>{Z.st++;try{return f()}finally{Z.st--}};
const razm=n=>NABOR[n]?[NABOR[n].w,NABOR[n].h]:IMG[n]?[IMG[n].width,IMG[n].height]:null;
// вещь на месте прежней: в ту же рамку, по середине; 'n' вторым — стоит на нижнем крае: {v_bud:['v_ped','n']}
const veshch=(n,x,y,w,h)=>{let q=Z.sl[n];if(q===undefined&&n.endsWith('_n')&&Z.sl[n.slice(0,-2)]!==undefined){const m=[].concat(Z.sl[n.slice(0,-2)])[0]+'_n';q=razm(m)?m:0}if(q===undefined)return null;if(q===0)return 0;const [m,niz]=[].concat(q),a=razm(n),b=razm(m);if(!b)throw Error(`подмена: нет слоя «${m}»`);if(!a)throw Error(`подмена: нет слоя «${n}»`);if(w==null)w=h==null?a[0]:a[0]*h/a[1];if(h==null)h=a[1]*Math.abs(w)/a[0];const k=Math.min(Math.abs(w)/b[0],h/b[1]),W=b[0]*k,H=b[1]*k;return[m,x+(w-Math.sign(w)*W)/2,niz?y+h-H:y+(h-H)/2,Math.sign(w)*W,H]};
// другая поза на месте прежней: тот же рост, взгляд в ту же сторону; то, что висело на прежней позе, не переносится
// статья на месте прежней: {gruning2023:['ward2017','слова под маркером, дословно из источника']}
const istochnik=(n,mark)=>{const q=Z.sl&&Z.sl[n];if(q)return[].concat(q).length>1||mark===undefined?[].concat(q):(()=>{throw Error(`подмена: статье «${q}» нужны слова под маркером: {${n}:['${q}','слова']}`)})();if(Z.t&&Z.ost&&!Z.t['*'])Z.ost('статья '+n);return[n,mark]};
const poza=(n,o)=>{const q=Z.sl[n];if(!q)return null;const m=[].concat(q)[0],A=POZ[n],B=POZ[m];if(!B)throw Error(`подмена: нет позы «${m}»`);const k=(A.ay||1)/(B.ay||1),r=GLAZ[n]&&GLAZ[m]?GLAZ[m][0][2]/GLAZ[n][0][2]:0,zr=o.zr&&r?(Array.isArray(o.zr[0])?o.zr.map(v=>[v[0]*r,v[1]*r]):[o.zr[0]*r,o.zr[1]*r]):undefined;return[m,{...o,s:o.s*k,zr,nad:null,pod:null}]};
// ---------- слова, нарисованные на самой картинке: карточка «Схема», кнопка «Сдать», окно «Сохраняю файл…», стикеры, указатели (slova_sloev.json).
// Старое слово стирается — под ним бумага, какая была вокруг, — новое ложится той же рукой, тем же цветом, на ту же строку
function steret(g,[x0,y0,x1,y1]){const M=Math.round((y1-y0)*.45),X=Math.max(0,x0-M),Y=Math.max(0,y0-M),w=Math.min(g.canvas.width,x1+M)-X,h=Math.min(g.canvas.height,y1+M)-Y,D=g.getImageData(X,Y,w,h),d=D.data,a0=x0-X,b0=y0-Y,a1=x1-X,b1=y1-Y,med=L=>L.sort((p,q)=>p-q)[L.length>>1]||0;
 const F=[0,1,2].map(j=>{const L=[];for(let x=a0;x<a1;x+=2)for(const y of [b0,b0+1,b1-2,b1-1])L.push(d[(y*w+x)*4+j]);for(let y=b0;y<b1;y+=2)for(const x of [a0,a0+1,a1-2,a1-1])L.push(d[(y*w+x)*4+j]);return med(L)}),R=i=>Math.abs(d[i*4]-F[0])+Math.abs(d[i*4+1]-F[1])+Math.abs(d[i*4+2]-F[2]);
 // цвет слова — самый далёкий от бумаги в середине рамки; буква — смесь этой краски с бумагой: красная черта и голубая линейка тетради — не буквы
 let mx=0;const C=[[],[],[]],s0=b0+Math.round((b1-b0)*.3),s1=b0+Math.round((b1-b0)*.6);for(let y=s0;y<s1;y++)for(let x=a0;x<a1;x++)mx=Math.max(mx,R(y*w+x));for(let y=s0;y<s1;y++)for(let x=a0;x<a1;x++)if(R(y*w+x)>mx*.86)for(let j=0;j<3;j++)C[j].push(d[(y*w+x)*4+j]);
 const K=C.map(med),V=K.map((v,j)=>v-F[j]),VV=V.reduce((s,v)=>s+v*v,0)||1,t=i=>((d[i*4]-F[0])*V[0]+(d[i*4+1]-F[1])*V[1]+(d[i*4+2]-F[2])*V[2])/VV,m=new Uint8Array(w*h),b=new Uint8Array(w*h),chuz=(i,q=t(i))=>Math.hypot(d[i*4]-F[0]-q*V[0],d[i*4+1]-F[1]-q*V[1],d[i*4+2]-F[2]-q*V[2])>52;for(let y=b0;y<b1;y++)for(let x=a0;x<a1;x++)if(t(y*w+x)>.3&&!chuz(y*w+x))m[y*w+x]=1;
 // что касается края рамки — не слово: обводка стрелки, загнутый уголок
 const vne=[],kray=(x,y)=>{const i=y*w+x;if(m[i]==1){m[i]=2;vne.push(i)}};for(let x=a0;x<a1;x++){kray(x,b0);kray(x,b1-1)}for(let y=b0;y<b1;y++){kray(a0,y);kray(a1-1,y)}while(vne.length){const i=vne.pop(),x=i%w,y=i/w|0;for(const [p,q] of [[1,0],[-1,0],[0,1],[0,-1]])if(x+p>=a0&&x+p<a1&&y+q>=b0&&y+q<b1)kray(x+p,y+q)}
 let kr=0;const bx=[1e9,1e9,-1,-1],k=Math.max(3,Math.round((y1-y0)*.045));for(let y=b0;y<b1;y++)for(let x=a0;x<a1;x++)if(m[y*w+x]==1){kr+=Math.min(1,t(y*w+x));if(t(y*w+x)>.5){bx[0]=Math.min(bx[0],x);bx[1]=Math.min(bx[1],y);bx[2]=Math.max(bx[2],x);bx[3]=Math.max(bx[3],y)}for(let q=-k;q<=k;q++)for(let p=-k;p<=k;p++)if(p*p+q*q<=k*k&&x+p>=a0&&x+p<a1&&y+q>=b0&&y+q<b1&&m[(y+q)*w+x+p]!=2&&!chuz((y+q)*w+x+p))b[(y+q)*w+x+p]=1}
 // бумага вокруг, размазанная под буквы, и её же зерно: рядом стоящий чистый кусочек
 const S=Array.from({length:4},()=>new Float64Array((w+1)*(h+1))),chuzh=i=>b[i]||R(i)>90||d[i*4+3]<250;for(let y=0;y<h;y++){const z=[0,0,0,0];for(let x=0;x<w;x++){const i=y*w+x;if(!chuzh(i)){z[3]++;for(let j=0;j<3;j++)z[j]+=d[i*4+j]}for(let j=0;j<4;j++)S[j][(y+1)*(w+1)+x+1]=S[j][y*(w+1)+x+1]+z[j]}}
 const sr=(x,y,r)=>{const p=Math.max(0,x-r),q=Math.max(0,y-r),s=Math.min(w,x+r+1),u=Math.min(h,y+r+1),v=j=>S[j][u*(w+1)+s]-S[j][q*(w+1)+s]-S[j][u*(w+1)+p]+S[j][q*(w+1)+p],n=v(3);return n>r?[v(0)/n,v(1)/n,v(2)/n]:null},R0=Math.round((y1-y0)*.3),N=d.slice(),H=Math.round((y1-y0)*.31);
 for(let y=b0;y<b1;y++)for(let x=a0;x<a1;x++){const i=y*w+x;if(!b[i])continue;const f=sr(x,y,R0)||sr(x,y,R0*2)||sr(x,y,R0*4)||F;let z=[0,0,0];for(const [p,q] of [[0,H],[0,-H],[H,0],[-H,0],[H,H],[-H,-H],[2*H,0],[-2*H,0],[0,2*H],[0,-2*H]]){const X_=x+p,Y_=y+q,o=Y_*w+X_;if(X_<0||Y_<0||X_>=w||Y_>=h||chuzh(o))continue;const e=sr(X_,Y_,R0);if(e){z=e.map((v,j)=>d[o*4+j]-v);break}}for(let j=0;j<3;j++)N[i*4+j]=Math.max(0,Math.min(255,f[j]+z[j]))}
 d.set(N);g.putImageData(D,X,Y);return{kr,r:[bx[0]+X,bx[1]+Y,bx[2]+X+1,bx[3]+Y+1],col:`rgb(${K.join()})`}}
function pisat(n,L,P){const im=IMG[n],k=createCanvas(im.width,im.height),g=k.getContext('2d');g.drawImage(im,0,0);L.forEach(([s,x0,y0,x1,y1,fa,fb,al],i)=>{if(P[i]===null)return;const {r,col,kr}=steret(g,[x0,y0,x1,y1]),O=(f,q)=>{g.font='200px '+f;const a=g.measureText(q);return{l:a.actualBoundingBoxLeft,w:a.actualBoundingBoxRight+a.actualBoundingBoxLeft,v:a.actualBoundingBoxAscent,h:a.actualBoundingBoxAscent+a.actualBoundingBoxDescent}};
 // начертание — то, у которого краски столько же, сколько было в старом слове (мелкие серые строки тоньше); кегль — по ширине
 g.textAlign='left';const [F,A]=['Ruka800','Ruka600','Ruka400'].map(f=>[f,O(f,s)]).map(([f,a])=>{const Z_=200*(r[2]-r[0])/a.w,q=createCanvas(r[2]-r[0]+8,Math.ceil(a.h*Z_/200)+8),c=q.getContext('2d');c.font=Z_+'px '+f;c.fillText(s,4+a.l*Z_/200,4+a.v*Z_/200);const D=c.getImageData(0,0,q.width,q.height).data;let n=0;for(let j=3;j<D.length;j+=4)n+=D[j]/255;return[f,a,Math.abs(Math.log(n/kr))]}).sort((p,q)=>p[2]-q[2])[0],z=200*(r[2]-r[0])/A.w;k.ramki=(k.ramki||[]).concat([[s,z/(200*(r[3]-r[1])/A.h),r,F]]);if(P[i]==='')return;
 const B=O(F,P[i]),w=B.w*z/200,k_=Math.min(1,(fb-fa)/w),Z_=z*k_,W=w*k_,X=al=='l'?r[0]:Math.max(fa,Math.min(fb-W,(r[0]+r[2])/2-W/2));g.font=Z_+'px '+F;g.fillStyle=col;g.fillText(P[i],X+B.l*Z_/200,r[1]+A.v*z/200-(z-Z_)*.24)});return k}
const risunok=n=>{const L=SLS[n];if(!L||!Z.t||Z.st||!IMG[n])return n;const P=L.map(([s])=>{const q=chem(s,1);return q===undefined||q===s?null:String(q)});if(!P.some(q=>q!==null))return n;const k=n+'§'+P.join('§');if(!IMG[k])IMG[k]=tiho(()=>pisat(n,L,P));return k};
module.exports=Object.assign(Z,{risunok,stroka,nadpis,tiho,veshch,poza,istochnik,chem,estZ:est});
