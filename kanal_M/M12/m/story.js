const M=require('./obsh'),fs=require('fs');let E=62;for(const[p,e]of[['p1',61.6],['p2',95],['p3',143],['p4',193],['p5',220],['p6',258]])if(fs.existsSync(__dirname+'/'+p+'.js')){require('./'+p);E=e}
module.exports={X:M.Z.X,END:E,corner:null};
