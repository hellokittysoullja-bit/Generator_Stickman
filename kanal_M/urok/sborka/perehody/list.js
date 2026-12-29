// листы проверки: node list.js per odeyalo,voda | node list.js kam|udar|... ; пишет в эту папку
process.env.MD='/home/user/library_M/M08/m';const D='/home/user/library_M/dvizhok/';const fs=require('fs');
const L=require(D+'lib'),Z=require(D+'shapka.js'),K=require(D+'kukla'),Q=require(D+'perehody.js');const {W,H,createCanvas,lerp,clamp}=L;const TT=L.TT;
const cv=()=>{const q=createCanvas(W,H);return[q,q.getContext('2d')]};
const SC={// шесть сцен
 kuh:c=>{Z.kuh(c,0,0);K.kuk(c,820,1040,760,.4,'zevaet')},
 noch:c=>{Z.kab(c,0,{nt:1});K.kuk(c,1100,1040,760,.4,'dumaet',{flip:1})},
 prih:c=>{Z.prih(c);K.kuk(c,900,1040,760,.4,'neset')},
 bass:c=>{Z.bass(c,0);K.kuk(c,1200,1040,760,.4,'mashet')},
 komn:c=>{Z.komn(c);K.kuk(c,620,1040,760,.4,'ruki_vverh')},
 den:c=>{Z.kab(c,0,{col:'ochre'});K.kuk(c,760,1040,760,.4,'facepalm')}};
Object.assign(SC,{chasy:c=>{Z.kab(c,0,{col:'teal',wx:0});Z.el(c,1500,300,130,130,'#EFE6D3',14,3,16);for(let i=0;i<12;i++)Z.li(c,[[1500+Math.sin(i*.5236)*104,300-Math.cos(i*.5236)*104],[1500+Math.sin(i*.5236)*118,300-Math.cos(i*.5236)*118]],7,i);Z.li(c,[[1500,300],[1500,216]],12,3);Z.li(c,[[1500,300],[1556,330]],12,4);K.kuk(c,700,1040,760,.4,'zevaet')},
 tarelka:c=>{Z.stol(c,{col:'rose'});c.fillStyle='#A97B35';c.fillRect(0,300,W,H);Z.el(c,960,560,300,300,'#EFE6D3',14,3,20);Z.el(c,960,560,220,220,'#E3D8C0',8,4,18);Z.el(c,900,560,90,80,'#FFF6E0',10,5,10);Z.el(c,905,565,38,36,'#F2C84B',8,6,9);Z.li(c,[[1010,480],[1060,560],[1030,650]],36,7);Z.li(c,[[1010,480],[1060,560],[1030,650]],20,7,'#B4665A');Z.bx(c,360,330,26,460,'#B9BDBC',9,3);Z.bx(c,1530,330,26,460,'#B9BDBC',9,4)},
 koleso:c=>{c.fillStyle='#8FB7C4';c.fillRect(0,0,W,H);c.fillStyle='#7C8451';c.fillRect(0,960,W,H);for(const x of[620,1240]){Z.el(c,x,790,190,190,'rgba(0,0,0,0)',22,x,18);for(let i=0;i<9;i++)Z.li(c,[[x,790],[x+Math.cos(i*.698)*186,790+Math.sin(i*.698)*186]],4,i)}for(const l of[[[620,790],[800,540],[1130,540],[1240,790]],[[620,790],[900,800],[1130,540]],[[800,540],[900,800]],[[1130,540],[1110,460],[1180,440]],[[800,540],[780,480]]]){Z.li(c,l,30,3);Z.li(c,l,16,3,'#B4665A')}Z.bx(c,730,460,110,30,'#36363A',8,3)},
 solnce:c=>{c.fillStyle='#E9A877';c.fillRect(0,0,W,H);Z.el(c,1480,300,150,150,'#F2C84B',14,3,18);c.fillStyle='#4C566B';for(let i=0;i<9;i++)Z.bx(c,i*220-20,640-((i*97)%200),210,600,['#4C566B','#5A4238','#6C8696'][i%3],10,i);K.kuk(c,620,1040,700,.4,'vboki')}});
