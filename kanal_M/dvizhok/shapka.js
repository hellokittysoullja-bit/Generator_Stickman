// общая шапка: в story.js — const Z=require(...)
const P=require('./pom'),D=require('./ris'),V=require('./kv'),V2=require('./kv2'),V3=require('./kv3'),V4=require('./kv4'),V5=require('./kv5');const fs=require('fs');P.M.END=+fs.readFileSync(process.env.MD+'/dur.txt','utf8');
module.exports={...P.L,...P,...D,...V,...V2,...V3,...V4,...V5};
