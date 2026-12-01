"""Збирає дані кланів OUN через офіційне API Supercell і пише stats.json."""
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone

CLANS = ["#2LQ0J8PYQ", "#2QYPGQ8VU", "#2YJ09URLC", "#2CPQ8CYV2"]
# Проксі RoyaleAPI дозволяє використовувати ключ з IP 45.79.218.79
BASE = "https://cocproxy.royaleapi.dev/v1/clans/"
token = os.environ.get("COC_API_TOKEN", "").strip()
if not token:
    sys.exit("Немає COC_API_TOKEN")

clans = {}
for tag in CLANS:
    req = urllib.request.Request(
        BASE + urllib.parse.quote(tag, safe=""),
        headers={"Authorization": "Bearer " + token, "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        d = json.load(resp)
    badges = d.get("badgeUrls") or {}
    clans[tag] = {
        "name": d.get("name", tag),
        "description": d.get("description", ""),
        "members": int(d.get("members", 0)),
        "level": d.get("clanLevel"),
        "points": d.get("clanPoints"),
        "warWins": d.get("warWins"),
        "warLeague": (d.get("warLeague") or {}).get("name"),
        "badge": badges.get("large") or badges.get("medium") or badges.get("small"),
    }

out = {
    "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "total": sum(c["members"] for c in clans.values()),
    "clans": clans,
}
with open("stats.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("Готово:", out["total"], "гравців")
