# video23 — 10 Towns With Rules You Won't Believe: план кадров

Текст диктора — `script_original.txt` (12 разделов, ~1500 слов, ≈11 мин).

**Главный приём — «правило на экране».** В каждом разделе, когда диктор произносит само правило, поверх кадра появляется крупная табличка в стиле дорожного знака или официального объявления (рисует Claude Code, единый стиль канала: тёмный фон, белый текст, янтарная рамка): `NO CARS`, `45 BINS`, `TUNNEL CLOSED`, `NO WI-FI`, `MUST OWN A GUN`, `LOCALS CAN'T PLAY`, `APPENDIX REQUIRED`, `NO BURIALS · NO CATS`, `ONLY ONE MAN`. Это плашка раздела (столбец «Плашка»), но крупнее и по центру, на 3–4 с, затем уходит в угол.

Правила — как обычно: без портретов и крупных лиц, без водяных знаков. **Элси Айлер (Моноуи)** — без портрета: дорожный знак «Monowi 1», таверна, библиотека Руди снаружи. **Кеннесо** — без людей с оружием и без политических символов. **Окиносима** — только общие планы острова, святилища и музейных находок. Без кадров из фильмов и сериалов.

| Раздел | Папка | Что показать по тексту | Плашка |
| --- | --- | --- | --- |
| 00_hook | все | Быстрая смена: знак «Monowi 1» → вход в тоннель Уиттиера → домики Вилья-Лас-Эстрельяс в снегу → остров Окиносима с моря; в конце FORBIDDEN EARTH | — |
| 01_monowi | `monowi` | Дорожный знак с населением 1, таверна Monowi, «Rudy's Library», пустые прерии Небраски, элеватор / старые постройки | POPULATION: 1 |
| 02_kennesaw | `kennesaw` | Центр Кеннесо, старое депо и железная дорога, гора Кеннесо (поле битвы), вывеска мэрии; оружие — только как общий нейтральный план (витрина издали), без людей с оружием | MUST OWN A GUN |
| 03_sark | `sark` | Остров с моря, грунтовые дороги без машин, конная повозка, трактор с прицепом для пассажиров, перешеек Ла-Купе, Сеньори (усадьба) | NO CARS |
| 04_kamikatsu | `kamikatsu` | Городок в горах Сикоку, центр Zero Waste с рядами ящиков и подписями, сортировка бутылок и банок (общие планы), лавка обмена | 45 BINS |
| 05_monaco | `monaco` | Казино Монте-Карло снаружи днём и ночью, площадь Казино, гавань с яхтами, вид Монако сверху; залы — только интерьер атриума (если есть под CC) | LOCALS CAN'T PLAY |
| 06_whittier | `whittier` | Begich Towers на фоне гор, вход в тоннель Антона Андерсона, машина и поезд в тоннеле / у въезда, табло расписания, ночной Уиттиер | TUNNEL CLOSED |
| 07_green_bank | `green_bank` | Телескоп Green Bank (100 м) с разных ракурсов, долина и лес, знак Quiet Zone / «No cell phones» (если есть под CC), ночное небо над телескопом | NO WI-FI |
| 08_villa_las_estrellas | `villa_las_estrellas` | Цветные домики в снегу на острове Кинг-Джордж, школа, часовня, аэродром Фрей с самолётом, карта «Антарктида — Пунта-Аренас» | APPENDIX REQUIRED |
| 09_longyearbyen | `longyearbyen` | Цветные дома на сваях, знак «Polar bear — all Svalbard», старое кладбище с белыми крестами, полярная ночь, северное сияние | NO BURIALS · NO CATS |
| 10_okinoshima | `okinoshima` | Остров Окиносима с моря (зелёные склоны, скалы), святилище Мунаката-тайся на Кюсю и Осиме, ворота тории у моря, находки из музея (зеркала, золотые кольца — общий план) | ONLY ONE MAN |
| 11_outro | — | Спокойный фон — Окиносима или море у Мунакаты на закате, медленная панорама; логотип и Subscribe слева, центр и правая половина свободны | — |

**Обложка** (Claude Code, `tools/thumbnail/make_thumbnail.js`):
- кадр: остров Окиносима с моря (крутые зелёные скалы); запасной — Begich Towers в горах;
- большой текст: `NOT ALLOWED`;
- янтарная строка: `10 TOWNS WITH IMPOSSIBLE RULES`.

Название на YouTube (ставит Claude при настройке): `10 Towns With Rules You Won't Believe (One Island Allows Only One Man)` (проверим по vidIQ).

Карты: глобус → страна → точка; для Вилья-Лас-Эстрельяс — до Пунта-Аренаса.

Произношение: Monowi — MON-oh-wye · Elsie Eiler — EL-see EYE-ler · Sark — SARK · Seigneur — sen-YUR · Kamikatsu — kah-mee-KAHT-soo · Whittier — WIT-ee-er · Begich — BEG-ich · Green Bank — as written · Kennesaw — KEN-uh-saw · Monaco — MON-uh-koh · Monte Carlo — MON-tee KAR-loh · Villa Las Estrellas — VEE-yah lahs es-TRAY-yahs · Longyearbyen — LONG-yeer-bee-en · Svalbard — SVAHL-bar · Okinoshima — oh-kee-NOH-shee-mah · Shinto — SHIN-toh · UNESCO — yoo-NES-koh.

Источники фактов: Wikipedia, Guinness World Records 2025 (Моноуи, Элси Айлер), Britannica, Wikipedia, CBS (Сарк: без машин, 2008, собаки), Japan MLIT, Nippon.com, WHYY (Камикацу: 45 категорий, 2003, ~80 %), Smithsonian, Alaska DOT, Alaska Beacon 2025 (Уиттиер: Begich Towers, тоннель), Green Bank Observatory FAQ, NPR, National Geographic, Fox 2025 (Green Bank: 1958, 10 миль, Wi-Fi 2,4 ГГц с августа 2025), CS Monitor 1982, UPI, AP, Fox 2025 (Кеннесо: закон 1982, исключения, никто не арестован), Wikipedia, SBM Gaming Room Rules, Monaco Tribune, HelloMonaco 2026 (Монако: запрет гражданам, закон 1987, налоги), Britannica 2024, Mental Floss, Wikipedia (Вилья-Лас-Эстрельяс: удаление аппендикса, >1000 км до больницы), Atlas Obscura, Mental Floss, Traveller (Лонгйир: кладбище с 1950-х, кошки, винтовка), Wikipedia, NYT / Gulf News, AFP 2017, Ms. Magazine, UNESCO (Окиносима: 200 мужчин раз в год, мисоги, запрет с 2018 года, ~80 000 находок).

Деликатное: Окиносима — уважительная подача без оценок; Кеннесо — нейтрально, без мнений о законе об оружии. Лонгйир — про грипп 1918 года спокойно, без пугающих кадров (только старое кладбище с крестами издали).
