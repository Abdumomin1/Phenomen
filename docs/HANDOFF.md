# Передача работы — генератор карточек (12.12.2026)

Ветка `claude/official-photos-and-specs`, в `main` **не влита**: GitHub Pages пока показывает старую версию.

## Сделано
- Правило: фото только с официального сайта завода. Реестр `photos/manifest.json`, запись — `tools/add_photo.py`.
  Генератор берёт только фото из реестра и ищет товар по заводу и артикулу из реестра.
- Логотипы — только официальные (`logoSource` в `brands.js`). Сейчас логотипов с источником нет, плашки нет.
- AC, замок, влагостойкость, страна — по коллекции из `data/collections.json` (выгрузка из maff-dealer-promo).
- В реестре 2 пробных фото: EPL265 (egger-russia.ru), Бисмарк (jossbeaumont.ru).
- Окружению открыты сайты: www.egger-russia.ru, jossbeaumont.ru, www.kronotex.ru, swisskrono.ru.

## Открыто
1. Влить ветку в `main` — по решению владельца.
2. Фото для 120 карточек промо-пакета (`maff-dealer-promo/exports/ready_2026-12-12` собран из фото с Диска,
   по новому правилу их надо заменить). Нужен доступ к сайтам AGT, Ultrafloor (ultradecor.com), Kronopol.
   У Kronospan нет официального сайта в `data/sites.json` — спросить у владельца.
3. Официальные логотипы заводов (с сайта или брендбука) — заполнить `logo` + `logoSource`.
4. Исправить в таблице «Каталог» (делает владелец): К476 у «Variostep C031 Дуб Атлас»; Свисс Кроно 3280
   (Джереми/Монталь), 50937 (Митфорд/Джакомо), 1803 (Аллама/Аламо).
5. Копия `card/cardgen.js` на shop.maff.uz осталась старой (значки на весь завод, AC из класса).
6. Значки без источника, скрыты до подтверждения: E1 Egger, O.R.C.A. Ultrablack, E0 и JCLICK Бамонт (старая партия).

## Ссылки владельца
- Google Диск, папка с материалами: https://drive.google.com/drive/u/0/folders/1rsAAa7mngASsJ-kDwgLT69rKPP-wMGyO
- Teletype: https://teletype.in/@phenomenn2
- Google Таблица (лист gid=644338504): https://docs.google.com/spreadsheets/d/1JSCgXBTlrYnvWLD-bHXfp9DCtXOKgFXZEh1zn2bBoe4/edit?gid=644338504#gid=644338504

## Логотипы (к пункту 3) — сделано для ЭГГЕР и СВИСС КРОНО
Владелец прислал три логотипа 12.12.2026 (исходники — `docs/logo-candidates/`). Каждый сверен со снимком шапки
официального сайта: совпадают. Фон у исходников уже прозрачный, файлы для карточки только обрезаны по краю.
- ЭГГЕР → `card/logo-egger-official.png`, `logoSource: https://www.egger-russia.ru/`. Старый `logo-egger.png` удалён.
- СВИСС КРОНО → `card/logo-swisskrono.png`, `logoSource: https://swisskrono.ru/`.
- PORTIKA → `card/logo-portika.png`, но в `brands.js` **не подключён**: portika.ru — фабрика дверей, в «Каталоге»
  её нет. Спросить владельца, будет ли генератор делать карточки дверей.
- Остальным заводам (Ultrafloor, AGT, Кронотекс, Кронопол, Kronospan, Joss Beaumont и др.) логотипы ещё нужны.
- Карточку с новой плашкой глазами не проверяли: открыть генератор и посмотреть ЭГГЕР и СВИСС КРОНО.
