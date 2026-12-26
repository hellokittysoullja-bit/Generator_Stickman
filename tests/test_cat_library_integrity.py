"""Библиотека оригиналов не теряет записи (26.12: найдено 42 файла без записи в каталоге — гонка параллельной генерации
и сохранение устаревшего списка). Каталог всегда равен папке originals/, снятое владельцем не возвращается."""
import hashlib
import json
import multiprocessing
import os
import sys
import threading

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import cat_library as cl  # noqa: E402


def _png(k):
    from PIL import Image
    import io
    b = io.BytesIO()
    Image.new("RGB", (8, 8), (k % 256, (k * 7) % 256, (k * 13) % 256)).save(b, "PNG")
    return b.getvalue()


@pytest.fixture
def lib(tmp_path, monkeypatch):
    monkeypatch.setattr(cl, "LIB", str(tmp_path / "lib"))
    monkeypatch.setattr(cl, "ROOT", str(tmp_path))
    return tmp_path


def test_parallel_threads_lose_no_entries(lib):
    ts = [threading.Thread(target=cl.add, args=(_png(k), f"gen_{k}", "генерация")) for k in range(24)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert len(cl._read()) == 24 and cl.check() == []


def _proc_add(lib_dir, k):
    cl.LIB = lib_dir
    for j in range(4):
        cl.add(_png(k * 10 + j), f"p{k}_{j}", "генерация")


def test_parallel_processes_lose_no_entries(lib):
    ctx = multiprocessing.get_context("fork")
    ps = [ctx.Process(target=_proc_add, args=(cl.LIB, k)) for k in range(6)]
    [p.start() for p in ps]
    [p.join() for p in ps]
    assert len(cl._read()) == 24 and cl.check() == []


def test_stale_list_save_keeps_others_entries(lib):
    cl.add(_png(1), "a", "генерация")
    stale = cl.load()                                  # прочитан до чужого add
    cl.add(_png(2), "b", "исправлена владельцем")
    stale[0]["note"] = "x"
    cl.save(stale)
    files = {r["file"] for r in cl._read()}
    assert len(files) == 2 and any("_b_" in f for f in files)


def test_file_without_entry_is_healed_and_entry_without_file_is_kept_and_reported(lib):
    r = cl.add(_png(1), "a", "генерация")
    o, _, c = cl._paths()
    open(os.path.join(o, "2026-12-26_owner_lost_deadbeef.png"), "wb").write(_png(2))
    json.dump(cl._read() + [dict(file="ghost.png", sha256="0" * 64, bytes=1, kind="генерация", used_in=[])],
              open(c, "w", encoding="utf8"))
    names = {x["file"] for x in cl.load()}
    assert names == {r["file"], "2026-12-26_owner_lost_deadbeef.png", "ghost.png"}
    assert cl.repair() == ["запись без файла: ghost.png"] and len(cl._read()) == 3


def test_remove_is_permanent_and_cleans_frame_caches(lib):
    data = _png(5)
    r = cl.add(data, "old", "генерация")
    cache = lib / "videos" / "L99" / "media_plan" / "image_cache"
    cache.mkdir(parents=True)
    (cache / "abc.png").write_bytes(data)
    (cache / "other.png").write_bytes(_png(6))
    sha = cl.remove(r["file"], "заменён")
    assert sha == hashlib.sha256(data).hexdigest() and sha in cl.removed()
    assert not (cache / "abc.png").exists() and (cache / "other.png").exists()
    assert cl.add(data, "old", "генерация") is None and cl._read() == [] and cl.check() == []


def test_replace_swaps_old_for_owner_version(lib):
    old = cl.add(_png(1), "gen", "генерация", used_in="videos/L99 (фраза 3)")
    new = cl.replace(old["file"], _png(2), "owner_fix", used_in="videos/L99 (фраза 3)")
    assert [x["file"] for x in cl._read()] == [new["file"]]
    assert old["sha256"] in cl.removed() and cl.check() == []


def test_repair_deletes_resurrected_removed_file_and_makes_thumbs(lib):
    data = _png(3)
    r = cl.add(data, "x", "генерация")
    cl.remove(r["file"], "снят")
    o, t, _ = cl._paths()
    open(os.path.join(o, r["file"]), "wb").write(data)      # вернулся из истории git / слияния
    cl.add(_png(4), "y", "генерация")
    for f in os.listdir(t):
        os.remove(os.path.join(t, f))
    assert any("вернулась" in b for b in cl.check()) and any("превью" in b for b in cl.check())
    assert cl.repair() == [] and len(os.listdir(o)) == 1


def test_duplicate_file_of_same_picture_is_reported_and_repaired(lib):
    r = cl.add(_png(7), "a", "генерация")
    o, _, _ = cl._paths()
    open(os.path.join(o, "2027-01-01_copy_aaaa.png"), "wb").write(_png(7))
    assert any("двумя файлами" in b for b in cl.check())
    assert cl.repair() == [] and os.listdir(o) == [r["file"]]


def test_real_library_catalog_matches_files():
    assert cl.check() == []


def test_replace_repoints_storyboards_and_broken_link_is_reported(lib):
    old = cl.add(_png(1), "gen", "генерация")
    sb = lib / "videos" / "L99" / "storyboard.json"
    sb.parent.mkdir(parents=True)
    sb.write_text(json.dumps({"frames": {"3": {"lib": old["file"]}}}), encoding="utf8")
    new = cl.replace(old["file"], _png(2), "owner_fix")
    assert json.loads(sb.read_text(encoding="utf8"))["frames"]["3"]["lib"] == new["file"] and cl.check() == []
    cl.remove(new["file"], "снят")
    assert any("битая ссылка" in b for b in cl.check())
