const V='M12,M13,M14,M15,M16';
const KAT={
 PER2:{opis:'словарь переходов: PER2[имя]={d,do,zv,opis,f(c,A,B,p,T,o)}; имена: '+Object.keys(PER2).join(', '),sig:'PER2.voda.f(c,A,B,p,T,{})',roliki:V},
 ...Object.fromEntries(Object.entries(PER2).map(([k,q])=>['per:'+k,{opis:q.opis,sig:`perehod('${k}',c,A,B,p,T,o) · ${q.d} с`,roliki:(q.opis.match(/М1\d/g)||[]).map(s=>'M'+s.slice(1)).join(',')||V}])),
 perehod:{opis:'нарисовать переход по имени; pD(k,T,tРеза,o) — доля или null; zvukP(k,tРеза) — звуки перехода',sig:"const p=pD('voda',T,t);if(p!==null)perehod('voda',c,A,B,p,T,o)",roliki:V},
 kamera:{opis:'камера по ключам с запаздыванием, рукой, тряской; за края o.mir не выезжает',sig:'kamera(c,T,[[t,x,y,z,вид]],(c,s)=>{…},{lag,ruch,tr:[[t,сила]],mir:[x0,y0,x1,y1]})',roliki:V},
 kamS:{opis:'то же состояние камеры без рисования — для sloi',sig:'kamS(T,ключи,o) → {x,y,z,r}',roliki:V},
 sloi:{opis:'слои с параллаксом и резкостью: дальний фон, герой, размытая вещь у камеры; key — слой не меняется (быстро)',sig:"sloi(c,kamS(…),[{g:2,key:'fon',f},{g:1,f},{g:.6,key:'chashka',f}],{fok:1,mut:15})",roliki:V},
 dolgiy:{opis:'длинный проезд через ряд комнат с разрезом стен; x комнаты i — mestoK(R,i)',sig:'dolgiy(c,T,ключи,[{w,f(c,T)}],{st:92,f(c,s),per:[[x,f(c)]]})',roliki:'M12,M13,M16'},
 tryaska:{opis:'затухающая тряска после удара',sig:'tryaska(T,t,сила,сек) → [dx,dy,поворот]',roliki:V},
 stopK:{opis:'сцена замирает на n кадров, голос идёт',sig:'stopK(T,t,n) → время сцены',roliki:V},
 udar:{opis:'удар целиком: замах, падение, кадр в два цвета, стоп, тряска, пыль, трещины. Не чаще 2–3 раз за ролик',sig:'udar(c,T,t0,x,y,(c,T)=>фон и герой,{f(c) предмет низом в 0,0,w,vis,sila})',roliki:'M14 сумка с антресоли,M12,M16'},
 sborka:{opis:'комната собирается вещами по весу и разбирается обратно (o.raz)',sig:'sborka(c,T,[{f(c,T),x,y,t,ves:0|1|2|3}],{t0,raz,shag})',roliki:'M16,M14'},
 mir:{opis:'герой стоит, места падают за спиной, поза меняется',sig:'mir(c,T,[[t,fon(c,T),поза,{cl,hat}]],{x,y,h})',roliki:'M12,M13 где вспомнил,M16'},
 zabyt:{opis:'вещь забывается: цвет, контур, осыпание; o.nazad=1 — вспомнилась',sig:"zabyt(c,T,t0,x,y,масштаб,'имя',картинка|f(c),{r:[x0,y0,x1,y1],nazad})",roliki:'M13'},
 kontur:{opis:'контур вырезки по прозрачности',sig:'kontur(картинка,n) → точки',roliki:'M13'},
 gnut:{opis:'старая вырезка гнётся: ступни стоят, верх опаздывает',sig:'gnut(c,картинка,x,y,h,zhest(T-t0))',roliki:V},
 slovoI:{opis:'слово играет смысл: '+Object.keys(IGR).join(', '),sig:"slovoI(c,'tyazhelo','ТЯЖЕЛО',x,y,кегль,T,t0,{col})",roliki:V},
 naPolu:{opis:'надпись краской на полу или дороге, герой её заслоняет',sig:"naPolu(c,'ПОТОМ',x,yДаль,yБлизко,{s0,s1,col,p})",roliki:'M12,M16'},
 naStene:{opis:'надпись на уходящей вдаль стене, заборе, борте',sig:"naStene(c,'ТЕКСТ',x0,y0,h0,x1,y1,h1,{col,p})",roliki:V},
 poKrivoy:{opis:'буквы вдоль линии: дорога, пар, дорожка бассейна; sd едет — бежит',sig:"poKrivoy(c,'ТЕКСТ',точки,кегль,{sd,col})",roliki:'M14,M15'},
 shtrih:{opis:'живая линия с нажимом (perfect-freehand): маршрут, след пальца, кардиограмма',sig:'shtrih(c,точки,{sz,col,p,tus}) → кончик [x,y,угол]',roliki:V},
 podch:{opis:'подчеркнуть от руки',sig:'podch(c,x0,x1,y,T,t0,{col,sz})',roliki:V},
 obved:{opis:'обвести кружком от руки',sig:'obved(c,x,y,rx,ry,T,t0,{col,sz})',roliki:V},
 spisokL:{opis:'список на листе, строки вычёркивает и отмечает лапа Сёмы с маркером',sig:"spisokL(c,x,y,w,T,t0,'ЗАГОЛОВОК',[{s,x:сек,v:сек}],{sz,h})",roliki:'M16,M12,M14'},
 baraban:{opis:'барабан цифр: день 1 → 30, рубли',sig:"baraban(c,x,y,кегль,T,t0,a,b,сек,{pre:'ДЕНЬ'})",roliki:'M16,M12'},
 ottisk:{opis:'красный оттиск штампа, остаётся на новом месте после PER2.shtamp',sig:"ottisk(c,'ДЕНЬ 9',x,y,масштаб,{rot,col})",roliki:'M16'},
 ruchka:{opis:'лапа из-за края кадра с предметом',sig:'ruchka(c,x,y,{k,S:[откуда],pr(c),kist})',roliki:V},
 stvor:{opis:'створка двери в перспективе: своя дверь в сцене с той же фазой, что переход',sig:'stvor(c,картинка,xПетли,y,w,h,угол,±1)',roliki:'M13'},
 stenaRez:{opis:'разрез стены: кирпич, труба, провод',sig:'stenaRez(c,x,w,h,y)',roliki:'M12,M13'}};
module.exports={PER2,perehod,pD,zvukP,kadr,kamS,vKam,kamera,sloi,dolgiy,mestoK,tryaska,stopK,udar,prilet,ulet,sborka,mir,kontur,zabyt,gnut,zhest,IGR,slovoI,strIm,naPolu,naStene,poKrivoy,shtrih,getStroke,podch,obved,marker,spisokL,baraban,ottisk,ruchka,stvor,tekD,stenaRez,ogon,sh1,KAT};
/* perfect-freehand 1.2.3
LICENSE*/
