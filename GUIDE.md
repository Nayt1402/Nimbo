# Packaging Nimbo / Сборка Nimbo

## Development build / Для разработки

Follow the [environment setup](README.md#build--сборка). Run `build.cmd` from the project directory. Keep the entire `dist\Nimbo` folder together. To make an installer with NSIS 3 and PyInstaller, use `make-setup.cmd` with a clean output directory.

Подготовьте Python по [инструкции](README.md#build--сборка) и запустите `build.cmd`. Для запуска нужна вся папка `dist\Nimbo`. Чтобы собрать установщик, установите NSIS 3 и запустите `make-setup.cmd`. Если уже есть папка payload, сначала перенесите её в другое место.

## Embedded Python / Встроенный Python

The distribution uses a native launcher and embedded Python 3.13 x64. Keep Nimbo.exe at the root of payload. Place Python, dependencies, application modules and assets in payload/runtime. Include the notices and licenses. Generate the uninstall manifest before NSIS packaging.

В готовой поставке используется отдельный загрузчик [launcher.c](launcher.c). Поместите собранный Nimbo.exe в корень payload, а встроенный Python, зависимости, модули и ресурсы — в payload/runtime. Добавьте лицензии и уведомления. Для готовой папки payload выполните следующие команды.

```bat
.venv\Scripts\python.exe manifest.py
makensis installer.nsi
```

Check the output on Windows before distribution. Проверьте запуск, работу трея, выход и удаление на Windows.
