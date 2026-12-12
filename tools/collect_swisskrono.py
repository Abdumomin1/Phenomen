"""Collect decor photos from swisskrono.ru into photos/manifest.json, for the articles of the catalog.

    python tools/collect_swisskrono.py --catalog ../maff-dealer-promo/specs/catalog.xlsx

The factory site has one page per collection (grotesk.html, mediator.html, ...). Each decor there
is «D50767 Дуб Лембрук» with several unlabelled pictures: a 500 px square, «board» (one plank),
«assembly» (several planks, close-up), «persp» (floor in perspective) and sometimes «interior».
The close-up of the decor is «assembly»; without it the 500 px square. Interiors are never taken.

One decor number is sold in several collections («1815 EC», «1815 MD»), with other planks and bevels.
So every photo is recorded with its collection (--coll) and the generator gives it only to products
of that collection, as the catalog names it. A collection the site does not show gets no photo.
"""
import argparse
import re
import sys
import time
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import add_photo  # noqa: E402

FACTORY = "Свисс Кроно"
BASE = "https://swisskrono.ru/"
DECOR = re.compile(r"<span>D(\d{4,5})[A-Z]?</span></div>\s*<strong>\s*([^<]+)")
TITLE = re.compile(r"<title>\s*(.*?)\s*</title>", re.S)


def html(path):
    return add_photo.get(BASE + path).decode("utf-8", "replace")


def key(text):
    return re.sub(r"[^0-9a-zа-я]+", " ", str(text).lower().replace("ё", "е")).strip()


def collection_pages():
    return sorted(set(re.findall(r'href="\./([a-z0-9-]+)\.html"', html("napolnye.html"))) - {"napolnye"})


def catalog(path):
    """{(article, collection key): collection as the catalog writes it}"""
    import openpyxl
    ws = openpyxl.load_workbook(path, read_only=True)["Ламинат"]
    rows = list(ws.iter_rows(values_only=True))
    h = rows[0]
    art, coll = h.index("Артикул"), h.index("Коллекция")
    return {(str(r[art]).split()[0], key(r[coll])): r[coll] for r in rows[1:] if r[0] == FACTORY and r[art]}


def picture(page, slug, num):
    names = re.findall(r'\./%s_files/([^"]*\.jpg)' % re.escape(slug), page)
    for want in (f"{num}_assembly", f"500_{num}_"):
        hit = sorted(n for n in set(names) if n.startswith(want))
        if hit:
            return f"{BASE}{slug}_files/{urllib.parse.quote(hit[0])}"
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--catalog", required=True, help="specs/catalog.xlsx (снимок таблицы «Каталог»)")
    a = ap.parse_args(argv)
    want = catalog(a.catalog)
    done, skipped, pages = set(), [], []
    for slug in collection_pages():
        page = html(f"{slug}.html")
        title = TITLE.search(page).group(1) if TITLE.search(page) else slug
        pages.append(title)
        for num, name in DECOR.findall(page):
            coll = want.get((num, key(title)))
            if not coll:
                continue                     # this decor of this collection is not in the catalog
            img = picture(page, slug, num)
            if not img:
                skipped.append(f"{num} {title}: нет фото декора крупным планом")
                continue
            try:
                e = add_photo.add(FACTORY, num, re.sub(r"\s+", " ", name).strip(), BASE + slug + ".html",
                                  img, coll=coll)
                done.add((num, key(title)))
                print("Записано:", e["file"])
            except add_photo.Refused as err:
                skipped.append(f"{num} {title}: {err}")
            time.sleep(0.4)
        time.sleep(0.4)
    print(f"\nЗаписано {len(done)}, пропущено {len(skipped)}.")
    for why in skipped:
        print(" -", why)
    print("Коллекции на сайте завода:", ", ".join(pages))
    rest = sorted(f"{art} {coll}" for (art, ck), coll in want.items() if (art, ck) not in done)
    print(f"Без фото: {len(rest)} строк каталога (коллекции нет на сайте или декора нет на её странице).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
