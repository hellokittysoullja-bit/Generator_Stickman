"""Проверка ролика одной командой: python3 zhivoy/proverka.py ПАПКА [ВИДЕО] → отчёт словами и листы кадров ПАПКА/kuski/list_N.jpg
  --sceny  только сцены, без видео: её зовёт sobrat.py до склейки, и артефакт останавливает сборку. Сами сцены осматривает render.js, пока
           считает кадры (zamer.js); чего нет или что устарело, досматривается сейчас
  --gotovye  вместе с --sceny: судить только о том, что уже осмотрено, остальное ещё пишется (sobrat.py --sledi)
  --kadry  только готовое видео: её зовёт sobrat.py после склейки

Сцены: надпись у края кадра, на рисунке, вплотную к нему (буквы от руки — с хвостиками), мелкая или ушла непрочитанной; край кадра режет
кота; огонёк за головой или за вещью; лучи и дым на морде, на руке и на надписи; ровно обрезанный край слоя посреди кадра. Каждое такое —
ошибка, а не совет: до 01.01 это были советы, и их видел владелец. Так и задумано — запись в rolik.json с причиной: kray, srez, ogonek —
{сцена: почему}, efekty — {"сцена дым": почему}, nadpisi — {текст: почему}; krupno — {"сцена слой": почему}, рисунок крупнее 1,25 раза:
её спрашивает проба (strazh.js).
Видео — по кадрам: пустые, чёрные, застывшие, вспышка в один кадр, число кадров. Звук — громкость и пик. И главное правило владельца:
в ролике вместе старые приёмы (надписи, статьи, графики, обращение кота, карточки, переходы) и живые сцены; пропал целый вид — ошибка.
✗ — исправить, ! — посмотреть глазами. Код выхода 1, если есть ✗."""

import collections
import concurrent.futures as cf
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np

REND = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rend.js')
FPS, SH, VY = 30, 192, 108
TONKO = 100  # столько тёмных точек под буквами уже видно глазом
KASANIE = 5  # ближе этого хвостик рукописной буквы уже лежит на линии рисунка
TESNO = 18  # столько точек чистого места нужно большой надписи до ближайшего рисунка
# виды приёмов канала: без каждого из них ролик не собирается. Слова-якоря и надписи от руки считаются по самим надписям
VIDY = {
    'исследования (статья, цитата)': {'titul', 'statya', 'stranica', 'marker', 'stroki', 'poloska'},
    'графики и схемы': set(
        'pirog stolb grafik termo shkala lyudki chelovek vesy povtor yashchik batareya chislo stakan brauzer gromko'.split()
    ),
    'карточки, листы, доска': {'kartochka', 'klet', 'probka'},
    'кот говорит со зрителем': {'vedushchiy'},
}
# эти — только по смыслу, ролик может обойтись и без них
AKCENTY = set('koltsa obvesti podcherk lupa prozhektor udiv kino stop peremotka pereteh punkty'.split())
ETALON = {'слов-якорей': 5.3, 'надписей от руки': 6.6, 'переходов': 12.7}  # сколько их в минуте L05, версия 5
ZAPOLNEN = (0.5, 0.2)  # какая доля кадра занята рисунком в L05 в среднем и ниже чего сцена читается пустой
err, vni, CFG = [], [], {}


def artefakt(pole, klyuch, s):
    """Артефакт — ошибка. Так задумано — поле pole в rolik.json: {klyuch: почему} или {сцена: почему}; пустая причина не считается."""
    im = re.search(r'\(сцена ([^)\s]+)\)', s)
    if not any(str(CFG.get(pole, {}).get(k, '')).strip() for k in (klyuch, im and im.group(1))):
        err.append(f'{s}. Так задумано — rolik.json, {pole}: {{"{klyuch}": "почему"}}')


def mmss(t):
    return f'{int(t // 60)}:{t % 60:04.1f}'


def node(*a, **env):
    r = subprocess.run(['node', REND, *map(str, a)], capture_output=True, text=True, env={**os.environ, **env})
    if r.returncode:
        raise SystemExit('СБОЙ ' + ' '.join(map(str, a)) + '\n' + r.stderr[-900:])
    return r.stdout


