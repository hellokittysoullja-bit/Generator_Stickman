// М04 v4: основа — вторая версия (титры, позы, вещи); голые стены заменены местами, пустые планы — действием
const Fo=require('/home/user/library_M/dvizhok/fony.js');
const {X}=require('./v2.js');require('./v4.js')(Fo);
X.sort((a,b)=>a.t-b.t);
module.exports={X,END:+require("fs").readFileSync(__dirname+"/dur.txt","utf8"),corner:null};
// картинки: bg_ofis bg_okno bg_stena bolen m02bg_igra m02bg_kuhnya m02dela m02igraet m02lica m02noutbuk m02posuda m02ryzhiy m02sc_telegram m03bg_spalnya m03byt m03dela m03lica m03telefon m03ustal nachalnik ob_polka okno polka qr sc_ekzamen sc_final sc_gosti sc_izvinyaetsya sc_krivo sc_noch sc_odinnadtsat_utra sc_otchet sc_perechital sc_shkaf sc_tri sc_vidnet sc_youtube sc_zapiska sc_zub utro zloy
