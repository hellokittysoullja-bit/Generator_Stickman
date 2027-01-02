"""Живые сцены: того, за что владелец возвращал ролик, движок и набор больше не пропускают.

Каждый тест нарочно делает ту самую ошибку и ждёт отказа. Таблица «что было — почему — что теперь держит» — zhivoy/README.md.
"""

import json
import os
import shutil
import subprocess
import sys

import numpy as np
import pytest

KOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZH, NB = os.path.join(KOR, 'zhivoy'), os.path.join(KOR, 'library', 'nabor')
if not shutil.which('node') or subprocess.run(['node', '-e', "require('./holst.js')"], cwd=ZH, capture_output=True).returncode:
    pytest.skip('нет node или холста: cd zhivoy && npm install', allow_module_level=True)
pytest.importorskip('cv2')
sys.path.insert(0, NB)
import kraya as K  # noqa: E402
import obvodka as OB  # noqa: E402
import ogonek as O  # noqa: E402
import osmotr  # noqa: E402
import tush  # noqa: E402

NACHALO = """const M=require('./mir.js'),SJ=require('./strazh.js'),SH=require('./shablony.js'),c=M.cx(M.createCanvas(1920,1080));
const P=(n,o)=>{const Z=M.POZ[n],im=M.IMG[n];return{x:960,y:900,s:600/im.width,T:1,...o}};
"""


def uzel(sloi, js, **okr):
    """js после загрузки слоёв: «ок» или слова, которыми движок остановил кадр"""
    gruz = f'for(const n of {json.dumps(sloi)})for(const q of M.semya(n))await M.load(q)'
    kod = f'{NACHALO}(async()=>{{{gruz};{js};console.log("ок")}})().catch(e=>{{console.log("СТОП "+e.message);process.exit(3)}})'
    r = subprocess.run(['node', '-e', kod], cwd=ZH, capture_output=True, text=True, env={**os.environ, **okr})
    assert r.returncode in (0, 3), r.stderr[-900:]
    return r.stdout.strip()


def test_predmet_ne_splyushchit():
    """01.01: аватарка сплющена — ширина и высота задавались отдельно"""
    assert 'сплющен' in uzel(['v_magnit'], "M.pic(c,'v_magnit',0,0,300,300)")
    assert 'сплющен' in uzel(['v_magnit'], "const i=M.IMG.v_magnit;M.pic(c,'v_magnit',0,0,300,300*i.height/i.width*1.05)")
    assert uzel(['v_magnit'], "const i=M.IMG.v_magnit;M.pic(c,'v_magnit',0,0,300);M.pic(c,'v_magnit',0,0,300,300*i.height/i.width)") == 'ок'


def test_kot_ne_szhimaetsya():
    """проба L06: «как будто его сжимают»"""
    assert 'сжат' in uzel(['kot_dumaet'], "c.scale(1,.9);M.kot(c,'kot_dumaet',P('kot_dumaet'))")
    assert 'сжат' in uzel(['kot_dumaet'], "c.transform(1,0,.2,1,0,0);M.kot(c,'kot_dumaet',P('kot_dumaet'))")
    assert uzel(['kot_dumaet'], "c.rotate(.1);c.scale(.8,.8);M.kot(c,'kot_dumaet',P('kot_dumaet'))") == 'ок'


def test_zerkala_net():
    """проба L06: отзеркаленный текст; загнутое ухо всегда слева"""
    assert 'в зеркале' in uzel([], "c.scale(-1,1);c.font='40px Onest';c.fillText('привет',-300,300)")
    assert 'в зеркале' in uzel(['ik_tt'], "c.scale(-1,1);M.pic(c,'ik_tt',-300,0,200)")
    assert 'в зеркале' in uzel(['kot_dumaet'], "c.scale(-1,1);M.kot(c,'kot_dumaet',P('kot_dumaet',{x:-960}))")
    assert uzel(['kot_dumaet'], "c.scale(-1,1);M.otrazhenie(()=>M.kot(c,'kot_dumaet',P('kot_dumaet',{x:-960})))") == 'ок'
    assert 'в зеркале' in uzel([], "c.scale(-1,1);M.otrazhenie(()=>{c.font='40px Onest';c.fillText('привет',-300,300)})")


def test_vedushchiy_tolko_nasha_kukla():
    """31.12: со зрителем говорил чужой кот с неправильным телом"""
    assert 'наша кукла' in uzel([], "SH.govorit('s',1,5,{poza:'k_bar',scn:()=>{}})")
    assert 'наша кукла' in uzel([], "require('./priemy.js').vedushchiy(c,2,1,5,()=>{},{n:'k_bar'})")


def rend(papka, scena, sloi, *a):
    """папка ролика из одной сцены на четыре секунды → ответ rend.js"""
    js = "'use strict';const M=require(%s);\nmodule.exports={PL:[[0,'s1',(c,T)=>{%s},%s]]};\n"
    (papka / 'sceny_1.js').write_text(js % (json.dumps(ZH + '/mir.js'), scena, json.dumps(sloi)), encoding='utf-8')
    return subprocess.run(['node', ZH + '/rend.js', str(papka), *a], capture_output=True, text=True, env={**os.environ, 'DO': '4'})


def osmotr_scen(papka, scena, sloi):
    """что намерил осмотр этой сцены — тот же, что идёт вместе со сборкой"""
    rend(papka, scena, sloi, 'list')
    r = subprocess.run(['node', ZH + '/render.js', str(papka), '--osmotr', '--do', '4'], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-600:] + r.stderr[-900:]
    return json.loads((papka / 'kuski' / 's1.osm.json').read_text(encoding='utf-8'))


