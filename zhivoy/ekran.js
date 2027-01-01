'use strict';
// Живой экран ноутбука: готовые слои, поверх — курсор, окно сохранения, полоса с огоньком. Координаты 1920×1296
const E=require('./kot.js'),{TAU,clamp,lerp,u,ss,eo,back,spr,hash,pic,kus,ogon,put,ugl,IMG}=E;
const WX=520,WY=430,WW=880,WH=330,KNX=1408,KNY=134,SL=['ek_den','ek_kn','ek_kn_nazh','ek_kursor','ek_okoshko','ek_gotovo','ek_polosa','ek_s20','ek_s21','ek_s22','ek_s23','ek_s24','ek_s25','ek_ch_1431','ek_ch_2108','ek_ch_1840','ek_ch_1120','nb_pered'];
// окно «Сохраняю файл»: пр — доля, sek — сколько осталось (null — ещё не посчитал), t0 — когда сменилась цифра
function okoshko(c,T,o){pic(c,'ek_okoshko',WX-24,WY-20,940,400);const w=640*clamp(o.pr);if(w>6){c.save();put(c,ugl(WX+190,WY+170,Math.max(w,30),38,19));c.clip();pic(c,'ek_polosa',WX+190,WY+170,640,38);c.restore();ogon(c,WX+190+Math.max(w,30)-4,WY+209,74,T,'n',{gl:.5,q:2})}
 if(o.sek!=null){const z=1+.22*Math.exp(-(T-(o.t0??0))*8);c.save();c.translate(WX+378,WY+253);c.scale(z,z);pic(c,'ek_s'+o.sek,0,-35,190,70);c.restore()}}
function ekr(c,T,o={}){pic(c,'ek_den',0,0,1920,1296);if(o.chas)pic(c,'ek_ch_'+o.chas,1772,0,130,46);
 if(o.pech!=null&&o.pech<1){const st='Почти вовремя.';c.font='32px Ruka600';const x0=876,w=286,n=Math.floor(o.pech*st.length+.01),k=n?(c.measureText(st.slice(0,n)).width+2.5)/w:0;if(k<.99)kus(c,'ek_den',2*(x0+w*k),2*838,2*w*(1-k),2*50,x0+w*k,764,w*(1-k),50);if(T%.9<.55){c.fillStyle='#f2524f';c.fillRect(x0+w*k+6,768,5,40)}}
 pic(c,o.kn?'ek_kn_nazh':'ek_kn',KNX,KNY,270,80);
 const okno=(k,f)=>{if(!(k>0))return;const s=k<1?lerp(.82,1,back(k,2)):1;c.save();c.globalAlpha*=clamp(k*4);c.translate(WX+WW/2,WY+WH/2);c.scale(s,s);c.translate(-WX-WW/2,-WY-WH/2);f();c.restore()};
 if(o.ok)okno(o.ok.k??1,()=>okoshko(c,T,o.ok));if(o.got)okno(o.got===true?1:o.got,()=>pic(c,'ek_gotovo',WX-24,WY-20,940,400));if(o.nad)o.nad(c);if(o.kur)pic(c,'ek_kursor',o.kur[0]-10,o.kur[1]-8,84,104)}
module.exports={SL,ekr,okoshko,WX,WY,WW,WH,KNX,KNY};
