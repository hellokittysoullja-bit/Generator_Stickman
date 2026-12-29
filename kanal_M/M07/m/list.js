const {X,END}=require('./eng/story');const t=X.map((x,i)=>{const e=(X[i+1]||{t:END}).t;return Math.max(x.t+.35,e-.25).toFixed(2)});console.log(t.join('\n'))
