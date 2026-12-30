# Nimbo

**Clipboard history for Windows 11 x64** · **История буфера обмена для Windows 11 x64**

[Download / Скачать](https://github.com/Nayt1402/Nimbo/releases) · [Русский](#русский) · [Build / Сборка](#build--сборка) · [Third-party notices](NOTICE.txt)

![Nimbo clipboard panel / Панель истории Nimbo](preview.png)

## English

Copy several snippets or screenshots, then choose the one you need from the tray. Nimbo keeps text and images in memory while it runs. Pin items you want to keep at hand, search the list, or pause capture before copying something private.

1. Save any clips you need and quit the previous version from its tray menu. Run the **0.9.0 Setup** file and open Nimbo from Start. Windows startup is enabled on first launch. Right-click the tray icon to change it.
2. Click the tray icon to open the panel. Press **Ctrl+F** to search. Double-click an item to copy it, then use **Ctrl+V** in the destination app.
3. Right-click the tray icon for themes, pause and memory usage. The NightFlow theme animates while visible. Existing theme choices survive updates.

**Notes in 0.9.0.** Press **Ctrl+J** for notes, **Ctrl+N** for a new one and **Ctrl+S** to save. The first line is the title. Changes autosave locally in `%LOCALAPPDATA%\Nimbo\notes.json`. This file is unencrypted and survives clipboard cleanup, restarts and uninstall. Avoid storing secrets. Quit Nimbo before copying the file for backup.

**What stays in memory?** History and pins disappear when Nimbo exits. There is no fixed item count. Each text item is limited to 200,000 characters, each image to 16 MB before compression. Images and thumbnails share 24 MB. Older unpinned images can be evicted. A full budget of pinned images can prevent new captures. Windows clipboard history is managed separately.

## Русский

Скопируйте несколько фрагментов текста и снимков экрана подряд. В нужный момент откройте историю у часов, найдите запись и скопируйте её снова. Часто используемые записи можно закрепить.

1. Сохраните нужные записи и завершите старую версию через меню в трее. Скачайте **Setup 0.9.0**, установите программу и откройте её через «Пуск». Автозапуск включается при первом старте. Его можно отключить в меню значка.
2. Левый клик по значку открывает панель. **Ctrl+F** включает поиск. Дважды щёлкните по записи и нажмите **Ctrl+V** в нужном приложении.
3. Правый клик открывает выбор темы, паузу и данные об использовании памяти. В версии 0.8.0 появились тема NightFlow, плавная прокрутка и загрузка миниатюр по мере просмотра.

**Заметки в 0.9.0.** Нажмите **Ctrl+J**, чтобы открыть заметки, **Ctrl+N** для новой и **Ctrl+S** для ручного сохранения. Первая строка становится заголовком. Заметки автоматически сохраняются без шифрования в `%LOCALAPPDATA%\Nimbo\notes.json`. Файл остаётся после очистки буфера, перезагрузки и удаления программы. Не храните в заметках пароли. Перед резервным копированием файла закройте Nimbo.

**Хранение данных.** При выходе история и закрепления исчезают. Перед копированием паролей ставьте запись на паузу. История Windows управляется отдельно. Число записей не ограничено, поэтому расход памяти зависит от содержимого. Лимит текста составляет 200 000 символов, картинки до сжатия — 16 МБ. У изображений и миниатюр общий бюджет 24 МБ. Старые незакреплённые снимки могут удаляться. Если весь бюджет занят закреплёнными, новый снимок может не сохраниться.

## Build / Сборка

Python 3.13 x64 · PySide6 Essentials 6.10.2 · Windows

```bat
py -3.13 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

Run each test script in a separate process with QtTest available. For a PyInstaller build run `build.cmd`. The embedded Python distribution uses [launcher.c](launcher.c) and a runtime folder. See [packaging notes](GUIDE.md).

Запускайте каждый файл тестов отдельно в окружении с QtTest. Для сборки через PyInstaller используйте `build.cmd`. [Подробнее об установщике](GUIDE.md). Сборки без цифровой подписи.
