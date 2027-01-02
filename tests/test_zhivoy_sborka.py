"""Живые сцены: старые приёмы канала, готовые движения L05 и быстрая сборка (владелец 02.01: «старые приёмы плюс новое, в хорошем балансе»,
«буквально 10 минут, такого же качества»). Ускорение не должно пропускать ошибку: что держит каждый замок — zhivoy/README.md."""

import json
import os
import re
import shutil
import subprocess
import sys

import pytest

KOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZH = os.path.join(KOR, 'zhivoy')
if not shutil.which('node') or subprocess.run(['node', '-e', "require('./holst.js')"], cwd=ZH, capture_output=True).returncode:
    pytest.skip('нет node или холста: cd zhivoy && npm install', allow_module_level=True)
sys.path.insert(0, ZH)
NACH = """'use strict';
const Z=%s,{scena,ch}=require(Z+'scena.js'),SH=require(Z+'shablony.js'),L5=require(Z+'gotovye.js'),
 D=require(Z+'detali.js');void[scena,ch,SH,L5,D];
module.exports={PL:[
%s
],PER:[%s]};
"""


def rolik(papka, sceny, per='', dlina=8, **cfg):
    """папка ролика из готовых строк"""
    (papka / 'sceny_1.js').write_text(NACH % (json.dumps(ZH + '/'), ',\n'.join(sceny), per), encoding='utf-8')
    (papka / 'rolik.json').write_text(json.dumps({'nazvanie': 'p', 'dlina': dlina, **cfg}), encoding='utf-8')
    return papka


def node(fayl, papka, *a, **okr):
    return subprocess.run(['node', f'{ZH}/{fayl}', str(papka), *map(str, a)], capture_output=True, text=True, env={**os.environ, **okr})


def otpechatki(papka):
    r = node('render.js', papka, '--plan', '--json')
    assert r.returncode == 0, r.stderr[-900:]
    return {q['n']: q['k'] for q in json.loads(r.stdout)['plan']}


@pytest.mark.parametrize('chast', range(4))
def test_vitrina_bez_oshibok(chast):
    """каждый шаблон, старый и новый, и каждый переход рисуются так, что страж их пропускает"""
    r = node('rend.js', ZH + '/primer', 'proba', chast, 4, DO='157.1')
    assert r.returncode == 0, r.stdout + r.stderr[-900:]


SCENY = [
    "scena('a',0,2,{kot:{n:'kot_dumaet',x:960,rost:700},nad:[[[['ПЕРВОЕ',.5]],960,150,110]]})",
    "SH.stupeni('b',2,5,{S:[['10 минут',2.5],['12 минут',3.3]]})",
    "L5('s15b','v',5,8,{t:{'Схема':'План','*':1}})",
]


def test_pomenyali_slovo_pereschitalas_odna_scena(tmp_path):
    """02.01: у готовых сцен код общий, отпечаток не видел слов, и после правки в ролике оставалась старая сцена"""
    bylo = otpechatki(rolik(tmp_path, SCENY))
    for n, a, b in (('a', 'ПЕРВОЕ', 'ВТОРОЕ'), ('b', '12 минут', '15 минут'), ('b', ',3.3]', ',3.4]'), ('v', "'План'", "'Порядок'")):
        S = list(SCENY)
        S['abv'.index(n)] = S['abv'.index(n)].replace(a, b)
        stalo = otpechatki(rolik(tmp_path, S))
        assert [k for k in bylo if bylo[k] != stalo[k]] == [n], (n, a, b)


def test_chuzhoe_slovo_iz_l05_ne_proydet(tmp_path):
    """сцену взяли из L05, а надпись оставили прежнюю: зритель прочтёт слова из другого ролика"""
    r = node('rend.js', rolik(tmp_path, ["L5('s15b','v',0,4,{})"], dlina=4), 'proba')
    assert r.returncode == 1 and 'осталось из L05 «Схема»' in r.stdout, r.stdout + r.stderr[-600:]
    r = node('rend.js', rolik(tmp_path, ["L5('s15b','v',0,4,{t:{'Схема':'План','*':1}})"], dlina=4), 'proba')
    assert r.returncode == 0, r.stdout + r.stderr[-600:]


def test_dvizhenie_l05_ne_uskorit_vtroe(tmp_path):
    """сцену на четыре секунды нельзя втиснуть в одну: кот забегает, как в ускоренной съёмке"""
    r = node('rend.js', rolik(tmp_path, ["L5('s5a','v',0,1.2,{t:1})"], dlina=1.2), 'proba')
    assert r.returncode == 1 and 'раза быстрее' in r.stdout, r.stdout + r.stderr[-600:]


