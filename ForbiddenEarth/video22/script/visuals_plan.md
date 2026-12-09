# video22 — 10 Cities Living Next to Active Volcanoes: план кадров

Текст диктора — `script_original.txt` (12 разделов, ~1500 слов, ≈11 мин).

**Главный приём — «город и вулкан в одном кадре».** Каждый раздел открывается кадром, где одновременно видны жилые дома и вулкан над ними (Катания с Этной, Кагосима с дымящей Сакурадзимой, Арекипа с Мисти и т. д.). Это и есть суть видео: люди живут прямо рядом. Затем — извержения (NASA, USGS, INGV, архивы PD) и быт: сирены, жёлтые мешки, щиты-укрытия.

Правила — как обычно: без портретов и крупных лиц, без водяных знаков. **Гома и Гриндавик** — без кадров с пострадавшими и погибшими, без беженцев крупно: только лава, разрушенные здания, вид города сверху, люди мелко на расстоянии. Новостные фото агентств (AP, Getty, Reuters) **не берём** — только PD / CC BY / CC BY-SA, NASA, USGS, Copernicus Sentinel, Icelandic Met Office / Civil Protection (если под CC BY).

| Раздел | Папка | Что показать по тексту | Плашка |
| --- | --- | --- | --- |
| 00_hook | все | Быстрая смена: дымящая Сакурадзима над Кагосимой → лава у домов Гриндавика (снимок сверху) → лавовое озеро Ньирагонго → вид на Поццуоли и кальдеру Флегрейских полей; в конце FORBIDDEN EARTH | — |
| 01_catania | `catania` | Катания на фоне Этны, извержение Этны ночью, фреска 1669 года из собора (PD, общий план), замок Урсино среди застывшей лавы | SAVED, THEN BURIED |
| 02_arequipa | `arequipa` | Арекипа с Мисти (снимок МКС NASA — город и конус рядом), белые здания из сильяра, Пласа-де-Армас, склоны с новыми кварталами | 17 KM FROM THE CRATER |
| 03_auckland | `auckland` | Окленд с вулканическими конусами среди кварталов (Маунгавау, Маунт-Иден), остров Рангитото из гавани, кратеры в парках, карта вулканического поля | 53 VOLCANOES |
| 04_quito | `quito` | Кито у склонов Пичинчи, снимок облака пепла 1999 года (NOAA GOES / USGS), Котопахи на горизонте из города | ASH LIKE CEMENT |
| 05_orting | `orting` | Ренье над долиной и городом, Ортинг на равнине, сирена-мачта (Commons / USGS), знак эвакуации LAHAR, схема лахара (USGS, PD) | 40 MINUTES TO RUN |
| 06_mexico_city | `mexico_city` | Попокатепетль с дымом над городом/Пуэблой, извержение ночью, пепел на машинах (только PD / CC), снимок NASA пепельного шлейфа 2023 | 25 MILLION NEARBY |
| 07_grindavik | `grindavik` | Трещины на улицах (Icelandic Civil Protection / CC), лавовые фонтаны у города, лава у домов сверху, земляные валы, снимок NASA / Sentinel 14 января 2024 | LAVA IN THE STREETS |
| 08_kagoshima | `kagoshima` | Кагосима и Сакурадзима через залив, взрыв с пеплом, жёлтые мешки для пепла, бетонные укрытия на острове, паром через залив | ASH FORECAST |
| 09_goma | `goma` | Лавовое озеро в кратере Ньирагонго, Гома и озеро Киву сверху, застывшая лава в городе (2002), снимок NASA 2002 года (поток через город), снимок Sentinel 2021 года | LAVA THROUGH THE CITY |
| 10_naples | `naples` | Везувий над Неаполем, Помпеи (общий план), кальдера Флегрейских полей сверху, Поццуоли, Сольфатара с паром, Рионе-Терра, сейсмограммы / карта поднятия грунта INGV (если под CC BY) | A SUPERVOLCANO |
| 11_outro | — | Спокойный фон — Неаполитанский залив с Везувием на закате, медленная панорама; логотип и Subscribe слева, центр и правая половина свободны | — |

**Обложка** (Claude Code, `tools/thumbnail/make_thumbnail.js`):
- кадр: дымящая Сакурадзима над Кагосимой (дома на переднем плане, вулкан с пеплом сзади); если нет чёткого свободного — Везувий над Неаполем;
- большой текст: `TOO CLOSE`;
- янтарная строка: `CITIES NEXT TO ACTIVE VOLCANOES`.

Название на YouTube (ставит Claude при настройке): `10 Cities Living Next to Active Volcanoes (One Sits on a Supervolcano)` (проверим по vidIQ; запасной хвост — `(One Gets Ash Almost Every Day)`).

Карты: глобус → страна → точка; для каждого города — кружок расстояния «город — кратер» (17 км, 11 км, 20 км и т. д.).

Произношение: Catania — kuh-TAH-nee-uh · Etna — ET-nuh · Paternò — pah-ter-NOH · Arequipa — ah-reh-KEE-pah · El Misti — el MEES-tee · sillar — see-YAR · Auckland — AWK-lund · Rangitoto — rang-ih-TOH-toh · Māori — MAH-oh-ree · Quito — KEE-toh · Pichincha — pee-CHEEN-chah · Guagua — GWAH-gwah · Cotopaxi — koh-toh-PAH-ksee · Orting — OR-ting · Rainier — ray-NEER · Tacoma — tuh-KOH-muh · lahar — LAH-har · Popocatépetl — poh-poh-kah-TEH-petl · Don Goyo — don GOH-yoh · Grindavík — GRIN-dah-veek · Kagoshima — kah-GOH-shee-mah · Sakurajima — sah-koo-rah-JEE-mah · Goma — GOH-mah · Kivu — KEE-voo · Nyiragongo — neer-ah-GONG-goh · Rwanda — roo-AHN-duh · Naples — NAY-pulz · Vesuvius — vuh-SOO-vee-us · Pompeii — pom-PAY · Campi Flegrei — KAHM-pee fleh-GRAY · Phlegraean — fleh-GREE-un · Pozzuoli — pot-SWOH-lee.

Источники фактов: Wikipedia, Protezione Civile, Lonely Planet (Этна 1669, стены Катании, замок Урсино), NASA Earth Observatory, Britannica, Smithsonian GVP (Арекипа, 17 км, сильяр, ~2000 лет назад), GNS Science, GeoNet, Te Ara (Окленд, 53 вулкана, Рангитото ~600 лет), NOAA OSEI, Springer «Bulletin of Volcanology», AP (Кито, 1660, октябрь 1999, пепел как цемент), USGS, Pierce County, CBS (Ренье, лахары, Ортинг, сирены, 40–60 мин, учения), NOAA NESDIS, AP, NPR (Попокатепетль, 25 млн в 100 км, май 2023), Smithsonian, National Geographic, Scientific American, NASA (Гриндавик, ноябрь 2023 – январь 2024, три дома), Japan MLIT, Wikipedia, Smithsonian GVP, PreventionWeb (Сакурадзима с 1955, >1000 взрывов в год, жёлтые мешки, каски, укрытия), National Geographic, Cambridge, NHM, NASA (Гома, 2002 и 2021), NPR 2025, INGV, Protezione Civile, Euronews 31.07.2026 (Флегрейские поля: красная зона, подъём грунта, M4.7 в 2026, план эвакуации за 72 часа).

Деликатное: Гома — спокойная подача, без политики и без кадров с людьми в беде крупно; Флегрейские поля — не пугать прогнозом: в тексте прямо сказано, что учёные не знают, будет ли извержение.
