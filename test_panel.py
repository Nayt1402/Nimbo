"""Run with python test_panel.py. Uses a simulated clipboard and tray."""
import os
os.environ['QT_QPA_PLATFORM']='offscreen'
import main
from PySide6.QtTest import QTest
main.win=False
app=main.QApplication([])
p=main.Panel()
click=main.QSystemTrayIcon.Trigger
p.clicked(click)
assert p.isVisible()
for i in range(10):
    p.pending_hide.start(150)
    p.clicked(click)
    assert not p.isVisible()
    p.clicked(click)
    QTest.qWait(170)
    assert p.isVisible()
p.clicked(main.QSystemTrayIcon.DoubleClick)
assert not p.isVisible()
p.clicked(main.QSystemTrayIcon.Context)
assert not p.isVisible()
p.clicked(click)
p.isActiveWindow=lambda: False
p.pending_hide.start(150)
QTest.qWait(200)
assert not p.isVisible()
print("PASS")
