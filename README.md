# Nimbo

**Clipboard history for Windows 11 x64** · **История буфера обмена для Windows 11**

[Download NimboSetup.exe · Скачать установщик](https://github.com/Nayt1402/Nimbo/releases/download/v0.7.0/NimboSetup.exe)  |  [All releases · Все версии](https://github.com/Nayt1402/Nimbo/releases)

![Nimbo clipboard panel](preview.png)

## English

Find a screenshot or a snippet you copied earlier without leaving the app you’re working in. Nimbo keeps up to 100 entries in memory. Open the tray icon, search with **Ctrl+F**, then double-click a card to copy the full item. Paste wherever you want with **Ctrl+V**.

- Pin frequently used entries and remove individual items with the three-dot menu.
- Resize the panel and follow the Windows accent color or select one of four themes.
- Right-click the tray icon to pause recording, check memory usage or disable startup.

Close older versions before running the unsigned alpha installer. No separate Python installation is needed. The interface is in Russian. Recording and startup are enabled on first launch. Pause before copying secrets. Exiting clears all entries, including pins. Windows clipboard history is managed separately.

## Русский

Nimbo хранит в памяти до 100 скопированных текстов и изображений. Нажмите значок у часов и найдите запись через **Ctrl+F**. Один щелчок выделяет карточку, двойной копирует её содержимое. Вставьте запись в нужное поле через **Ctrl+V**.

- Булавка закрепляет запись, а три точки открывают корзину.
- Размер окна запоминается. Можно выбрать цвета Windows или одну из четырёх тем.
- Правый клик по значку открывает настройки автозапуска, паузу и сведения о памяти.

Перед установкой закройте старую версию через «Выход». Для установки нужен только **NimboSetup.exe**. Это тестовая сборка без цифровой подписи. При первом запуске включаются запись и автозапуск. Приостанавливайте запись перед копированием паролей. Выход очищает все записи, включая закреплённые. Системная история Windows управляется отдельно.

## Development · Разработка

Python 3.13 x64 · PySide6 · NSIS

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

[Build guide · Сборка](GUIDE.md) · [Changes · Изменения](RELEASE.md) · [Third-party notices](NOTICE.txt)
