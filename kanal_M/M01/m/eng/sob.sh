cd /home/user/library_M/M01/m/eng; { grep -v 'module.exports={X,END' story_v1.js; cat v2.js v3.js; echo 'X.sort((a,b)=>a.t-b.t);X[0].t=0;module.exports={X,END:334.4};'; } > story.js
