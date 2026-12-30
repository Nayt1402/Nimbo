import os
os.environ['QT_QPA_PLATFORM']='offscreen'
import main
from history import pack,unpack
from PySide6.QtTest import QTest
main.win=False
app=main.QApplication([])
p=main.Panel()
p.select_theme('night')
for i in range(5000):
    p.clip.setText(f'Запись {i}')
assert len(p.items)==5000
p.pin(4999)
p.open_panel()
app.processEvents()
assert p.rows.count()==5000 and p.rows.item(0).data()=='Запись 0'
assert len(p.rows.records.cache)<=40 and p.clock.isActive()
p.search.setText("запись 3114")
QTest.qWait(180)
assert p.rows.count()==1
p.copy_item(p.rows.item(0))
assert p.clip.text()=='Запись 3114'
p.hide()
assert not p.clock.isActive() and not p.theme_timer.isActive() and not p.rows.records.cache and not p.cards.lines
text='Пример строки 🌙 '*5000+'Искомый фрагмент'
assert isinstance(pack(text),bytes) and unpack(pack(text))==text
p.clip.setText(text)
p.open_panel()
p.search.setText("искомый фрагмент")
QTest.qWait(180)
assert p.rows.count()==1
p.copy_item(p.rows.item(0))
assert p.clip.text()==text
p.hide()
p.tray.hide()
print("PASS")
