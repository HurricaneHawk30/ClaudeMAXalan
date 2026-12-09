# video21 — 10 Places on Maps That Never Existed: план кадров

Текст диктора — `script_original.txt` (12 разделов, ~1500 слов, ≈11 мин).

**Новый формат подачи.** Главный приём этого видео — «карта против реальности». Сначала показываем место на старой карте (PD), затем медленный наезд на него, а потом то, что там на самом деле: пустой океан, лёд, поле или перекрёсток. Старых карт на Wikimedia Commons, в Library of Congress и Stanford (David Rumsey — только под CC BY / PD) очень много. Карты — основной материал, природа и пейзажи — вторые.

Правила — как обычно: без портретов и крупных лиц, без водяных знаков. Пири, Толль, Фробишер — **без портретов**: вместо них их корабли (Roosevelt, «Заря»), снаряжение и пейзажи. Карты 1798–1936 — PD. Google Maps и Google Earth — **без скриншотов интерфейса** (это не наша лицензия); вместо них спутниковые снимки NASA / Copernicus Sentinel того же места (пустой океан) и наша собственная анимированная «карта с меткой», которая исчезает.

| Раздел | Папка | Что показать по тексту | Плашка |
| --- | --- | --- | --- |
| 00_hook | все | Быстрая смена: горы Конг на старой карте → остров Калифорния «морковкой» → ледяная пустыня Арктики → метка «Sandy Island» на нашей карте гаснет, под ней океан; в конце FORBIDDEN EARTH | — |
| 01_kong | `kong` | Карта Реннелла 1798 года с горами через всю Западную Африку (наезд), другие атласы XIX века с горами, затем реальная саванна и холмы Буркина-Фасо / Кот-д'Ивуара, город Конг | NEVER EXISTED |
| 02_frisland | `frisland` | Карта Дзено 1558 года, Фрисландия на карте Меркатора, затем побережье Гренландии с моря (то, что увидел Фробишер), айсберги | INVENTED IN 1558 |
| 03_hy_brasil | `hy_brasil` | Карты с круглым островом с каналом посередине (Ортелий 1572 и др.), туман над Атлантикой у западного побережья Ирландии, скалы Мохер в тумане | SEEN 1 DAY IN 7 YEARS |
| 04_california | `california` | Карты с островной Калифорнией (1622–1700), затем спутниковый снимок полуострова Нижняя Калифорния (NASA) — видно, что он соединён с материком | "NOT AN ISLAND" |
| 05_sannikov | `sannikov` | Остров Котельный, Новосибирские острова, корабль «Заря» (архивное фото PD), паковый лёд, миражи над льдом, ледокол 1930-х | EXPLORER VANISHED |
| 06_crocker | `crocker` | Карта 1910-х с «Crocker Land — seen by Peary 1906», скалы мыса Томас-Хаббард / Элсмир, собачьи упряжки (архив экспедиции, PD), фата-моргана над льдом | IT WAS A MIRAGE |
| 07_argleton | `argleton` | Поля и дорога A59 у Охтона (Geograph), станция Town Green, наша анимированная метка «Argleton» на схеме, которая исчезает | ONLY ONLINE |
| 08_bermeja | `bermeja` | Карта 1779 года с Бермехой (LOC), Мексиканский залив со спутника, нефтяная платформа в заливе, исследовательское судно | $ BILLIONS IN OIL |
| 09_agloe | `agloe` | Дорожные карты 1930-х (если найдутся PD / CC — без логотипов Esso), холмы Катскилл, перекрёсток NY 206 (Geograph-аналог / Commons), старый сельский магазин (общий кадр без вывесок брендов) | A FAKE TOWN BECAME REAL |
| 10_sandy | `sandy` | Карта Адмиралтейства с «Sandy I.» (PD), Коралловое море со спутника (NASA / Sentinel) — пустая вода, исследовательское судно в море (CSIRO, если под CC BY), плот пемзы в океане (NASA Earth Observatory, 2019), наша метка гаснет | 136 YEARS ON THE MAP |
| 11_outro | — | Спокойный фон — старая карта Атлантики крупно, медленная панорама; логотип и Subscribe слева, центр и правая половина свободны | — |

**Анимированная метка** (делает Claude Code, без чужих интерфейсов): простая тёмная карта-схема в стиле канала, красная точка-маркер с подписью места; на словах «nothing there» маркер мигает и исчезает. Используется в 00_hook, 07_argleton и 10_sandy.

**Обложка** (Claude Code, `tools/thumbnail/make_thumbnail.js`):
- кадр: старая карта Атлантики или Тихого океана (PD) с островом, обведённым красным кругом; если карта слишком пёстрая — пустой океан сверху (NASA) с красным кругом;
- большой текст: `DOESN'T EXIST`;
- янтарная строка: `BUT IT WAS ON THE MAP`.

Название на YouTube (ставит Claude при настройке): `10 Places on Maps That Never Existed (One Was on Google for Years)` (проверим по vidIQ).

Произношение: Kong — KONG · Rennell — REN-ul · Mungo Park — MUNG-goh PARK · Louis-Gustave Binger — loo-EE goos-TAHV ban-ZHAY · Frisland — FRIZ-lund · Nicolò Zeno — nee-koh-LOH ZEH-noh · Mercator — mer-KAY-ter · Frobisher — FROH-bish-er · Hy-Brasil — HY bruh-ZIL · Ferdinand — FUR-dih-nand · Sannikov — SAN-ih-kof · Yakov — YAH-kof · Eduard von Toll — ED-oo-ard fon TOLL · Zarya — ZAR-yuh · Peary — PEER-ee · Crocker — KROK-er · MacMillan — mak-MIL-un · Argleton — AR-gul-tun · Ormskirk — ORMS-kurk · Lancashire — LANG-kuh-sher · Bermeja — ber-MEH-hah · Yucatán — yoo-kuh-TAHN · Agloe — AG-loh · Lindberg — LIND-burg · Alpers — AL-perz · Catskill — KAT-skil · Rand McNally — RAND mak-NAL-ee · New Caledonia — new kal-ih-DOH-nee-uh · Velocity — vuh-LOS-ih-tee · pumice — PUM-iss.

Источники фактов: Wikipedia + Cambridge «Journal of African History» и Big Think (горы Конг, Реннелл 1798, Бингер 1887–1889, Oxford Atlas 1936 — UCL 2026), Library of Congress и Atlas Obscura (Фрисландия, карта Дзено 1558, Меркатор 1569, Фробишер 1578), Library of Congress и Big Think (Хай-Бразил, 1325, Brasil Rock 1865), Public Domain Review, Big Think и Stanford (Калифорния-остров, 1622, указ Фердинанда VI 1747, ~1000 карт), Springer «Eastern Arctic Seas Encyclopedia» и РГО (Земля Санникова, 1811, Толль 1900–1902, «Садко» 1937), Wikipedia, National Geographic и Mental Floss (Земля Крокера, 1906, экспедиция 1913–1917, дневник Пири), ABC News, Telegraph и Atlas Obscura (Арглтон, 2008–2010), Lonely Planet, AFP и La Jornada (Бермеха, 1539, поиски 2009), Wikipedia, NPR / WAMC и Big Think (Агло, Линдберг и Алперс, 1930-е), CSIRO, Университет Сиднея, Monash «Obituary: Sandy Island (1876–2012)», NBC / Live Science (остров Сэнди, ноябрь 2012, Velocity 1876, пемза).

Деликатное: Бермеха — версию о «тайном уничтожении» подаём только как слух («Some people in Mexico claimed…»), без ЦРУ и без политических символов.
