'use strict';
const Z='../../../zhivoy/',{scena}=require(Z+'scena.js'),SH=require(Z+'shablony.js'),L5=require(Z+'gotovye.js'),M=require(Z+'mir.js'),D=require(Z+'detali.js'),P=require(Z+'priemy.js');
const {W,H,TAU,lerp,u,ss,eo,ei,back,kf,pic,lin_,ugl,put,ten,krP}=M,PL=[],NAD=[],add=e=>(PL.push(e),e);
const K='#e2433f',G='#2fa84f';
const papka=f=>({sl:f});
add(SH.statya('s20',59.03,63.17,{ist:'ward2017',kto:'uf_n',nad:'ИССЛЕДОВАНИЕ 2017',t:61.3}));
add(L5('s41b','s21',63.17,73.9,{k:[[231.4,64.7],[233.4,67.3],[235.5,70.4],[236.9,72.25]],t:1}));
add(scena('s25',73.9,77.95,{kot:{n:'k_cheshet',x:960,rost:760,gl:T=>{const a=T*2.1;return[960+Math.cos(a)*560,225+Math.sin(a)*85]}},
 dop:(c,T)=>{const L=[['7','#ffd35c'],['К','#9fd0ff'],['3','#b9ecb0'],['Р','#ffc2b0'],['9','#d9c8ff'],['М','#ffe7a3']],n=Math.min(6,1+Math.floor((T-74.9)/.3));for(let i=0;i<n;i++){const a=i/6*TAU+T*1.15,z=Math.sin(a),x=960+Math.cos(a)*640,y=225+z*85,k=back(u(T,74.9+i*.3,75.1+i*.3),1.6)*(1+.14*z);if(k<=0)continue;c.save();c.translate(x,y);c.scale(k,k);c.rotate(.12*Math.sin(T*2+i));const Q=ugl(-62,-74,124,148,16);put(c,Q);c.save();c.shadowColor='rgba(74,44,32,.3)';c.shadowBlur=18*M.zt(c);c.fillStyle=L[i][1];c.fill();c.restore();lin_(c,Q,7,M.TU,i+1,true);M.nad(c,L[i][0],0,36,104,{al:'center',ob:0,col:'#1b1815'});c.restore()}},
 ruka:[['много сразу',1640,930,68,76.3,{al:'c',col:K}]],zv:[[76.8,'swoosh','карточки кружат над головой']]}));
add(L5('s42a','s26',77.95,81.79,{t:1}));
add(L5('s42b','s27',81.79,84.67,{sl:{ward2017:['ward2017','the mere presence of these devices reduces available cognitive capacity']},t:{'телефон рядом,':'экраном вниз','и думать труднее':'не помогло'}}));
const s28=add(SH.krug('s28',84.67,88.83,{zg:'твоё внимание',A:[[.74,'письмо',85.0,'#8fd6a0'],[.26,'телефон',86.3,'#ef5f55']],sprava:true}));
add(scena('s29',88.83,91.87,{kot:{n:'k_ruka',x:500,rost:740,gl:[[88.8,'z'],[90.2,[1350,420]]],pozy:[[90.9,'kot_plechi',740]]},ruka:[['проверил на себе',1430,330,92,89.5,{al:'c'}],['самым глупым способом',1430,450,62,90.3,{al:'c',col:K}]]}));
add(SH.stol('s30',91.87,95.29,{A:[[91.87,[1500,1500,.1,1]],[92.55,[1330,860,-.1,1]],[93.05,[1330,860,-.1,0]],[93.35,[1330,860,-.1,0]],[93.75,[900,640,-.25,1]],[94.0,[860,560,-.25,0]],[94.2,[900,590,-.25,1]],[94.4,[820,560,-.25,0]],[94.6,[880,590,-.25,1]],[94.85,[850,560,-.25,0]],[95.29,[860,570,-.25,1]]],sloi:['v_tlezh'],
 na:(c,T)=>{const q=Math.min(1,u(T,91.87,92.95)),x=lerp(1480,1330,ss(q)),y=lerp(1380,800,ss(q));c.save();c.translate(x,y);c.rotate(-.12);c.shadowColor='rgba(40,24,16,.4)';c.shadowBlur=(8+26*(1-q))*M.zt(c);c.shadowOffsetY=(6+26*(1-q))*M.zt(c);pic(c,'v_tlezh',-230,-131,460,262);c.restore()},zv:[[93.0,'oof','телефон лёг на стол']]}));
