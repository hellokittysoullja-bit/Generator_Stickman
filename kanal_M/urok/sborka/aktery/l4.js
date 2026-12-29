// кадр 1920×1080: рост 760 на полу 1010
const {K,A,L,fs}=require('./l.js');const {createCanvas}=require('/home/user/library_M/dvizhok/node_modules/@napi-rs/canvas');
const kadr=(n,f)=>{const S=createCanvas(1920,1080),c=S.getContext('2d');L.TT.v=1.4;c.fillStyle='#C9BFA6';c.fillRect(0,0,1920,1080);c.fillStyle='#8a9a8c';c.fillRect(0,900,1920,180);f(c,1.4);fs.writeFileSync(__dirname+'/listy/'+n+'.jpg',S.toBuffer('image/jpeg',85))};
kadr('11_masshtab',(c,T)=>{A.nelovkost(c,1500,1010,1,T,.85);A.razgovor(c,T,{kto:'syoma',x:330,y:1010,h:760},{kto:'kassirsha',x:800,y:1010,h:760},{rep:[[0,3,'b','podozr','ukaz','vinovat']]});A.golubok(c,1090,1040,.8,T,'stoit');A.belka(c,120,1040,.9,T,'zamer',{povodok:[290,640]})});
kadr('12_masshtab2',(c,T)=>{A.boris(c,1390,1000,.95,T,{glaz:1});A.delo(c,'gladit',560,1010,760,T);A.delo(c,'zuby',180,1010,760,T)});
