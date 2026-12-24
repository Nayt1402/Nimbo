"""Standard per-user startup registration. Never override Task Manager's disabled status."""
from pathlib import Path
import sys
import subprocess

RUN = r"Software\Microsoft\Windows\CurrentVersion\Run"


def command():
    exe = Path(sys.executable).resolve()
    app = Path(__file__).resolve().parent
    launcher = app.parent / "Nimbo.exe"
    if getattr(sys, "frozen", False):
        args = [exe]
    elif app.name == "runtime" and launcher.is_file():
        args = [launcher]
    else:
        pythonw = exe.with_name("pythonw.exe")
        args = [pythonw if pythonw.exists() else exe, app / "main.py"]
    return subprocess.list2cmdline([*args, "--background"])


def registered():
    if sys.platform != "win32":
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN) as key:
            return winreg.QueryValueEx(key,"Nimbo")[0] == command()
    except OSError:
        return False


def register(enabled):
    import winreg
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            cmd = command()
            if len(cmd) > 260:
                raise OSError("Переместите Nimbo в папку с более коротким путём.")
            winreg.SetValueEx(key,"Nimbo",0,winreg.REG_SZ,cmd)
        else:
            try:
                winreg.DeleteValue(key,"Nimbo")
            except FileNotFoundError:
                pass
