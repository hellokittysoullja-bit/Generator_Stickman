'use strict';
// Холст для рисования. Один раз на новой машине: cd zhivoy && npm install
let H;for(const p of ['@napi-rs/canvas','/home/user/library_M/dvizhok/node_modules/@napi-rs/canvas'])try{H=require(p);break}catch(e){if(e.code!=='MODULE_NOT_FOUND')throw e}
if(!H)throw Error('нет холста: выполни «npm install» в папке zhivoy');
module.exports=H;
