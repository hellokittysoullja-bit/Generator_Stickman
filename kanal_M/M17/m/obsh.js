// ОБЩЕЕ М17 «Как стать неприлично дисциплинированным, даже если ты всё бросаешь»: формат Дани — кремовый лист и сгенерированные места, герой играет.
// Время нигде не числом: w('слова из текста') — секунда, когда это сказано. Переозвучка сама сдвигает весь монтаж.
const fs=require('fs');const {X,Z}=require('/home/user/library_M/M18/m/obsh.js');
const Q=require('./lyudi17.js'),B17=require('./veshi17.js');
const nz=s=>s.toLowerCase().replace(/ё/g,'е').replace(/эс-дэ-вэ-гэ/g,'сдвг').replace(/телеграм/g,'telegram').replace(/[^а-яa-z0-9 -]/g,' ').trim().split(/\s+/);
const WD=JSON.parse(fs.readFileSync(__dirname+'/words.json','utf8')).map(q=>[nz(q[0]).join(''),q[1],q[2]]);
let OT=0,DO=1e9;                                                // окно главы: слова ищутся только в нём
const nayti=(s,k)=>{const m=s.match(/#(\d+)$/),n=m?+m[1]:0;const A=nz(s.replace(/#\d+$/,''));const R=[];for(let i=0;i+A.length<=WD.length;i++){if(WD[i][1]<OT||WD[i][1]>DO)continue;let ok=1;for(let j=0;j<A.length;j++)if(WD[i+j][0]!==A[j]){ok=0;break}if(ok)R.push(k?WD[i+A.length-1][2]:WD[i][1])}if(!R.length)throw Error('нет слов: «'+s+'»');if(R.length>1&&!m)throw Error('слов «'+s+'» несколько: '+R.map(x=>x.toFixed(1)).join(', '));if(m&&!R[n-1])throw Error('нет '+n+'-го: «'+s+'»');return m?R[n-1]:R[0]};
const w=(s,d=0)=>nayti(s,0)+d,we=(s,d=0)=>nayti(s,1)+d;          // начало фразы / конец её последнего слова
const glav=(a,b)=>{OT=0;DO=1e9;const A=a?nayti(a,0)-.01:0,B=b?nayti(b,0)-.01:1e9;OT=A;DO=B};   // с какой фразы до какой идёт глава
const {gitara,drozh,vLapah,GP,boy,chaynik,ogon,korob,konv,pismo,kalen,tetr,bokal,botinok,kryuk,shtamp,papka,plan,tx,RU,chas,silomer,molot,shtany,turnik,den,dolg,bankaD,moneta,vaza,vedom,planZh,lopata,yaico,batar,dver17,propala,parovoz,vagon,ezhed,snimok,peydzher,shkafB,chehol,shkafchik,sverhu,mozg,yashchik,stupeni,shkala,strun17}=B17;
Object.assign(globalThis,{Q,B17,w,we,glav,gitara,drozh,vLapah,GP,boy,chaynik,ogon,korob,konv,pismo,kalen,tetr,bokal,botinok,kryuk,shtamp,papka,plan,tx,RU,chas,silomer,molot,shtany,turnik,den,dolg,bankaD,moneta,vaza,vedom,planZh,lopata,yaico,batar,dver17,propala,parovoz,vagon,ezhed,snimok,peydzher,shkafB,chehol,shkafchik,sverhu,mozg,yashchik,stupeni,shkala,strun17});
// кассир за стеклом банка: рисуется только в проёме окошка
const okoshko=(c,T,S,o={})=>{c.save();c.beginPath();c.rect(962,236,816,464);c.clip();const s=geroy(c,T,S,{kto:Q.KAS,x:o.x||1330,y:o.y||1290,h:o.h||960,flip:1,ten:0,...o});c.restore();return s};
const lotok=c=>{const i=FO.kart('m17_bank');if(i&&!L.SFX){const a=i.width/1920,b=i.height/1080;c.drawImage(i,1284*a,650*b,196*a,70*b,1284,650,196,70)}};
const mot=(c,T,S,o={},sv)=>geroy(c,T,S,{kto:Q.MOT,...o},sv),val=(c,T,S,o={},sv)=>geroy(c,T,S,{kto:Q.VAL,...o},sv),bab=(c,T,S,o={},sv)=>geroy(c,T,S,{kto:Q.BAB,...o},sv);
const holod=[1370,205,430,785];   // дверца холодильника в m17_kuhnya
const noch=(c,a=.5,col='#141833')=>tma(c,a,col);
const stena17=(c,col='#5F8A80',pol='#A8623E')=>{c.fillStyle=col;c.fillRect(-300,-300,W+600,H+600);c.fillStyle=pol;c.fillRect(-300,930,W+600,500);li(c,[[-300,930],[W+300,930]],12,2)};
Object.assign(globalThis,{mot,val,bab,okoshko,lotok,noch,stena17,holod});
module.exports={X,Z};