def osmotr(papka, dlina):
    """Что намерил осмотр сцен (zamer.js). Он идёт вместе со сборкой, по тем же кадрам; чего нет или устарело — досматривается сейчас."""
    if '--gotovye' not in sys.argv:
        k = ['node', os.path.join(os.path.dirname(REND), 'render.js'), papka, '--osmotr', '--do', str(dlina)]
        r = subprocess.run(k, capture_output=True, text=True)
        plohie = [s[2:] for s in r.stdout.split('\n') if s.startswith('✗ ')]
        err.extend(plohie)
        if 'СБОЙ' in r.stdout or r.returncode and not plohie:
            raise SystemExit((r.stdout + r.stderr)[-1500:])
    L = []
    for q in json.load(open(papka + '/kuski/plan.json', encoding='utf-8')):
        try:
            if json.load(open(f'{papka}/kuski/{q["n"]}.key', encoding='utf-8'))['k'] == q['k']:
                L.append(json.load(open(f'{papka}/kuski/{q["n"]}.osm.json', encoding='utf-8')))
        except FileNotFoundError:  # страж остановил эту сцену: что в ней не так, уже сказано
            continue
    ITOG = {v: sorted((q for x in L for q in x[v]), key=lambda q: q['t']) for v in ('nadpisi', 'koty', 'srezy', 'efekty', 'ogon', 'strazh')}
    err.extend(f'{mmss(q["t"])} {q["s"]} (сцена {q["im"]})' for q in ITOG['strazh'])
    ITOG['priemy'] = sorted(q for x in L for q in x['priemy'])
    ITOG['zap'] = sorted((q for x in L for q in x.get('zap', [])), key=lambda q: q['t'])
    ITOG['vidno'] = collections.defaultdict(list)
    for s, k in (q for x in L for q in x['vidno'].items()):
        ITOG['vidno'][s] = sorted(ITOG['vidno'][s] + k)
    return ITOG


def kot_v_kadre(K):
    """Край кадра не режет кота: хвост, пламя и уши видны целиком. Снизу можно — это крупный план. Кот, который входит, уходит
    или мелькает, пока летит камера, не считается: режет — это полсекунды и дольше."""
    D = collections.defaultdict(list)
    for q in K:
        x = {'слева': q['lev'], 'справа': q['prav'], 'сверху': q['verh'], 'пламя': q.get('og', -1)}
        gde = max(x, key=x.get)
        if x[gde] > 10 and q['rost'] > 170 and 0 < q['dolya'] < 0.5:
            D[q['im'], ('' if q.get('v') else 'кота ') + q['n']].append((q['t'], x[gde], gde))
    for (im, n), L in sorted(D.items(), key=lambda q: q[1][0]):
        R = [[L[0]]]
        for q in L[1:]:
            R[-1].append(q) if q[0] - R[-1][-1][0] < 0.6 else R.append([q])
        for r in (r for r in R if len(r) > 1):
            _, px, gde = max(r, key=lambda q: q[1])
            artefakt('kray', im, f'{mmss(r[0][0])}–{mmss(r[-1][0])} край кадра режет {n} {gde}: {px} px (сцена {im})')


def ogonek_viden(G):
    """Огонёк на хвосте — примета героя: его не закрывает ни собственная голова, ни вещь. 02.01: хвост качнулся к голове, и на 0:15 огонёк
    на 0,7 с ушёл за затылок. Лист или карточка, пролетевшие мимо, не считаются: закрыт — это полсекунды и дольше."""
    D = collections.defaultdict(list)
    for q in G:
        L = D[q['im'], q['n']]
        if L and q['t'] - L[-1][-1] < 0.3:
            L[-1].append(q['t'])
        else:
            L.append([q['t']])
    for (im, n), L in D.items():
        for r in (r for r in L if r[-1] - r[0] > 0.45):
            artefakt('ogonek', im, f'{mmss(r[0])}–{mmss(r[-1])} огонёк кота {n} закрыт: отведи хвост (hv) или вещь (сцена {im})')


