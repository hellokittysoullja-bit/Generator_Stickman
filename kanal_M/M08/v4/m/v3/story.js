const M=require('./obsh'),fs=require('fs');let E=127.3;for(const[p,e]of[['p1',127.3],['p2',237.8],['p3',+fs.readFileSync(__dirname+'/dur.txt')]])if(fs.existsSync(__dirname+'/'+p+'.js')){require('./'+p);E=e}
module.exports={X:M.Z.X,END:E,corner:null};