def proba(papka, scena, sloi):
    """всё, что нашла проба"""
    r = rend(papka, scena, sloi, 'proba')
    return r.returncode, r.stdout + r.stderr


def test_kot_ne_melche_200_tochek(tmp_path):
    """01.01: мутная аватарка — целый кот в 130 точек"""
    sl = ['kot_dumaet', 'zr_kot_dumaet', 'kot_dumaet_bz', 'zv_kot_dumaet']
    risuy = "M.kot(c,'kot_dumaet',{x:900,y:900,s:%s/M.IMG.kot_dumaet.width,T})"
    k, s = proba(tmp_path, risuy % 130, sl)
    assert k == 1 and 'мельче 200' in s, s
    k, s = proba(tmp_path, risuy % 500, sl)
    assert k == 0, s


def test_neprinyatyy_sloy_ne_risuetsya(tmp_path):
    """слой, который никто не посмотрел крупно, в ролик не попадёт; принятый, но потом изменённый — тоже"""
    from PIL import Image

    sl = tmp_path / 'sloi'
    sl.mkdir()
    Image.new('RGBA', (400, 300), (200, 40, 40, 255)).save(sl / 'nov.png')
    risuy, nuzhno = "M.pic(c,'nov',200,200,400)", ['nov']
    k, s = proba(tmp_path, risuy, nuzhno)
    assert k == 1 and 'никто не смотрел' in s, s
    otp = json.loads(
        subprocess.run(['node', ZH + '/list.js'], input=json.dumps({'sloi': str(sl), 'otp': nuzhno}), capture_output=True, text=True).stdout
    )
    (sl / 'dopusk.json').write_text(json.dumps(otp))
    k, s = proba(tmp_path, risuy, nuzhno)
    assert k == 0, s
    Image.new('RGBA', (400, 300), (200, 40, 41, 255)).save(sl / 'nov.png')
    k, s = proba(tmp_path, risuy, nuzhno)
    assert k == 1 and 'изменился' in s, s


def test_ves_nabor_prinyat():
    """в наборе нет ни одного слоя без осмотра: отпечатки в dopusk.json — от того, что лежит на диске"""
    N = json.load(open(NB + '/nabor.json', encoding='utf-8'))
    b = sorted({osmotr.osn(n) for n in N})
    r = subprocess.run(['node', ZH + '/list.js'], input=json.dumps({'otp': b}), capture_output=True, text=True)
    est, otp = json.load(open(NB + '/dopusk.json', encoding='utf-8')), json.loads(r.stdout)
    assert [n for n in b if est.get(n) != otp[n]] == []


def oval(w=200, h=200, rx=40, ry=70):
    y, x = np.mgrid[:h, :w]
    return ((x - w / 2) / rx) ** 2 + ((y - h / 2) / ry) ** 2 < 1


def kontur(m):
    import cv2

    return max(cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)


