import os
os.environ['QT_QPA_PLATFORM']='offscreen'
import main
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt
main.win=False
app=main.QApplication([])
p=main.Panel()
p.open_panel()
for v in ['https://github.com','Nimbo — история буфера','Отправить проект по английскому']:
    p.clip.setText(v)
app.processEvents()
def click(n,part):
    r=p.rows.visualItemRect(p.rows.item(n))
    pos=p.cards.parts(r,n)[part].center()
    QTest.mouseClick(p.rows.viewport(),Qt.LeftButton,pos=pos)
    app.processEvents()
click(1,2)
assert p.items[1][1]
click(1,1)
QTest.qWait(240)
assert p.cards.width==74
for light,file in [(False,'preview.png'),(True,'light.png')]:
    p.apply_theme(light)
    app.processEvents()
    p.grab().save(file)
click(1,3)
assert len(p.items)==2 and p.items[0][1]
p.search.setText("github")
click(0,2)
assert p.items[1][1]
click(0,1)
QTest.qWait(240)
click(0,1)
QTest.qWait(240)
assert p.cards.width==0
print("PASS")
