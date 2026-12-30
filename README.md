# Jons-ms.github.io

Файл `.well-known/assetlinks.json` підтверджує, що Android-застосунок CRYP (`com.jonslab.cryp`) і сайт https://jons-ms.github.io/mining-game/ мають одного власника. Завдяки йому застосунок відкривається без смужки з адресою.

Не видаляйте цей репозиторій, файл `.well-known/assetlinks.json` і `.nojekyll` (без нього GitHub Pages не публікує теку `.well-known`), і не робіть репозиторій приватним: смужка повернеться.

## Сайт гри

https://jons-ms.github.io/ — головна з міні-фермою, https://jons-ms.github.io/download/ — завантаження. Звичайні HTML, CSS і JS без збірки.

- **Google Play і App Store:** коли гра там з'явиться, встав посилання в `STORES` на початку `site/download.js`. Кнопка ввімкнеться сама.
- **Подіум:** https://jons-ms.github.io/podium/, `site/podium.js`. Топ-10 гравців з документа гри `podium/current` (його раз на годину пише сервер гри), читається без входу через REST API Firestore. Правила гри (`firestore.rules` у `mining-game`) відкривають без входу лише цей документ; якщо їх закрити, сторінка покаже «Не вдалося завантажити рейтинг».
- **Міні-ферма:** `site/farm.js`. Ціни, швидкість карт, стартові гроші й рух курсу повторюють `functions/lib/engine.js` і `functions/lib/market.js` гри; якщо там щось зміниться, онови й тут. Час прискорено в `SPEED` разів.
- **Після зміни** файлів CSS чи JS збільш `?v=` у посиланнях на них в обох HTML.
- **Скриншоти** в `site/img` зняті в емуляторі з вигаданим гравцем. Логотип з анімацією (`login-lights.js`, `wide-*.webp`) взято з гри. Шрифт Onest, ліцензія у `site/fonts/OFL.txt`.
- **Ілюстрації на екранах телефонів** (`app-card.webp`, `app-lab.webp`) зібрані з піксельних картинок лабораторії гри скриптом `docs/px.py`: `python3 docs/px.py ../mining-game/assets/lab site/img` (потім перейменувати `px-card.webp` і `px-lab.webp`).
- **Власний домен** до цього репозиторію не підключати без підготовки: адреса гри `/mining-game/` теж зміниться, а від неї залежать APK і вхід.

## Сторінка JonsLAB

`jonslab/index.html` — https://jons-ms.github.io/jonslab/, усі проєкти в одному місці. CRYP, Інвентар і планер відкриваються у вікні поверх сторінки (iframe), без переходу на іншу адресу; їхні адреси — у `SITES` наприкінці файлу. Для планера відкривається його сайт https://jons-ms.github.io/planner/about/, а вже з нього — сам планер.
