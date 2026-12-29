module.exports=(M,K,Z,L)=>{const {kuk,igra,shag,put}=K,{lerp,clamp,W,H}=L,F=1010;
const cam=(c,x,y,z,f)=>{c.save();c.translate(W/2,H/2);c.scale(z,z);c.translate(-x,-y);f();c.restore()};
const S={};
S.palatka={t:[.4,1.4,2.4,3.4],cols:2,tw:940,f:(c,T,i)=>{M.palatka_detstva(c,T,{stena:[0,0,1,1][i],risunok:i==3?M.palatka_korabl:0,mama:i==1?1:0});M.palatka_detstva_per(c,T)}};
S.detskaya={t:[.5,1,1.5,2],cols:2,tw:940,f:(c,T,i)=>{const X=[960,1440,960,1440][i];cam(c,X,540,1,()=>M.detskaya(c,T,{svet:['den','utro','vecher','noch'][i],palatka:i%2==0,g:c=>kuk(c,i%2?1500:1560,F,520,T,i%2?'chitaet':'ruki_vverh')}));if(i==1)M.detskaya_per(c,T)}};
S.zavtrak={t:[.5,1.2,2,3],cols:2,tw:940,f:(c,T,i)=>{M.zavtrak(c,T,{svet:['utro','den','vecher','noch'][i],g:c=>{kuk(c,840,F,760,T,{...M.SID_M,rL:[230,-760],rR:[280,-770],lL:1,lR:1,kL:'kul',kR:'kul',gol:.12,lico:'obych'},{ly:.6});M.vLapah(c,840+140,F-405,.95)}});M.zavtrak_per(c,T,0)}};
S.metro={t:[.5,1.2,2,3],cols:2,tw:940,f:(c,T,i)=>{cam(c,[960,1640,1500,960][i],540,1,()=>M.metro(c,T,{za:['tonnel','most','stanciya','tonnel'][i],v:i==2?0:1,dver:i==2?1:0,lyudi:1,g:c=>{if(i==1||i==2)kuk(c,1740,F,760,T,{...M.SID_M,rL:[230,-700],rR:[270,-710],lL:1,lR:1,kL:'kul',kR:'kul',gol:.12},{ly:.7});if(i==1||i==2)M.vLapah(c,1740+134,F-376,.8);if(i==0)kuk(c,1080,F,760,T,{rR:[330,-1330],lR:1,kR:'kul',lico:'ustal'})}}));if(i%2==1)M.metro_per(c,T)}};
S.tumba={t:[.5,1.2,2,3],cols:2,tw:940,f:(c,T,i)=>{M.tumba_romana(c,T,{svet:['vecher','den','den','noch'][i],pyl:i==2?1:0,g:c=>{i==0?kuk(c,360,930,190,T,'tolkaet'):i==1?kuk(c,1000,344,190,T,'plechi'):kuk(c,360,930,190,T,'dumaet',{ly:-.8})}});if(i==3)M.tumba_romana_per(c,T)}};
S.kupe={t:[.5,1.2,2.2,3,4,5],cols:2,tw:940,f:(c,T,i)=>{const V=['zapiska','smotrit',{ot:'tyanet',kol:1},{ot:'tyanet',kol:1},{ot:'ah',kol:1},'ulyb'][i];const p=[0,0,.02,.5,1,1][i];const h=[[],[],[1262,690],[1190,768],[],[]][i];if(h.length){const k=1.12;V.rR=[(h[0]-1010)/k,(h[1]-900)/k]}
 M.kupe(c,T,{p,vera:V,vx:V.kol?1010:400,vy:V.kol?900:818,glaz:i==5?1:0,zapiska:0});if(i==1)M.kupe_per(c,T);M.rasskaz_ramka(c)}};
S.poezd={t:[.5,.6,.7,2],cols:2,tw:940,f:(c,T,i)=>{M.poezd_noch(c,T,{tx:i==3?300:-560});M.poezd_noch_per(c,T);M.rasskaz_ramka(c)}};
S.perron={t:[.5,1,2,3],cols:2,tw:940,f:(c,T,i)=>{cam(c,[960,1640,1640,960][i],540,1,()=>M.perron(c,T,{svet:['noch','noch','utro','vecher'][i],px:0,g:c=>{kuk(c,i%2?1240:1150,F,760,T,i==0?'mashet':'stoit',i==1||i==2?{per:{fu:'#D8692B',or:'#A94A1B',og:0,ushi:'oba'}}:{});if(i==1)Z.babka(c,2040,F,700,T,{arm:0})}}));if(i==1)M.perron_per(c,T)}};
S.stranitsa={t:[2,6,3,8,3,16],cols:2,tw:940,f:(c,T,i)=>{M.stranitsa(c,T,{n:[1,1,2,2,3,3][i]});M.stranitsa_per(c,T)}};
S.dyra={t:[0,.04,.14,.2,.3,.45,.6,.8,1],cols:3,tw:640,f:(c,T,i)=>M.dyra(c,c=>M.stranitsa(c,9,{n:1}),c=>{M.kupe(c,T+1,{vera:'zapiska'})},T)};
S.poezd={t:[.5,1.4,2,2.6],cols:2,tw:940,f:(c,T,i)=>{M.poezd_noch(c,T,{tx:[-1200,-1200,-4260,300][i],boris:i==1});M.poezd_noch_per(c,T);M.rasskaz_ramka(c)}};
const kom=c=>{c.fillStyle='#8FA7A0';c.fillRect(0,0,W,900);c.fillStyle='#A07A52';c.fillRect(0,900,W,180);Z.wob(c,0,900,W,900,9,'#141414',1,2);for(let i=0;i<3;i++)Z.plakat(c,1500,360,260,200,()=>Z.ln(c,'КОТ',0,0,60,'#141414'),.03)};
S.svet_dnya={t:[6,8,10,13,16,18.5,20,22],cols:4,tw:470,f:(c,T,i,h)=>{L.TT.v=1;kom(c);M.svetDnya(c,h,{okno:[420,170,420,430],pol:900,x:1150,y:F,g:c=>kuk(c,1150,F,700,1,h<9?'zevaet':h<17?'dumaet':'plechi',{ten:0}),ogon:[1040,560]})}};
S.odin={t:[.5,1.2,2,2.8],cols:2,tw:940,f:(c,T,i)=>{if(i==0)M.odinIstochnik(c,T,{x:330,y:760,r:1100,gx:900,svecha:1,fon:kom,k:1.42,g:c=>kuk(c,860,F,620,T,'stoit',{ten:0}),ten:c=>kuk(c,860,F,620,T,'ruki_vverh',{ten:0})});
 if(i==1)M.odinIstochnik(c,T,{x:960,y:760,r:560,fon:kom,k:1.6,ty:-60,g:c=>kuk(c,960,F,640,T,'na_polu',{ten:0}),dx:0,dy:12,kray:1});
 if(i==2){const f=c=>kuk(c,960,F,760,T,'chitaet',{ten:0});c.fillStyle='#27304A';c.fillRect(0,0,W,H);M.kontur_sveta(c,f,{dx:-14,dy:-5})}
 if(i==3){M.serovse(c,1,c=>M.zavtrak(c,T,{g:c=>kuk(c,840,F,760,T,{...M.SID_M,lico:'skuka',gol:.1})}),c=>M.lezhit_kniga?0:Z.g(c,980,770,1,()=>M.vLapah(c,0,-60,1.1)),{svet:12})}}};
// полосы движения: подряд идущие кадры
const pol=(t0,n,dt,f,o={})=>({t:[...Array(n)].map((_,i)=>t0+i*dt),cols:4,tw:470,f,...o});
S.d_odeyalo=pol(0,12,.1,(c,T)=>{const p=L.eo?K.hod((T-.1)/.9,'myagko'):T;const[hx,hy]=[Z.lerp(1262,1120,p),Z.lerp(690,846,p)];M.kupe(c,T+3,{p,vx:1010,vy:900,vera:{ot:'tyanet',kol:1,lean:.3-.28*p,rR:[(hx-1010)/1.12,(hy-900)/1.12]}});M.rasskaz_ramka(c)});
S.d_dyra=pol(0,12,1/12,(c,T)=>M.dyra(c,c=>M.stranitsa(c,9,{n:1}),c=>M.kupe(c,T+1,{vera:'zapiska'}),T/.95));
S.d_metro=pol(1,8,1/15,(c,T)=>cam(c,[960][0],540,1,()=>M.metro(c,T,{})));
S.d_poezd=pol(1,8,1/15,(c,T)=>{M.poezd_noch(c,T,{});M.poezd_noch_per(c,T)});
S.krup={t:[1.2,2,3,.6],cols:2,tw:940,f:(c,T,i)=>{if(i==0)cam(c,760,700,2.2,()=>M.palatka_detstva(c,T,{}));if(i==1)cam(c,1080,500,1.7,()=>M.metro(c,T,{g:c=>kuk(c,1080,F,760,T,{rR:[330,-1330],lR:1,kR:'kul',lico:'ustal'})}));if(i==2)cam(c,1500,700,1.9,()=>M.kupe(c,T,{p:1,vera:0,glaz:1}));if(i==3)cam(c,400,520,1.9,()=>M.kupe(c,T,{vera:'zapiska'}))}};
// герой идёт сквозь место: камера за ним, передний план едет быстрее
S.d_hodit=pol(0,8,.1,(c,T)=>{const x=1200+T*330,X=x+160;cam(c,X,540,1,()=>M.perron(c,T+3,{svet:'utro',g:c=>kuk(c,x,F,760,T,shag(T*330/404,{}))}));M.perron_per(c,T,-(X-1360)*1.8)});
S.d_sadik=pol(0,8,.1,(c,T)=>{const x=900+T*330;cam(c,x+60,540,1,()=>M.detskaya(c,T+3,{svet:'utro',g:c=>kuk(c,x,F,760,T,shag(T*330/404,{}))}))});
return S};
