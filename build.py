"""Builds the Parish Life site: resizes photos and writes manifest.json into _site/."""
import json, os, shutil
from PIL import Image, ImageOps
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except Exception:
    pass

SRC, OUT = "events", "_site"
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
MAX_SIDE = 1600

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
shutil.copy("index.html", OUT)
open(os.path.join(OUT, ".nojekyll"), "w").close()

week = open("week.txt", encoding="utf-8").read().strip() if os.path.exists("week.txt") else ""

def read_caption(folder):
    info = {"title": "", "text": "", "es": ""}
    path = os.path.join(folder, "caption.txt")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8-sig"):
            if ":" not in line:
                continue
            key, val = line.split(":", 1)
            key = key.strip().lower()
            val = val.strip()
            if key in ("title", "título", "titulo"):
                info["title"] = val
            elif key in ("text", "texto"):
                info["text"] = val
            elif key in ("español", "espanol", "spanish"):
                info["es"] = val
    return info

events = []
if os.path.isdir(SRC):
    for name in sorted(os.listdir(SRC)):
        folder = os.path.join(SRC, name)
        if not os.path.isdir(folder) or name.startswith((".", "_")):
            continue
        info = read_caption(folder)
        if not info["title"]:
            parts = name.split("-", 1)
            base = parts[1] if len(parts) == 2 and parts[0].isdigit() else name
            info["title"] = base.replace("-", " ").replace("_", " ").title()
        photos = []
        out_dir = os.path.join(OUT, "photos", name)
        for fname in sorted(os.listdir(folder)):
            stem, ext = os.path.splitext(fname)
            if ext.lower() not in IMG_EXT:
                continue
            try:
                im = Image.open(os.path.join(folder, fname))
                im = ImageOps.exif_transpose(im).convert("RGB")
                im.thumbnail((MAX_SIDE, MAX_SIDE))
                os.makedirs(out_dir, exist_ok=True)
                dest = os.path.join(out_dir, stem + ".jpg")
                im.save(dest, "JPEG", quality=82, optimize=True, progressive=True)
                photos.append(f"photos/{name}/{stem}.jpg")
            except Exception as e:
                print(f"Skipped {fname}: {e}")
        info["photos"] = photos
        events.append(info)
        print(f"{name}: {len(photos)} photo(s)")

with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump({"week": week, "events": events}, f, ensure_ascii=False, indent=1)
print("Done.")
