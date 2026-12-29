// М06 v4: основа — вторая версия (титры, позы, вещи); голые стены заменены местами, пустые планы — действием
const Fo=require('/home/user/library_M/dvizhok/fony.js');
const {X}=require('./v2.js');require('./v4.js')(Fo);require('./v5.js')(Fo);
X.sort((a,b)=>a.t-b.t);
module.exports={X,END:+require("fs").readFileSync(__dirname+"/dur.txt","utf8"),corner:null};
// картинки: a_bg_igra a_dela a_lica a_nalogi a_noutbuk a_sc_4chasa a_sc_telegram b_bg_dvor b_bg_komnata b_bg_podezd b_dela b_lica b_svoyo b_telefon bg_lift bg_prihozhaya bg_stol_noch kalendar krossovki lica noch qr sbory sc_daleko sc_nikakoy sc_ocenka sc_pokaz sc_spit sc_sreda sc_student sc_taxi sc_utro sc_zadanie sc_zapravka veshi
