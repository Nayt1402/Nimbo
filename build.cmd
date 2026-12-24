@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe -m pip install pyinstaller || goto error
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --windowed --onedir --name Nimbo --icon clip.ico --add-data "board.svg;." --add-data "cloud.svg;." main.py || goto error
echo Ready: dist\Nimbo\Nimbo.exe
pause
exit /b
:error
echo Check README.md
pause
exit /b 1
