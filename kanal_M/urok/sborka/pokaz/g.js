const D='/home/user/library_M/dvizhok/',A=require(D+'aktery'),L=require(D+'lib');const fs=require('fs');L.TT.v=1.3;
const G=L.createCanvas(1920,1500),c=G.getContext('2d');const F=(y0,y1,yf,a,b)=>{c.fillStyle=a;c.fillRect(0,y0,1920,y1-y0);c.fillStyle=b;c.fillRect(0,yf,1920,y1-yf)};
F(0,480,415,'#C9BFA5','#8FA1A6');['syoma','ryzhiy','mama','sestra','nachalnik','kollega','kassirsha','vrach','trener','spasatel'].forEach((n,i)=>A.kto(c,n,110+i*188,445,370,1.3+i*.4,'stoit',{}));
F(480,960,895,'#9DB0A4','#6F867C');['babushka','chebureki','provodnitsa','malysh','sosed','soseda','nevesta','zhenih'].forEach((n,i)=>A.kto(c,n,110+i*188,925,370,2+i*.4,'stoit',{}));A.belka(c,1720,925,.8,1.3,'sidit',{});
F(960,1500,1400,'#B9A9B4','#857683');A.boris(c,470,1440,.62,1.3,{oba:1,golova:1});A.nelovkost(c,1060,1440,.5,1.3,.12,{});A.nelovkost(c,1480,1440,.5,1.3,1,{});
fs.writeFileSync(__dirname+'/geroi.png',G.toBuffer('image/png'));
