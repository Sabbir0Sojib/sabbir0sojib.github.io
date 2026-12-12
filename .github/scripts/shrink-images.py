"""Shrink images uploaded through Pages CMS so the website stays fast.

Usage: python shrink-images.py [image paths...]
JPG and PNG become WebP (the original is removed and every reference in
content/*.json and *.html is updated). Big WebP files are re-encoded in place.
Spaces in file names become hyphens ("My map.png" -> "My-map.webp"), so web addresses stay clean.
Images are fitted inside MAX x MAX pixels, which is still sharp for "View full size".
"""
import pathlib
import re
import sys
from urllib.parse import quote, unquote

from PIL import Image, ImageOps

MAX = 2400
QUALITY = 82
KEEP = {"assets/img/sabbir-portrait.jpg", "assets/img/share-card.jpg"}  # link preview images must stay JPG

def clean(stem):
    """File name without spaces: "My map" -> "My-map"."""
    return re.sub(r"\s+", "-", stem.strip())

renamed = {}
for arg in sys.argv[1:]:
    path = pathlib.Path(arg)
    rel = path.as_posix()
    ext = path.suffix.lower()
    if rel in KEEP or not path.is_file() or ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        continue
    before = path.stat().st_size
    stem = clean(path.stem)
    out = path.with_name(stem + ".webp")
    n = 1
    while out != path and out.exists():
        out = path.with_name(f"{stem}-{n}.webp")
        n += 1
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im)
        big = max(im.size) > MAX
        if ext == ".webp" and not big and before < 1_500_000:
            if out == path:
                continue
            im = None   # small WebP with spaces in its name: only rename it
        if im is not None:
            im.thumbnail((MAX, MAX), Image.LANCZOS)
            if im.mode not in ("RGB", "RGBA"):
                im = im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")
            im.save(out, "WEBP", quality=QUALITY, method=6)
    if im is None:
        path.rename(out)
    if out != path:
        if path.exists():
            path.unlink()
        renamed[rel] = out.as_posix()
    print(f"{rel}: {before // 1024} KB -> {out.as_posix()} {out.stat().st_size // 1024} KB")

# Point content and pages at the new file names. This also repairs entries saved
# later that still name the original upload (Pages CMS saves the image first and
# the entry afterwards), by switching any missing JPG/PNG to its WebP twin.
def newest_twin(p):
    """The WebP made from p most recently: name.webp, or name-1.webp, name-2.webp... when an older
    upload with the same name was converted first (the loop above takes the next free number).
    Spaces in the name are hyphens in the WebP."""
    for stem in dict.fromkeys([clean(p.stem), p.stem]):
        twin, n = None, 0
        cand = p.with_name(stem + ".webp")
        while cand.exists():
            twin = cand
            n += 1
            cand = p.with_name(f"{stem}-{n}.webp")
        if twin:
            return twin
    return None

files = list(pathlib.Path("content").glob("*.json")) + list(pathlib.Path(".").glob("*.html"))
ref = re.compile(r"assets/img/[^\"'\n<>]+?\.(?:jpe?g|png|webp)", re.IGNORECASE)   # names may hold spaces until renamed
for f in files:
    text = f.read_text(encoding="utf-8")
    new = text
    for old, rep in renamed.items():
        new = new.replace(old, rep).replace(quote(old), quote(rep))
    for m in set(ref.findall(new)):
        on_disk = pathlib.Path(unquote(m))   # a name with spaces may be written as "a b.png" or "a%20b.png"
        twin = newest_twin(on_disk)
        if twin and not on_disk.exists():
            new = new.replace(m, quote(twin.as_posix()) if "%20" in m else twin.as_posix())
    if new != text:
        f.write_text(new, encoding="utf-8")
        print(f"updated {f}")
