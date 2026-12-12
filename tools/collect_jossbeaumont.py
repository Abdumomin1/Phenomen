"""Collect decor photos from jossbeaumont.ru into photos/manifest.json, for the decors of the catalog.

    python tools/collect_jossbeaumont.py --catalog ../maff-dealer-promo/specs/catalog.xlsx

Joss Beaumont has no articles: a product is found by collection and decor name.
Every decor page shows a gallery: interior shots first, the close-up of the boards last
(checked by eye for all catalog decors on 12.12.2026). The script takes the last gallery image
and records it with the collection, through tools/add_photo.py, which repeats all checks.
"""
import argparse
import html as H
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import add_photo  # noqa: E402

FACTORY = "Бамонт"
BASE = "https://jossbeaumont.ru"
COLLS = ("gusto", "liberte", "opus", "veritas", "sophistica", "valeure", "vertu")
H1 = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S)
GALLERY = re.compile(r'<a href="(/upload/iblock/[^"]+)"')


def text(path):
    return add_photo.get(BASE + path).decode("utf-8", "replace")


def catalog_decors(xlsx):
    from openpyxl import load_workbook
    ws = load_workbook(xlsx, read_only=True, data_only=True)["Ламинат"]
    want = {}
    for r in ws.iter_rows(values_only=True):
        if r and r[0] == FACTORY and r[14]:
            want[(str(r[2]).upper(), str(r[14]).strip().upper())] = (str(r[2]), str(r[14]).strip())
    return want


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", required=True)
    a = ap.parse_args(argv)
    want = catalog_decors(a.catalog)
    found = set()
    for c in COLLS:
        try:
            lst = text(f"/catalog/kollektsiya_{c}/")
        except Exception as e:  # noqa: BLE001
            print("нет коллекции", c, e)
            continue
        for page in sorted(set(re.findall(rf'href="(/catalog/kollektsiya_{c}/[^"]+/)"', lst))):
            body = text(page)
            parts = [H.unescape(t).strip() for t in re.split(r"<br\s*/?>", H1.search(body).group(1))]
            coll = parts[0].replace("JOSS BEAUMONT", "").strip().upper()
            key = (coll, parts[1].upper())
            if key not in want:
                continue
            gallery = body[body.find("slider_detail_picture"):]
            imgs = GALLERY.findall(gallery[:gallery.find("</picture>")])
            if len(imgs) < 2:
                print("нет крупного плана:", page)
                continue
            cat_coll, decor = want[key]
            add_photo.add(FACTORY, "", decor, BASE + page, BASE + imgs[-1], coll=cat_coll)
            found.add(key)
            print("ok", cat_coll, decor)
            time.sleep(0.5)
    for k in sorted(set(want) - found):
        print("нет на сайте:", *want[k])


if __name__ == "__main__":
    main()
