const D='/home/user/library_M/dvizhok/',L=require(D+'lib'),K=require(D+'kukla'),A=require(D+'aktery'),P=require(D+'perehody'),R=require(D+'ris'),V=require(D+'veshi1'),V2=require(D+'veshi2'),M3=require(D+'mesta3'),KR=require(D+'krup');const {loadImage}=require(D+'node_modules/@napi-rs/canvas/index.js').loadImage?require(D+'node_modules/@napi-rs/canvas/index.js'):require('@napi-rs/canvas');const fs=require('fs');L.TT.v=1.3;const T=1.3,W=1920,H=1080;
(async()=>{const im={};for(const n of['m07_bg_ulica','m07_bg_lift','m05_bg_kuhnya_holod','m06_sc_spit','m07_sc_okno','m07_sc_film','m06_bg_prihozhaya','m07_sc_minuta'])im[n]=await loadImage('/home/user/library_M/originals/'+n+'.png');
const bg=(c,n,z=1,x=960,y=540)=>{const i=im[n],k=Math.max(W/i.width,H/i.height)*z;c.drawImage(i,W/2-x*z-(i.width*k-W*z)/2,H/2-y*z-(i.height*k-H*z)/2,i.width*k,i.height*k)};
const C=f=>{const a=L.createCanvas(W,H);f(a.getContext('2d'));return a};
const okno=C(c=>bg(c,'m07_sc_okno')),spit=C(c=>bg(c,'m06_sc_spit'));
const cells=[
 c=>bg(c,'m07_bg_ulica'),
 c=>{bg(c,'m07_bg_ulica');c.save();K.kuk(c,760,985,700,T,K.shag(.18,{k:1}),{});A.kto(c,'ryzhiy',1180,985,700,T+.4,K.shag(.62,{k:1}),{});c.restore();[430,520,1480].forEach((x,i)=>A.golubok(c,x,1040,.3,T+i,'stoit',{}))},
 c=>bg(c,'m05_bg_kuhnya_holod'),
 c=>{bg(c,'m05_bg_kuhnya_holod');V2.svitok(c,1090,1010,.95,T,{vid:'gord'});K.kuk(c,640,1010,760,T,'plechi',{});V2.tortKus(c,330,650,.5,T,{})},
 c=>bg(c,'m07_sc_okno'),
 c=>{bg(c,'m07_sc_okno');c.save();c.globalCompositeOperation='multiply';c.fillStyle='rgba(70,80,130,.5)';c.fillRect(0,0,W,H);c.restore();V2.zapiska&&V2.zapiska(c,420,780,.9,T,{})},
 c=>bg(c,'m06_sc_spit'),
 c=>P.PER2.voda.f(c,spit,okno,.45,T,{}),
 c=>bg(c,'m07_sc_minuta'),
 c=>{bg(c,'m07_sc_minuta');A.nelovkost(c,470,1010,.62,T,.75,{lx:1})},
 c=>bg(c,'m07_bg_lift'),
 c=>{bg(c,'m07_bg_lift');A.kto(c,'sosed',620,1010,740,T,'stoit',{});K.kuk(c,980,1010,740,T,'stoit',{});A.kto(c,'soseda',1330,1010,740,T+.6,'stoit',{flip:1})}];
const G=L.createCanvas(1920,6*546),g=G.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,1920,9999);
cells.forEach((f,i)=>{const a=L.createCanvas(W,H);try{f(a.getContext('2d'))}catch(e){console.log(i,e.message)}g.drawImage(a,i%2*964,Math.floor(i/2)*546,956,538)});fs.writeFileSync(__dirname+'/p.png',G.toBuffer('image/png'))})();
