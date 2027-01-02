"""Живые сцены: старые приёмы канала, готовые движения L05 и быстрая сборка (владелец 02.01: «старые приёмы плюс новое, в хорошем балансе»,
«буквально 10 минут, такого же качества»). Ускорение не должно пропускать ошибку: что держит каждый замок — zhivoy/README.md."""

import json
import os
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
const Z=%s,{scena,ch}=require(Z+'scena.js'),SH=require(Z+'shablony.js'),L5=require(Z+'gotovye.js');void[scena,ch,SH,L5];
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
    r = node('rend.js', ZH + '/primer', 'proba', chast, 4, DO='131.1')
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


def zvuki(papka):
    import zvuk

    return [(t, im) for t, im, *_ in zvuk.spisok(str(papka), 8)]


def test_zvuk_podbiraetsya_sam(tmp_path):
    """на каждом переходе звук есть, и он не такой, как соседние; у сцены свой звук едет вместе с ней; второй подряд из L05 убирается"""
    SV = ((0.5, 'swoosh', 'слово'), (3.3, 'level_up', 'ступень'))
    S = [q[:-2] + ",zv:[[%s,'%s','%s']]})" % z for q, z in zip(SCENY, SV)] + [SCENY[2]]
    L = zvuki(rolik(tmp_path, S, "[2,'tolchok',{kuda:'l',why:'дальше'}],[5,'list',{ot:'r',why:'новое'}]"))
    assert [t for t, _ in L[:4]] == [0.5, 2, 3.3, 5], L
    assert all(a[1] != b[1] for a, b in zip(L, L[1:])), L
    S[1] = S[1].replace('level_up', 'swoosh')
    with pytest.raises(SystemExit, match='два одинаковых звука подряд'):
        zvuki(rolik(tmp_path, S))


def test_balans_kak_v_etalone(monkeypatch, capsys):
    """надписей от руки не меньше 60 %, приёмы канала не пропадают рядом с живыми сценами"""
    import proverka as PV

    monkeypatch.setattr(PV, 'err', [])
    monkeypatch.setattr(PV, 'vni', [])
    PV.balans([1] * 34, [1] * 60, [1] * 81, 381)
    assert not PV.err and not PV.vni, 'сам L05 проходит'
    PV.balans([1] * 50, [1] * 40, [1] * 81, 381)
    assert len(PV.err) == 1 and 'от руки' in PV.err[0]
    PV.balans([1] * 8, [1] * 14, [1] * 20, 381)
    assert len(PV.vni) == 3, PV.vni
