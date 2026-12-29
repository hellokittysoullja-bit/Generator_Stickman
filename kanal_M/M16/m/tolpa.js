// ТОЛПА: 14 советов — живые вещи на ножках. pun(c,i,x,y,h,T,{f:фаза шага,lico,ruki,nomer,ser,r,lx}) — x,y ступни; h — высота без ножек
const DD='/home/user/library_M/dvizhok/';const Z=require(DD+'shapka.js');const{INK,clamp,lerp,rnd,el,sh,li,bx,ln}=Z,L=require(DD+'lib');const V2=require(DD+'veshi2'),O=require(DD+'ozhiv');const{sin,cos,PI,max,min,abs}=Math;
// имя, рост относительно h, середина глаз (доля высоты), радиус глаз, цвет век
const PU=[['budilnik_zl',1,0,0,'подъём в 6:00'],['limon',1,.40,.10,'вода с лимоном'],['utochka',.86,0,0,'холодный душ'],['girya',.9,0,0,'зарядка'],['dnevB',.8,.4,.10,'дневник'],['kashaS',.74,.36,.10,'каша с семечками'],['roman',.7,.5,.10,'чтение'],['tortKus',.76,.46,.09,'без сахара'],['ked',.62,.44,.085,'прогулка'],['termos',1.05,.42,.09,'десять стаканов'],['kovrik',.62,.5,.11,'растяжка'],['seyf',.86,.36,.08,'без телефона'],['maskaS',.6,0,0,'медитация'],['podushka',.62,.56,.11,'сон в 22:00']];
const V3=require(DD+'veshi3');
const ked=c=>{sh(c,[[-150,0],[-156,-60],[-150,-190],[-70,-206],[-40,-150],[60,-110],[140,-84],[164,-30],[160,0]],'#C4553F',13,3);sh(c,[[-160,6],[-162,-34],[168,-34],[170,-8],[156,8]],'#F6F1E4',11,5);for(let i=0;i<3;i++)li(c,[[-46+i*36,-150+i*17],[-14+i*36,-176+i*17]],10,i+9,'#F6F1E4');li(c,[[-120,-70],[-60,-96],[-10,-66]],10,14,'#F6F1E4')};
const vid=(c,i,h,T)=>{const n=PU[i][0];if(n=='ked'){c.save();c.scale(h/214,h/214);ked(c);c.restore();return}O.stavka(c,n=='dnevB'?['dnevB',{s:'торт',zakr:1}]:n=='podushka'?['podushka',{mk:'22:00'}]:n=='budilnik_zl'?['budilnik_zl',{s:'6:00',f:'hitro'}]:n,h,T,h*1.5)};
const KH={};const kart=(i,ser)=>{const k=i+(ser?'s':'');if(KH[k])return KH[k];const q=L.createCanvas(620,520),c=q.getContext('2d');c.translate(310,500);const v=L.TT.v;L.TT.v=1;vid(c,i,430*PU[i][1]/1.05,1);L.TT.v=v;if(ser){c.setTransform(1,0,0,1,0,0);const D=c.getImageData(0,0,620,520),d=D.data;for(let j=0;j<d.length;j+=4){const y=d[j]*.3+d[j+1]*.59+d[j+2]*.11;d[j]=d[j+1]=y*.75+34;d[j+2]=y*.75+40}c.putImageData(D,0,0)}return KH[k]=q};
const pun=(c,i,x,y,h,T,o={})=>{const f=o.f??null,n=h*.3,b=f==null?abs(sin(T*2.2+i*1.7))*h*.025:abs(sin(f*6.283))*h*.09,H=h*PU[i][1],q=h/200;c.save();c.translate(x,y);if(o.flip)c.scale(-1,1);if(o.r)c.rotate(o.r);
 if(o.ten!==0){c.fillStyle='rgba(0,0,0,.18)';c.beginPath();c.ellipse(0,4,h*.42,h*.07,0,0,7);c.fill()}
 c.save();c.scale(q,q);V2.nog(c,0,-n/q-6,30,n/q-4,f,T,{w:12});c.restore();
 c.translate(0,-n-b+h*.06);c.rotate(f==null?sin(T*1.7+i)*.025:sin(f*6.283)*.07);
 const s=430*PU[i][1]/1.05,kk=H/s,ru=o.ruki||'vniz',w=h*.34;
 c.save();c.scale(q,q);for(const z of[-1,1]){const a=sin(T*(ru=='ura'?14:3)+i+z)*10,P=ru=='ura'?[[z*62,-90],[z*108,-140],[z*(100+a),-216]]:ru=='bok'?[[z*62,-90],[z*122,-76],[z*74,-40]]:f!=null?[[z*62,-84],[z*98,-60],[z*96+sin(f*6.283)*z*44,-24]]:[[z*62,-84],[z*98,-60],[z*(90+a*.4),-20]];li(c,P,21,z+4);li(c,P,11,z+4,'#3A3D45');const e=P[2];el(c,e[0],e[1],14,14,'#F6F1E4',6,z+7,8)}c.restore();
 c.save();c.scale(kk,kk);c.drawImage(kart(i,o.ser),-310,-500);c.restore();
 const ey=PU[i][2];if(ey)V2.mord(c,0,-H*ey,h*PU[i][3],T,o.lico||'dovol',{d:h*PU[i][3]*1.3,ph:i*.7,sk:'#D8C9A6',lx:o.lx||0,ly:o.ly});
 c.restore();
 if(o.nomer){c.save();c.translate(x+h*.46,y-n-H*.95);el(c,0,0,h*.17,h*.17,'#F2C14E',6,i,10);ln(c,''+(i+1),0,3,h*.2,INK,'center');c.restore()}
 if(o.krest){const p=clamp(o.krest),r=h*.55;li(c,[[x-r,y-h*.6-r],[x-r+2*r*min(1,p*2),y-h*.6-r+2*r*min(1,p*2)]],h*.09,i+3,'#E2503A');if(p>.5)li(c,[[x+r,y-h*.6-r],[x+r-2*r*(p*2-1),y-h*.6-r+2*r*(p*2-1)]],h*.09,i+8,'#E2503A')}};
module.exports={PU,pun,ked,kart};
