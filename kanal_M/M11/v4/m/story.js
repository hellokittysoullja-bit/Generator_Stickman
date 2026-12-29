// М11 v4: основа — вторая версия (титры, позы, вещи); голые стены заменены местами, пустые планы — действием
const Fo=require('/home/user/library_M/dvizhok/fony.js');
const {X}=require('./v2.js');require('./v4.js')(Fo);
X.sort((a,b)=>a.t-b.t);
module.exports={X,END:281.48,corner:null};
