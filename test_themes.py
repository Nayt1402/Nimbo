import os
os.environ['QT_QPA_PLATFORM']='offscreen'
import main
from cards import preview_lines
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt
main.win=False
app=main.QApplication([])
p=main.Panel()
p.open_panel()
p.system_colors=lambda:(False,'#529dff')
p.select_theme('system')
assert p.accent=='#529dff'
p.system_colors=lambda:(True,'#0060aa')
p.refresh_theme()
assert p.light and p.accent=='#0060aa'
for key in main.THEMES:
    p.theme_actions[key].trigger()
    assert p.theme==key and p.theme_actions[key].isChecked()
    assert sum(a.isChecked() for a in p.theme_actions.values())==1
    assert p.settings.value('theme')==key
    if key!='system':
        colors=p.background_colors
        p.system_colors=lambda:(False,'#7000ff')
        p.refresh_theme()
        assert colors==p.background_colors
q=main.Panel()
assert q.theme=='mist'
q.tray.hide()
p.select_theme('system')
text='Начало текста. '+('Проверка переноса длинного текста и эмодзи 🎉. '*3000)+'Конец.'
for width in [120,221,532]:
    lines=preview_lines(text,p.rows.font(),width)
    assert len(lines)==3 and lines[0].startswith('Начало') and lines[-1].endswith('…'),lines
p.clip.setText(text)
p.clip.setText('new')
app.processEvents()
pos=p.rows.visualItemRect(p.rows.item(1)).center()
QTest.mouseClick(p.rows.viewport(),Qt.LeftButton,pos=pos)
assert p.clip.text()=='new'
QTest.mouseDClick(p.rows.viewport(),Qt.LeftButton,pos=pos)
assert p.clip.text()==text
print("PASS",len(text))
