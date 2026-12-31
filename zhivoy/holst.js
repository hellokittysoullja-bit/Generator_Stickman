'use strict';
// Холст для рисования. Один раз на новой машине: cd zhivoy && npm install
let H;for(const p of ['@napi-rs/canvas','/home/user/library_M/dvizhok/node_modules/@napi-rs/canvas'])try{H=require(p);break}catch(e){if(e.code!=='MODULE_NOT_FOUND')throw e}
if(!H)throw Error('нет холста: выполни «npm install» в папке zhivoy');
// Картинка с тенью: холст размывает тень по всему кадру, даже если картинка маленькая (60 мс на каждую). Поэтому рисуем её
// внутри своего прямоугольника с запасом под размытие: разница не больше 2 из 255 (глазу не видна), а рисуется в десятки раз быстрее.
const P=H.createCanvas(1,1).getContext('2d').constructor.prototype,di=P.drawImage;
P.drawImage=function(...a){const b=this.shadowBlur;if(!(b>0)||/transparent|[ ,]0\)$/.test(this.shadowColor))return di.apply(this,a);
 const [x,y,w,h]=a.length>5?a.slice(5):[a[1],a[2],a[3]??a[0].width,a[4]??a[0].height],m=this.getTransform(),X=[],Y=[];for(const [p,q] of [[x,y],[x+w,y],[x,y+h],[x+w,y+h]]){X.push(m.a*p+m.c*q+m.e);Y.push(m.b*p+m.d*q+m.f)}
 const R=b*2+3,ox=this.shadowOffsetX,oy=this.shadowOffsetY,x0=Math.floor(Math.min(...X)+Math.min(0,ox)-R),y0=Math.floor(Math.min(...Y)+Math.min(0,oy)-R),x1=Math.ceil(Math.max(...X)+Math.max(0,ox)+R),y1=Math.ceil(Math.max(...Y)+Math.max(0,oy)+R),k=new H.Path2D();
 this.save();this.setTransform(1,0,0,1,0,0);k.rect(x0,y0,x1-x0,y1-y0);this.clip(k);this.setTransform(m);di.apply(this,a);this.restore()};
module.exports=H;