def chistoe_mesto(E):
    """Лучи и дым не ложатся на морду, на руку и на надпись. 01.01: дым стоял числами в пустой точке и оказался на лбу кота, лучи часов
    шли через «20 минут», а два луча «15 секунд» лежали на костяшках руки."""
    for q in {(q['im'], q['s']): q for q in reversed(E)}.values():
        artefakt('efekty', f'{q["im"]} {q["n"]}', f'{mmss(q["t"])} {q["n"]} ложится на: {q["s"]} (сцена {q["im"]})')


def rovnye_srezy(S):
    """Рисунок обрезан своей картинкой, и этот прямой край виден в кадре: лапа без продолжения, стол без низа, полоса под фоном.
    Экраны, значки и мультики внутри рамки не смотрим. Ровная сторона самого предмета (дверь, рама) — osmotr.json, «кадр»."""
    nab = os.path.join(os.path.dirname(REND), '..', 'library', 'nabor')
    N, tak = (json.load(open(f'{nab}/{f}.json', encoding='utf-8')) for f in ('nabor', 'osmotr'))
    D = collections.defaultdict(list)
    for q in S:
        vnutri = N.get(q['n'], {}).get('p') in ('telefon', 'noutbuk', 'logo') or q['n'].startswith('sg_mu_')
        if q['px'] >= 60 and not vnutri and 'кадр' not in tak.get(q['n'], {}):
            D[q['im'], q['n'], q['s']].append(q)
    for (im, n, s), L in D.items():
        m = max(L, key=lambda q: q['px'])
        if len(L) > 1 or m['px'] > 200:
            gde = {'v': 'сверху', 'n': 'снизу', 'l': 'слева', 'p': 'справа'}[s]
            mesto = f'{m["px"]} px, от {m["r"][0]} до {m["r"][1]}'
            artefakt('srez', im, f'{mmss(m["t"])} у слоя {n} виден ровный срез {gde}: {mesto} (сцена {im})')