def test_sobytie_l05_na_svoyom_slove():
    """событие встаёт ровно на названную секунду, рядом с ним движение идёт со своей скоростью"""
    js = """const {karta}=require('./gotovye.js'),{vr,ob}=karta(10,16,50,54,[[51,12],[53,14.5]]);
    console.log(JSON.stringify([vr(10),vr(12),vr(14.5),vr(16),vr(12.2)-vr(12),ob(53)].map(x=>+x.toFixed(3))));
    try{karta(0,5,50,54,[[53,1],[51,3]])}catch(e){console.log(e.message)}"""
    r = subprocess.run(['node', '-e', js], cwd=ZH, capture_output=True, text=True).stdout.strip().split('\n')
    assert json.loads(r[0]) == [50, 51, 53, 54, 0.2, 14.5] and 'не по порядку' in r[1], r


def test_kadr_ne_zavisit_ot_proshlogo(tmp_path):
    """рабочие считают сцены вразнобой: кадр обязан выйти тем же, что бы ни рисовали до него. Размытая сцена за ведущим этого не умела"""
    sl = "scn:(c,T)=>{c.fillStyle='#6cc';c.fillRect(300+T*40,300,500,400)},nad:'ПРАВДА?',t:2.6"
    S = ["scena('a',0,1,{kot:{n:'kot_dumaet',x:700,rost:700}})", "SH.govorit('g',1,6,{%s})" % sl]
    L = node('rend.js', rolik(tmp_path, S, dlina=6), 'hesh', 3.1, 0.5, 5.2, 3.1, 2.2, 0.5).stdout.split('\n')
    o = [s.split(' ')[1] for s in L if s]
    assert o[0] == o[3] and o[1] == o[5] and len(set(o)) == 4, L


def test_chernovik_v_rolik_ne_idet(tmp_path):
    """сцену предложила программа, и её никто не решил — ролик не собирается"""
    S = [SCENY[0], SCENY[1].replace('SH.stupeni(', 'ch(SH.stupeni(') + ')']
    r = node('render.js', rolik(tmp_path, S, dlina=5), '--bez-chernovikov', '--plan')
    assert r.returncode == 1 and 'черновики' in r.stdout and ' b' in r.stdout, r.stdout + r.stderr[-600:]
    plan = json.loads(node('render.js', tmp_path, '--sledi', '--plan', '--json').stdout)['plan']
    assert [q['n'] for q in plan] == ['a'], 'пока сцены пишутся, черновик не считается'


def test_chernovik_predlagaet_mesto(tmp_path):
    """02.01: L04 сначала вышел белым листом с котом посередине — места действия никто не предложил. Теперь комната, стол или улица
    есть у каждой третьей сцены, подходят к словам и рисуются; «придумал» — это не «иду»"""
    frazy = ['Ночью ты лежишь под одеялом и не спишь.', 'Я придумал большую мечту про комикс.', 'Утром звенит будильник, а ты не встал.',
             'Мечта большая, а сил на неё совсем нет.', 'Сегодня я иду по дороге домой.', 'Потом становится скучно и очень грустно.',
             'Пишу на листе бумаги один маленький шаг.', 'И снова ничего не выходит, как вчера.', 'Открываю ноутбук и сажусь за проект.']
    slova, t = [], 0.2
    for i, f in enumerate(frazy):
        w = []
        for x in f.split():
            w.append({'word': x, 'start': round(t, 2), 'end': round(t + .36, 2)})
            t += .4
        slova.append({'n': i, 'w': w})
        t += .3
    (tmp_path / 'slova.json').write_text(json.dumps(slova, ensure_ascii=False), encoding='utf-8')
    r = node('novyy.js', tmp_path, '--golos', 'x.flac')
    assert r.returncode == 0, r.stdout + r.stderr[-600:]
    cher = (tmp_path / 'sceny_1.js').read_text(encoding='utf-8')
    L = re.findall(r"scena\('(s\d+)',([\d.]+),([\d.]+),\{(?:fon:'(\w+)')?", cher)
    est = {n: (float(a), f) for n, a, _, f in L if f}
    assert len(est) * 3 >= len(L), f'мест {len(est)} на {len(L)} сцен'
    assert est['s1'][1] in ('k_krovat', 'k_noch', 'z_bodr') and 'z_park' in [f for _, f in est.values()], est
    assert 's2' not in est, 'придумал — не улица, и два места подряд не нужны'
    k = node('rend.js', tmp_path, 'hesh', *[a + 1 for a, _ in est.values()])
    assert k.returncode == 0, k.stdout + k.stderr[-900:]


