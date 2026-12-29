const D='/home/user/library_M/dvizhok/';exports.list=require('./list.js');const V=exports.V=require(D+'veshi2.js'),K=exports.K=require(D+'kukla.js');
exports.q=(n,k,o,T,y=400,x=240)=>[n+' '+JSON.stringify(o||{}).slice(0,40),(c,t)=>V[n](c,x,y,k,t,o||{}),T];
exports.G=(n,o,T=1.3,p='stoit',ko)=>['на голове '+n,(c,t)=>K.kuk(c,240,800,760,t,p,{hat:V.naGol(V[n],o),...ko}),T];
// в лапе: крупно правая лапа
exports.Lp=(n,p,o,T=1.3,x=130,y=590)=>['в лапе '+n,(c,t)=>K.kuk(c,x,y,760,t,p,{vR:V.vLapu(V[n],o)}),T];
