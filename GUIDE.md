## 5. Посмотреть код / Open in VS Code

Установи Python 3.13 x64 и расширение Python от Microsoft. File → Open Folder → Nimbo. Слева открой main.py. Terminal → New Terminal. Выполняй команды по одной в PowerShell.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Закрой приложение через значок перед сборкой. Для сборки следующего установщика установи NSIS 3 с https://nsis.sourceforge.io/Download и запусти make-setup.cmd из папки проекта. Сценарий использует PyInstaller и NSIS. Готовый файл появится рядом с ним. Сборка в чате использует встроенный Python 3.13.12, launcher.c и NSIS, поэтому результат локальной сборки будет отличаться. Перед новой версией исправь номер в installer.nsi, README.md, RELEASE.md и icon.rc.

Open the folder in VS Code, install Python and run the commands above. Exit Nimbo, install NSIS 3, then run make-setup.cmd to package the application on Windows.

## Справка / References

- https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository
- https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository
- https://docs.github.com/en/repositories/releasing-projects-on-github/linking-to-releases
