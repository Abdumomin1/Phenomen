"""Collect decor photos from egger-russia.ru into photos/manifest.json, for the articles of the catalog.

    python tools/collect_egger.py --catalog ../maff-dealer-promo/specs/catalog.xlsx

Walks the flooring catalog of the official site (both 2026 collections), opens every decor page,
takes the image the factory labels «Декор» (close-up, not «Интерьер») and records it through
tools/add_photo.py, which repeats all checks: official host, article on the page, image on the page.
Article and decor name are taken from the page heading, as the factory writes them.
Pages without a «Декор» image are reported and skipped. Nothing is guessed.
"""
import argparse
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import add_photo  # noqa: E402

FACTORY = "Эггер Гагарин"
BASE = "https://www.egger-russia.ru"
LISTS = [f"/products/flooring/decors/filter/collection-is-{c}/apply/" for c in ("home-2026", "pro-2026")]
LINK = re.compile(r'href="(/products/flooring/[a-z0-9-]+-2026/[^"/]+/)"')
DECOR_IMG = re.compile(r'<a href="(/upload/[^"]+)"[^>]*data-caption="Декор"')
H1 = re.compile(r"<h1[^>]*>\s*([A-Z]+\d+)\s+(.*?)\s*</h1>", re.S)


def html(path):
    return add_photo.get(BASE + path).decode("utf-8", "replace")


def decor_pages():
    seen = []
    for lst in LISTS:
        for n in range(1, 15):
            found = [p for p in LINK.findall(html(f"{lst}?PAGEN_1={n}")) if p not in seen]
            if not found:          # past the last page the site repeats the first one
                break
            seen += found
            time.sleep(0.5)
    return seen


def catalog_arts(path):
    import openpyxl
    ws = openpyxl.load_workbook(path, read_only=True)["Ламинат"]
    rows = list(ws.iter_rows(values_only=True))
    col = rows[0].index("Артикул")
    return {re.match(r"[A-Z]+\d+", str(r[col]).upper()).group()
            for r in rows[1:] if r[0] == FACTORY and re.match(r"[A-Z]+\d+", str(r[col]).upper())}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--catalog", required=True, help="specs/catalog.xlsx (снимок таблицы «Каталог»)")
    a = ap.parse_args(argv)
    want = catalog_arts(a.catalog)
    done, skipped = [], []
    for path in decor_pages():
        page = html(path)
        h = H1.search(page)
        img = DECOR_IMG.search(page)
        if not h:
            skipped.append((path, "нет заголовка с артикулом"))
            continue
        art, decor = h.group(1), re.sub(r"\s+", " ", h.group(2)).strip()
        if art not in want:
            continue
        if not img:
            skipped.append((path, f"{art}: нет фото с подписью «Декор»"))
            continue
        try:
            e = add_photo.add(FACTORY, art, decor, BASE + path, BASE + img.group(1))
            done.append(e["file"])
            print("Записано:", e["file"])
        except add_photo.Refused as err:
            skipped.append((path, f"{art}: {err}"))
        time.sleep(0.5)
    print(f"\nЗаписано {len(done)}, пропущено {len(skipped)}.")
    for p, why in skipped:
        print(" -", why, BASE + p)
    found = {re.match(r"photos/[^/]+/([A-Z]+\d+)", f).group(1) for f in done}
    print(f"Нет на сайте завода: {len(want - found)} артикулов каталога:", " ".join(sorted(want - found)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
