// ii.js M04 story_v1.js|story.js: где на экране целая ИИ-картинка (сцена или фон)
const [,,m,st]=process.argv,R='/home/user/library_M/';process.env.MD=R+m+'/m';
const L=require('./dvizhok/lib.js');const {createCanvas,W,H}=L;
(async()=>{await L.load();const {X,END}=require(R+m+'/m/'+st);const cv=createCanvas(W,H),c=cv.getContext('2d');let hit=0;
const od=c.drawImage.bind(c);c.drawImage=(im,...a)=>{const q=c.getTransform();const w=(a.length>=8?a[6]:a[2]||im.width)*Math.abs(q.a);if(im!==cv&&im.width>=900&&w>=1500&&im.constructor.name=='Image')hit=1;return od(im,...a)};
const r=[];X.forEach((x,i)=>{const e=(X[i+1]||{t:END}).t,T=x.t+(e-x.t)*.7;hit=0;L.TT.v=T;c.setTransform(1,0,0,1,0,0);c.save();try{x.f(c,T,(T-x.t)/(e-x.t),i)}catch(q){}c.restore();if(hit)r.push(+x.t.toFixed(2))});
console.log(JSON.stringify(r))})().catch(e=>console.log('ERR',e.message))
