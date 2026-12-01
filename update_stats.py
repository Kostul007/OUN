"""Збирає кількість гравців у кланах OUN через API Supercell і пише stats.json."""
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
        data = json.load(resp)
    clans[tag] = {"name": data["name"], "members": int(data["members"])}

out = {
    "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "total": sum(c["members"] for c in clans.values()),
    "clans": clans,
}
with open("stats.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(out)
