"""Récupère les derniers reels de @agencememento (API officielle Instagram)
et prépare _site/reels/ + _site/reels.json pour la page."""
import json, os, subprocess, sys, urllib.parse, urllib.request

OUT = "_site"
MAX = 10
token = os.environ.get("IG_TOKEN_CURRENT", "").strip()

def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)

def write(items):
    with open(os.path.join(OUT, "reels.json"), "w") as f:
        json.dump({"items": items}, f)

if not token:
    print("Pas de clé Instagram : on garde les vidéos fixes.")
    write([]); sys.exit(0)

try:
    q = urllib.parse.urlencode({"fields": "id,media_type,media_url,thumbnail_url,permalink,timestamp",
                                "limit": 30, "access_token": token})
    data = get("https://graph.instagram.com/me/media?" + q).get("data", [])
except Exception as e:
    print("Instagram ne répond pas :", type(e).__name__); write([]); sys.exit(0)

os.makedirs(os.path.join(OUT, "reels"), exist_ok=True)
items = []
for m in data:
    if m.get("media_type") != "VIDEO" or len(items) >= MAX:
        continue
    mid, link = m["id"], m.get("permalink", "https://www.instagram.com/agencememento/")
    item = {"link": link}
    try:
        if m.get("thumbnail_url"):
            urllib.request.urlretrieve(m["thumbnail_url"], f"{OUT}/reels/{mid}.jpg")
            item["image"] = f"reels/{mid}.jpg"
        if m.get("media_url"):
            raw = f"/tmp/{mid}.mp4"
            urllib.request.urlretrieve(m["media_url"], raw)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-t", "15", "-an",
                            "-vf", "scale=540:-2", "-c:v", "libx264", "-crf", "24", "-preset", "veryfast",
                            "-movflags", "+faststart", f"{OUT}/reels/{mid}.mp4"], check=True)
            item["video"] = f"reels/{mid}.mp4"
    except Exception as e:
        print("Reel ignoré", mid, type(e).__name__)
    if item.get("video") or item.get("image"):
        items.append(item)

print(len(items), "reels prêts")
write(items)
