// сухой прогон: рисует каждый план в начале, середине, конце и на 6 точках между — ловит падения до сборки. MD=… node suho.js [шаг 0.15]
const L=require(process.env.LIB||'/home/user/library_M/dvizhok/lib.js');const S=require(process.env.MD+'/'+(process.env.ST||'story.js'));
(async()=>{await L.load();const c=L.createCanvas(L.W,L.H),x=c.getContext('2d');const X=S.X;let n=0,e=0;const A=+(process.argv[2]||0),B=+(process.argv[3]||1);
for(let i=0;i<X.length;i++){if(i%B!=A)continue;const a=X[i].t,b=X[i+1]?X[i+1].t:S.END;for(let k=0;k<9;k++){const T=k==8?b+.12:a+(b-a)*k/8+(k?0:.001);x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.filter='none';try{X[i].f(x,T,a,b);n++}catch(r){e++;console.log('ПЛАН',a.toFixed(2),'T',T.toFixed(2),r.message)}}}console.log('проверено',n,'ошибок',e)})();
