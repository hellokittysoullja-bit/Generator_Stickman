"""Цвет и фактура бумаги сборки длинного ролика. По умолчанию — кремовая, как была. Поле ролика edit.json
"look": {"paper": "cream" | "old" | "white"}:
  cream  тёплая кремовая с лёгкой фактурой старого листа — выбор владельца 26.12 («2», между прежней и старой книгой);
  old    лист старой книги (владелец 26.12: «более кремовую, будто листы какой-то старой книги»): тёплый жёлтый тон,
         пятна пожелтения, волокна, края чуть темнее; "paper_age" — своя сила фактуры;
  white  чисто белая (опыт на потом, владелец 26.12: «потом, может быть, сделаем эксперимент с белой»).

Модули берут цвет при импорте (canvas, long_fx, long_motion, long_transitions), поэтому сборщик зовёт from_video() до
их импорта, а дочерние процессы получают его переменной окружения. Фактура кладётся последним слоем кадра (age)."""
import functools
import json
import os

ENV, ENV_AGE = "LONG_PAPER", "LONG_PAPER_AGE"
COLORS = {"": (250, 247, 240), "white": (254, 254, 254), "cream": (247, 239, 220), "old": (243, 230, 201)}
AGE = {"cream": 0.6, "old": 1.0}      # сила фактуры; у остальных её нет


def from_video(video_dir):
    try:
        with open(os.path.join(video_dir, "edit.json"), encoding="utf-8") as f:
            look = json.load(f).get("look") or {}
    except (OSError, ValueError):
        look = {}
    kind = look.get("paper") or ""
    if kind not in COLORS:
        raise ValueError(f"look.paper «{kind}» — одно из: cream, old, white (без поля — кремовая)")
    os.environ[ENV] = kind
    os.environ[ENV_AGE] = str(float(look.get("paper_age", AGE.get(kind, 0.0))))


def color():
    return COLORS[os.environ.get(ENV, "")]


@functools.lru_cache(maxsize=2)
def _texture(h, w, k):
    """Множитель кадра: крупные пятна пожелтения (синий уходит сильнее), редкие волокна, тёплые неровные края."""
    import cv2
    import numpy as np
    r = np.random.default_rng(4)

    def spots(s):
        g = cv2.GaussianBlur(r.normal(0, 1, (h//4 + 1, w//4 + 1)).astype(np.float32), (0, 0), s*h/1080)
        g = cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        return g/g.std()

    m = spots(38)*0.55 + spots(12)*0.3
    fib = [cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sx, sigmaY=sy) for sx, sy in ((6, .7), (.8, 5))]
    fib = sum(f/f.std() for f in fib)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))/h + spots(30)*0.018
    e = np.clip(1 - d/0.16, 0, 1)**2
    out = np.stack([1 - k*(0.016*m*a + 0.004*fib + 0.10*e*a) for a in (0.35, 0.65, 1.25)], axis=-1)
    return np.clip(out, 0, 1.02).astype(np.float32)


def age(f):
    """Фактура старой бумаги поверх готового кадра; без поля "cream" или "old" кадр возвращается тем же объектом."""
    if os.environ.get(ENV) not in AGE:
        return f
    import numpy as np
    f = np.asarray(f, np.float32)
    return np.clip(f*_texture(f.shape[0], f.shape[1], float(os.environ.get(ENV_AGE) or AGE[os.environ[ENV]])), 0, 255)
