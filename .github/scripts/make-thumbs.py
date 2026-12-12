"""Make smaller copies of every large image, so phones and small cards do not download the full file.

Usage: python make-thumbs.py
For each image in assets/img/work, assets/img/photos and assets/img/research:
  wider than 960 px  -> name.w640.webp (640 px wide, for small cards on computers)
  wider than 1400 px -> name.w1080.webp (1080 px wide, for phones, whose screens have 2 to 3 pixels per point)
and removes copies whose original is gone or has become too small to need them.
assets/js/site.js and the page generator offer the copies through srcset; the photo viewer
and "Open the full image" always use the original.
"""
import pathlib
import re
import subprocess

from PIL import Image, ImageOps

COPIES = [(640, 960), (1080, 1400)]   # (copy width, only for originals wider than this); keep in step with site.js and build-pages.py
QUALITY = 80
FOLDERS = ["assets/img/work", "assets/img/photos", "assets/img/research"]
COPY = re.compile(r"\.w\d+\.webp$")


def committed(path):
    """When git last saved this file (seconds), or None if it is new or changed since. File times are no
    help on GitHub's servers, where every file is checked out at the same moment."""
    if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", str(path)], capture_output=True).returncode != 0:
        return None
    out = subprocess.run(["git", "log", "-1", "--format=%ct", "--", str(path)], capture_output=True, text=True).stdout.strip()
    return int(out) if out else None


def stale(src, thumb):
    """A small copy needs (re)making when it is missing, or when the original was replaced after it."""
    if not thumb.exists():
        return True
    s, t = committed(src), committed(thumb)
    if s is None:                      # original uploaded or converted in this run
        return t is not None or thumb.stat().st_mtime < src.stat().st_mtime
    return t is not None and s > t

made = removed = 0
for folder in FOLDERS:
    root = pathlib.Path(folder)
    if not root.is_dir():
        continue
    for thumb in root.rglob("*.w*.webp"):
        if not COPY.search(thumb.name):
            continue
        stem = COPY.sub("", thumb.name)
        if not any(thumb.with_name(stem + ext).exists() for ext in (".webp", ".jpg", ".jpeg", ".png")):
            thumb.unlink()
            removed += 1
    for src in sorted(root.rglob("*")):
        if not src.is_file() or COPY.search(src.name) or src.suffix.lower() not in {".webp", ".jpg", ".jpeg", ".png"}:
            continue
        for width, min_source in COPIES:
            thumb = src.with_name(f"{src.stem}.w{width}.webp")
            if not stale(src, thumb):
                continue
            with Image.open(src) as im:
                if im.width <= min_source:
                    if thumb.exists():
                        thumb.unlink()
                        removed += 1
                    continue
                im = ImageOps.exif_transpose(im)
                if im.mode not in ("RGB", "RGBA"):
                    im = im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")
                im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
                im.save(thumb, "WEBP", quality=QUALITY, method=6)
                made += 1
print(f"smaller copies: {made} made, {removed} removed")
