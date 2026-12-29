const M=require('./obsh'),fs=require('fs');let E=62;for(const[p,e]of[['p1',31.9],['p2',71.6],['p3',117.8],['p4',175.3],['p5',225.3],['p6',278.7],['p7',334.4]])if(fs.existsSync(__dirname+'/'+p+'.js')){require('./'+p);E=e}
module.exports={X:M.Z.X,END:E,corner:null};
