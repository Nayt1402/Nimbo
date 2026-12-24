import os
os.environ['QT_QPA_PLATFORM']='offscreen'
import main
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage
main.win=False
a=main.QApplication([])
p=main.Panel()
p.hide_after.setChecked(False)
p.open_panel()
p.resize(352,400)
def click(n,part=0):
    r=p.rows.visualItemRect(p.rows.item(n))
    pos=p.cards.parts(r,n)[part].center()
    QTest.mouseClick(p.rows.viewport(),Qt.LeftButton,pos=pos)
    a.processEvents()
def second(n):
    pos=p.rows.visualItemRect(p.rows.item(n)).center()
    QTest.mouseDClick(p.rows.viewport(),Qt.LeftButton,pos=pos)
    QTest.mouseRelease(p.rows.viewport(),Qt.LeftButton,pos=pos)
    a.processEvents()
for v in ['https://github.com','Nimbo — история буфера','Отправить проект по английскому','Редактор кода']:
    p.clip.setText(v)
p.pin(2)
a.processEvents()
click(2)
assert p.clip.text()=='Редактор кода' and p.rows.currentRow()==2
second(2)
assert p.clip.text()=='Отправить проект по английскому' and p.isVisible()
assert len(p.items)==4
p.grab().save('preview.png')
pic=QImage('preview.png')
p.clip.setImage(pic)
p.clip.setText('new')
a.processEvents()
click(2)
assert p.clip.text()=='new'
second(2)
assert p.clip.image()==pic and p.isVisible()
click(1,2)
assert p.clip.image()==pic
p.zoom.click()
p.search.setText("github")
a.processEvents()
click(0)
assert p.clip.image()==pic
second(0)
assert p.clip.text()=='https://github.com'
p.hide_after.setChecked(True)
click(0)
assert p.isVisible()
second(0)
assert not p.isVisible()
count=len(p.items)
p.pause.trigger()
p.clip.setText("ignored")
assert len(p.items)==count
p.pause.trigger()
p.clip.setText("recorded")
assert len(p.items)==count+1
p.hide_after.setChecked(False)
print('PASS')