def proverka_nadpisey(N):
    D, TO = collections.OrderedDict(), collections.defaultdict(list)
    for q in N:
        if not q['ekr']:  # слова на экране телефона и ноутбука — часть экрана: лента проезжает под вырез камеры, экран уходит за кадр
            if q['ch'] < 2:
                D.setdefault((q['im'], q['s']), []).append(q)
            if q['pl'] > TONKO:
                TO[q['im'], q['s']].append(q)
    for (im, s), L in D.items():
        t, kr = L[0]['t'], sorted(q['kray'] for q in L)
        # камера может увести надпись из кадра в конце; если она не помещается и в лучший момент — это ошибка
        if kr[-1] < 20 or kr[len(kr) // 2] < 30:
            artefakt('nadpisi', s, f'{mmss(t)} надпись «{s}» у самого края: запас {kr[-1]} px, обычно {kr[len(kr) // 2]} (сцена {im})')
        T = [q['tush'] for q in L]
        # от 3 % — надпись уже задевает предмет краем: так «one sec» стояла на рамке телефона (01.01)
        if max(T) > 0.03 and min(T) < 0.6:
            artefakt('nadpisi', s, f'{mmss(L[int(np.argmax(T))]["t"])} под надписью «{s}» рисунок: {max(T):.0%} (сцена {im})')
        # тонкая линия под длинной надписью — меньше процента, поэтому считаем и сами точки, двенадцать раз в секунду: так стрелка шла
        # по «важно!», край ноутбука — под «уже тянется», а листок календаря пролетал под «ПЕРВЫЕ 3 ДНЯ» (01.01)
        if TO[im, s] and max(T) <= 0.03:
            m, d = max(TO[im, s], key=lambda q: q['pl']), (TO[im, s][-1]['t'] - TO[im, s][0]['t'] + 0.08)
            artefakt('nadpisi', s, f'{mmss(m["t"])} под надписью «{s}» что-то проходит: {m["pl"]} точек, {d:.1f} с (сцена {im})')
        # вплотную к рисунку: два кадра подряд и больше — не пролетевший мимо предмет, а тесная расстановка
        B = [(max(a['tes'], b['tes']), a['t']) for a, b in zip(L, L[1:]) if a.get('tes') is not None and b.get('tes') is not None]
        if B and min(B)[0] < TESNO and max(T) <= 0.03:
            artefakt('nadpisi', s, f'{mmss(min(B)[1])} надпись «{s}» вплотную к рисунку: {min(B)[0]} px, нужно от {TESNO} (сцена {im})')
        # то же у рукописных слов, но по каждой букве с её хвостиком: «ц» у «в конце» стояла на кончике шерсти, «р» — на рамке (01.01)
        B = [(max(a['kas'], b['kas']), a['t']) for a, b in zip(L, L[1:]) if a.get('kas') is not None and b.get('kas') is not None]
        if B and min(B)[0] < KASANIE and max(T) <= 0.03:
            artefakt('nadpisi', s, f'{mmss(min(B)[1])} буква в «{s}» касается рисунка: {min(B)[0]:.0f} px, нужно от {KASANIE} (сцена {im})')
        if max(q['z'] for q in L) < 40:
            artefakt('nadpisi', s, f'{mmss(t)} мелкая надпись «{s}»: {max(q["z"] for q in L)} px (сцена {im})')
    return D


def chitaetsya(D, V):
    """Надпись дописана — и сразу ушла: такую не прочтут. V — по каким кадрам каждая стоит дописанной: [[с, по], …]."""
    for (im, s), L in D.items():
        if sum(q['g'] for q in L if not q['ch']) >= 2:
            continue
        a, b, nach, pred = L[0]['t'], L[-1]['t'], None, None
        for f0, f1 in V[s]:  # надпись может остаться и в следующей сцене; переход (до 0,6 с) её не прерывает
            if f1 / FPS >= a - 0.5 and f0 / FPS <= b + 1 and (pred is None or f0 - pred <= 18):
                nach, pred = f0 if nach is None else nach, f1
        d = (pred - nach + 1) / FPS if pred is not None else 0
        if d < 0.35:
            artefakt('nadpisi', s, f'{mmss(a)} надпись «{s}» дописана и стоит только {d:.1f} с (сцена {im})')


def kadry(video, i, k, kuda, kol=9):
    """Кусок i видео длиной k секунд за один проход: мелкие серые кадры для счёта и лист «кадр в секунду» для глаз."""
    podp = f"drawtext=text='%{{pts\\:hms\\:{i * k}}}':x=4:y=h-20:fontsize=15:fontcolor=red:box=1:boxcolor=white@0.7"
    f = (
        f'[0:v]split[a][b];[a]scale={SH}:{VY}:flags=area,format=gray[m];'
        f'[b]fps=1,scale=264:-2,{podp},tile={kol}x{-(-int(k) // kol)}:padding=2[l]'
    )
    r = subprocess.run(
        [
            'ffmpeg',
            '-y',
            '-v',
            'error',
            '-ss',
            str(i * k),
            '-t',
            str(k),
            '-i',
            video,
            '-filter_complex',
            f,
            '-map',
            '[m]',
            '-f',
            'rawvideo',
            '-pix_fmt',
            'gray',
            'pipe:1',
            '-map',
            '[l]',
            '-frames:v',
            '1',
            '-q:v',
            '3',
            f'{kuda}/list_{i}.jpg',
        ],
        capture_output=True,
        check=True,
    ).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, VY, SH).astype(np.int16)


def vspyshki(b1, b2, ris, rezy):
    """Кадр не похож на соседей, а они друг на друга похожи. В хлёсте картинка едет по кругу и через кадр стоит там же — это не вспышка:
    у настоящей и рисунка в кадре вдвое меньше или больше, чем у соседей."""
    R = []
    for i in np.where((b1[:-1] > 5) & (b1[1:] > 5) & (b2 < 0.3 * np.minimum(b1[:-1], b1[1:])))[0]:
        dolya = ris[i + 1] / max(1e-6, (ris[i] + ris[i + 2]) / 2)
        if not (0.5 < dolya < 2 and min((abs((i + 1) / FPS - r) for r in rezy), default=9) < 0.3):
            R.append(int(i))
    return R


