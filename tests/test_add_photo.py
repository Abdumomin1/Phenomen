# python -m pytest tests/
import io
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import add_photo  # noqa: E402

PAGE = "https://www.egger-russia.ru/products/flooring/pro-2026/2026-epl265/"
IMAGE = "https://www.egger-russia.ru/upload/iblock/6ff/berq.jpg"
HTML = b"<title>EPL265 \xd0\x94\xd1\x83\xd0\xb1</title><a href='/upload/iblock/6ff/berq.jpg'>"


def jpeg():
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (3000, 2000), "tan").save(buf, "JPEG")
    return buf.getvalue()


@pytest.fixture
def repo(tmp_path, monkeypatch):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "sites.json").write_text(json.dumps({"sites": {"Эггер Гагарин": ["www.egger-russia.ru"]}}))
    monkeypatch.setattr(add_photo, "ROOT", tmp_path)
    monkeypatch.setattr(add_photo, "SITES", tmp_path / "data" / "sites.json")
    monkeypatch.setattr(add_photo, "MANIFEST", tmp_path / "photos" / "manifest.json")
    return tmp_path


def fake(url):
    return HTML if url == PAGE else jpeg()


def test_official_photo_is_saved_with_its_source(repo):
    e = add_photo.add("Эггер Гагарин", "EPL265", "Дуб Уэно Айвори", PAGE, IMAGE, fetch=fake)
    reg = json.loads((repo / "photos" / "manifest.json").read_text())
    assert reg["photos"] == [e] and e["page"] == PAGE and len(e["sha256"]) == 64
    from PIL import Image
    assert max(Image.open(repo / e["file"]).size) == 1600


@pytest.mark.parametrize("page,image,art,why", [
    ("https://drive.google.com/x", IMAGE, "EPL265", "официальный сайт"),        # not the factory site
    (PAGE, "https://dealer.ru/upload/berq.jpg", "EPL265", "официальный сайт"),  # image from a dealer
    (PAGE, IMAGE, "EPL264", "нет «EPL264»"),                                     # page of another decor
    (PAGE, "https://www.egger-russia.ru/upload/other.jpg", "EPL265", "не найдено"),  # image not on the page
])
def test_refused(repo, page, image, art, why):
    calls = []
    with pytest.raises(add_photo.Refused, match=why):
        add_photo.add("Эггер Гагарин", art, "x", page, image, fetch=lambda u: calls.append(u) or fake(u))
    assert not (repo / "photos" / "manifest.json").exists()
    if why == "официальный сайт":
        assert calls == []          # nothing is downloaded from a non-official host


def test_collection_is_recorded_when_photo_fits_one_collection(repo):
    e = add_photo.add("Эггер Гагарин", "EPL265", "Дуб Уэно Айвори", PAGE, IMAGE, fetch=fake, coll="Large")
    assert e["coll"] == "Large" and e["file"].endswith("Large.jpg")
    e2 = add_photo.add("Эггер Гагарин", "EPL265", "Дуб Уэно Айвори", PAGE, IMAGE, fetch=fake)
    assert "coll" not in e2
