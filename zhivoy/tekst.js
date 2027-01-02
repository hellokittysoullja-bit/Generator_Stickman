'use strict';
// Код сцены вместе со всем, от чего он зависит, — по тексту файла. По нему render.js понимает, что пересчитать, а rend.js — какие слои нужны.
const fs=require('fs'),CHT={},chit=f=>CHT[f]??=fs.readFileSync(f,'utf8');
// Верхний уровень файла начинается с первого столбца, продолжения — с пробела
const FA={};function kuski(f){if(FA[f])return FA[f];const L=chit(f).split('\n'),B=[];for(const l of L){if(/^\S/.test(l)&&!/^\/\//.test(l)&&!/^[}\])]/.test(l))B.push(l);else if(B.length&&!/^\/\//.test(l))B[B.length-1]+='\n'+l}
 const I={};for(const b of B){const m=b.match(/^(?:async\s+)?function\s+([\w$]+)/);if(m)I[m[1]]=b;else if(/^(const|let|var)\b/.test(b))for(const q of b.matchAll(/(?:^(?:const|let|var)\s+|[,}\]\)'"\d\s])([A-Za-z_$][\w$]*)\s*=(?![=>])/g))I[q[1]]=I[q[1]]||b}return FA[f]={B,I}}
function tekst(f,nach){const {I}=kuski(f),V_=new Set(),Q=[nach],D=[];while(Q.length){const s=Q.pop();for(const m of s.matchAll(/[A-Za-z_$][\w$]*/g)){const b=I[m[0]];if(b&&!V_.has(b)){V_.add(b);D.push(b);Q.push(b)}}}return nach+D.sort().join('')}
// Запись сцены: от её имени в кавычках — до скобок, в которых оно стоит. 02.01: у готовых сцен (scena, SH.*) код общий, а слова, секунды и
// предметы — только в этих скобках; отпечаток их не видел, и после правки слова в ролике оставалась старая сцена.
const SK={};function skobki(f){if(SK[f])return SK[f];const s=chit(f),P=[],IM=[],st=[];let pr='(';for(let i=0;i<s.length;i++){const a=s[i];
  if(a=='/'&&s[i+1]=='/'){i=s.indexOf('\n',i);if(i<0)break;continue}if(a=='/'&&s[i+1]=='*'){i=s.indexOf('*/',i)+1;if(i<1)break;continue}
  if(a=="'"||a=='"'||a=='`'||a=='}'&&st.length&&s[st[st.length-1]]=='$'){const k=a=='}'?'`':a,n=i;if(a=='}')st.pop();for(i++;i<s.length&&s[i]!=k;i++){if(s[i]=='\\')i++;else if(k=='`'&&s[i]=='$'&&s[i+1]=='{'){st.push(i++);break}}if(s[i]==k&&a!='}')IM.push([n,s.slice(n+1,i)]);pr="'";continue}
  if(a=='/'&&/[(,=:[!&|?{};+\-*%<>~^]/.test(pr)){let kl=0;for(i++;i<s.length&&(s[i]!='/'||kl);i++){if(s[i]=='\\')i++;else if(s[i]=='[')kl=1;else if(s[i]==']')kl=0}pr="'";continue}
  if('([{'.includes(a))st.push(i);else if(')]}'.includes(a)){const n=st.pop();if(n===undefined)return SK[f]={s};P.push([n,i])}if(!/\s/.test(a))pr=a}return SK[f]=st.length?{s}:{s,P,IM}}
const zapis=(f,n)=>{const {s,P,IM}=skobki(f),L=P?IM.filter(q=>q[1]===n).map(([i])=>P.filter(([a,b])=>a<i&&i<b).sort((x,y)=>(x[1]-x[0])-(y[1]-y[0]))[0]).filter(Boolean).map(([a,b])=>s.slice(a,b+1)):[];
 // имя собрано на ходу или сцена берёт другие сцены из PL — тогда она зависит от всего файла
 return L.length&&!L.some(q=>/\bPL\b/.test(q))?L.join(''):s};
// Слои, названные в коде: имя слоя стоит в кавычках у самой сцены или у помощника движка, которого она зовёт (D.lapaKar рисует «karand_z»). До 02.01 их
// писали в sloi руками и забывали: пять сцен из ста двадцати. POM — помощники движка по именам, SV — свои вещи ролика (svoe.js, S.имя), est — есть ли такой слой. Имя, собранное на ходу
// ('l_'+n), отсюда не видно: такой помощник перечисляет свои слои в .sl
function sloi_koda(kod,POM,est,SV={}){const V_=new Set(),R=new Set(),Q=[kod],zov=/\b([DPMS])\.([A-Za-z_$][\w$]*)|(?<![\w$.])([A-Za-z_$][\w$]*)\(/g,v=(G,n)=>Object.hasOwn(G,n)&&G[n];
 while(Q.length){const s=Q.pop();for(const m of s.matchAll(/(['"])([A-Za-z_]\w*)\1/g))if(est(m[2]))R.add(m[2]);
  for(const m of s.matchAll(zov)){const n=m[2]||m[3],g=m[1]=='S'?v(SV,n)||v(POM,n):v(POM,n)||v(SV,n);if(typeof g=='function'&&!V_.has(g)){V_.add(g);Q.push(g.toString());for(const q of g.sl||[])if(est(q))R.add(q)}}}return[...R]}
module.exports={chit,CHT,kuski,tekst,skobki,zapis,sloi_koda};
