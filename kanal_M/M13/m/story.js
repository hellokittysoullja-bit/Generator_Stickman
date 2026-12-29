const M=require('./obsh'),fs=require('fs');let E=62;for(const[p,e]of[['p1',82],['p2',129],['p3',194.7],['p4',255.7],['p5',303.7],['p6',344.4],['p7',395.9],['p8',434.2],['p9',499.05]])if(fs.existsSync(__dirname+'/'+p+'.js')){require('./'+p);E=e}
module.exports={X:M.Z.X,END:E,corner:null};
