// полоса подряд идущих кадров (1/30 с), герой в сценах живой: node polosa.js имя1,имя2
const X=require('./list.js'),{L,Q,Z,K,list,cv,TT}=X;const S1=(c,T)=>{Z.kuh(c,T,0);K.kuk(c,820,1040,760,T,'idet1')},S2=(c,T)=>{Z.kab(c,T,{col:'ochre'});K.kuk(c,900,1040,760,T,'ruki_vverh')};
(async()=>{await L.load();for(const k of process.argv[2].split(',')){const d=Q.PER2[k].d,t=1,n=20,t0=t-d*Q.PER2[k].do-.034,N=Math.min(35,Math.ceil(d*30)+3);const[A,a]=cv(),[B,b]=cv();
list('pol_'+k,N,(c,i)=>{const T=t0+i/30;TT.v=T;a.save();S1(a,T);a.restore();b.save();S2(b,T);b.restore();const p=Q.pD(k,T,t);if(p===null)c.drawImage(T<t?A:B,0,0);else Q.perehod(k,c,A,B,p,T)},i=>k+' '+(t0+i/30).toFixed(3),7,274)}})();