def zvuki(papka):
    import zvuk

    return [(t, im) for t, im, *_ in zvuk.spisok(str(papka), 8)]


def test_zvuk_podbiraetsya_sam(tmp_path):
    """на каждом переходе звук есть, и он не такой, как соседние; у сцены свой звук едет вместе с ней; второй свист подряд меняется,
    второй удар подряд — ошибка: его смысл выбирает автор"""
    SV = ((0.5, 'swoosh', 'слово'), (3.3, 'level_up', 'ступень'))
    S = [q[:-2] + ",zv:[[%s,'%s','%s']]})" % z for q, z in zip(SCENY, SV)] + [SCENY[2]]
    L = zvuki(rolik(tmp_path, S, "[2,'tolchok',{kuda:'l',why:'дальше'}],[5,'list',{ot:'r',why:'новое'}]"))
    assert [t for t, _ in L[:4]] == [0.5, 2, 3.3, 5], L
    assert all(a[1] != b[1] for a, b in zip(L, L[1:])), L
    S[1] = S[1].replace('level_up', 'swoosh')
    L = [im for _, im in zvuki(rolik(tmp_path, S))]
    assert L[0] == 'swoosh' and L[1] in ('fast_whoosh', 'swoosh_deep'), L
    S = [q.replace('swoosh', 'oof') for q in S]
    with pytest.raises(SystemExit, match='два одинаковых звука подряд'):
        zvuki(rolik(tmp_path, S))


def test_balans_kak_v_etalone(monkeypatch, capsys):
    """надписей от руки не меньше 60 %, приёмы канала не пропадают рядом с живыми сценами"""
    import proverka as PV

    monkeypatch.setattr(PV, 'err', [])
    monkeypatch.setattr(PV, 'vni', [])
    PV.balans([1] * 34, [1] * 42, [1] * 81, 381, [1] * 18)
    assert not PV.err and not PV.vni, 'сам L05 проходит'
    PV.balans([1] * 50, [1] * 40, [1] * 81, 381)
    assert len(PV.err) == 1 and 'от руки' in PV.err[0]
    PV.balans([1] * 8, [1] * 14, [1] * 20, 381)
    assert len(PV.vni) == 3, PV.vni


def test_hlyst_ne_vspyshka():
    """в быстром хлёсте картинка через кадр стоит на том же месте — сборка зря останавливалась; пустой кадр в переходе по-прежнему ошибка"""
    import numpy as np
    import proverka as PV

    b1, b2 = np.array([1, 42, 42, 1.0]), np.array([40, 3, 40.0])
    polno, pusto = np.array([0.3, 0.3, 0.31, 0.3, 0.3]), np.array([0.3, 0.3, 0.02, 0.3, 0.3])
    assert PV.vspyshki(b1, b2, polno, [2 / 30]) == []
    assert PV.vspyshki(b1, b2, pusto, [2 / 30]) == [1]
    assert PV.vspyshki(b1, b2, polno, [5.0]) == [1]


def test_osmotr_dlinnoy_sceny_ne_sedaet_pamyat(tmp_path):
    """02.01: осмотр пятисекундной сцены с надписью во всю длину копил кадры и падал на 6 ГБ — осмотр всего ролика вставал на ней"""
    S = "scena('a',0,3,{kot:{n:'kot_dumaet',x:500,rost:700},ruka:[['надпись во всю сцену',1350,300,90,0.05,{al:'c'}]]})"
    rolik(tmp_path, [S], dlina=3)
    kod = ("import resource,subprocess,sys;r=subprocess.run(sys.argv[1:],capture_output=True,text=True);"
           "print(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss//1024,r.returncode)")
    r = subprocess.run([sys.executable, '-c', kod, 'node', ZH + '/render.js', str(tmp_path), '--osmotr'], capture_output=True, text=True)
    mb, rc = map(int, r.stdout.split())
    assert rc == 0 and mb < 650, f'{mb} МБ, было 927, стало 368'


