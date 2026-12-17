"""Builds the Parish Life site.

Each week lives in its own folder:  weeks/YYYY-MM-DD/<event-folder>/
Each event folder holds photos (caption.txt is optional: without it, the folder name becomes the title).
An event only appears once it has at least one photo.
The newest week becomes the main slideshow; older weeks show under "Past weeks".
(The original events/ folder + week.txt is kept as the week of 2026-12-07.)
"""
import json, os, shutil, datetime
from PIL import Image, ImageOps
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except Exception:
    pass

OUT = "_site"
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
MAX_SIDE = 1600
LEGACY_DATE = "2026-12-07"

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
for page in ("index.html", "archive.html"):
    if os.path.exists(page):
        shutil.copy(page, OUT)
open(os.path.join(OUT, ".nojekyll"), "w").close()


def read_caption(folder):
    info = {"title": "", "text": "", "es": ""}
    path = os.path.join(folder, "caption.txt")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8-sig"):
            if ":" not in line:
                continue
            key, val = line.split(":", 1)
            key, val = key.strip().lower(), val.strip()
            if key in ("title", "título", "titulo"):
                info["title"] = val
            elif key in ("text", "texto"):
                info["text"] = val
            elif key in ("español", "espanol", "spanish"):
                info["es"] = val
    return info


def nice_title(date_str):
    try:
        d = datetime.date.fromisoformat(date_str)
        return f"Week of {d.strftime('%B')} {d.day}"
    except ValueError:
        return date_str


def build_week(src, date_str, title_file):
    events = []
    for name in sorted(os.listdir(src)):
        folder = os.path.join(src, name)
        if not os.path.isdir(folder) or name.startswith((".", "_")):
            continue
        info = read_caption(folder)
        if not info["title"]:
            parts = name.split("-", 1)
            base = parts[1] if len(parts) == 2 and parts[0].isdigit() else name
            info["title"] = base.replace("-", " ").replace("_", " ").title()
        photos = []
        out_dir = os.path.join(OUT, "photos", date_str, name)
        for fname in sorted(os.listdir(folder)):
            stem, ext = os.path.splitext(fname)
            if ext.lower() not in IMG_EXT:
                continue
            try:
                im = Image.open(os.path.join(folder, fname))
                im = ImageOps.exif_transpose(im).convert("RGB")
                im.thumbnail((MAX_SIDE, MAX_SIDE))
                os.makedirs(out_dir, exist_ok=True)
                im.save(os.path.join(out_dir, stem + ".jpg"), "JPEG", quality=82, optimize=True, progressive=True)
                photos.append(f"photos/{date_str}/{name}/{stem}.jpg")
            except Exception as e:
                print(f"Skipped {fname}: {e}")
        info["photos"] = photos
        if photos:  # an event shows up only once it has photos
            events.append(info)
    title = ""
    if title_file and os.path.exists(title_file):
        title = open(title_file, encoding="utf-8").read().strip()
    return {"date": date_str, "title": title or nice_title(date_str), "events": events}


weeks = []
if os.path.isdir("events"):
    weeks.append(build_week("events", LEGACY_DATE, "week.txt"))
if os.path.isdir("weeks"):
    for d in sorted(os.listdir("weeks")):
        path = os.path.join("weeks", d)
        if os.path.isdir(path) and not d.startswith((".", "_")):
            weeks.append(build_week(path, d, os.path.join(path, "week.txt")))

weeks = [w for w in weeks if w["events"]]
weeks.sort(key=lambda w: w["date"], reverse=True)
for w in weeks:
    print(w["date"], w["title"], sum(len(e["photos"]) for e in w["events"]), "photo(s)")

with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump({"weeks": weeks}, f, ensure_ascii=False, indent=1)
print("Done.")
