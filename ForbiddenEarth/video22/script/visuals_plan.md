# video22 — 10 Places Where People Vanished Without a Trace: план кадров

Текст диктора — `script_original.txt` (12 разделов, ~1500 слов, ≈11 мин).

**Главный приём — «последнее известное место».** Каждый раздел заканчивается одним и тем же визуальным ходом: медленный наезд на место, где человека (или людей) видели в последний раз, и тонкая янтарная метка-крестик с подписью `LAST SEEN` + дата (рисует Claude Code). Начало раздела — пейзаж места «как сейчас», середина — архивные кадры эпохи (PD), конец — метка. Цвет чуть холоднее обычного, туман/сумерки там, где они есть в кадрах.

**Правила по людям.** **Без портретов пропавших** (Пола Уэлден, Джим Томпсон, Валентич, Фосетт, Эрхарт и др.) — даже если фото в общественном достоянии: история про места, а не лица. Вместо них — их вещи и транспорт (самолёт Lockheed Electra на общих планах PD, Cessna того же типа, шхуна Carroll A. Deering — PD-фото Береговой охраны, TBM Avenger — PD ВМС США), дома, маяки, карты маршрутов. Без кадров из фильмов и сериалов, без «реконструкций» с актёрами, без НЛО-картинок.

| Раздел | Папка | Что показать по тексту | Плашка |
| --- | --- | --- | --- |
| 00_hook | все | Быстрая смена: туман над лесом Гластенбери → маяк Эйлен-Мор с моря → руины церкви Хвалси → столб/реконструкция надписи CROATOAN (музей / NPS); в конце FORBIDDEN EARTH | — |
| 01_bennington | `bennington` | Гора Гластенбери, лес и тропа Long Trail, Беннингтон сверху, старые лесовозные дороги, осенний туман | 1945–1950 |
| 02_cameron_highlands | `cameron_highlands` | Чайные плантации, джунгли на холмах, коттедж «Moonlight» снаружи (если есть под CC), тропы, туман | WENT FOR A WALK |
| 03_bass_strait | `bass_strait` | Бассов пролив с воздуха, маяк мыса Отуэй (последняя связь), Cessna 182 общим планом, остров Кинг, ночное море | "NOT AN AIRCRAFT" |
| 04_diamond_shoals | `diamond_shoals` | Мыс Хаттерас, маяк Хаттерас, мели сверху, фото шхуны Deering на мели 1921 (PD, USCG) | NO ONE ON BOARD |
| 05_bermuda_triangle | `bermuda_triangle` | Атлантика у Флориды, TBM Avenger в строю (PD ВМС США), PBM Mariner (PD), карта маршрута Flight 19 с меткой | 27 MEN, 6 PLANES |
| 06_mato_grosso | `mato_grosso` | Джунгли и реки Мату-Гросу сверху, река Шингу, карта маршрута 1925 года, экспедиционное снаряжение тех лет (музейное, общий план) | LOST CITY OF Z |
| 07_howland | `howland` | Остров Хауленд сверху (NOAA / USFWS, PD), Lockheed Electra 10E (PD, общий план), риф Никумароро со спутника, карта маршрута через Тихий океан | NEVER FOUND |
| 08_flannan | `flannan` | Острова Фланнан с моря, маяк на Эйлен-Мор, лестница от причала, ворота и дверь маяка, шторм на Атлантике | THE LIGHT WENT DARK |
| 09_greenland | `greenland` | Руины церкви Хвалси (UNESCO, Kujataa), фьорды юга Гренландии, руины ферм, лёд и айсберги | LAST RECORD: 1408 |
| 10_roanoke | `roanoke` | Остров Роанок, Fort Raleigh NHS (NPS, PD), рисунки Джона Уайта (PD, без портретов крупно — индейские деревни и карта), надпись CROATOAN (музейная реконструкция / иллюстрация PD), Внешние отмели | CROATOAN |
| 11_outro | — | Спокойный фон — туман над морем у острова Роанок или маяк Фланнан на закате; логотип и Subscribe слева, центр и правая половина свободны | — |

**Обложка** (Claude Code, `tools/thumbnail/make_thumbnail.js`):
- кадр: маяк на Эйлен-Мор (Фланнан) на скале в сумерках или тумане; запасной — руины церкви Хвалси на фоне фьорда;
- большой текст: `GONE`;
- янтарная строка: `NO TRACE WAS EVER FOUND`.

Название на YouTube (ставит Claude при настройке): `10 Places Where People Vanished Without a Trace (One Was an Entire Colony)` (проверим по vidIQ).

Карты: глобус → страна → точка; маршруты для Валентича, Flight 19, Фосетта, Эрхарт — тонкая линия, обрывающаяся меткой `LAST SEEN`.

Произношение: Bennington — BEN-ing-tun · Glastenbury — GLAS-ten-ber-ee · Middie Rivers — MID-ee RIV-erz · Paula Welden — PAW-luh WEL-den · Tetford — TET-ferd · Cameron Highlands — as written · Frederick Valentich — VAL-en-tich · Cessna — SES-nuh · Bass Strait — BASS · Tasmania — taz-MAY-nee-uh · Carroll A. Deering — KAIR-ul A DEER-ing · Hatteras — HAT-er-us · Fort Lauderdale — LAW-der-dale · Percy Fawcett — PER-see FAW-set · Raleigh Rimell — RAW-lee rih-MEL · Mato Grosso — MAH-toh GROH-soh · Amelia Earhart — uh-MEEL-yuh AIR-hart · Fred Noonan — NOO-nun · Howland — HOW-lund · Nikumaroro — nee-koo-mah-ROH-roh · Flannan — FLAN-un · Eilean Mòr — EH-lan MOR · Ducat — DUK-ut · Erik the Red — as written · Hvalsey — KVAL-see · Norse — NORS · Roanoke — ROH-uh-nohk · Virginia Dare — as written · Croatoan — kroh-uh-TOH-un.

Источники фактов: Wikipedia, Mental Floss, Explorersweb, Seven Days VT (Беннингтон: 1945–1950, Риверс, Уэлден 1946, термин Дж. Ситро), Bangkok Post, TIME 1967, Wikipedia (Томпсон: 26 марта 1967, Пасха, поиски), Wikipedia, Flight Safety Australia, Snopes (Валентич: 21.10.1978, «not an aircraft», 17 секунд шума, поиски до 25 октября), NPS Cape Hatteras, NC DNCR, USCG (Carroll A. Deering: 31.01.1921, расследование ФБР), US Navy / NHHC (Flight 19: 5.12.1945, 14 + 13 человек), Wikipedia, National Geographic (Фосетт, 1925, Dead Horse Camp), Wikipedia, TIGHAR, NOAA (Эрхарт, 2.07.1937, Хауленд, версия Никумароро), National Records of Scotland, Northern Lighthouse Board, History Hit, Discovery (Фланнан, 15–26.12.1900), UNESCO Kujataa, Britannica (Гренландия: ~985, свадьба в Хвалси 1408), NPS Fort Raleigh, Britannica (Роанок: 1587, Вирджиния Дэр, 1590, CROATOAN).

Деликатное: подача спокойная, без «мистики» и НЛО-картинок — только факты и открытые версии; о Томпсоне — без политических обвинений.