add(scena('s31',95.29,98.91,{kot:{n:'kot_kosit',x:620,y:1000,rost:600,gl:[[95.3,[300,900]],[96.98,1],[97.7,[300,900]],[98.14,1]]},p:[{n:'d_nast',x:1180,y:300,h:330,ten:1,nad:(c,T)=>{for(const [a,l,w] of [[T*.9,60,11],[T*6,92,7]])lin_(c,[[0,0],[Math.sin(a)*l,-Math.cos(a)*l]],w,M.TU,2)}},{n:'v_tlezh',x:1440,y:950,w:420,r:-.02}],
 pod:(c,T)=>{lin_(c,[[40,1008],[1880,1008]],9,M.TU,3)},ruka:[['каждые 2 минуты',1450,570,76,96.98,{al:'c',st:[[1480,600],[1500,690],[1470,790]]}]]}));
add(scena('s32',98.91,101.71,{kot:{n:'k_pech',x:440,rost:620,gl:0},p:[{d:(c,T)=>D.kastr(c,T,520,u(T,99.1,100.9)),x:1300,y:960,w:620,h:560,stoit:1,ten:0}],udar:[100.4],ruka:[['вот-вот закипит',820,250,98,100.0,{al:'c',col:K}]],zv:[[100.5,'fast_whoosh','крышка запрыгала']]}));
add(scena('s33',101.71,104.02,{kam:[[101.71,[985,545,1.05]],[104.02,[960,540,1.02]]],kot:{n:'kot_tel2',x:440,rost:620,gl:[[101.7,1]]},p:[{d:(c,T)=>D.kastr(c,T,520,1),x:1300,y:960,w:620,h:560,stoit:1,ten:0},{n:'uv_kto',x:1300,y:330,w:560,ot:'pop',t:102.1,kach:.6}],ruka:[['вдруг ответили?',590,190,84,102.14,{al:'c'}]],zv:[[102.1,'notify_2','уведомление выпрыгнуло из кастрюли']]}));
add(SH.lupa('s34',104.02,106.86,{e:s28,ts:88.6,tx:1030,ty:470,x:985,y:515,r:205,k:1.8,t:104.3,nad:'ЭТА ЧАСТЬ ЗАНЯТА',tn:104.9,nx:640,ny:102,kg:68}));
add(scena('s35',106.86,109.61,{kot:{n:'k_ruki',x:560,rost:720,gl:[[106.9,0],[107.9,'z']]},p:[{n:'d_stolik',x:1370,y:1010,h:520,stoit:1},{n:'v_tlezh',x:1370,y:505,w:360}],ruka:[['не открывал',1370,280,104,107.53,{al:'c'}]]}));
add(L5('s8c','s36',109.61,111.7,{t:1}));
add(scena('s37',111.7,116.22,{kot:[],p:[{x:560,y:1000,h:900,w:660,stoit:1,sloi:['uf_1','zru_l','zru_r'],d:(c,T)=>{D.uchenik(c,'u_1',-330,-900,.703,T,{gl:kf(T,[[111,[.1,.9]],[115.2,[.1,.9]],[115.4,[1,-.2],eo],[116.3,[1,-.2]]])})}},{n:'uv_kto',x:1370,y:560,w:760,r:.02,ot:'r',t:114.85,kach:.5}],ruka:[['Флорида',1370,260,118,112.81,{al:'c',col:'#e0872b'}]],zv:[[114.9,'notify_2','пришло сообщение']]}));
add(scena('s39',116.22,118.71,{kam:[[116.22,[960,540,1]],[118.71,[985,545,1.045]]],kot:[],p:[{x:560,y:1000,h:900,w:660,stoit:1,sloi:['uf_1','zru_l','zru_r'],d:(c,T)=>{D.uchenik(c,'u_1',-330,-900,.703,T,{gl:kf(T,[[116,[1,-.2]],[117.2,[1,-.2]],[117.4,[.1,.9],eo],[119,[.1,.9]]])})}},{n:'uv_kto',x:1370,y:560,w:760,r:.02,kach:.5}],ruka:[['не открыли',1370,800,100,117.1,{al:'c',col:K}]]}));
add(SH.stolbiki('s40',118.71,124.63,{zg:'ошибки',B:[[.3,'тихо',118.9,G],[.9,'пришло',119.5,K],[.93,'переписка',122.6,'#ff9d4d']]}));
module.exports={PL,NAD};
