// листы: node l.js имя
process.env.MD='/home/user/library_M/M08/m';const fs=require('fs');const D='/home/user/library_M/dvizhok/';const L=require(D+'lib.js'),K=require(D+'kukla.js'),A=require(D+'aktery.js');
const {createCanvas}=require(D+'node_modules/@napi-rs/canvas');
const list=(name,N,cw,ch,cols,f,bg='#9FB0B4')=>{const S=createCanvas(cw*cols,ch*Math.ceil(N.length/cols)),c=S.getContext('2d');c.fillStyle=bg;c.fillRect(0,0,S.width,S.height);N.forEach((n,i)=>{c.save();c.translate((i%cols)*cw,Math.floor(i/cols)*ch);c.beginPath();c.rect(0,0,cw,ch);c.clip();c.save();L.TT.v=1;f(c,n,i);c.restore();c.fillStyle='#111';c.font='600 17px IntC';c.fillText(Array.isArray(n)?n.join(' '):''+n,6,ch-7);c.restore()});fs.writeFileSync(__dirname+'/listy/'+name+'.jpg',S.toBuffer('image/jpeg',88));console.log(name,S.width,S.height)};
module.exports={L,K,A,list,fs};