def test_srezannyy_zrachok_viden():
    """01.01: зрачок обрезан веком. Целый — круглый, овальный, щёлочкой — проходит"""
    for rx, ry in ((70, 70), (40, 70), (14, 70)):
        m = oval(rx=rx, ry=ry)
        assert osmotr.srezan(kontur(m)) < 0.04
        m[: 100 - ry + ry // 3] = False
        assert osmotr.srezan(kontur(m)) > 0.04


def test_vse_zrachki_nabora_tselye():
    import cv2

    for n, G in json.load(open(NB + '/zrachki.json', encoding='utf-8')).items():
        if not osmotr.est('zr_' + n):
            continue
        z = O.chitat('zr_' + n)
        m = (z[..., 3] > 128) & (z[..., :3].max(2) < 110)
        k, l_, st, ce = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
        for e in G:
            r = max(e[2], e[3])
            C = [j for j in range(1, k) if st[j, 4] > 0.01 * r * r and np.hypot(ce[j][0] - e[0], ce[j][1] - e[1]) < 1.6 * r]
            assert C, f'{n}: у глаза {e[:2]} нет зрачка'
            j = max(C, key=lambda j: st[j, 4])
            assert osmotr.srezan(kontur(l_ == j)) < 0.04, f'{n}: зрачок у {e[:2]} срезан'


def test_vtoroy_blik_viden():
    """01.01: в глазу остался блик прежнего зрачка — стало два"""
    import cv2

    osmotr.nachat(None)
    n = 'kot_dumaet'
    a = O.chitat(n).copy()
    assert 'блики' not in osmotr.glaza_(n, a)
    e = osmotr.SL['glaz'][n][0]
    cv2.circle(a, (round(e[0] + e[2] * 0.5), round(e[1] + e[3] * 0.5)), round(e[2] * 0.12), (255, 255, 255, 255), -1, cv2.LINE_AA)
    assert 'блики' in osmotr.glaza_(n, a)


def test_ogonyok_rastyot_iz_konchika():
    """01.01: огонёк стоял наклейкой: точка огня была на 10–46 точек в глубине меха, а низ пламени — ровный"""
    import cv2

    for n, p in json.load(open(NB + '/pozy.json', encoding='utf-8')).items():
        o = (p.get('hv') or {}).get('o')
        if not o or not osmotr.est(n) or osmotr.papka(n) != 'koty' or p.get('plamya'):
            continue
        m = (O.chitat(n)[..., 3] > 128).astype(np.uint8)
        x, y = (int(min(max(0, v), s - 1)) for v, s in zip(o, m.shape[::-1]))
        assert 0.9 < cv2.distanceTransform(m, cv2.DIST_L2, 5)[y, x] < 6, n
    for n in ('ogon_n', 'ogon_z', 'ogon_g'):
        m = O.chitat(n)[..., 3] > 128
        ys = np.nonzero(m.any(1))[0]
        assert m[ys.max() - 2].sum() < 0.45 * m.sum(1).max(), f'{n}: низ пламени ровный, нужна ножка'


def test_krasnaya_veshch_ne_teryaet_krasku(monkeypatch):
    """01.01: магнит съеден по контуру — тёмно-красная линия не считалась тушью"""
    import cv2

    h, w = 420, 420
    u = np.full((h, w, 3), (236, 226, 214), np.uint8)
    cv2.circle(u, (210, 210), 130, (205, 62, 52), -1, cv2.LINE_AA)
    cv2.circle(u, (210, 210), 130, (92, 22, 20), 7, cv2.LINE_AA)
    m = np.zeros((h, w), np.uint8)
    cv2.circle(m, (213, 208), 136, 255, -1, cv2.LINE_AA)
    monkeypatch.setattr(K, 'ishod', lambda n, h, w: (u.astype(np.float32), np.zeros((h, w), bool)))
    monkeypatch.setitem(K.KR, 'krug', {'tush': True})
    monkeypatch.setitem(K.IST, 'krug', {'f': '-', 'xy': [0, 0]})
    monkeypatch.setitem(O.NAB, 'krug', {'p': 'predmety', 'w': w, 'h': h})
    o, _, d = K.kray('krug', np.dstack([u, m]).astype(np.float32))
    y, x = np.mgrid[:h, :w]
    r = np.hypot(x - 210, y - 210)
    assert o[..., 3][r < 130].min() > 250, 'внутри контура дырка'
    assert o[..., 3][r > 137].max() < 5, 'вокруг осталась бумага'
    assert not d['kras']


def test_seroe_uho_vidno():
    """01.01: правка обесцветила рыжую середину ушей, подушечки и язычок"""
    n = 'k_dysh'
    a = O.chitat(n).astype(np.float32)
    assert 'цвет' not in osmotr.ushi_(n, a)
    e = SLP()[n]['ushi'][0]
    y, x = np.mgrid[: a.shape[0], : a.shape[1]]
    m = ((x - e['c'][0]) / e['r'][0]) ** 2 + ((y - e['c'][1]) / e['r'][1]) ** 2 < 1.2
    a[m, :3] = a[m, :3].mean(1, keepdims=True)
    assert 'цвет' in osmotr.ushi_(n, a)


def SLP():
    return json.load(open(NB + '/pozy.json', encoding='utf-8'))


def test_punktir_stanovitsya_liniey():
    """01.01: контур шёл бусинами — после прежней правки контраста вышел пунктир. Две разные линии рядом не слипаются"""
    import cv2

    a = np.full((200, 400, 4), 255, np.uint8)
    for x in range(20, 380, 14):
        cv2.rectangle(a, (x, 56), (x + 8, 64), (20, 18, 18, 255), -1)
    for y in (130, 156):
        cv2.line(a, (20, y), (380, y), (20, 18, 18, 255), 8)
    o = tush.splosh(a, 6, 40)[..., :3].mean(2)
    assert a[60, 40:360, 0].max() > 200 and o[60, 40:360].max() < 60, 'линия осталась пунктиром'
    assert o[143, 40:360].min() > 200, 'две линии слиплись'


def test_ten_tolko_temnit():
    """01.01: коричневая тень лапы на чёрной шерсти ложилась рыжей дымкой"""
    js = """c.fillStyle='#3c3c3e';c.fillRect(0,0,1920,1080);M.nadst(c,'v_magnit',700,500,0,.5,{a:.9,vys:.5});
    const d=c.getImageData(0,0,1920,1080).data,im=M.IMG.v_magnit;let s=0;
    for(let y=0;y<1080;y+=4)for(let x=0;x<1920;x+=4){const i=(y*1920+x)*4;
      if(Math.abs(x-700)<im.width*.27&&Math.abs(y-500)<im.height*.27)continue;
      if(d[i]>61||d[i]-d[i+2]>10)throw Error('тень светлее или рыжее шерсти');if(d[i]<52)s++}
    if(s<50)throw Error('тени нет')"""
    assert uzel(['v_magnit'], js) == 'ок'


def test_dym_i_luchi_ne_na_morde(tmp_path):
    """01.01: дым стоял числами в пустой точке и лёг на лоб коту, лучи часов шли через надпись"""
    sl = ['kot_dumaet', 'zr_kot_dumaet', 'kot_dumaet_bz', 'zv_kot_dumaet']
    kot = "const s=600/M.IMG.kot_dumaet.width,P=M.POZ.kot_dumaet,G=M.GLAZ.kot_dumaet;"
    kot += "M.bel(c);M.kot(c,'kot_dumaet',{x:960,y:900,s,T});"
    lob = '960+((G[0][0]+G[1][0])/2-P.ax)*s,900+((G[0][1]+G[1][1])/2-P.ay)*s-40'
    nad = "const H=require('%s/priemy.js');H.zag(c,T,[['НАДПИСЬ',0]],400,300,120);" % ZH
    for chto, zhdu in (
        (f'M.dym(c,{lob},150,T,1);', 'морда'),
        ('M.dym(c,1700,900,150,T,1);', ''),
        ("M.efekt(c,'луч',[[560,470],[560,180]]);" + nad, 'надпись'),
        ("M.efekt(c,'луч',[[1700,470],[1700,180]]);" + nad, ''),
        # штрихи движка раньше надписи: сами её обходят
        ('M.shtr(c,400,520,60,400,9,-2.6,-.5,.4);' + nad, ''),
    ):
        E = osmotr_scen(tmp_path, kot + chto, sl)['efekty']
        assert (zhdu in E[0]['s']) if zhdu else not E, (chto, E)


def test_ogonek_ne_pryachetsya(tmp_path):
    """02.01: хвост качнулся к голове, и огонёк ушёл за затылок; знак встал прямо на него. Раньше это искали глазами"""
    sl = ['kot_dumaet', 'zr_kot_dumaet', 'kot_dumaet_bz', 'zv_kot_dumaet', 'ogon_n']
    kot = "const s=600/M.IMG.kot_dumaet.width,P=M.POZ.kot_dumaet;M.bel(c);"
    kot += "M.kot(c,'kot_dumaet',{x:960,y:900,s,T,og:{h:.14,st:'n'}});"
    list_ = "if(%s){c.fillStyle='#4cc45c';c.fillRect(960+(P.hv.o[0]-P.ax)*s-90,900+(P.hv.o[1]-P.ay)*s-190,180,230)}"
    k, o = proverka(tmp_path, kot + list_ % 'T>1&&T<2', sl)
    assert k == 1 and 'огонёк кота kot_dumaet закрыт' in o, o
    k, o = proverka(tmp_path, kot + list_ % 'T>1&&T<2', sl, {'ogonek': {'s1': 'проверка самой проверки'}})
    assert k == 0, o
    k, o = proverka(tmp_path, kot + list_ % 'T>1.1&&T<1.4', sl)  # лист пролетел мимо
    assert k == 0, o


def test_dyhanie_nachinaetsya_u_rta():
    """02.01: штрихи воздуха на 2:45 висели в пустом месте. Облачко выдоха выходит изо рта, и на надпись оно тоже не ложится"""
    js = """const D=require('./detali.js'),O=[];
    for(const t of [.04,.3,.6]){c.clearRect(0,0,1920,1080);D.vydoh(c,t,0,900,400,{ug:Math.PI,dl:400});
    const d=c.getImageData(0,0,1920,1080).data;let a=1e9,b=-1;
    for(let i=3;i<d.length;i+=4)if(d[i]>40){const x=(i>>2)%1920;a=Math.min(a,x);b=Math.max(b,x)}O.push([a,b])}
    console.log(JSON.stringify(O))"""
    G = json.loads(uzel([], js).splitlines()[0])
    assert all(840 < b < 960 for _, b in G[:2]), G  # след тянется от самого рта
    assert G[0][0] > 780 and G[2][0] < 560, G  # и уходит от него


def test_shtrihi_ne_na_kota_ruku_i_bukvy():
    """01.01: штрихи удара стояли числами на глаз и ложились на лоб, лапу, пальцы и буквы. Теперь место проверяет движок"""
    js = """const ris=f=>{M.novyy();c.clearRect(0,0,1920,1080);f();const d=c.getImageData(0,0,1920,1080).data;
      Object.assign(M.UCH,{EF:[],KT:[],K:c.canvas});return d};
    const shtr=(x,y)=>{M.shtr(c,x,y,80,300,24,0,Math.PI*2,.4);const E=M.UCH.EF;M.UCH.EF=M.UCH.KT=M.UCH.K=null;return E};
    const vidno=(d,[x,y])=>x>=0&&y>=0&&x<1920&&y<1080&&d[(Math.round(y)*1920+Math.round(x))*4+3]>200;
    for(const [n,f,x,y] of [['кот',()=>M.kot(c,'kot_dumaet',P('kot_dumaet')),700,420],['рука',()=>M.pic(c,'r_pust',500,200,900),900,560],
      ['буквы',()=>require('./priemy.js').zag(c,2,[['НАДПИСЬ',0]],900,560,160),900,700]]){
      const d=ris(f),E=shtr(x,y);if(E.some(q=>q.p.some(p=>vidno(d,p))))throw Error(n+': штрих лёг сверху');
      if(!E.length||E.length>=24)throw Error(n+': '+E.length+' штрихов, проба ничего не доказывает')}
    const d=ris(()=>M.kot(c,'kot_dumaet',P('kot_dumaet')));if(shtr(930,780).length)throw Error('посреди кота остались одинокие штрихи')"""
    assert uzel(['kot_dumaet', 'r_pust'], js) == 'ок'


def test_shtrihi_obhodyat_kota_v_lyubom_poryadke():
    """01.01: штрихи, нарисованные раньше кота, не знали, где он встанет: торчали из-за ушей крошками и шли через огонёк"""
    js = """const kot=()=>M.kot(c,'kot_dumaet',{...P('kot_dumaet'),og:{h:.2}});
    c.clearRect(0,0,1920,1080);kot();const d=c.getImageData(0,0,1920,1080).data,U=M.UCH;
    const vidno=([x,y])=>x>=0&&y>=0&&x<1920&&y<1080&&d[(Math.round(y)*1920+Math.round(x))*4+3]>200;
    const na=q=>[...Array(13)].some((_,i)=>vidno([0,1].map(j=>q.p[0][j]+(q.p[1][j]-q.p[0][j])*i/12)));
    const im=M.IMG.kot_dumaet,Q=M.POZ.kot_dumaet,s=600/im.width,o=[960+(Q.hv.o[0]-Q.ax)*s,900+(Q.hv.o[1]-Q.ay)*s-40];
    for(const [x,y] of [[700,420],o]){const ris=f=>{Object.assign(U,{EF:[],KT:[],K:c.canvas});f();const E=U.EF.filter(q=>q.n=='луч');
        U.EF=U.KT=U.K=null;return E},b=()=>{M.bel(c);M.shtr(c,x,y,60,300,24,0,Math.PI*2,.4);kot()};
      M.novyy();if(!ris(b).some(na))throw Error('проба '+[x,y]+' ничего не доказывает');
      const E=ris(()=>M.tochno(b,()=>{U.EF.length=U.KT.length=0}));
      if(!E.length||E.some(na))throw Error('штрихов '+E.length+', лежат на коте или огне')}"""
    assert uzel(['kot_dumaet', 'ogon_n'], js) == 'ок'


def test_odinokogo_shtriha_net():
    """01.01: крайний штрих ряда считал соседом штрих с другого конца и стоял один, как соринка"""
    js = """const U=M.UCH,P=[0,1,2,3,4,5].map(i=>[300+i*120,600,-Math.PI/2]);
    for(const [krug,skolko] of [[false,4],[true,5]]){M.novyy();Object.assign(U,{EF:[],KT:[],K:c.canvas});
      M.mesto(c,(x,y)=>x>770&&x<790);M.shtrT(c,P,.4,{krug});M.novyy();const n=U.EF.length;U.EF=U.KT=U.K=null;
      if(n!=skolko)throw Error('штрихов '+n+', а надо '+skolko)}"""
    assert uzel([], js) == 'ок'


def test_strelka_ne_lozhitsya_na_bukvy():
    """01.01: хвост стрелки стоял числом и шёл прямо по восклицательному знаку «важно!». Теперь она сама начинается за буквами"""
    js = """const {strelka}=require('./priemy.js'),{bukvy}=require('./detali.js'),U=M.UCH;c.font='120px Ruka800';
    const w=c.measureText('важно!').width/2,na=([x,y])=>Math.abs(x-770)<w&&y>120&&y<225,S=()=>bukvy(c,'важно!',770,210,120,9,1,{});
    const tochki=(...F)=>{Object.assign(U,{EF:[],KT:[],K:c.canvas});M.tochno(()=>F.forEach(f=>f()),()=>{U.EF.length=0});
      const E=U.EF.filter(q=>q.n=='стрелка').flatMap(q=>q.p);U.EF=U.KT=U.K=null;return E};
    const s=()=>strelka(c,[[960,190],[1080,190],[1190,330]],1);if(!tochki(s).some(na))throw Error('проба ничего не доказывает');
    for(const F of [[S,s],[s,S]]){const E=tochki(...F);if(E.length<20||E.some(na))throw Error('стрелка на буквах')}"""
    assert uzel([], js) == 'ок'
    # насквозь через слово — ошибка самой сцены: укоротить такую стрелку нельзя
    assert 'по буквам' in uzel([], js + ';tochki(S,()=>strelka(c,[[300,190],[770,180],[1300,190]],1))')


def test_lapa_bez_obrubka():
    """01.01: лапа кончалась ровным срезом посреди кадра. Короткая сама меняется на длинную, не хватило и её — кадр не рисуется"""
    lapa = "require('./komnata.js').lapa(c,960,%s,0,1,{s:%s})"
    assert uzel(['lapa_kota', 'lapa_dl'], lapa % (900, 1)) == 'ок'
    assert 'срезом' in uzel(['lapa_kota', 'lapa_dl'], lapa % (100, 0.3))


def proverka(papka, scena, sloi, cfg=None):
    """проверка сцен до рендера: код и слова"""
    rend(papka, scena, sloi, 'list')
    (papka / 'rolik.json').write_text(json.dumps({'dlina': 4, **(cfg or {})}), encoding='utf-8')
    r = subprocess.run([sys.executable, ZH + '/proverka.py', str(papka), '--sceny'], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def test_nadpis_ne_vplotnuyu(tmp_path):
    """01.01: надписи стояли вплотную к телефону, к уху, к дужке арки. Ошибка, пока не записано, почему так задумано"""
    s = "const H=require('%s/priemy.js');M.bel(c);c.fillStyle='#1d1716';c.fillRect(1000,200,500,600);" % ZH
    s += "H.zag(c,T,[['ТЕСНО',.2]],%d,500,120,{al:'p'});"
    k, o = proverka(tmp_path, s % 985, [])
    assert k == 1 and 'вплотную' in o, o
    k, o = proverka(tmp_path, s % 985, [], {'nadpisi': {'ТЕСНО': 'проверка самой проверки'}})
    assert k == 0, o
    k, o = proverka(tmp_path, s % 940, [])
    assert k == 0, o


def test_hvostik_bukvy_ne_na_risunke(tmp_path):
    """01.01: «ц» у «в конце» стояла хвостиком на кончике шерсти, «р» — на рамке карточки: сама строка ещё далеко, буква уже касается"""
    s = "const D=require('%s/detali.js');M.bel(c);D.bukvy(c,'в конце',960,500,110,T,.1);" % ZH
    s += "c.fillStyle='#1d1716';c.fillRect(1000,%d,300,200);"
    k, o = proverka(tmp_path, s % 517, [])
    assert k == 1 and 'касается рисунка' in o, o
    k, o = proverka(tmp_path, s % 560, [])
    assert k == 0, o


def test_risunok_ne_krupnee_chetverti(tmp_path):
    """01.01: камера подъехала к морде над «Отчётом», и мех пошёл рябью. Ровное место можно, но причина записана"""
    sl = ['z_okno', 'zr_z_okno', 'z_okno_bz', 'zv_z_okno']
    s = "M.bel(c);c.save();M.kam(c,1672,1200,%s);M.kot(c,'z_okno',{x:1672,y:1882,s:1,T,dyh:0});c.restore()"
    k, o = proba(tmp_path, s % 1.48, sl)
    assert k == 1 and 'увеличен в 1.48' in o, o
    assert proba(tmp_path, s % 1.2, sl)[0] == 0
    (tmp_path / 'rolik.json').write_text(json.dumps({'krupno': {'s1 z_okno': 'проверка самой проверки'}}), encoding='utf-8')
    k, o = proba(tmp_path, s % 1.48, sl)
    assert k == 0, o


def test_svet_ne_tuman():
    """01.01: свет от листа и от телефона был краской поверх кота: чёрная шерсть бурела, зрачок терял черноту. На белом — прежний ореол"""
    kod = """M.bel(c);const o=P('k_pech');M.kot(c,'k_pech',{...o,T:1,dyh:0,mig:0});
    const t=(x,y)=>{const d=c.getImageData(x,y,1,1).data;return(d[0]+d[1]+d[2])/3};let m=[255,0,0];
    for(let y=300;y<900;y+=3)for(let x=660;x<1260;x+=3){const v=t(x,y);if(v<m[0])m=[v,x,y]}
    M.svet(c,m[1],m[2],300,'255,206,110',.6);const a=t(m[1],m[2]);M.novyy();M.bel(c);M.svet(c,960,500,300,'255,206,110',.6);
    if(a>m[0]+12)throw Error('туман: было '+m[0]+', стало '+a);if(t(960,500)>240)throw Error('ореола на белом нет')"""
    assert uzel(['k_pech'], kod) == 'ок'


def test_perehod_nachinaetsya_starym_kadrom():
    """01.01: «разрез» делил кадр ещё до разреза, поперёк телефона шёл шов. Первый миг — старый кадр, последний — новый"""
    kod = """const PH=require('./perehody.js');for(const q of PH.vidy)for(const n of PH.SLOI[q]||[])await M.load(n);
    const K=M.createCanvas(1920,1080);
    const ris=(X,b)=>{const g=M.cx(X);g.setTransform(1,0,0,1,0,0);g.fillStyle=b?'#2f6fb0':'#c8d8a0';g.fillRect(0,0,1920,1080)};
    const chuzhih=(T,p,et)=>{PH.kadr(K,p,T,ris);const d=M.cx(K).getImageData(0,0,1920,1080).data;let n=0;
      for(let i=0;i<d.length;i+=4)if(Math.abs(d[i]-et[0])+Math.abs(d[i+1]-et[1])+Math.abs(d[i+2]-et[2])>6)n++;return n};
    for(const q of PH.vidy){const p=[5,q,{}],[a,b]=PH.okno(p),n=chuzhih(a,p,[200,216,160]),k=chuzhih(b,p,[47,111,176]);
      if(n>40||k>40)throw Error(q+': в начале чужих точек '+n+', в конце '+k)}"""
    assert uzel([], kod) == 'ок'


def test_v_konce_perehoda_nichego_ne_propadaet_shchelchkom():
    """02.01: лист садился ровно на кадр, его обводка три кадра стояла рамкой вокруг картинки; у рваной бумаги край пропадал щелчком.
    За кадр до конца чужого уже нет, где бы ни прошёл разрез. У толчка, круга и кляксы край едет до конца: там чист только конец"""
    kod = """const PH=require('./perehody.js');for(const q of PH.vidy)for(const n of PH.SLOI[q]||[])await M.load(n);
    const K=M.createCanvas(1920,1080),KON=[['tolchok',{}]];
    const V=[['stranica',{}],['dveri',{}],['lapa',{}],['klubok',{}],['naezd',{x:100,y:900}],['rasfokus',{}]];
    for(const ot of 'rlud')V.push(['list',{ot}]);
    for(const x of [300,1000,1600]){V.push(['razrez',{x,ug:.22}],['razrez',{x}],['obryv',{x}]);
      KON.push(['krug',{x,y:900}],['klyaksa',{x,y:200}])}
    const ris=(X,b)=>{const g=M.cx(X);g.setTransform(1,0,0,1,0,0);g.fillStyle=b?'#2f6fb0':'#c8d8a0';g.fillRect(0,0,1920,1080)};
    const chuzhih=(T,p)=>{PH.kadr(K,p,T,ris);const d=M.cx(K).getImageData(0,0,1920,1080).data;let n=0;
      for(let i=0;i<d.length;i+=4)if(Math.abs(d[i]-47)+Math.abs(d[i+1]-111)+Math.abs(d[i+2]-176)>18)n++;return n};
    for(const [L,za] of [[V,1],[KON,0]])for(const [q,o] of L){const p=[5,q,o],b=PH.okno(p)[1],n=chuzhih(b-za/30,p)+(za?chuzhih(b,p):0);
      if(n>40)throw Error(q+' '+JSON.stringify(o)+': в конце чужих точек '+n)}"""
    assert uzel([], kod) == 'ок'


def test_tonkaya_liniya_pod_slovami(tmp_path):
    """01.01: под «уже тянется» шёл край ноутбука, под «ПЕРВЫЕ 3 ДНЯ» за 0,2 с пролетал листок: доля туши меньше процента"""
    s = "M.bel(c);require('%s/priemy.js').zag(c,T,[['ДЛИННАЯ',0],['НАДПИСЬ',2]],960,300,120);" % ZH
    for liniya, zhdu in (
        ('M.lin_(c,[[700,150],[700,420]],5)', 1),
        ('if(T>1.3&&T<1.48)M.lin_(c,[[700,150],[700,420]],5)', 1),  # мелькнула между основными замерами
        ('if(T>1.3&&T<1.48)M.lin_(c,[[1300,150],[1300,420]],5)', 0),  # слово на этом месте ещё не написано
        ('M.lin_(c,[[600,420],[1300,420]],5)', 0),
    ):
        k, o = proverka(tmp_path, s + liniya, [])
        assert (k == 1 and 'что-то проходит' in o) if zhdu else k == 0, (liniya, o)


def test_mig_mezhdu_probami_tozhe_viden(tmp_path):
    """01.01: телефон сжимался на повороте 0.4 с, и проба из шести мест сцены его не видела"""
    s = 'M.bel(c);c.save();c.translate(900,540);c.scale(T>1.9&&T<2.1?.7:1,1);M.tel(c,0,0,.8,0,()=>{});c.restore()'
    assert proba(tmp_path, s, ['tel5'])[0] == 0
    k, o = proverka(tmp_path, s, ['tel5'])
    assert k == 1 and 'телефон сжат' in o, o


def test_slova_vedushchego_ne_kasayutsya_kota(tmp_path):
    """01.01: «НЕ В ТЕЛЕФОНЕ» упиралось в щёку: заготовка считала место только до края кадра"""
    s = "const g=require('%s/shablony.js').govorit('s1',.1,4,{scn:c=>M.bel(c),nad:'И ДЕЛО|НЕ В ТЕЛЕФОНЕ',t:1.6,x:%d});g[2](c,T)"
    sl = json.loads(uzel([], "console.log(JSON.stringify(SH.govorit('s',1,5,{scn:()=>{}})[3]))").split('\n')[0])
    for x in (1230, 520):
        k, o = proverka(tmp_path, s % (ZH, x), sl)
        assert k == 0, o
    dl = 'ОЧЕНЬ ДЛИННАЯ СТРОКА БЕЗ ЕДИНОГО РАЗРЫВА ДЛЯ ЭТОГО МЕСТА'
    assert 'не помещается' in uzel([], f"SH.govorit('s',1,5,{{scn:()=>{{}},nad:'{dl}',t:2.8}})")


def test_us_ne_obryvaetsya_kraem_vyrezki(monkeypatch):
    """01.01: ус и кончик хвоста обрывались ровно по краю самой вырезки, а на картинке шли дальше"""
    import cv2

    h, w = 240, 320
    monkeypatch.setitem(K.IST, 'us', {'f': '-', 'xy': [0, 0]})
    for nachalo, est in ((-12, True), (20, False)):
        u = np.full((h + 24, w + 24, 3), 250, np.uint8)
        cv2.line(u, (nachalo + 12, 132), (200, 132), (22, 20, 20), 7)
        cv2.circle(u, (220, 132), 50, (60, 58, 58), -1)
        monkeypatch.setattr(K, 'ishod', lambda n, h, w, zap=0, u=u: (u.astype(np.float32), np.zeros(u.shape[:2], bool)))
        m = (u.max(2) < 128)[12:-12, 12:-12].astype(np.uint8) * 255
        a = np.dstack([u[12:-12, 12:-12], m])
        assert bool(osmotr.obryv_('us', a)) == est


def test_kray_bez_tushi_viden():
    """01.01: под щекой и у спины висели серые клочки без контура — остатки чужой тени и линии стола"""
    import cv2

    a = np.pad(O.chitat('kn_b').astype(np.float32), ((60, 60), (60, 60), (0, 0)))
    assert osmotr.kontur_(a, a[..., 3] > 128) is None
    y, x = np.nonzero(a[..., 3] > 250)
    i, m = int(np.argmin(y)), np.zeros(a.shape[:2], np.uint8)
    cv2.circle(m, (int(x[i]), int(y[i]) - 8), 26, 1, -1)
    a[(m > 0) & (a[..., 3] < 128)] = (66, 63, 62, 255)
    assert osmotr.kontur_(a, a[..., 3] > 128)


def test_poluprozrachnoe_pyatno_vidno():
    """01.01: сквозь дырочку в лапе k_kolpak виден фон — светлая крошка на шерсти"""
    al = np.zeros((900, 900), np.float32)
    al[100:800, 100:800] = 255
    assert osmotr.prosvet_(al) is None
    al[400:410, 400:410] = 150
    assert osmotr.prosvet_(al)[0] == 100
    al[400:410, 400:410] = 0  # просвет между прядями, нарисованный художником
    assert osmotr.prosvet_(al) is None


def test_dlinnaya_lapa_ta_zhe():
    """01.01: контур починили у короткой лапы, а в сцене стояла длинная — с прежним рыжим пунктиром"""
    a, b = (O.chitat(n).astype(np.float32)[:380] for n in ('lapa_kota', 'lapa_dl'))
    assert (np.abs(a[..., :3] * a[..., 3:] - b[..., :3] * b[..., 3:]).max(2) / 255 > 24).sum() < 60


def test_pravka_vo_vseh_sloyah_kota():
    """01.01: хвост почистили в одном слое, а ролик рисует другой — тот же кот с чистыми глазами"""
    osmotr.nachat(None)
    n = 'kot_dumaet'
    a = O.chitat(n).astype(np.float32)
    assert osmotr.raznye_(n, a) is None
    y, x = np.nonzero(a[..., 3] > 250)
    i = int(np.argmax(y))
    a[y[i] - 90 : y[i] - 30, x[i] - 30 : x[i] + 30, :3] = 200
    assert osmotr.raznye_(n, a)


def test_kraska_ne_svetlit_tush(tmp_path):
    """02.01: цветной сектор лёг на часы пеленой, и чёрные цифры под ним стали рыжими"""
    krug = "M.bel(c);c.fillStyle='#1b1716';for(let i=0;i<9;i++)c.fillRect(700+i*40,420,22,160);%s"
    krug += "c.fillStyle='rgba(240,150,60,.6)';%sc.beginPath();c.moveTo(860,500);c.arc(860,500,170,0,4);c.fill()"
    k, o = proba(tmp_path, krug % ('', ''), [])
    assert k == 1 and 'поверх туши' in o, o
    # умножением чёрное остаётся чёрным; у наклейки своя тень — это вещь, а не краска; мелькнувшее на миг не в счёт
    umn, ten, mig = "c.globalCompositeOperation='multiply';", "c.shadowColor='#000';c.shadowBlur=8;", 'if(T>1.9&&T<2.1){'
    for do, pered in ((umn, ''), ('', ten), (mig, '')):
        k, o = proba(tmp_path, krug % (do, pered) + ('}' if '{' in do else ''), [])
        assert k == 0, (do, pered, o)
    (tmp_path / 'rolik.json').write_text(json.dumps({'kraska': {'s1 #f0963c': 'цифры под плёнкой, так задумано'}}), encoding='utf-8')
    k, o = proba(tmp_path, krug % ('', ''), [])
    assert k == 0, o


def test_obvodka_ne_ostayotsya_na_kartinke():
    """02.01: край вещей местами неровный — кусок линии тушью при вырезке остался на картинке"""
    a = O.chitat('rybka')
    assert not OB.srez('rybka', a)[1].any()
    # срезаем линию хвоста так же, как её срезала вырезка: по внутреннему краю туши
    h, w = a.shape[:2]
    kus = np.zeros((h, w), bool)
    kus[60:300, 0:190] = True
    b = a.copy()
    b[kus & (K.dal(a[..., 3] < 128) < 9), 3] = 0
    _, r, _ = OB.srez('rybka', b)
    assert r.sum() > 60 and 'линия' in osmotr.vid('rybka', b, b[..., 3] > 128, 'predmety', False)
    o = OB.vernut('rybka', b)
    assert not OB.srez('rybka', o)[1].any()
    # целое не тронуто: голова с глазом осталась как была
    dx = o.shape[1] - w
    assert np.array_equal(o[40:200, 300 + dx : 440 + dx], a[40:200, 300:440])


def test_u_veshchi_izvestna_kartinka():
    """у каждой вещи записано, с какой картинки она вырезана, или почему сверять не с чем: иначе срез линии не увидеть"""
    bez = [n for n, q in O.NAB.items() if q['p'] not in OB.NE_VESHCH and not q.get('ot') and n not in OB.IV]
    assert not bez, bez
    # у первых лап в кадре записи не было, и никто не видел, что у всех прядей срезаны острые кончики
    koty = {osmotr.osn(n) for n, q in O.NAB.items() if q['p'] in osmotr.MOHNATYE}
    bez = [n for n in koty if n not in K.IST and n not in OB.IV]
    assert not bez, bez
    for n, q in OB.IV.items():
        assert q.get('tak', '').strip() if 'tak' in q else os.path.exists(os.path.join(OB.ORIG, q['f'])), n


def test_shag_tolko_s_netronutyh_vyrezok(tmp_path):
    """02.01: один шаг, запущенный отдельно, ложился поверх уже правленного слоя — вторая линия рядом с первой"""
    okr = {k: v for k, v in os.environ.items() if k != 'NABOR_ISH'}
    R = {n: subprocess.Popen([sys.executable, os.path.join(NB, n + '.py'), str(tmp_path)], env=okr, stderr=subprocess.PIPE, text=True)
         for n in ('cveta', 'glaza', 'ogonek', 'kraya', 'veshchi', 'tush')}  # fmt: skip
    for n, r in R.items():
        o = r.communicate()[1]
        assert r.returncode and 'нетронутые вырезки' in o, (n, o[-400:])
    assert not list(tmp_path.iterdir())


def test_vnutri_kontura_net_svetloy_nitki():
    """02.01: тушь на картинке зернистая, и внутри самого контура просвечивала тонкая нитка — на белом это светлые крошки"""
    d = np.repeat(np.maximum(0, np.arange(20) - 4)[None], 12, 0).astype(np.float32)
    N = np.clip(d / 3, 0, 1)
    N[:, 9] = 0.82
    shchel = np.zeros(N.shape, bool)
    shchel[:3] = True  # щель между прядями, нарисованная художником, остаётся
    o = K.vnutr(N, d, shchel)
    assert o[6, 9] == 1 and (o[6, :8] == N[6, :8]).all() and np.isclose(o[1, 9], 0.82)
    # и у готовых котов: глубже мягкого края шерсть непрозрачна
    for n in ('k_dumal', 'k_boks', 'lp_l'):
        al = O.chitat(n)[..., 3]
        vn = (K.dal(al < 20) > 7) & (al > 128)
        assert (al[vn] < 236).mean() < 0.004, n


def test_dyrka_u_konchika_pryadi_vidna(monkeypatch):
    """01.01, четвёртый снимок владельца: у кончиков шерсти белые точки — бледный мех картинки программа сочла бумагой"""
    a = O.chitat('k_dumal').astype(np.float32)
    assert 'дырка' not in osmotr.kray_('k_dumal', a)
    q = {k: v for k, v in K.KR['k_dumal'].items() if k not in ('latka', 'liniya')}
    monkeypatch.setitem(K.KR, 'k_dumal', q)
    a[844:878, 462:488, 3] = 0
    n, (x0, y0, x1, y1) = osmotr.kray_('k_dumal', a)['дырка']
    assert n == 1 and x0 < 476 < x1 and y0 < 862 < y1
    # просвет, который есть и на картинке, записывают точкой
    monkeypatch.setitem(K.KR, 'k_dumal', {**q, 'tak': [*q.get('tak', []), [(x0 + x1) // 2, (y0 + y1) // 2]]})
    assert 'дырка' not in osmotr.kray_('k_dumal', a)
