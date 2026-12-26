"""Цвет бумаги сборки: по умолчанию кремовый, чисто белый — полем ролика (владелец 26.12)."""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = ("import sys; sys.path.insert(0, 'scripts'); import paper; paper.from_video(sys.argv[1]);"
        "import canvas, long_fx, long_motion, long_transitions as t;"
        "print({tuple(int(x) for x in c) for c in (canvas.CREAM, long_fx.PAPER, long_motion.PAPER, t.PAPER)})")


def _color(d):
    return subprocess.run([sys.executable, "-c", CODE, str(d)], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def test_paper_is_cream_by_default_and_white_by_field(tmp_path):
    assert _color(tmp_path) == "{(250, 247, 240)}"
    (tmp_path / "edit.json").write_text(json.dumps({"look": {"paper": "white"}}), encoding="utf-8")
    assert _color(tmp_path) == "{(254, 254, 254)}"
    (tmp_path / "edit.json").write_text(json.dumps({"look": {"paper": "old"}}), encoding="utf-8")
    assert _color(tmp_path) == "{(243, 230, 201)}"
    (tmp_path / "edit.json").write_text(json.dumps({"look": {"paper": "cream"}}), encoding="utf-8")
    assert _color(tmp_path) == "{(247, 239, 220)}"    # выбор владельца 26.12


def test_old_paper_texture_only_with_field(monkeypatch):
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import numpy as np
    import paper
    f = np.full((108, 192, 3), 240, np.float32)
    monkeypatch.setenv(paper.ENV, "")
    assert paper.age(f) is f                       # прежние ролики не меняются
    monkeypatch.setenv(paper.ENV, "old")
    g = paper.age(f)
    assert g[50:58, 90:100].mean() > g[:4].mean()  # края темнее середины
    assert (g[:4, :, 0] - g[:4, :, 2]).mean() > 3  # и теплее
