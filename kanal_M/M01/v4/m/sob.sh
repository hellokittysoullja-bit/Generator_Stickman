#!/bin/bash
# story.js = старый сюжет М01 + новый слой v4.js
cd /home/user/library_M/M01/v4/m; { grep -v '^X.sort((a,b)=>a.t-b.t);X\[0\]' staryy.js; cat v4.js; echo 'X.sort((a,b)=>a.t-b.t);X[0].t=0;module.exports={X,END:334.4};'; } > story.js
