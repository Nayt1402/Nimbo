import os,sys,json,tempfile,subprocess
from pathlib import Path
from unittest.mock import patch
if len(sys.argv)==1:
    with tempfile.TemporaryDirectory() as root:
        for phase in ('write','read','delete','broken'):
            subprocess.run([sys.executable,'-B',__file__,phase,root],check=True)
    print('PASS')
    sys.exit()
phase,root=sys.argv[1:]
os.environ.update(QT_QPA_PLATFORM='offscreen',LOCALAPPDATA=root,XDG_CONFIG_HOME=root)
import main
from PySide6.QtTest import QTest
main.win=False
app=main.QApplication([])
p=main.Panel()
p.open_panel()
p.resize(300,320)
app.processEvents()
assert p.pad.x()<p.zoom.x()
p.pad.click()
app.processEvents()
b=p.book
v='Планы на завтра 🌙\n\nТест 123'
w='Вторая заметка\n'+'Я'*12000
if phase=='write':
    b.editor.setPlainText(v)
    QTest.qWait(450)
    assert json.loads(b.file.read_text('utf-8'))==[v]
    b.back.click()
    b.new.click()
    b.editor.setPlainText(w)
    p.hide()
    assert json.loads(b.file.read_text('utf-8'))==[w,v]
elif phase=='read':
    assert b.pages==[w,v]
    p.clip.setText('test')
    with patch.object(main.QMessageBox,'question',return_value=main.QMessageBox.Yes):
        p.clear_all()
    assert b.pages==[w,v] and not p.items
    b.edit(0)
    assert b.editor.toPlainText()==w
    with patch.object(main.QMessageBox,'question',return_value=main.QMessageBox.Yes):
        b.delete.click()
    assert b.pages==[v]
    b.edit(0)
    b.copy.click()
    assert p.clip.text()==v
    p.zoom.click()
    assert not p.pad.isChecked() and p.search.isVisible()
elif phase=='delete':
    assert b.pages==[v]
    b.file.write_text('broken',encoding='utf-8')
else:
    assert b.failed and b.file.read_text('utf-8')=='broken'
p.hide()
p.tray.hide()
