/**
 * Оформление карточки по заводам: логотип, название на плашке, шаблон заголовка, подписи фаски,
 * 4-й значок.
 *
 * Характеристик здесь НЕТ. Толщина, класс и фаска берутся из таблицы «Каталог» по каждому товару.
 * AC, замок, влагостойкость и «Сделано в России» берутся из data/collections.json по коллекции,
 * с сайта завода, и там же записан источник. Раньше замок и влагостойкость стояли здесь на весь завод.
 * Это было неверно: у Эггера «Влагостойкий» попадал и на Classic, и на Home 8/32, где завод
 * влагостойкость не заявляет.
 *
 * 4-й значок (extraValue) рисуется, только если заполнен extraSource: ссылка на сайт завода или паспорт.
 * Логотип рисуется, только если заполнен logoSource: откуда взят официальный логотип завода.
 * Без него плашки с логотипом на карточке нет (и текста вместо логотипа тоже нет). Решение владельца 12.12.2026:
 * только официальные логотипы.
 *
 * title: шаблон заголовка. {art} — артикул, {decor} — декор, {th} — толщина, {coll} — коллекция.
 */
window.BRANDS = {
  'Эггер Гагарин': {
    // Файл прислал владелец 12.12.2026, совпадает с логотипом в шапке egger-russia.ru (сверено по снимку сайта).
    logo: 'logo-egger-official.png', logoSource: 'https://www.egger-russia.ru/', name: 'ЭГГЕР', title: '{art} {decor}',
    // E1 был взят с готовых карточек, не с сайта завода. Вернуть, когда будет источник.
    extraTop: 'Класс Эко', extraBottom: 'Безопасности', extraValue: 'E1', extraGreen: true, extraSource: '',
    bevelYes: 'С фаской', bevelNo: 'Без Фаски',
  },
  'Ultrablack': {
    logo: '', name: 'ULTRABLACK', title: 'Ultrablack {th}мм {decor}',
    // O.R.C.A. был взят с готовых карточек, не с сайта завода.
    extraTop: 'Технология', extraBottom: 'O.R.C.A.', extraValue: 'O.R. C.A.', extraGreen: false, extraSource: '',
    bevelYes: 'Фаска V4|с 4-х сторон', bevelNo: 'Без Фаски',
  },
  // Логотип card/logo-ultrafloor.png не подключён: на ultradecor.com (сайт бренда) его нет, источник не найден.
  // Kronospan и Ultrafloor — одно (владелец, 12.12.2026): когда будет источник, подключить и для двух «Кроношпан».
  'Ultrafloor': { name: 'ULTRAFLOOR', title: '{art} {decor}' },
  'Свисс Кроно': {
    // Файл прислал владелец 12.12.2026, совпадает с логотипом в шапке swisskrono.ru (сверено по снимку сайта).
    logo: 'logo-swisskrono.png', logoSource: 'https://swisskrono.ru/',
    name: 'SWISS KRONO', title: '{art} {decor}', bevelYes: 'Фаска V4|с 4-х сторон',
  },
  'Кроношпан Егорьевск': { name: 'KRONOSPAN', title: '{art} {decor}' },
  'Кроношпан Сморгонь': { name: 'KRONOSPAN', title: '{art} {decor}' },
  'AGT': {
    // Файл прислал владелец 12.12.2026, совпадает с логотипом в шапке agt.com.tr (сверено по снимку сайта).
    logo: 'logo-agt.png', logoSource: 'https://www.agt.com.tr/', name: 'AGT', title: '{art} {decor}',
  },
  'Кронотекс': {
    // Файл прислал владелец 12.12.2026, совпадает с логотипом в шапке kronotex.ru (сверено по снимку сайта).
    logo: 'logo-kronotex.png', logoSource: 'https://www.kronotex.ru/', name: 'KRONOTEX', title: '{art} {decor}',
  },
  'Кронопол': {
    // Файл прислал владелец 12.12.2026. На swisskrono.com/pl-en/products/flooring/ есть KronoPol_Logo_RGB,
    // но сайт не отдал картинку для сверки; файл сделан по тому же образцу, что сверенный KRONOTEX.
    // Подключён по решению владельца 12.12.2026.
    logo: 'logo-kronopol.png', logoSource: 'https://www.swisskrono.com/pl-en/products/flooring/ (решение владельца)',
    name: 'KRONOPOL', title: '{art} {decor}',
  },
  'Бамонт': {
    // Только надпись JOSS BEAUMONT из логотипа завода (решение владельца 12.12.2026): без «est 2016» и подписи.
    // Надпись совпадает с шапкой jossbeaumont.ru. Исходник — docs/logo-candidates/joss-beaumont.png.
    logo: 'logo-joss-beaumont.png', logoSource: 'https://jossbeaumont.ru/',
    name: 'JOSS BEAUMONT', title: '{coll} {decor}',
    // E0 есть на jossbeaumont.ru, но сайт описывает новую партию (34 класс). Партии Maff старше (33 класс),
    // поэтому E0 для них не подтверждён. Решение владельца 12.12.2026.
    extraTop: 'Класс Эко', extraBottom: 'Безопасности', extraValue: 'E0', extraGreen: true, extraSource: '',
    bevelYes: 'Фаска 4V|с 4-х сторон',
  },
  'Melodia': {
    // Собственная торговая марка Maff: логотип принадлежит Maff, файл дал владелец 12.12.2026.
    logo: 'logo-melodia.png', logoSource: 'СТМ Maff — файл владельца марки (12.12.2026)', name: 'MELODIA', title: '{art} {decor}',
  },
  'Caravan': { name: 'CARAVAN', title: '{art} {decor}' },
};
