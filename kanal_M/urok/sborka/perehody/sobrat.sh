# src1..4 + perfect-freehand → dvizhok/perehody.js
cd /home/user/library_M/urok/sborka/perehody; node -e "
const fs=require('fs'),L='/home/user/library_M/urok/remeslo/lib_proba/node_modules/perfect-freehand/';let s=[1,2,3,4].map(i=>fs.readFileSync('src'+i+'.js','utf8')).join('');
const f=fs.readFileSync(L+'dist/esm/index.mjs','utf8').replace(/\/\/# source.*/,'').trim().replace(/export\{.*\};?\$/,'return R');s=s.replace('/*FREEHAND*/',()=>f).replace('LICENSE*/',()=>fs.readFileSync(L+'LICENSE','utf8').trim()+'*/');fs.writeFileSync('/home/user/library_M/dvizhok/perehody.js',s)"
MD=/home/user/library_M/M08/m node -e "const Z=require('/home/user/library_M/dvizhok/shapka.js'),Q=require('/home/user/library_M/dvizhok/perehody.js');console.log('совпало имён:',Object.keys(Q).filter(k=>k in Z).join(' ')||'нет',Object.keys(Q.PER2).length,'переходов')"
