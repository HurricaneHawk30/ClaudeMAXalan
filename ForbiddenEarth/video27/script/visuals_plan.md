# video27 — 10 Places Where the Ground Swallowed Everything: план кадров

Текст диктора — `script_original.txt` (12 разделов, ~1560 слов, ≈11 мин). Выход — суббота, 26 декабря.

**Главный приём — «масштаб провала».** В каждом разделе на словах о размере поверх кадра провала появляется простой силуэт для сравнения (рисует Claude Code, белая линия): Эйфелева башня (Сяочжай, две друг на друге), футбольное поле (Сакатепек), дом (Уинтер-Парк), 30-этажный дом (Гватемала), сбоку — шкала глубины с отметкой (`662 M`, `314 M`, `~100 M`). Для озера Пенье — анимация «до/после»: синее озеро на карте сжимается в воронку за 3 секунды, плашка `3 HOURS`.

Правила — как обычно: без портретов и крупных лиц, без водяных знаков. **Мэй Роуз Оуэнс** — без портрета, только дом/провал на фото USGS (PD). **Семья в Сакатепеке и собаки** — только общие планы провала и дома издали, без лиц. **Гватемала** — без людей у края крупно. Без кадров из фильмов.

| Раздел | Папка | Что показать по тексту | Плашка |
| --- | --- | --- | --- |
| 00_hook | все | Быстрая смена: Батагайка сверху → горящий кратер Дарваза ночью → провал в Березниках → озеро Пенье (старый снимок/карта); в конце FORBIDDEN EARTH | — |
| 01_xiaozhai | `xiaozhai` | Сяочжай-Тянькэн сверху и с края, лес на дне, лестница по стене, водопад в сезон дождей | DEEPEST ON EARTH |
| 02_sima_humboldt | `sima_humboldt` | Тепуи Сарисариньяма с воздуха, два круглых провала в лесу, лес на дне | A FOREST INSIDE A HOLE |
| 03_winter_park | `winter_park` | Серия фото USGS 1981 (PD): дом в провале, машины, бассейн; озеро Роуз сегодня | IT ATE A HOUSE |
| 04_guatemala | `guatemala` | Круглый провал 2010 года на перекрёстке (Commons), провал 2007 года, город на вулканической равнине | 30 STORIES DEEP |
| 05_zacatepec | `zacatepec` | Провал с водой посреди полей сверху, дом на краю издали, оцепление | BIGGER THAN A FOOTBALL FIELD |
| 06_bayou_corne | `bayou_corne` | Провал в болоте сверху (Louisiana DNR / Sandia, если PD), пустые дома, затопленный лес, схема соляного купола и каверны | THE SWAMP OPENED |
| 07_berezniki | `berezniki` | Город Березники, огромные провалы рядом с домами и заводами, железная дорога, схема шахт под городом | A CITY OVER EMPTY MINES |
| 08_batagaika | `batagaika` | Батагайка сверху (NASA Earth Observatory / Copernicus Sentinel, PD/CC), стены из льда и грунта, тайга вокруг | GATEWAY TO THE UNDERWORLD |
| 09_darvaza | `darvaza` | Горящий кратер ночью и днём, пустыня Каракумы, люди у края издали (силуэты) | BURNING SINCE 1971? |
| 10_peigneur | `peigneur` | Озеро Пенье и остров Джефферсон сегодня, Rip Van Winkle Gardens, старые фото/схема 1980 (если под свободной лицензией), канал Делькамбр, анимация «озеро → воронка» | GONE IN 3 HOURS |
| 11_outro | — | Спокойный фон — Сяочжай сверху или озеро Роуз; логотип и Subscribe слева, центр и правая половина свободны | — |

**Обложка** (Claude Code, `tools/thumbnail/make_thumbnail.js`):
- кадр: круглый провал на перекрёстке Гватемалы (2010) или горящий кратер Дарваза ночью; запасной — Сяочжай сверху;
- большой текст: `SWALLOWED`;
- янтарная строка: `10 HOLES THAT ATE THE GROUND`.

Название на YouTube (ставит Claude при настройке): `10 Places Where the Ground Swallowed Everything (One Lake Vanished in 3 Hours)`.

Карты: глобус → страна → точка для каждого места.

Произношение: Xiaozhai Tiankeng — shyow-JY tyen-KUNG · Chongqing — chong-CHING · Sima Humboldt — SEE-mah HUM-bolt · Sarisariñama — sah-ree-sah-ree-NYAH-mah · tepui — teh-PWEE · Mae Rose Owens — as written · Agatha — as written · Zacatepec — sah-kah-teh-PEK · Puebla — PWEB-lah · Sánchez Xalamihua — SAHN-chez hah-lah-MEE-wah · Bayou Corne — BY-oo KORN · Berezniki — beh-REZ-nee-kee · Batagaika — bah-tah-GAI-kah · Darvaza — dar-VAH-zah · Karakum — kah-rah-KOOM · Turkmenistan — turk-MEN-ih-stan · Peigneur — pen-YUR.

Источники фактов: Wikipedia, Showcaves, Discover Wildlife (Сяочжай: 662 м, 626×537 м, 1994, 1285 видов растений, ~2800 ступеней); Wikipedia (Сима Гумбольдт: 314 м, 352 м, 1961 пилот, кварцит, разрешение); USGS, The History Center, ClickOrlando (Уинтер-Парк: 8–9 мая 1981, дом, Porsche, бассейн, озеро Роуз); Wikipedia, National Geographic, AP (Гватемала: 30 мая 2010, ~20 м, ~30 этажей, 2007 — ~100 м); Mexico News Daily, NPR, TV Azteca (Сакатепек: конец мая 2021, ~126 м, дом, две собаки); Wikipedia, 64 Parishes, Places Journal (Байю-Корн: 3 авг 2012, ~350 жителей, 37 акров к 2024); Wikipedia, Mining.com, Moscow Times (Березники: 2006, «Дедушка», вагон на вокзале 2010); NASA Earth Observatory, ESA, Live Science (Батагайка: ~1 км, ~100 м, ~1 млн м³/год); Live Science, Wikipedia, Discover Wildlife (Дарваза: ~70×30 м, версия 1971 года спорна, 2022 указ президента, 2025 — огонь слабеет); Wikipedia, 64 Parishes, Atlas Obscura, Gizmodo (Пенье: 20 ноября 1980, бур ~1230 футов, ~3 часа, 11 барж, водопад 50 м, 9 барж всплыли, никто из шахтёров не погиб).

Деликатное: Гватемала и Березники — без подсчётов жертв; Дарваза — версия 1971 подана как «самая распространённая история»; Байю-Корн — без обвинений компаний в кадре.
