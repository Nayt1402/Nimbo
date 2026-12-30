@echo off
cd /d "%~dp0"
set "NSIS=%ProgramFiles(x86)%\NSIS\makensis.exe"
if not exist "%NSIS%" set "NSIS=%ProgramFiles%\NSIS\makensis.exe"
if not exist "%NSIS%" goto fail
if exist payload goto existing
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install -r requirements.txt pyinstaller || goto fail
"%PY%" -m PyInstaller --clean --noconfirm --windowed --onedir --name Nimbo --icon clip.ico --add-data "board.svg;." --add-data "cloud.svg;." --add-data "clip.ico;." main.py || goto fail
xcopy dist\Nimbo payload\ /E /I /Y || goto fail
for %%F in (NOTICE.txt LGPL-3 GPL-3) do copy "%%F" payload\
"%PY%" manifest.py || goto fail
"%NSIS%" installer.nsi || goto fail
echo Ready: NimboSetup.exe
pause
exit /b
:existing
echo Move the existing payload folder elsewhere before rebuilding.
:fail
echo Check Python, .venv and NSIS. See GUIDE.md
pause
exit /b 1
