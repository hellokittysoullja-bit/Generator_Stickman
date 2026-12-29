const M=require('./obsh'),fs=require('fs');let E=62;for(const[p,e]of[['p1',44],['p2',87.7],['p3',138.8],['p4',195.4],['p5',248.4],['p6',336.7]])if(fs.existsSync(__dirname+'/'+p+'.js')){require('./'+p);E=e}
module.exports={X:M.Z.X,END:E,corner:null};