def test_povtor_golosa_ne_nadpis(monkeypatch, tmp_path):
    """L04: надписей от руки вышло вдвое больше, чем в L05, — половина слово в слово повторяла голос. Сборка называет лишние сама"""
    import proverka as PV

    W = [{'word': w, 'start': 1 + i * 0.4} for i, w in enumerate('Силы воли тут не нужно. Ждём шесть недель, говорит Анна Кох.'.split())]
    (tmp_path / 'slova.json').write_text(json.dumps([{'w': W}]), encoding='utf-8')
    NA = [(1.5, 's1', 'силы воли'), (2.2, 's1', 'не нужно'), (3.5, 's2', '6 недель'), (4.5, 's3', 'Анна Кох'), (2.0, 's4', 'лень')]
    assert PV.povtory(str(tmp_path), NA) == ['s1 «силы воли»', 's1 «не нужно»']
    assert PV.povtory(str(tmp_path / 'net'), NA) == []
    monkeypatch.setattr(PV, 'err', [])
    monkeypatch.setattr(PV, 'vni', [])
    PV.balans([1] * 39, [1] * 101, [1] * 126, 465, [1] * 183, ['s1 «не нужно»'])
    assert not PV.err and len(PV.vni) == 1 and 's1 «не нужно»' in PV.vni[0], PV.vni


def kod(js, sloi=()):
    """js с подключённым движком: что напечатал"""
    nach = "const M=require('./mir.js'),{scena}=require('./scena.js'),SH=require('./shablony.js'),D=require('./detali.js'),"
    nach += "P=require('./priemy.js'),H=f=>{const k=M.createCanvas(1920,1080),c=M.cx(k);c.fillStyle='#fff';"
    nach += 'c.fillRect(0,0,1920,1080);f(c);return k.data()};void[scena,SH,D,P,H];'
    imena = json.dumps(['ogon_n', 'ogon_z', 'ogon_g', *sloi])
    g = "await M.load('bumaga');for(const n of %s)for(const q of M.semya(n))await M.load(q)" % imena
    r = subprocess.run(['node', '-e', '%s(async()=>{%s;%s})()' % (nach, g, js)], cwd=ZH, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-900:]
    return r.stdout.strip()


def osmotr(papka, scena, sloi=()):
    """что намерил осмотр одной сцены на четыре секунды"""
    zag = "'use strict';const Z=%s,M=require(Z+'mir.js'),SH=require(Z+'shablony.js'),D=require(Z+'detali.js'),"
    js = zag % json.dumps(ZH + '/') + "P=require(Z+'priemy.js');void[M,SH,D,P];\n"
    js += "module.exports={PL:[[0,'s1',(c,T)=>{%s},%s]]};\n" % (scena, json.dumps(list(sloi)))
    (papka / 'sceny_1.js').write_text(js, encoding='utf-8')
    (papka / 'rolik.json').write_text(json.dumps({'nazvanie': 'p', 'dlina': 4}), encoding='utf-8')
    r = node('render.js', papka, '--osmotr', '--do', 4)
    assert r.returncode in (0, 1), r.stdout[-600:] + r.stderr[-900:]
    if r.returncode:  # страж остановил сцену: намеренного нет, есть только его слова
        return {'strazh': [{'s': q} for q in r.stdout.split('\n') if '✗' in q], 'nadpisi': [], 'koty': []}
    return json.loads((papka / 'kuski' / 's1.osm.json').read_text(encoding='utf-8'))


def test_svoy_risunok_ne_stiraet_shablon():
    """02.01: своё dop молча убирало рисунок шаблона, и на экране не было батарейки"""
    o = "K:[[.1,1],[1,.5]],podp:'сила воли',t:.5"
    js = "const r=q=>Buffer.from(H(c=>SH.batareya('a',0,4,{%s,...q})[2](c,2))).toString('base64'),a=r({});"
    js += 'console.log(a===r({dop:()=>{}}),a===r({pod:()=>{}}))'
    assert kod(js % o, ['k_shag']) == 'true true'


def test_slova_na_kartochke_vidny_proverke(tmp_path):
    """02.01: на обложке кот закрывал «ёшь» у «начнёшь»: слова на карточке проверка не смотрела вовсе"""
    s = "M.bel(c);P.kartochka(c,T,g=>{M.bel(g);g.fillStyle='#222';g.fillRect(%d,380,400,500);"
    s += "D.bukvy(g,'не начнёшь',90,540,190,99,0,{al:'l',ob:0})},960,540,980,.05)"
    for x, zhdu in ((800, True), (1300, False)):
        L = osmotr(tmp_path, s % x)['nadpisi']
        assert L and all(q['s'] == 'не начнёшь' and q['g'] for q in L), 'слова карточки записаны'
        assert (max(q['tush'] for q in L) > 0.03) is zhdu, (x, L[0])
        assert 480 < L[0]['r'][0] < 580 and L[0]['z'] in range(92, 102), ('место и кегль — как в кадре', L[0])


