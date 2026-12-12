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
- AGT → `card/logo-agt.png`, `logoSource: https://www.agt.com.tr/` (второй пакет логотипов, тоже 12.12.2026).
  Белый фон исходника убран, внутренний квадрат и просветы в буквах теперь прозрачные.
- ZADOOR → `card/logo-zadoor.png`, совпадает с za-door.ru. Тоже двери, как PORTIKA: в `brands.js` не подключён.
- JOSS BEAUMONT → `card/logo-joss-beaumont.png`, подключён. По решению владельца только надпись JOSS BEAUMONT,
  без «est 2016», подписи про завод и черты. Надпись совпадает с jossbeaumont.ru.
- KRONOTEX → `card/logo-kronotex.png`, `logoSource: https://www.kronotex.ru/` (третий пакет, 12.12.2026).
- ULTRAFLOOR → `card/logo-ultrafloor.png`, **не подключён**. Стиль тот же, что у логотипа ultradecor
  (сайт бренда, раздел ULTRAFLOOR), но самого логотипа «ultrafloor» на ultradecor.com нет: источник не найден.
  Спросить владельца, откуда файл (брендбук, письмо завода).
- KRONOPOL → `card/logo-kronopol.png`, **не подключён**. На swisskrono.com/pl-en/products/flooring/ есть файл
  `KronoPol_Logo_RGB`, но сайт не отдаёт картинку и на снимке её нет — сверить не удалось.
- Kronospan = Ultrafloor (слова владельца 12.12.2026; дилеры пишут так же: «Ultrafloor — новое имя Kronospan»).
  В `data/sites.json` «Кроношпан Егорьевск» и «Кроношпан Сморгонь» получили сайт ultradecor.com — там раздел
  ULTRAFLOOR с декорами K476, K478 и т. д. Логотип Ultrafloor для них подключить вместе с самим Ultrafloor.
- MELODIA → `card/logo-melodia.png`, подключён. Это СТМ Maff: источник — сам владелец, сайт не ищем.
  Исходник маленький (498×153), для плашки хватает. Для печати крупно понадобится файл побольше.
- **Проблема в `data/sites.json`:** «Кронопол» → kronopol-russia.ru. Это не сайт завода: в заголовке
  «Официальный магазин в Москве», адрес ТК в Реутове, корзина. По правилу фото с него брать нельзя.
  Решение за владельцем: убрать его и брать Кронопол только с swisskrono.com.
- Карточку с новой плашкой глазами не проверяли: открыть генератор и посмотреть ЭГГЕР и СВИСС КРОНО.
