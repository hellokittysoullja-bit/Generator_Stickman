const {K,A,list,L}=require('./l.js');
list('05_zveri',['spit','glaz','golova','odeyalo0','odeyalo.5','idet','klyuet','letit','stoit','b_bezhit','b_zamer','b_sidit','b_pryach','n0','n.3','n.6','n1','obnyal','glaza','razg'],480,400,5,(c,n)=>{c.fillStyle='#8a9a8c';c.fillRect(0,330,480,70);const T=1.4;const P=[235,350];
({spit:()=>A.boris(c,...P,.45,T,{zzz:1}),glaz:()=>A.boris(c,...P,.45,T,{glaz:1}),golova:()=>A.boris(c,...P,.45,T,{glaz:1,oba:1,golova:1}),odeyalo0:()=>A.pod_odeyalom(c,...P,.42,T,0),'odeyalo.5':()=>A.pod_odeyalom(c,...P,.42,T,.55),
idet:()=>A.golubok(c,...P,1.4,T,'idet'),klyuet:()=>A.golubok(c,...P,1.4,T,'klyuet',{cvet:1}),letit:()=>A.golubok(c,...P,1.3,T,'letit',{cvet:2}),stoit:()=>A.golubok(c,...P,1.4,T,'stoit',{cvet:3}),
b_bezhit:()=>A.belka(c,260,350,.75,T,'bezhit',{povodok:[20,120]}),b_zamer:()=>A.belka(c,...P,1,T,'zamer',{povodok:[440,120]}),b_sidit:()=>A.belka(c,...P,1,T,'sidit',{lapy:'oreh'}),b_pryach:()=>A.belka(c,...P,1,T,'pryach',{p:.5}),
n0:()=>A.nelovkost(c,...P,1,T,0),'n.3':()=>A.nelovkost(c,...P,.7,T,.3),'n.6':()=>A.nelovkost(c,...P,.6,T,.6),n1:()=>A.nelovkost(c,...P,.42,T,1),
obnyal:()=>A.obnyalis(c,...P,320,T),glaza:()=>{c.fillStyle='#1B1E2E';c.fillRect(0,0,480,400);A.glaza_t(c,220,200,.8,T,'dosada',{lx:.2,ly:-.4});},razg:()=>A.razgovor(c,T,{kto:'syoma',x:130,y:350,h:310},{kto:'mama',x:350,y:350,h:310},{rep:[[.2,3,'a','ulyb']]})})[n]()},'#C9BFA6');
