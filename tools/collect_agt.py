"""Collect decor photos from agt.com.tr into photos/manifest.json, for the articles of the catalog.

    python tools/collect_agt.py --catalog ../maff-dealer-promo/specs/catalog.xlsx

Every laminate decor of AGT has its own page under /urunler/agt-parke/koleksiyonlar/<collection>/<decor>,
headed «MOOD XLarge / Marine / PRK1001». The sitemap misses some decors, so the decor pages are also
collected from the links on every collection page. The close-up of the decor is the page's
og:image (a square swatch, 682 px); the slider images are interiors and are never taken.
One PRK article is often shown in several collections (Effect, Effect Premium, ...). The swatch shows
the print only, no planks or bevels, so if every collection page has the very same swatch file
(same SHA-256), the photo fits them all and is recorded once. If the swatches differ, the article is
taken from the page of the collection the catalog names (exact name, case aside) and recorded with
that collection, so the generator gives it only to that collection. Otherwise it is skipped and
reported: which one fits must be decided by a person.
"""
import argparse
import hashlib
import html as html_lib
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import add_photo  # noqa: E402

FACTORY = "AGT"
BASE = "https://www.agt.com.tr"
COLL = re.compile(r"<loc>https://www\.agt\.com\.tr(/urunler/agt-parke/koleksiyonlar/[^/<]+)(?:/[^/<]+)?</loc>")
DECOR_LINK = re.compile(r"href=(/urunler/agt-parke/koleksiyonlar/[a-z0-9-]+/[a-z0-9-]+)[ >]")
H1 = re.compile(r'<h1[^>]*>\s*<span[^>]*>(.*?)</span>\s*(.*?)\s*<span[^>]*>\s*(PRK\s?\d{3,4})\s*</span>', re.S)
OG = re.compile(r"<meta property=og:image content=(https://www\.agt\.com\.tr/medium/Product/Image/[0-9a-f-]{36})>")


def key(text):
    return re.sub(r"[^0-9a-z]+", " ", html_lib.unescape(str(text)).lower()).strip()


def catalog_arts(path):
    """{PRK: {collection key: collection as the catalog writes it}}"""
    import openpyxl
    ws = openpyxl.load_workbook(path, read_only=True)["Ламинат"]
    rows = list(ws.iter_rows(values_only=True))
    art, coll = rows[0].index("Артикул"), rows[0].index("Коллекция")
    out = defaultdict(dict)
    for r in rows[1:]:
        if r[0] == FACTORY and r[art]:
            out[re.sub(r"\s", "", str(r[art]).upper())][key(r[coll])] = r[coll]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--catalog", required=True, help="specs/catalog.xlsx (снимок таблицы «Каталог»)")
    a = ap.parse_args(argv)
    want = catalog_arts(a.catalog)
    sitemap = add_photo.get(BASE + "/tr/sitemap.xml").decode("utf-8", "replace")
    urls = set()
    for coll in sorted(set(COLL.findall(sitemap))):
        urls.add(BASE + coll)
        urls |= {BASE + u for u in DECOR_LINK.findall(add_photo.get(BASE + coll).decode("utf-8", "replace"))}
        time.sleep(0.3)
    pages = defaultdict(list)            # PRK -> [(page, decor, collection, image)]
    for url in sorted(urls):
        html = add_photo.get(url).decode("utf-8", "replace")
        t, og = H1.search(html), OG.search(html)
        time.sleep(0.3)
        if not t:
            continue                     # a collection page, not a decor
        art = re.sub(r"\s", "", t.group(3))
        if art in want:
            pages[art].append((url, re.sub(r"\s+", " ", t.group(2)).strip(), t.group(1).strip(),
                               og.group(1) if og else None))
    done, skipped = 0, []
    for art, found in sorted(pages.items()):
        if len({c for _, _, c, _ in found}) > 1:
            shas = {hashlib.sha256(add_photo.get(img)).hexdigest() if img else None for _, _, _, img in found}
            if len(shas) > 1 or None in shas:
                ours = [(f, want[art][key(f[2])]) for f in found if key(f[2]) in want[art] and f[3]]
                if not ours:
                    colls = ", ".join(sorted({html_lib.unescape(c) for _, _, c, _ in found}))
                    skipped.append(f"{art}: в коллекциях {colls} у декора разные фото, а коллекции каталога "
                                   f"({', '.join(want[art].values())}) среди них нет — решает человек")
                    continue
                for (url, decor, _, img), coll in ours:
                    try:
                        e = add_photo.add(FACTORY, art, decor, url, img, coll=coll)
                        done += 1
                        print("Записано:", e["file"])
                    except add_photo.Refused as err:
                        skipped.append(f"{art} {coll}: {err}")
                continue
        url, decor, coll, img = found[0]
        if not img:
            skipped.append(f"{art}: нет фото декора на странице {url}")
            continue
        try:
            e = add_photo.add(FACTORY, art, decor, url, img)
            done += 1
            print("Записано:", e["file"], "—", coll)
        except add_photo.Refused as err:
            skipped.append(f"{art}: {err}")
    print(f"\nЗаписано {done}, пропущено {len(skipped)}.")
    for why in skipped:
        print(" -", why)
    print(f"Нет на сайте завода: {len(set(want) - set(pages))} артикулов каталога:", " ".join(sorted(set(want) - set(pages))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