def proverka_kadrov(video, dlina, rezy, kuda, n=4):
    for f in glob.glob(kuda + '/list_*.jpg'):
        os.remove(f)
    kusok = int(np.ceil(dlina / n))
    with cf.ThreadPoolExecutor(n) as e:
        K = np.concatenate(list(e.map(lambda i: kadry(video, i, kusok, kuda), range(n))))
    d1 = np.abs(np.diff(K, axis=0)).mean((1, 2))
    # вспышка — кадр не похож на соседей целиком; дрожь от удара сдвигает картинку на пиксели и на крупных клетках не видна
    B = K[:, : VY // 12 * 12].reshape(len(K), VY // 12, 12, SH // 12, 12).mean((2, 4))
    b1, b2 = np.abs(np.diff(B, axis=0)).mean((1, 2)), np.abs(B[2:] - B[:-2]).mean((1, 2))
    ris = (K < 244).mean((1, 2))
    sr = K.mean((1, 2))

    def podryad(m, k, chto, kuda):
        i = 0
        while i < len(m):
            if m[i]:
                j = i
                while j < len(m) and m[j]:
                    j += 1
                if j - i >= k:
                    kuda.append(f'{mmss(i / FPS)} {chto}: {(j - i) / FPS:.1f} с')
                i = j
            i += 1

    podryad((ris < 0.012)[: int((dlina - 1.2) * FPS)], 8, 'пустой кадр', err)
    podryad(sr < 10, 5, 'чёрный кадр', err)
    podryad((d1 < 0.02)[: int((dlina - 1.0) * FPS)], 18, 'картинка застыла', err)
    for i in vspyshki(b1, b2, ris, rezy):
        sila = min(b1[i], b1[i + 1])
        # слабое — экран телефона мигнул или свет дрогнул: смотреть глазами; сильное — кадр выпал или пустой
        (err if sila > 12 else vni).append(f'{mmss((i + 1) / FPS)} {"вспышка" if sila > 12 else "мигание"} в один кадр, сила {sila:.0f}')
    # картинка сменилась за один кадр там, где нет ни склейки, ни перехода: поза подменилась без прыжка
    S = [(b1[i], i) for i in range(1, len(b1) - 1) if b1[i] > 9 and max(b1[i - 1], b1[i + 1]) < 0.3 * b1[i]]
    for _, i in sorted(S, reverse=True)[:8]:
        if min(abs((i + 1) / FPS - r) for r in rezy) > 0.6:
            vni.append(f'{mmss((i + 1) / FPS)} картинка сменилась за один кадр внутри сцены')
    return len(K)


def zvuk(video):
    o = subprocess.run(
        ['ffmpeg', '-hide_banner', '-nostats', '-i', video, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
        capture_output=True,
        text=True,
    ).stderr
    o = o[o.rindex('Integrated') :]
    return float(re.search(r'I:\s+(-?[\d.]+)', o)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', o)[1])


def povtory(papka, NA):
    """Надписи, которые только повторяют голос: каждое слово звучит рядом, числа и имени нет (владелец 04.11: «редко и только по делу»)."""
    f = os.path.join(papka, 'slova.json')
    if not os.path.exists(f):
        return []
    W = [w for q in json.load(open(f, encoding='utf-8')) for w in q['w']]

    def osn(x):
        return re.sub('[^а-яa-z0-9]', '', x.lower().replace('ё', 'е'))[:5]

    R = []
    for t, im, x in NA:
        H = {osn(w['word']) for w in W if t - 1.4 < w['start'] < t + 1.8}
        if not re.search(r'\d', x) and not x[:1].isupper() and all(osn(q) in H for q in x.split() if osn(q)):
            R.append(f'{im} «{x}»')
    return R


def balans(YA, RU, PER, dlina, LI=(), POVT=()):
    """Слов на экране столько же, сколько в эталоне, и от руки их больше, чем жирных: 60 на 40 (владелец 04.11, в L05 — 64 на 36).
    В долю идут и слова на листах: их тоже пишет кот. В счёт «сколько в минуту» — нет."""
    ruk = len(RU) + len(LI)
    if YA and ruk < 0.6 * (len(YA) + ruk):
        dolya = ruk / (len(YA) + ruk)
        err.append(f'надписей от руки {dolya:.0%}, нужно от 60 %: крупной строкой оставить только главное, остальное — от руки у предмета')
    for (v, n), L in zip(ETALON.items(), (YA, RU, PER)):
        m = len(L) * 60 / dlina
        print(f'  {v} в минуту: {m:.1f}, в L05 — {n}')
        if m < n * 0.6:
            vni.append(f'{v} в минуту {m:.1f} — почти вдвое меньше, чем в L05 ({n}): картинка живая, а приёмы канала теряются')
        if L is RU and m > n * 1.5:
            vni.append(f'{v} в минуту {m:.1f}, в L05 — {n}: экран читают, а не смотрят. Оставить имя, число, подпись графика и вывод'
                       + (f'; повторяют голос: {", ".join(POVT)}' if POVT else ''))


def zapolneno(Z):
    """Рисунок занимает кадр, а не стоит посреди белого листа. 02.01: ролик, написанный за двадцать минут, вышел вдвое пустее эталона —
    кот мелкий, предмет влетает через секунду, — и ни одна проверка этого не сказала. Меряется доля кадра, где есть хоть какой-то цвет."""
    if not Z:
        return
    D, sr = collections.OrderedDict(), sum(q['v'] for q in Z) / len(Z)
    for q in Z:
        D.setdefault(q['im'], []).append(q['v'])
    print(f'  рисунком занято в среднем {sr:.0%} кадра, в L05 — {ZAPOLNEN[0]:.0%}')
    P = sorted((max(v), im) for im, v in D.items() if max(v) < ZAPOLNEN[1])
    if sr < ZAPOLNEN[0] * 0.75:
        vni.append(f'кадр пустой: рисунком занято {sr:.0%}, в L05 — {ZAPOLNEN[0]:.0%}. Кот 800–950 точек, главный предмет от 600, '
                   'каждая третья-четвёртая сцена — с комнатой, столом или картинкой')
    if P:
        vni.append('самые пустые сцены: ' + ', '.join(f'{im} {v:.0%}' for v, im in P[:12]) + (f' и ещё {len(P) - 12}' if P[12:] else ''))
    R = [im for im, v in D.items() if len(v) > 2 and v[0] < 0.14 and v[0] < 0.6 * max(v)]
    if R:
        vni.append('начинаются почти с пустого листа: ' + ', '.join(R[:14]) + '. Главный предмет — с первого кадра, на слове он меняется')


def sceny(papka, dlina, PL, PER):
    """Всё, что видно без видео: артефакты в сценах и старые приёмы на своих местах."""
    ITOG = osmotr(papka, dlina)
    PR = ITOG['priemy']
    ogonek_viden(ITOG['ogon'])
    chistoe_mesto(ITOG['efekty'])
    kot_v_kadre(ITOG['koty'])
    rovnye_srezy(ITOG['srezy'])
    D = proverka_nadpisey(ITOG['nadpisi'])
    chitaetsya(D, ITOG['vidno'])
    YA = [L[0]['t'] for L in D.values() if any(q.get('tes') is not None for q in L)]
    # слова на листе, карточке, в комментарии — часть рисунка: в счёт надписей не идут, иначе ролик со списками «перебирает» вчетверо
    R_ = [(L[0]['t'], L[0].get('li'), *k) for k, L in D.items() if any(q.get('kas') is not None for q in L)]
    RU, LI = [q[0] for q in R_ if not q[1]], [q[0] for q in R_ if q[1]]
    est = collections.OrderedDict({'слова-якоря (крупная строка)': sorted(YA), 'надписи от руки': sorted(RU)})
    est.update((v, [t for t, p in PR if S & set(p)]) for v, S in VIDY.items())
    print(f'Сцен {len(PL)}, в среднем {dlina / len(PL):.1f} с. Надписей {len(D) - len(LI)}, слов на листах и карточках {len(LI)}, '
          f'переходов {len(PER)} на {len(PL) - 1} стыков.')
    for v, T in est.items():
        kus = len(T) if v not in VIDY else 1 + sum(b - a > 1.1 for a, b in zip(T, T[1:])) if T else 0
        print(f'  {v}: {kus} раз' + (f', первый на {mmss(T[0])}, последний на {mmss(T[-1])}' if T else ''))
        if not T and dlina > 120 and '--gotovye' not in sys.argv:
            err.append(f'в ролике совсем нет: {v}. Старые приёмы и живые сцены должны быть вместе')
    A = sorted({a for _, p in PR for a in AKCENTY & set(p)})
    print(f'  акценты по смыслу: {", ".join(A) or "нет"}')
    if dlina <= 120 or '--gotovye' in sys.argv:
        return
    balans(YA, RU, PER, dlina, LI, povtory(papka, [(t, im, x) for t, li, im, x in R_ if not li]))
    zapolneno(ITOG['zap'])
    if len(PER) < 0.35 * (len(PL) - 1):
        err.append(f'переходов мало: {len(PER)} на {len(PL) - 1} стыков, нужно хотя бы треть')
    for m in range(int(dlina // 60)):
        k = {v if v in VIDY else 'надписи' for v, T in est.items() if any(m * 60 <= t < m * 60 + 60 for t in T)}
        if len(k) < 2:
            vni.append(f'минута {m}:00–{m + 1}:00 почти без старых приёмов: только {", ".join(k) or "ничего"}')
    V = est['кот говорит со зрителем']
    G = [a for a, b in zip(V, [-9] + V) if a - b > 5]
    if G and G[0] < 10:
        vni.append('кот выходит к зрителю раньше десятой секунды')
    for a, b in zip([0] + G, G + [dlina]):
        if b - a > 185:
            vni.append(f'с {mmss(a)} до {mmss(b)} кот не обращается к зрителю: {b - a:.0f} с (обычно 90–180)')


def gotovoe(video, dlina, PL, PER, kuda):
    """Готовый файл: кадры и звук."""
    n, nado = proverka_kadrov(video, dlina, [t for t, _ in PL] + [p[0] for p in PER], kuda), round(dlina * FPS)
    (print if abs(n - nado) <= 2 else err.append)(f'кадров {n} из {nado}')
    o = ['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', video]
    if subprocess.run(o, capture_output=True, text=True).stdout.strip():
        i, p = zvuk(video)
        print(f'громкость {i} LUFS, пик {p} дБ')
        if not (-15 <= i <= -13 and p <= -1):
            err.append(f'громкость {i} LUFS и пик {p} дБ: нужно около −14 и не выше −1')
    print(f'листы кадров для глаз: {kuda}/list_0…3.jpg')


def main():
    A = [a for a in sys.argv[1:] if not a.startswith('--')]
    papka = A[0].rstrip('/')
    if os.path.exists(papka + '/rolik.json'):
        CFG.update(json.load(open(papka + '/rolik.json', encoding='utf-8')))
    video = A[1] if len(A) > 1 else f'{papka}/{CFG.get("nazvanie", "rolik")}.mp4'
    PL = [(float(a), b) for a, b in (x.split(' ') for x in node(papka, 'list').strip().split('\n'))]
    PER = json.loads(node(papka, 'per'))
    dlina = CFG.get('dlina') or PL[-1][0] + 5
    if '--kadry' not in sys.argv:
        sceny(papka, dlina, PL, PER)
    if '--sceny' not in sys.argv:
        if os.path.exists(video):
            gotovoe(video, dlina, PL, PER, papka + '/kuski')
        elif '--kadry' in sys.argv:
            err.append('нет видео ' + video)
        else:
            print('видео ещё нет — проверены только сцены')
    for q in vni:
        print(' !', q)
    for q in err:
        print(' ✗', q)
    print('Ошибок нет.' if not err else f'Ошибок: {len(err)}.')
    return 1 if err else 0


if __name__ == '__main__':
    sys.exit(main())
