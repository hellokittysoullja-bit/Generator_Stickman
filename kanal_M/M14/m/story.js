const M=require('./obsh'),fs=require('fs');let E=62;for(const[p,e]of[['p1',81],['p2',128.8],['p3',187.7],['p4',248.4],['p5',307.8],['p6',355.4],['p7',412.9],['p8',446.7]])if(fs.existsSync(__dirname+'/'+p+'.js')){require('./'+p);E=e}
module.exports={X:M.Z.X,END:E,corner:null};
