import os
os.environ['QT_QPA_PLATFORM']='offscreen'
from PySide6.QtTest import QTest
from PySide6.QtCore import QPoint,QSettings
from unittest.mock import patch
import main
from main import Qt,QApplication,QMessageBox
main.win=False
app=QApplication([])
QSettings.setDefaultFormat(QSettings.IniFormat)
p=main.Panel()
p.open_panel()
p.resize(352,400)
for v in ['https://github.com','Nimbo — история буфера','Отправить проект по английскому','Редактор кода']:
    p.clip.setText(v)
p.pin(2)
app.processEvents()
p.grab().save('preview.png')
p.zoom.click()
p.search.setText('проект')
app.processEvents()
assert p.rows.count()==1 and p.search.isVisible()
p.grab().save('search.png')
QTest.keyClick(p.search,Qt.Key_Escape)
assert p.search.isHidden() and p.rows.count()==4
p.resize(100,100)
app.processEvents()
assert (p.width(),p.height())==(300,320)
QTest.keyClick(p,Qt.Key_F,Qt.ControlModifier)
assert p.search.isVisible()
p.grab().save('/tmp/small.png')
p.escape()
p.resize(1000,1000)
assert p.width()==600 and p.height()<=750
p.resize(340,380)
p.move(150,100)
app.processEvents()
for x,y in [(0,1),(1,0),(1,1),(1,-1),(-1,1),(-1,-1),(-1,0),(0,-1)]:
    p.setGeometry(150,100,340,380)
    pos=QPoint(170+x*165,190+y*185)
    QTest.mousePress(p,Qt.LeftButton,pos=pos)
    QTest.mouseMove(p,pos+QPoint(x*10,y*10))
    QTest.mouseRelease(p,Qt.LeftButton,pos=pos)
    assert (p.width(),p.height())==(340+abs(x)*10,380+abs(y)*10),(x,y,p.geometry())
app.processEvents()
assert p.settings.value('panelSize')==p.size()
with patch.object(QMessageBox,'question',return_value=QMessageBox.No):
    p.clear.click()
    assert len(p.items)==4
with patch.object(QMessageBox,'question',return_value=QMessageBox.Yes):
    p.clear.click()
    assert not p.items
p.resize(352,400)
print('PASS')
