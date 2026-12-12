"""Download a decor photo from the factory's official site and record it in photos/manifest.json.

The card generator only accepts photos from this registry. Each record keeps the factory,
the article and the decor as the factory's page shows them, the page and image URLs, the date
and a SHA-256 fingerprint of the saved file. If a wrong photo ever goes out, the record shows
which factory page it came from.

    python tools/add_photo.py --factory "Эггер Гагарин" --art EPL265 --decor "Дуб Уэно Айвори" \
        --page https://www.egger-russia.ru/products/flooring/pro-2026/2026-epl265-ivory%C2%A0-ueno-oak/ \
        --image https://www.egger-russia.ru/upload/iblock/53c/9u7c2vu19456un895dvz45wy7v13w4bg.jpg

Checks, any failure = nothing is saved:
  1. page and image are on the factory's official site (data/sites.json);
  2. the page names this article (or --expect text, for factories whose pages have no article);
  3. the image is on that page (its file name appears in the page's HTML).
Needs Pillow (pip install pillow): the photo is saved as JPEG, longest side 1600 px.
"""
import argparse
import datetime
import hashlib
import io
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITES = ROOT / "data" / "sites.json"
MANIFEST = ROOT / "photos" / "manifest.json"
MAX_SIDE = 1600
LOOK = str.maketrans("АВСЕНКМОРТХУ", "ABCEHKMOPTXY")   # Cyrillic look-alikes in articles: «К405» = «K405»
UA = {"User-Agent": "Mozilla/5.0 (photo registry)"}


class Refused(Exception):
    pass


def norm(text):
    text = urllib.parse.unquote(unicodedata.normalize("NFKC", text)).upper().translate(LOOK)
    return re.sub(r"[^0-9A-ZА-ЯЁ]+", "", text)


def get(url, tries=3):
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError:
            raise                      # the site answered (404 etc.): retrying will not help
        except OSError:
            if n == tries - 1:
                raise
            time.sleep(3 * (n + 1))    # dropped connection: wait and retry


def check_hosts(factory, page, image, sites):
    hosts = sites.get(factory)
    if not hosts:
        raise Refused(f"для завода «{factory}» нет официального сайта в data/sites.json")
    for what, url in (("страница", page), ("фото", image)):
        host = urllib.parse.urlparse(url).hostname or ""
        if host not in hosts:
            raise Refused(f"{what} на {host}, а официальный сайт «{factory}»: {', '.join(hosts)}")


def check_page(image, expect, html):
    if norm(expect) not in norm(html):
        raise Refused(f"на странице завода нет «{expect}» — это страница другого декора?")
    name = urllib.parse.unquote(Path(urllib.parse.urlparse(image).path).name)
    if not name or name not in urllib.parse.unquote(html):
        raise Refused(f"фото {name} не найдено на этой странице завода")


def slug(text):
    return re.sub(r"[\\/:*?\"<>|]+", " ", text).strip()


def add(factory, art, decor, page, image, expect=None, fetch=get, today=None, coll=""):
    sites = json.loads(SITES.read_text(encoding="utf-8"))["sites"]
    check_hosts(factory, page, image, sites)          # before any request: never download from elsewhere
    try:
        html = fetch(page).decode("utf-8", "replace")
    except OSError as err:
        raise Refused(f"страница завода не открылась: {err}")
    check_page(image, expect or art or decor, html)

    from PIL import Image
    try:
        raw = fetch(image)
    except OSError as err:
        raise Refused(f"фото не скачалось: {err}")
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90, optimize=True)
    data = buf.getvalue()

    rel = Path("photos") / slug(factory) / (" ".join(x for x in (slug(art), slug(decor), slug(coll)) if x) + ".jpg")
    (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / rel).write_bytes(data)
    entry = {
        "file": rel.as_posix(), "sha256": hashlib.sha256(data).hexdigest(),
        "factory": factory, "art": art, "decor": decor, "page": page, "image": image,
        "downloaded": (today or datetime.date.today()).strftime("%d.%m.%Y"),
    }
    if coll:   # photo from one collection's page: the generator gives it only to that collection
        entry["coll"] = coll
    reg = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {"photos": []}
    reg["photos"] = [e for e in reg["photos"] if e["file"] != entry["file"]] + [entry]
    reg["photos"].sort(key=lambda e: (e["factory"], e["art"]))
    MANIFEST.write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return entry


def main(argv=None):
    ap = argparse.ArgumentParser(description="Фото декора с официального сайта завода → реестр")
    ap.add_argument("--factory", required=True, help="завод как в таблице «Каталог»")
    ap.add_argument("--art", default="", help="артикул как на сайте завода (у Joss Beaumont артикулов нет)")
    ap.add_argument("--decor", required=True, help="название декора как на сайте завода")
    ap.add_argument("--page", required=True, help="страница декора на сайте завода")
    ap.add_argument("--image", required=True, help="адрес фото с этой страницы")
    ap.add_argument("--coll", default="", help="коллекция, если фото подходит только ей (как в «Каталоге»)")
    ap.add_argument("--expect", help="текст, который должен быть на странице (по умолчанию — артикул, без него — декор)")
    a = ap.parse_args(argv)
    try:
        e = add(a.factory, a.art, a.decor, a.page, a.image, a.expect, coll=a.coll)
    except Refused as err:
        print(f"Не записано: {err}", file=sys.stderr)
        return 1
    print(f"Записано: {e['file']} ({e['sha256'][:12]}…)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