const im={};const S=n=>{if(!im[n]){const[q,c]=cv();c.save();SC[n](c);c.restore();im[n]=q}return im[n]};
const PARY={forma:[['chasy','tarelka'],['koleso','solnce']],def:[['kuh','noch'],['bass','prih']],pereg:[['kuh','den'],['noch','den']],glaza:[['noch','prih'],['den','kuh']],otraz:[['den','bass'],['prih','noch']],voda:[['kuh','bass'],['den','noch']],shtamp:[['noch','komn'],['prih','den']]};
const OO={glaza:[{a:[1085,480,46],b:[925,470,46],oa:[1282,470,1],ob:[755,500,.9]},{a:[780,480,44],b:[830,470,44],oa:[645,432,1],ob:[690,470,.9]}],klyaksa:[{x:980,y:560,s:'О',sz:260},{x:640,y:420,col:'#2A2F4A'}],krugT:[{x:850,y:480},{x:1200,y:520,vnutr:1,col:'#8CCAD8',fx:1210,fy:480}],pereg:[{},{os:'y',r:-1}],hlyst:[{},{r:'U'}],dveri:[{n:'47'},{col:'#5E7FA3',n:'12'}],shtamp:[{s:'ДЕНЬ 9'},{s:'5 ЛЕТ'}],rvan:[{},{x:700,sid:5}],prozhog:[{},{x:1200,y:400}],odeyalo:[{},{col:['#7C6B8E','#E2BC62','#C97E6C']}],komiks:[{},{n:6}],zanav:[{},{col:['#5E7FA3','#4B6A8C','#86A5C2']}],forma:[{a:[1500,300,130],b:[960,560,300]},{a:[620,790,190],b:[1480,300,150]}],cherez:[{a:[520,640],b:[1450,560]},{a:[1450,760],b:[500,700]}],otraz:[{},{r:-1}]};
const [C,c]=cv();
const list=(name,n,fn,lab,cols=5,tw=384)=>{const th=tw*H/W,r=Math.ceil(n/cols),q=createCanvas(cols*(tw+6)+6,r*(th+24)+6),s=q.getContext('2d');s.fillStyle='#fff';s.fillRect(0,0,q.width,q.height);let mx=0;for(let i=0;i<n;i++){c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.filter='none';c.globalCompositeOperation='source-over';c.setLineDash([]);c.fillStyle='#f0f';c.fillRect(0,0,W,H);c.save();const t=Date.now();fn(c,i);c.restore();mx=Math.max(mx,Date.now()-t);const x=6+i%cols*(tw+6),y=6+(i/cols|0)*(th+24);s.drawImage(C,x,y,tw,th);s.fillStyle='#000';s.font='15px sans-serif';s.fillText(lab(i),x+3,y+th+17)}fs.writeFileSync(__dirname+'/'+name+'.jpg',q.toBuffer('image/jpeg',86));console.log(name,q.width+'x'+q.height,'макс мс/кадр',mx)};
const raz=(A,B)=>{const a=A.getContext('2d').getImageData(0,0,W,H).data,b=B.getContext('2d').getImageData(0,0,W,H).data;let s=0;for(let i=0;i<a.length;i+=44)s+=Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2]);return s/(a.length/44)/3};
module.exports={L,Z,K,Q,S,SC,PARY,OO,list,raz,C,c,cv,TT,W,H};
if(require.main===module)(async()=>{try{await L.load()}catch(e){}
 const[,,m,arg]=process.argv;if(m=='per')for(const k of arg.split(',')){const P=PARY[k]||PARY.def,O=OO[k]||[{},{}],d=Q.PER2[k].d,n=10;
  list('per_'+k,20,(c,i)=>{const v=i/10|0,p=(i%10)/9*.96+.02,[a,b]=P[v];TT.v=p*d;Q.perehod(k,c,S(a),S(b),p,p*d,O[v])},i=>`${k} ${((i%10)/9*.96+.02).toFixed(2)}`);
  for(const v of[0,1]){const[a,b]=P[v],e=[];for(const p of[0,1]){c.fillStyle='#f0f';c.fillRect(0,0,W,H);TT.v=p*d;Q.perehod(k,c,S(a),S(b),p,p*d,O[v]);e.push(raz(C,S(p?b:a)).toFixed(2))}
   let mg=0;const N=Math.round(d*30);let pr=null,sk=[];for(let i=0;i<=N;i++){c.fillStyle='#f0f';c.fillRect(0,0,W,H);TT.v=i/30;Q.perehod(k,c,S(a),S(b),i/N,i/30,O[v]);const z=c.getImageData(0,0,W,H).data;let q=0;for(let j=0;j<z.length;j+=404)if(z[j]>240&&z[j+1]<20&&z[j+2]>240)q++;mg=Math.max(mg,q)}console.log(' ',k,v,'края A/B:',e.join('/'),'дыр:',mg)}}
})();
