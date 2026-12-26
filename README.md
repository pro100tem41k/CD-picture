# CD Picture (CD Risunok)

**[Русский](#русский) · [English](#english)**

---

## Русский

Программа делает MP3-диск, на рабочей стороне которого виден рисунок: музыка ближе к центру, картинка кольцом снаружи. Всё работает в браузере, в одном HTML-файле, без интернета. Интерфейс на шести языках: русский, английский, испанский, немецкий, словацкий, украинский.

### Как это работает

Привод пишет на CD-R спираль из меток. Если специально подобрать байты в файле на диске, участки дорожки становятся темнее или светлее, и из них складывается картинка. Программа:

- собирает образ ISO 9660 + Joliet с вашими MP3 (каждый альбом в своей папке) и файлом `PICTURE.BIN` с рисунком;
- учитывает скремблер CD-ROM и перемежение CIRC, чтобы каждый байт лёг в нужное место на дорожке;
- рисует по спирали конкретной болванки. Её два числа (`tr0` — длина первого витка, `dtr` — прирост на виток) можно **измерить самим приводом** на уже записанном диске той же пачки, без линейки и тестовых болванок.

### Файлы

| Файл | Что это |
|---|---|
| `CD Risunok UI.html` | Программа с удобным интерфейсом: шаги, вкладки, отмена, автосохранение. Открыть в браузере. |
| `CD Risunok.html` | Та же программа в простом оформлении. Из неё собирается UI-версия. |
| `Start helper.command` | Запуск помощника (macOS): даёт странице читать привод. **Только чтение.** |
| `pomoshnik/` | Код помощника: `server.py` + `discprobe` (из discprobe-macos) + `discprobe-spt.c`. |
| `izmerenie/make_ui.py` | Собирает `CD Risunok UI.html` из `CD Risunok.html`. |
| `izmerenie/i18n.js` | Переводы интерфейса (встраиваются в HTML). |
| `izmerenie/geo_cd.py`, `dp.py` | Замер спирали CD из командной строки. |
| `blanks.json` | База болванок (DiscImageStudio, disc-probe). |
| `SHRIFTY-LICENZII.txt` | Лицензии встроенных шрифтов (SIL OFL 1.1). |

### Как пользоваться

1. Открыть `CD Risunok UI.html` в Chrome или Safari.
2. **Музыка:** перетащить папки с альбомами, выбрать, где на диске будет картинка.
3. **Рисунок:** текст (13 встроенных шрифтов с кириллицей и латиницей), сюжет (горы, города, лес, море, звёзды), фото, контрольная линия и шкала оттенков. Просмотр: бледный «как на диске», контрастный или 3D, который можно вертеть.
4. **Болванка:** выбрать из списка или измерить. Для замера дважды щёлкнуть `Start helper.command`, вставить записанный диск той же пачки и нажать «Прочитать диск», затем «Измерить спираль» (5–10 минут).
5. **Запись:** «Создать ISO», затем `hdiutil burn -noverifyburn файл.iso`. После записи можно проверить диск: помощник сравнит песни с оригиналами байт в байт.

### Помощник

- macOS, Python 3.10+, инструменты командной строки Xcode (`xcode-select --install`).
- Работает на `http://127.0.0.1:8743`, только для этого компьютера. Сторонним сайтам отвечает отказом.
- Ничего не пишет на диск: программа доступа к приводу пропускает только команды чтения и отклоняет передачу данных на диск.
- macOS не пускает к приводу программу, собранную внутри «Документов», поэтому `Start helper.command` копирует помощника в `~/Library/Application Support/CD Risunok` и запускает оттуда.
- Проверен с Apple USB SuperDrive (HL-DT-ST GX50N): привод читает CD с постоянной скоростью вращения, замер повторяется с точностью около 1° на кольце рисунка.

### Что проверено, а что нет

- ✅ Замер спирали приводом: два независимых замера совпали, числа сошлись с базой для той же линии болванок.
- ✅ Образ: MP3 в ISO совпадают с исходными, ISO читается.
- ❌ **Запись диска с рисунком пока не проверялась ни разу.** Как выглядит рисунок на настоящем диске, неизвестно; 3D-вид — приближение.

### Авторы и источники

- Замер спирали: [discprobe-macos](https://github.com/NaiveTomcat/discprobe-macos) (NaiveTomcat) и [disc-probe](https://github.com/Ashley-QwQ/disc-probe) (Ashley-QwQ), GPL-3.0. Подробности в `pomoshnik/AVTORY.txt`.
- Числа болванок: [DiscImageStudio](https://github.com/JiaFeiMiao-K-Cat/DiscImageStudio) (JiaFeiMiao-K-Cat), база disc-probe.
- Идеи: [cdimage-cdr](https://github.com/Zaakkuu/cdimage-cdr), [MacDVDArt](https://github.com/Hendler/MacDVDArt).
- Шрифты: Nunito, M PLUS Rounded, Comfortaa, Rubik, Balsamiq Sans, Unbounded, Russo One, Oswald, Jura, Lobster, Pacifico, Caveat, Press Start 2P — SIL OFL 1.1, через [Fontsource](https://fontsource.org).

Лицензия проекта: **GPL-3.0-or-later** (см. `LICENSE`).

---

## English

A tool that makes an MP3 CD with a picture visible on its data side: music near the centre, the picture as a ring outside. It runs in the browser from a single HTML file, offline. The interface is available in Russian, English, Spanish, German, Slovak and Ukrainian.

### How it works

A CD-R burner writes a spiral of marks. With carefully chosen bytes in a file, stretches of the track come out darker or lighter, forming an image. The tool:

- builds an ISO 9660 + Joliet image with your MP3s (one folder per album) plus a `PICTURE.BIN` file that carries the picture;
- accounts for the CD-ROM scrambler and CIRC interleaving so every byte lands where it should on the track;
- draws along the spiral of your specific blank. Its two numbers (`tr0`, the first turn length, and `dtr`, the growth per turn) can be **measured by the drive itself** on an already burned disc from the same pack — no ruler, no test burns.

### Files

| File | What it is |
|---|---|
| `CD Risunok UI.html` | The app with the comfortable interface: steps, tabs, undo, autosave. Open it in a browser. |
| `CD Risunok.html` | The same app with a plain layout; the UI version is built from it. |
| `Start helper.command` | Starts the helper (macOS) that lets the page read the drive. **Read-only.** |
| `pomoshnik/` | Helper code: `server.py` + `discprobe` (from discprobe-macos) + `discprobe-spt.c`. |
| `izmerenie/make_ui.py` | Builds `CD Risunok UI.html` from `CD Risunok.html`. |
| `izmerenie/i18n.js` | Interface translations (embedded into the HTML). |
| `izmerenie/geo_cd.py`, `dp.py` | Command-line CD spiral measurement. |
| `blanks.json` | Blank disc database (DiscImageStudio, disc-probe). |
| `SHRIFTY-LICENZII.txt` | Licenses of the embedded fonts (SIL OFL 1.1). |

### Usage

1. Open `CD Risunok UI.html` in Chrome or Safari.
2. **Music:** drop album folders and choose where the picture goes on the disc.
3. **Picture:** text (13 embedded fonts with Cyrillic and Latin), scenes (mountains, cities, forest, sea, stars), a photo, a control line and a shade scale. Preview modes: faint "as on the disc", high contrast, or a 3D disc you can tilt.
4. **Blank disc:** pick one from the list or measure it: double-click `Start helper.command`, insert a burned disc from the same pack, press "Read disc", then "Measure spiral" (5–10 minutes).
5. **Burn:** "Create ISO", then `hdiutil burn -noverifyburn file.iso`. Afterwards the helper can verify the songs on the disc byte for byte.

### Helper

- macOS, Python 3.10+, Xcode command line tools (`xcode-select --install`).
- Listens on `http://127.0.0.1:8743`, this computer only; other websites are refused.
- Never writes to a disc: the drive access program only passes read commands and refuses data-out transfers.
- macOS refuses drive access to a binary built inside `~/Documents`, so `Start helper.command` copies the helper to `~/Library/Application Support/CD Risunok` and runs it from there.
- Tested with an Apple USB SuperDrive (HL-DT-ST GX50N): it reads CDs at constant rotation, and the measurement repeats within about 1° on the picture ring.

### Status

- ✅ Drive-based spiral measurement: two independent runs agreed and matched the database for the same blank line.
- ✅ Image: MP3s inside the ISO match the originals; the ISO reads fine.
- ❌ **Burning a disc with a picture has not been tested yet.** How the picture looks on a real disc is unknown; the 3D view is an approximation.

### Credits

- Spiral measurement: [discprobe-macos](https://github.com/NaiveTomcat/discprobe-macos) (NaiveTomcat) and [disc-probe](https://github.com/Ashley-QwQ/disc-probe) (Ashley-QwQ), GPL-3.0. See `pomoshnik/AVTORY.txt`.
- Blank disc numbers: [DiscImageStudio](https://github.com/JiaFeiMiao-K-Cat/DiscImageStudio) (JiaFeiMiao-K-Cat) and the disc-probe database.
- Ideas: [cdimage-cdr](https://github.com/Zaakkuu/cdimage-cdr), [MacDVDArt](https://github.com/Hendler/MacDVDArt).
- Fonts: Nunito, M PLUS Rounded, Comfortaa, Rubik, Balsamiq Sans, Unbounded, Russo One, Oswald, Jura, Lobster, Pacifico, Caveat, Press Start 2P — SIL OFL 1.1, via [Fontsource](https://fontsource.org).

License: **GPL-3.0-or-later** (see `LICENSE`).
