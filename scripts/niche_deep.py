#!/usr/bin/env python3
"""Глубже по нескольким роликам ниши: полное описание (главы с таймкодами), длительность и топ-комментарии.

Владелец 03.12 («подсмотреть у лучших залётных видео в этой нише их хуки и сценарии»): к срезу niche_scan берём 6–8
роликов и смотрим их структуру по главам описания и что зрители цитируют в комментариях. YouTube Data API v3, ключ —
`.env` (YOUTUBE_API_KEY, в вывод не попадает). Квота: videos.list — 1 единица на всех, commentThreads — 1 на ролик
(maxResults 100, order=relevance). quotaExceeded — останавливается и пишет, что успело.

    python scripts/niche_deep.py OUT.json [--comments 100] -- ID [ID ...]   (id может начинаться с «-»)
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import niche_scan  # noqa: E402  (key(), minutes())

API = "https://www.googleapis.com/youtube/v3/"


def call(method, **p):
    p["key"] = KEY
    with urllib.request.urlopen(API + method + "?" + urllib.parse.urlencode(p), timeout=60) as r:
        return json.load(r)


def reason(e):
    try:
        return json.load(e)["error"]["errors"][0]["reason"]
    except Exception:
        return str(e.code)


def main():
    global KEY
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--comments", type=int, default=100)
    a = ap.parse_args()
    KEY = niche_scan.key()
    out = {"videos": {}, "errors": []}
    try:
        r = call("videos", part="snippet,contentDetails,statistics", id=",".join(a.ids), maxResults=50)
    except urllib.error.HTTPError as e:
        sys.exit(f"videos.list: {reason(e)}")
    for it in r.get("items", []):
        s, st = it["snippet"], it.get("statistics", {})
        out["videos"][it["id"]] = {
            "title": s["title"], "channel": s["channelTitle"], "published": s["publishedAt"],
            "minutes": round(niche_scan.minutes(it["contentDetails"]["duration"]), 1),
            "views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)),
            "comment_count": int(st.get("commentCount", 0)), "description": s.get("description", ""),
            "tags": s.get("tags", []), "comments": [],
        }
    for vid in a.ids:
        if vid not in out["videos"]:
            out["errors"].append(f"{vid}: нет в ответе videos.list")
            continue
        try:
            c = call("commentThreads", part="snippet", videoId=vid, order="relevance",
                     maxResults=min(100, a.comments), textFormat="plainText")
        except urllib.error.HTTPError as e:
            why = reason(e)
            out["errors"].append(f"{vid}: commentThreads {why}")
            if why == "quotaExceeded":
                break
            continue
        for t in c.get("items", []):
            top = t["snippet"]["topLevelComment"]["snippet"]
            out["videos"][vid]["comments"].append({"text": top["textDisplay"], "likes": top.get("likeCount", 0),
                                                   "replies": t["snippet"].get("totalReplyCount", 0)})
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"роликов {len(out['videos'])}, комментариев {sum(len(v['comments']) for v in out['videos'].values())}, "
          f"ошибок {len(out['errors'])}: {out['errors']}")


if __name__ == "__main__":
    main()
