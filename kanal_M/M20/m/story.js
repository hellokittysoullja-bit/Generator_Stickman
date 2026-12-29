const {Z}=require('./obsh');
for(const f of ['p1','p2','p3','p4','p5','p6','p7','p8','p9'])if(require('fs').existsSync(__dirname+'/'+f+'.js'))require('./'+f);
module.exports={X:Z.X,END:Z.M.END,corner:null};
