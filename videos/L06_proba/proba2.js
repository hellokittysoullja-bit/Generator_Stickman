const E=require('./dvig.js'),U=require('./ekrany.js'),fs=require('fs');(async()=>{for(const n of ['bumaga','okno','stol','telefon','ogon_n'])await E.load(n);const c=E.createCanvas(1920,1080),g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,1920,1080);const T=+process.argv[2]||5.2;
const V=(x,y,s,f)=>{g.save();g.translate(x,y);g.scale(s,s);f();g.restore()};
V(0,0,.42,()=>U.nout(g,T,{pech:1,kur:[1600,210,0],dlg:{k:1,pr:.12,sek:25,sekk:.5}}));V(0,545,.42,()=>U.nout(g,T,{pech:1,chas:'21:08',dlg:{k:1,gotovo:1,y:640}}));
V(820,-20,.5,()=>{g.translate(-2380,0);U.nebo(g,T,1,{gas:9});E.pic(g,'okno',2380,60)});V(820,520,.5,()=>{g.translate(-2380,0);U.nebo(g,T,.45);E.pic(g,'okno',2380,60)});
V(1290,20,.62,()=>U.uved(g,T,0,0,582,1226,[[4,'Скидка 3 %','на носки',U.C.kor,'nosok'],[4.2,'Кто-то','что-то выложил',U.C.gol,'gl'],[4.4,'Мы скучаем','ты не заходишь уже час',U.C.med,'serd'],[5,'Ещё носки','вдруг понравятся',U.C.kor,'nosok']]));
V(1670,20,.42,()=>U.lenta(g,T,0,0,560,1180,1.0));V(1670,540,.42,()=>U.lenta(g,T,0,0,560,1180,2.35));V(1290,800,.35,()=>U.lenta(g,T,0,0,560,1180,.3));V(1480,800,.35,()=>U.lenta(g,T,0,0,560,1180,4));
fs.writeFileSync('/tmp/claude-0/s/462109446119/scratchpad/q.png',c.toBuffer('image/png'))})()