def test_lupa_ne_rezhet_slova(tmp_path):
    """02.01: лупа накрыла половину заголовка листа, из-под стекла торчало «имание»"""
    s = "const e=[0,'v',(g,T)=>{M.bel(g);D.bukvy(g,'твоё внимание',1000,250,90,T,0)},[]];"
    s += "SH.lupa('s1',0,4,{e,tx:1000,ty:600,x:1000,y:%d,r:250,t:.3})[2](c,T)"
    for y, zhdu in ((430, True), (700, False)):
        assert any('лупа режет слова «твоё внимание»' in q['s'] for q in osmotr(tmp_path, s % y)['strazh']) is zhdu, y


def test_oblako_mysli_ne_rezhet_kray(tmp_path):
    """02.01: облако с «трудным местом» торчало из-за края кадра"""
    for x, zhdu in ((1700, True), (1400, False)):
        L = [q for q in osmotr(tmp_path, f"M.bel(c);D.mysl(c,T,{x},500,700,400,null,1)")['koty'] if q['n'] == 'мысль облаком']
        assert L and (max(q['prav'] for q in L) > 10) is zhdu, (x, L[:1])


def test_nitka_idyot_iz_lapy():
    """02.01: нитка клубка выходила из глаза — место лапы было числом на глаз. Теперь его знает поза"""
    import cv2

    NB = os.path.join(KOR, 'library', 'nabor')
    LAP = json.load(open(f'{NB}/ladoni.json', encoding='utf-8'))
    assert len(LAP) > 15
    papki = {n: q['p'] for n, q in json.load(open(f'{NB}/nabor.json', encoding='utf-8')).items()}
    for n, L in LAP.items():
        im = next(cv2.imread(p, cv2.IMREAD_UNCHANGED) for e in ('webp', 'png') if os.path.exists(p := f'{NB}/{papki[n]}/{n}.{e}'))
        for ch, (x, y) in L.items():
            assert im[y - 6:y + 7, x - 6:x + 7, 3].min() > 200, f'{n} {ch}: точка мимо лапы'
    js = "const s=q=>scena('a',0,4,{kot:{n:q,x:470,rost:680,gl:'z'},dop:(c,T)=>{"
    js += "console.log(M.lapka(T).map(Math.round).join(' '))}})[2];"
    js += "H(c=>s('k_bar')(c,2));try{H(c=>s('kot_dumaet')(c,2))}catch(e){console.log(e.message)}"
    o = kod(js, ['k_bar', 'kot_dumaet']).split('\n')
    x, y = map(int, o[0].split())
    assert abs(x - 787) < 14 and abs(y - 720) < 14, o[0]
    assert 'нет поднятой лапы' in o[1]


def test_tolstoe_koltso_smykaetsya():
    """02.01: на оправе лупы, где линия встречается сама с собой, была ступенька"""
    js = "const d=H(c=>M.lin_(c,M.krP(960,540,300,70),30,'#000',2,true)),V=[];for(let a=-14;a<=14;a++){const u=a*.006;let r=330;"
    js += 'while(r>280&&'
    js += 'd[(Math.round(540+r*Math.sin(u))*1920+Math.round(960+r*Math.cos(u)))*4]>128)r-=.5;V.push(r)}'
    js += 'console.log(Math.max(...V.slice(1).map((v,i)=>Math.abs(v-V[i]))))'
    assert float(kod(js)) <= 1.5


def test_nadpis_sama_nahodit_mesto(tmp_path):
    """02.01: из 64 замечаний к первому черновику большая часть — надпись на рисунке или у края. Двигает их движок, а не человек"""
    a = "scena('a',0,2,{fon:c=>{M.bel(c);c.fillStyle='#1d1716';c.fillRect(1000,300,500,500)},"
    a += "ruka:[['на шкафу',1080,360,90,.2]],nad:[[[['КРАЙ',.3]],60,500,110]]})"
    b = "scena('b',2,4,{fon:c=>M.bel(c),ruka:[['чисто',960,500,90,2.2]]})"
    rolik(tmp_path, [q.replace('M.bel', "require(Z+'mir.js').bel") for q in (a, b)], dlina=4)
    bylo = otpechatki(tmp_path)
    assert node('render.js', tmp_path, '--osmotr', '--do', 4).returncode == 0
    plohie = json.dumps({'a': ['на шкафу', 'КРАЙ'], 'b': ['чисто']}, ensure_ascii=False)
    r = node('mesta.js', tmp_path, plohie)
    assert r.returncode == 0 and r.stdout.count('подвинул сам') == 2, r.stdout + r.stderr[-600:]
    stalo = otpechatki(tmp_path)
    assert stalo['a'] != bylo['a'] and stalo['b'] == bylo['b'], 'пересчитается только сцена, где слова переехали'
    assert node('render.js', tmp_path, '--osmotr', '--do', 4).returncode == 0
    for q in json.loads((tmp_path / 'kuski' / 'a.osm.json').read_text(encoding='utf-8'))['nadpisi']:
        assert q['tush'] <= 0.01 and q['kray'] >= 30, q
    assert node('mesta.js', tmp_path, plohie).returncode == 4, 'всё на месте — двигать нечего'


