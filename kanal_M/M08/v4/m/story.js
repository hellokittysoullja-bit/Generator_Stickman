// М08 v4: основа — вторая версия (титры, позы, предметы); из третьей взяты только сцены, которые сильнее (VZ)
const Z=require('/home/user/library_M/dvizhok/shapka.js');const XX=Z.X;const {TX,Y,GT,RT}=Z;const L=require('/home/user/library_M/dvizhok/lib');
require('./v2.js');const V2=XX.splice(0);require('./v3/story.js');const V3=XX.splice(0);V2.sort((a,b)=>a.t-b.t);V3.sort((a,b)=>a.t-b.t);
// [начало, конец, титры поверх] — из третьей версии
const VZ=[
 [22.10,26.20,[['НЕ ЗАСТАВИТ',960,960,170,25.5,{color:GT}]]],
 [31.55,34.40,[]], // прихожая с говорящим ковриком
 [61.75,68.35,[]], // тренер порядка
 [99.65,106.05,[['ВНИМАНИЕ УБЕЖАЛО',960,190,120,101.9,{color:Y,off:103.8}],['МЕЛОЧИ НЕ ВИДИШЬ',960,190,120,104.0,{color:RT}]]], // белка-внимание
 [111.45,122.55,[['ОДНА ВЕЩЬ С СОБОЙ',960,970,118,116.6,{color:GT,off:119.0}]]], // проход из комнаты на кухню
 [211.45,224.35,[['10 МИНУТ',960,960,190,213.7,{color:Y,off:215.6}],['ДУМАТЬ — ПОТОМ',960,970,130,217.0,{off:220.6}],['ДЗЫНЬ!',960,960,190,221.2,{color:Y,s:'dzyn'}]]], // уборка на скорость
 [224.35,228.35,[]], // куча по пояс
 [265.95,270.50,[['МЕШАЮТ ДРУГ ДРУГУ',960,970,118,267.1,{color:RT}]]]]; // мозг на нитках
const X=[];const vnutri=t=>VZ.some(([a,b])=>t>=a-.001&&t<b-.001);
const SDV={'26.45':26.20,'69.20':68.35,'106.25':106.05,'122.75':122.55,'228.35':228.35};
for(const x of V2){const t=SDV[x.t.toFixed(2)]??x.t;if(t!==x.t)x.t=t;if(!vnutri(x.t))X.push(x)}
for(const [a,b,tt] of VZ){for(let i=0;i<V3.length;i++){const x=V3[i],e=(V3[i+1]||{t:318.3}).t;if(e<=a+.001||x.t>=b-.001)continue;const y={...x,t:Math.max(x.t,a)};if(x.t<a)y.tr='zoom';if(tt.length){const f=x.f;y.f=(c,T,...q)=>{f(c,T,...q);TX(c,T,tt,a)}}X.push(y)}}
{const x=X.find(x=>Math.abs(x.t-270.65)<.02);x.t=270.5}
X.sort((a,b)=>a.t-b.t);
// переходы по смыслу
for(const[t,k]of[[11.25,'dveri'],[46.00,'kalendar'],[83.95,'korobka'],[132.45,'listva'],[136.85,'kalendar'],[166.75,'zastezhka'],[184.75,'telefon'],[188.85,'zevok'],[228.35,'zoom'],[237.85,'zanav'],[277.75,'hlyst']]){const x=X.find(x=>Math.abs(x.t-t)<.02);if(!x)throw Error('нет плана '+t);x.tr=k}
module.exports={X,END:318.3,corner:null};
