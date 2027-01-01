'use strict';
// Ровный срез слоя, видимый в кадре: рисунок когда-то обрезали рамкой картинки (лапа, стол, нижний край фона), и этот прямой край
// оказался не за кадром и не под другим предметом. Читает proverka.py через rend.js nadpisi; повод — лапа с телефоном на 1:33 в L05.
const GL=6,KR={};
// открытые стороны слоя: где рисунок упирается в край своей картинки → [сторона, [[место, r, g, b], …]], цвет взят на 5 px внутрь
function storony(E,n){if(KR[n])return KR[n];const im=E.IMG[n];if(!im)return KR[n]=[];const w=im.width,h=im.height,A=[];
 const kus=(x,y,ww,hh)=>{const c=E.createCanvas(ww,hh),g=E.cx(c);g.drawImage(im,-x,-y);return g.getImageData(0,0,ww,hh).data};
 const st=(d,ww,hor,s)=>{const L=[],dal=s=='n'||s=='p';for(let i=0;i<(hor?w:h);i+=6){const q=j=>(hor?(dal?GL-1-j:j)*ww+i:i*ww+(dal?GL-1-j:j))*4,a=q(0),b=q(GL-1);if(d[a+3]>200&&d[b+3]>200)L.push([i,d[b],d[b+1],d[b+2]])}if(L.length>4)A.push([s,L])};
 st(kus(0,0,w,GL),w,true,'v');st(kus(0,h-GL,w,GL),w,true,'n');st(kus(0,0,GL,h),GL,false,'l');st(kus(w-GL,0,GL,h),GL,false,'p');return KR[n]=A}
// S — слои кадра с их положением (E.UCH.SR), d — точки готового кадра. Точка среза видна, если внутри неё цвет самого слоя, а снаружи — другой.
// Считается самый длинный кусок подряд: разбросанные точки — это просто похожий цвет у предмета, который лежит сверху.
function srezy(E,S,d){const {W,H}=E,R=[],sv=j=>d[j]*.3+d[j+1]*.59+d[j+2]*.11;
 for(const [n,a,b,c,e,f,g] of S){const im=E.IMG[n],z=Math.hypot(a,b);for(const [s,L] of storony(E,n)){const nx=s=='l'?-1:s=='p'?1:0,ny=s=='v'?-1:s=='n'?1:0,l=Math.hypot(a*nx+c*ny,b*nx+e*ny)||1,ux=(a*nx+c*ny)/l,uy=(b*nx+e*ny)/l;let px=0,r=null,nach=null,pred=-99;
  for(const [i,r0,g0,b0] of L){const x=s=='l'?0:s=='p'?im.width:i,y=s=='v'?0:s=='n'?im.height:i,X=a*x+c*y+f,Y=b*x+e*y+g,v=5*Math.max(1,z),ix=Math.round(X-ux*v),iy=Math.round(Y-uy*v),ox=Math.round(X+ux*4),oy=Math.round(Y+uy*4);
   if(Math.min(ix,ox)<2||Math.min(iy,oy)<2||Math.max(ix,ox)>W-3||Math.max(iy,oy)>H-3)continue;const p=(iy*W+ix)*4,q=(oy*W+ox)*4;
   if(Math.abs(d[p]-r0)+Math.abs(d[p+1]-g0)+Math.abs(d[p+2]-b0)<70&&Math.abs(sv(p)-sv(q))>45){const k=[Math.round(X),Math.round(Y)];if(!nach||i-pred>12)nach=[i,k];pred=i;if((i-nach[0])*z>px){px=(i-nach[0])*z;r=[nach[1],k]}}}
  if(px>40)R.push({n,s,px:Math.round(px),r})}}
 return R}
module.exports={srezy};
