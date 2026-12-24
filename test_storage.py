import os
os.environ['QT_QPA_PLATFORM']='offscreen'
from storage import Snapshot,QImage
import main
main.win=False
app=main.QApplication([])
p=main.Panel()
for fmt in [QImage.Format_ARGB32, QImage.Format_RGB32, QImage.Format_RGBA8888, QImage.Format_RGB888]:
    img=QImage(1919,1080,fmt)
    img.fill(0x80554433)
    img.setPixel(11,10,0x90432111)
    snap=Snapshot(img)
    assert snap.restore()==img and snap.size < img.sizeInBytes()/5
    assert snap == Snapshot(img)
img=QImage(512,512,QImage.Format_ARGB32)
img.bits()[:]=os.urandom(img.sizeInBytes())
s=Snapshot(img)
assert s.raw is not None and s.restore()==img
for n in range(110):
    img=QImage(128,96,QImage.Format_ARGB32)
    img.fill(0xff000000+n)
    p.clip.setImage(img)
assert len(p.items)==100
p.open_panel()
app.processEvents()
assert p.rows.count()==100
p.hide()
assert p.rows.count()==0 and len(p.items)==100
p.open_panel()
assert p.rows.count()==100
print('PASS')
