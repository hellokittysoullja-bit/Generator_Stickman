const{list,lin,I}=require('./pol.js');const w=process.argv[2];
const st=(c,x,y,b,h=20)=>{c.fillStyle='#8A6A48';c.strokeStyle='#141414';c.lineWidth=7;c.fillRect(x,y,b,h);c.strokeRect(x,y,b,h);for(const q of[x+20,x+b-40]){c.fillRect(q,y+h,20,1010-y-h);c.strokeRect(q,y+h,20,1010-y-h)}};
if(w=='f')list('a_anfas',[['zametil',.2,1.7],['rashohotalsya',.3,3.4],['zevnul',.3,2.6],['v_kapyushon',.3,3.2],['vskipel',.2,2.9],['zakatil',.2,1.9],['ustydilsya',.2,2.4],['vspyhnul',.2,2.2]].map(([n,a,b])=>({im:n,t:lin(1+a,1+b,9),f:(c,T)=>I.morda(c,T,[[1,n]],{x:400,y:470,r:210})})),{w:800,h:900,m:.33,n:9});
if(w=='v'){const X=640;const dv=t=>Math.max(0,Math.min(1,(t-.74)/.9)),D=[700,1010,210,620];
 list('a_veshi',[
 {im:'берёт',t:lin(.3,2,9),f:(c,T)=>{st(c,430,690,360);I.akt(c,T,[[.4,'берёт','kruzhka',[520,660]]],{x:300})}},
 {im:'кладёт',t:lin(.3,2,9),f:(c,T)=>{st(c,430,690,360);I.akt(c,T,[[-2,'держит','yabloko'],[.4,'кладёт',560,664],[1.2,'лицо','ulyb']],{x:300})}},
 {im:'с пола',t:lin(.3,2,9),f:(c,T)=>I.akt(c,T,[[.4,'берёт','klyuch',[470,930]]],{x:300})},
 {im:'дверь',t:lin(.3,2.2,9),f:(c,T)=>{I.dversy(c,...D,ease(dv(T)),{nap:-1});I.akt(c,T,[[.4,'открывает',p=>I.dvRuchka(...D,p,{nap:-1}),{d:.9}]],{x:440})}},
 {im:'холод.',t:lin(.3,3,9),f:(c,T)=>{I.dversy(c,120,1010,260,680,ease(dv(T)),{nap:1,col:'#EDEBE6',fil:0,dlin:1,temno:'#CFE3EA'});I.akt(c,T,[[.4,'открывает',p=>I.dvRuchka(120,1010,260,680,p),{d:.9}],[1.75,'принюхался']],{x:600,flip:1})}},
 {im:'печатает',t:lin(.5,3,9),f:(c,T)=>{st(c,430,700,330);c.fillStyle='#33363E';c.fillRect(470,684,150,14);c.beginPath();c.moveTo(620,690);c.lineTo(680,560);c.lineTo(692,560);c.lineTo(636,698);c.fill();I.akt(c,T,[[.4,'печатает',540,680,{d:2.4}]],{x:250,nachalo:'sidit_rovno'})}},
 {im:'наливает',t:lin(.4,3.8,9),f:(c,T)=>{st(c,430,690,360);c.save();c.translate(560,660);c.scale(.53,.53);I.VESH.kruzhka(c,T);c.restore();I.akt(c,T,[[.4,'наливает',560,650,{d:3}]],{x:270})}},
 {im:'листает',t:lin(.4,3,9),f:(c,T)=>I.akt(c,T,[[.1,'листает',2.6],[1.5,'telo',{d:1.4,k:[[.1,.12,'m',{lico:'smeh'}],[1,.3,'m',{vse:1}]]}]],{x:300})}],{w:800,h:900,m:.33,n:9})}
function ease(p){return p*p*(3-2*p)}
if(w=='d')list('a_dvoe',[
 {im:'даёт',t:lin(.3,2.6,8),f:(c,T)=>{const[a,b]=I.peredal(.5,720,680,'podarok');I.vmeste(c,T,[{x:450,S:[[-3,'держит','podarok'],...a,[1.3,'лицо','ulyb']]},{kto:'mama',x:990,flip:1,S:[...b,[1.2,'растрогался']]}])}},
 {im:'толкает',t:lin(.3,2.4,8),f:(c,T)=>{const[a,b]=I.tolknul(.6,760,620);I.vmeste(c,T,[{x:560,S:[...a,[1.4,'обиделся']]},{kto:'ryzhiy',x:880,flip:1,S:b}])}},
 {im:'обнял',t:lin(.2,3.2,8),f:(c,T)=>I.vmeste(c,T,[{x:300,S:[[.2,'idet',620],[1.2,'обнимает',{d:1.6}]]},{kto:'sestra',x:830,flip:1,S:[[1.25,'обнимает',{d:1.6,fz:-1}]]}])},
 {im:'переглянулись',t:lin(.4,2.2,8),f:(c,T)=>{const[a,b]=I.pereglyad(.5);I.vmeste(c,T,[{x:450,S:[...a,[2,'пожал плечами']]},{kto:'kollega',x:920,S:[...b,[1.9,'закатил глаза']]}])}},
 {im:'говорит — скучает',t:lin(.4,5.4,8),f:(c,T)=>I.vmeste(c,T,[{kto:'nachalnik',x:420,S:[[.1,'смотрит',{na:1}],[.4,'говорит',4.6]]},{x:950,flip:1,S:[[.4,'слушает',1.6],[2,'заскучал',{dlya:.6}],[4.6,'клюёт носом и просыпается']]}])},
 {im:'трое',t:lin(.4,4.4,8),f:(c,T)=>I.vmeste(c,T,[{kto:'babushka',x:330,S:[[.3,'говорит',2.2,{vsluh:1}],[2.7,'расхохотался до слёз']]},{x:720,flip:1,S:[[.1,'смотрит',{na:0}],[2.5,'хлопнул себя по лбу']]},{kto:'mama',x:1080,flip:1,S:[[.3,'слушает',2],[2.6,'хихикнул']]}])}
 ],{w:1360,h:900,m:.215,n:8});
if(w=='s'){const S=[[.3,'идёт устало к 620'],[2.2,'заметил'],[3.4,'берёт','pismo',[770,650]],[4.6,'удивился вещи в лапе',{dlya:.4}],[7.2,'осенило'],[9.2,'идёт торопится к 1500',{yuz:1}]];console.log(I.kogda(S,{x:100}));const R=[0,1,2,3].map(j=>({im:'',t:lin(.3+j*2.8,.3+j*2.8+2.5,8),f:(c,T)=>{st(c,700,680,300);I.akt(c,T,S,{x:100})}}));list('a_spektakl',R,{w:1700,h:900,m:.17,n:8,x0:-50})}
