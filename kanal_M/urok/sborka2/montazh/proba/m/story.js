// проба сборщика 2: новые переходы, планы камеры, передний план, затемнение, звук раньше картинки, фоны и тишина
const Z=require('/home/user/library_M/dvizhok/shapka.js');const{X,Q,TX,snd,W,H}=Z,D='/home/user/library_M/dvizhok/',M1=require(D+'mesta1'),M2=require(D+'mesta2'),K=require(D+'kukla');const L=require(D+'lib');
const D_=(o)=>Object.assign(X[X.length-1],o);const kart=n=>{const s={};return(c,T)=>{const im=L.img?.['o:'+n];if(im)c.drawImage(im,0,0,W,H)}};
const kuh=(c,T,a)=>{M1.kuhnya30(c,T,{svet:'utro',geroi:(g,t)=>K.kuk(g,820,1000,720,t,'idet1')})},okno=(c,T)=>{const im=L.img['o:m07_sc_okno'];const s=Math.max(W/im.width,H/im.height);c.drawImage(im,(W-im.width*s)/2,(H-im.height*s)/2,im.width*s,im.height*s)};
const ul=(c,T)=>{const im=L.img['o:m07_bg_ulica'];const s=Math.max(W/im.width,H/im.height);c.drawImage(im,0,(H-im.height*s)/2,im.width*s,im.height*s);K.kuk(c,500+(T-8)*170,1000,680,T,K.shag(T*.9,{k:190}),{})};
Q(0,'cut',(c,T)=>kuh(c,T));D_({plan:['obshiy',{x:900}],fon:'komnata',gl:{x:820,y:420,r:700,a:.35}});
Q(3.1,'kalendar',(c,T)=>okno(c,T));D_({plan:['sredniy',{x:1150,y:470}],po:{},fon:'komnata'});
Q(6.3,'shnurok',(c,T)=>kuh(c,T));D_({plan:['naezd',{x:850,y:420,tt:7.4}],zr:[['lampochka',.5,-4]]});
Q(8.6,'elektrichka',(c,T)=>ul(c,T));D_({plan:['dogonyaet',{put:t=>[500+(t-8)*170,560],tt:9.6}],fon:'ulica'});
Q(12.4,'snezhok',(c,T)=>okno(c,T));D_({plan:['za_plechom',{n:-1,x:1000}],tih:[14.2,14.9]});
Q(15.75,'chemodan',(c,T)=>kuh(c,T));D_({plan:['iznutri',{vesh:'korobka',tt:16.3}],fon:'komnata'});
Q(18.7,'cut',(c,T)=>{});D_({plan:['krupno_glaza',{lico:'shok',gl:[[18.7,0,0],[19.4,-.8,.1],[20.2,.8,0]]}]});
Q(21.2,'zontik',(c,T)=>ul(c,T+(-13)));D_({kam:[[21.2,960,540,1.1],[24,1100,560,1.35,'plavno']],kamo:{ruch:.5},per:(c,T,dx)=>M1.kvart_per&&0});
module.exports={X,END:26,corner:null};
