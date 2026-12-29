const O=require('./obsh'),fs=require('fs');for(const p of ['p1','p2','p3','p4','p5','p6','p7','p8'])if(fs.existsSync(__dirname+'/'+p+'.js'))require('./'+p);
const END=parseFloat(fs.readFileSync(__dirname+'/dur.txt','utf8'));O.dopisat(END);
const CH=[[1,'День был чужой',134.75,178.9],[2,'Ночью лучше думается',179.4,217.0],[3,'Дело делается само',217.5,256.7],[4,'Лечь не получается',257.12,293.9],[5,'Чужой часовой пояс',294.35,341.4],[6,'Им можно написать ночью',342.3,369.9]];
const slova=globalThis.FO.subt(__dirname+'/subt.json',{k:98,y:958,bez:[...CH.map(q=>[q[2]-.05,q[2]+1.25]),...(O.bez||[]),[469.6,477.0]]});
module.exports={X:O.X,END,corner:(c,T)=>{for(const[n,s,t,t1]of CH)globalThis.plashka(c,T,{n,s,t,t1});slova(c,T)}};