def osmotr_sceny(papka, S, *args, cfg=None):
    """сцены собраны через scena(): что намерил осмотр каждой"""
    rolik(papka, S, dlina=4)
    (papka / 'rolik.json').write_text(json.dumps({'nazvanie': 'p', 'dlina': 4, **(cfg or {})}, ensure_ascii=False), encoding='utf-8')
    r = node('render.js', papka, '--osmotr', '--do', 4, *args)
    f = papka / 'kuski' / 'a.osm.json'
    return r, json.loads(f.read_text(encoding='utf-8')) if f.exists() else None


def test_sloi_podklyuchayutsya_sami(tmp_path):
    """02.01: в пяти сценах черновика забыт слой «karand_z», который рисует помощник. Теперь его находят по коду сцены"""
    s = "scena('a',0,4,{kot:[],dop:(c,T)=>D.lapaKar(c,900,600,0)})"
    r, _ = osmotr_sceny(tmp_path, [s])
    assert r.returncode == 0, r.stdout[-600:]
    js = "const T=require('./tekst.js'),S=require('./sloy.js');const L=T.sloi_koda(\"D.lapaKar(c,1,2,0);M.pic(c,'puf1',0,0)\",D,S.est);"
    assert 'karand_z' in kod(js + 'console.log(L.join())')


def test_sloi_svoih_veshchey_nahodyatsya(tmp_path):
    """02.01: свой помощник ролика (svoe.js) звал лапу с карандашом, а её слоя в сцене не было — кадр падал"""
    js = "'use strict';const D=require(%s);module.exports={pishet:c=>D.lapaKar(c,900,600,0)};\n" % json.dumps(ZH + '/detali.js')
    (tmp_path / 'svoe.js').write_text(js, encoding='utf-8')
    r, _ = osmotr_sceny(tmp_path, ["scena('a',0,4,{kot:[],dop:c=>{const S=require('./svoe.js');S.pishet(c)}})"])
    assert r.returncode == 0, r.stdout[-600:] + r.stderr[-600:]


def test_pishushchaya_lapa_i_slova_na_liste(tmp_path):
    """02.01: в L04 лапа пишет на листе, и проверка восемь раз назвала её рисунком под надписью. Пока пишет, она закрывает слово по делу;
    поднятая лапа поверх слова — по-прежнему ошибка. Слово на листе в счёт надписей у предмета не идёт, рядом с листом — идёт"""
    s = ("scena('a',0,4,{kot:[],dop:(c,T)=>{P.klet(c,960,600,1100,600,0,{kl:0,"
         "d:g=>D.bukvy(g,'без выходных',160,300,120,99,0,{al:'l',ob:0})});"
         "D.bukvy(c,'рядом',960,180,100,99,0,{});D.lapaKar(c,760,560,%s)}})")
    for v, meshaet in ((0, False), (1, True)):
        _, o = osmotr_sceny(tmp_path, [(s % v).replace('P.klet', "require(Z+'priemy.js').klet")])
        L = {q['s']: q for q in sorted(o['nadpisi'], key=lambda q: q['tush'])}
        assert (L['без выходных']['tush'] > 0.03) is meshaet, (v, L['без выходных'])
        assert (L['без выходных']['li'], L['рядом']['li']) == (1, 0)


def test_kamera_ne_rezhet_kota(tmp_path):
    """02.01: в восьми сценах черновика наезд срезал коту бок или хвост. Кот отступает от края сам, наезд мягче — только если этого мало"""
    s = "scena('a',0,4,{kam:[[0,[960,540,1]],[1,[1100,560,1.12]]],kot:{n:'kot_tel2',x:440,rost:620,gl:'z'}})"
    rez = [q for q in osmotr_sceny(tmp_path, [s])[1]['koty'] if max(q['lev'], q['prav'], q['verh']) > 10]
    assert not rez, rez[:2]
    rez = [q for q in osmotr_sceny(tmp_path, [s], cfg={'kray': {'a': 'так задумано'}})[1]['koty'] if q['lev'] > 100]
    assert len(rez) > 3, 'записано как задуманное — движок не трогает'


