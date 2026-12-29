// полосы кадров: node pol.js реакции имя1 имя2 … → listy/<файл>.jpg
process.env.MD=process.env.MD||'/home/user/library_M/M10/m';
const M='/home/user/library_M/',{createCanvas}=require(M+'dvizhok/node_modules/@napi-rs/canvas'),fs=require('fs');const L=require(M+'dvizhok/lib'),I=require(M+'dvizhok/igra2');
fs.mkdirSync(__dirname+'/listy',{recursive:true});
// ryad: {im, t:[…времена], f(c,T)}; окно w×h мира, масштаб m
exports.list=(fn,R,{w=560,h=900,m=.42,x0=0,y0=140,n=10}={})=>{const S=createCanvas(n*w*m,R.length*h*m),c=S.getContext('2d');R.forEach((r,j)=>r.t.forEach((T,i)=>{L.TT.v=T;c.save();c.beginPath();c.rect(i*w*m,j*h*m,w*m-3,h*m-3);c.clip();c.translate(i*w*m,j*h*m);c.scale(m,m);c.translate(-x0,-y0);c.fillStyle='#C9BFA6';c.fillRect(-3000,0,8000,1010);c.fillStyle='#A9A08A';c.fillRect(-3000,1010,8000,400);r.f(c,T);c.restore();c.fillStyle='#141414';c.font='12px sans-serif';c.fillText((i?'':r.im+'  ')+T.toFixed(2),i*w*m+5,(j+1)*h*m-8)}));fs.writeFileSync(__dirname+'/listy/'+fn+'.jpg',S.toBuffer('image/jpeg',86))};
exports.lin=(a,b,n)=>[...Array(n)].map((_,i)=>a+(b-a)*i/(n-1));exports.I=I;exports.L=L;