def test_nadpis_uspevayut_prochest(tmp_path):
    """02.01: шесть надписей черновика дописались и тут же ушли"""
    s = "scena('a',0,4,{kot:[],ruka:[['изучает внимание',900,500,90,3.4]],nad:[[[['ТРУДНОЕ',3.3],['МЕСТО',3.75]],900,300,110]]})"
    V = osmotr_sceny(tmp_path, [s])[1]['vidno']
    assert set(V) == {'изучает внимание', 'ТРУДНОЕ МЕСТО'}
    for t, k in V.items():
        assert sum(b - a + 1 for a, b in k) >= 11, (t, k)


def test_podskazka_imeni(tmp_path):
    """D.uch вместо D.uchenik: страж называет, что есть, — искать в файлах не нужно"""
    r, _ = osmotr_sceny(tmp_path, ["scena('a',0,4,{kot:[],dop:(c,T)=>D.uch(c)})"])
    assert r.returncode == 1 and 'нет D.uch, есть ' in r.stdout and 'D.uchenik' in r.stdout, r.stdout[-500:]


def test_slova_lista_i_ekrana_ne_trogayutsya(tmp_path):
    """02.01: письмо уехало с экрана ноутбука вниз, а подпись «один шаг» — на чужой экран: белое внутри контура не свободное место"""
    a = "scena('a',0,4,{kot:[],sloi:['nb_pered'],pod:(c,T)=>D.nout(c,1230,560,1150,g=>{g.fillStyle='#fff';g.fillRect(0,0,1920,1296);"
    a += "D.bukvy(g,'По поводу цены',90,670,108,99,0,{al:'l',ob:0})}),ruka:[['один шаг',1230,1052,96,.2,{al:'c'}]]})"
    rolik(tmp_path, [a], dlina=4)
    assert node('render.js', tmp_path, '--osmotr', '--do', 4).returncode == 0
    r = node('mesta.js', tmp_path, json.dumps({'a': ['По поводу цены', 'один шаг']}, ensure_ascii=False))
    M = json.loads((tmp_path / 'mesta.json').read_text(encoding='utf-8'))['a']
    assert r.returncode == 0 and list(M) == ['один шаг'], r.stdout
    x, y = 1230 + M['один шаг'][0], 1052 + M['один шаг'][1]
    assert not (700 < x < 1760 and 200 < y < 830), ('на экран ноутбука нельзя', x, y)


def test_shpargalka_ne_vret():
    """по шпаргалке пишется весь ролик: каждое имя в ней есть в движке, и ни один шаблон и переход в ней не забыт"""
    import re

    s = open(ZH + '/SHPARGALKA.md', encoding='utf-8').read()
    js = "const k=Object.keys;console.log(JSON.stringify({SH:k(SH),sh:k(SH).filter(n=>/so_zvukom/.test(SH[n])),"
    js += "D:k(D),P:k(P),M:k(M),per:require('./perehody.js').vidy}))"
    est = json.loads(kod(js))
    net = [m[0] for m in re.finditer(r'\b(SH|D|P|M)\.(\w+)', s) if m[2] not in est[m[1]]]
    assert not net, net
    assert len(est['sh']) > 30
    assert not [n for n in est['sh'] if f'SH.{n}' not in s], 'шаблон не записан'
    assert not [n for n in est['per'] if f'`{n}' not in s], 'переход не записан'


def test_nadpis_poverh_gotovoy_sceny(tmp_path):
    """02.01: nad и ruka у сцены из L05 и у шаблона, который рисует сам, молча терялись — зритель слышал слово, а на экране его не было"""
    nad = "nad:[[[['СВОЁ',.6]],960,140,110]],ruka:[['от руки',960,960,90,.8,{al:'c'}]]"
    for s in ("L5('s15b','a',0,4,{t:{'Схема':'План','*':1},%s})", "SH.stupeni('a',0,4,{S:[['10 минут',.5],['12 минут',1.3]],%s})"):
        V = osmotr_sceny(tmp_path, [s % nad])[1]['vidno']
        assert {'СВОЁ', 'от руки'} <= set(V), (s, list(V))


def test_slova_vedushchego_zhdut_kota(tmp_path):
    """слово сказано на полсекунды раньше, чем кот сел: строка подождёт сама, сборка не встаёт. Раньше на секунду — уже ошибка автора"""
    s = "SH.govorit('a',0,4,{scn:c=>{c.fillStyle='#6cc';c.fillRect(300,300,500,400)},nad:'ПРАВДА?',t:%s})"
    r, osm = osmotr_sceny(tmp_path, [s % 1.1])
    assert r.returncode == 0, r.stdout[-500:]
    assert min(a for a, _ in osm['vidno']['ПРАВДА?']) >= 1.37 * 30, osm['vidno']
    assert osmotr_sceny(tmp_path, [s % 0.5])[0].returncode == 1


def test_dlinnaya_stroka_nad_statyoy_vlezaet(tmp_path):
    """02.01: имя учёного над листом статьи уходило за левый край кадра: кегль подбирает шаблон"""
    s = "SH.statya('a',0,4,{ist:'ward2017',kto:'uf_n',nad:'ПСИХОЛОГИ ПРОВЕРИЛИ ЭТО',t:.5})"
    L = [q for q in osmotr_sceny(tmp_path, [s])[1]['nadpisi'] if 'ПСИХОЛОГИ' in q['s']]
    assert L and min(q['r'][0] for q in L) > 30, L[:1]


def test_razreshenie_l05_prihodit_so_scenoy(tmp_path):
    """сцена L05 приходит вместе с тем, что там уже проверено глазами: крупная ровная стена мозга — не новая ошибка"""
    r, _ = osmotr_sceny(tmp_path, ["L5('s35a','a',0,4,{t:{'*':1}})"])
    assert 'mozg_dom' not in r.stdout, r.stdout[-500:]


def test_kot_i_veshch_vyrastayut_sami(tmp_path):
    """02.01: быстрый ролик вышел вдвое пустее эталона — размеры ставились с запасом. Запас занимает движок; где размер важен или вещь
    в лапе — не трогает, ролик без поля razmer не меняется"""
    veshch = "p:[{x:1350,y:560,w:300,h:200,d:c=>M.plash(c,-150,-100,300,200,12,{f:'#ffd35c'})}]".replace('M.', "require(Z+'mir.js').")
    S = ["scena('a',0,2,{kot:{n:'kot_dumaet',x:500,rost:400},%s})" % veshch,
         "scena('b',2,4,{rovno:1,kot:{n:'kot_dumaet',x:500,rost:400},%s})" % veshch,
         # жёлтая плашка вплотную к груди кота: он её держит
         "scena('v',4,6,{kot:{n:'kot_dumaet',x:500,rost:400},dop:c=>{c.fillStyle='#ffd35c';c.fillRect(520,760,300,90)}})"]
    bylo = otpechatki(rolik(tmp_path, S, dlina=6))
    assert node('razmer.js', tmp_path).stdout == '' and not (tmp_path / 'razmery.json').exists()
    rolik(tmp_path, S, dlina=6, razmer=1)
    r = node('razmer.js', tmp_path)
    R = json.loads((tmp_path / 'razmery.json').read_text(encoding='utf-8'))
    assert R['a']['кот 1'][2] > 1.3 and R['a']['вещь 1'][2] > 1.3, r.stdout + r.stderr[-600:]
    assert list(R['b']) == ['otp'] and list(R['v']) == ['otp'], R
    stalo = otpechatki(tmp_path)
    assert [k for k in bylo if bylo[k] != stalo[k]] == ['a']
    assert node('razmer.js', tmp_path).stdout == '', 'сцены те же — второй раз не считает'


def test_pustoy_kadr_vidno(tmp_path, monkeypatch, capsys):
    """Сколько кадра занято рисунком, меряет осмотр, а проверка сравнивает с L05 и называет пустые сцены"""
    fon = "fon:c=>{require(Z+'mir.js').bel(c);c.fillStyle='#ffd35c';c.fillRect(0,0,960,1080)}"
    _, o = osmotr_sceny(tmp_path, ["scena('a',0,4,{%s,kam:[[0,[960,540,1]]]})" % fon])
    assert o['zap'] and all(abs(q['v'] - 0.5) < 0.02 for q in o['zap']), o['zap'][:3]
    import proverka
    monkeypatch.setattr(proverka, 'vni', [])
    proverka.zapolneno(o['zap'])
    assert not proverka.vni
    proverka.zapolneno([{'t': i / 2, 'im': im, 'v': v} for im, L in (('p', (.1, .12, .15)), ('q', (.05, .3, .4))) for i, v in enumerate(L)])
    s = ' '.join(proverka.vni)
    assert 'кадр пустой' in s and 'самые пустые сцены: p 15%' in s and 'почти с пустого листа: q' in s, s
    assert 'рисунком занято в среднем 50% кадра' in capsys.readouterr().out
