"""Small in-memory records. No persistent clipboard database."""
import zlib
from collections import OrderedDict
from PySide6.QtCore import QAbstractListModel, QModelIndex, QSize, Qt, QTimer
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QListView
from storage import Snapshot
from time import perf_counter

def pack(value):
    if len(value)<512:
        return value
    data=zlib.compress(value.encode('utf-8','surrogatepass'),1)
    return data if len(data)+32 < value.__sizeof__() else value

def unpack(value):
    if isinstance(value,bytes):
        return zlib.decompress(value).decode('utf-8','surrogatepass')
    return value

def label(value):
    if isinstance(value,Snapshot):
        return f"Изображение {value.meta[0]} × {value.meta[1]}"
    return unpack(value)

class HistoryModel(QAbstractListModel):
    def __init__(self,view):
        super().__init__(view)
        self.order=[]
        self.entries=[]
        self.cache=OrderedDict()

    def rebuild(self,items,query):
        self.beginResetModel()
        self.entries=items
        self.cache.clear()
        front,normal=[],[]
        for i,(v,pinned) in enumerate(items):
            if not query or query in label(v).casefold():
                (front if pinned else normal).append(i)
        front.extend(normal)
        self.order=front
        self.endResetModel()

    def rowCount(self,parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.order)

    def data(self,index,role=Qt.DisplayRole):
        if not index.isValid() or index.row()>=len(self.order):
            return None
        i=self.order[index.row()]
        if role==Qt.UserRole:
            return i
        if role not in (Qt.DisplayRole,Qt.DecorationRole) or i>=len(self.entries):
            return None
        val=self.entries[i][0]
        if role==Qt.DecorationRole and not isinstance(val,Snapshot):
            return None
        key=(i,int(role))
        if key not in self.cache:
            if role==Qt.DecorationRole:
                result=QIcon(QPixmap.fromImage(val.small))
            else:
                result=" ".join(label(val)[:4096].split())[:1024]
            self.cache[key]=result
            if len(self.cache)>40:
                self.cache.popitem(last=False)
        return self.cache[key]

class HistoryView(QListView):
    def __init__(self):
        super().__init__()
        self.records=HistoryModel(self)
        self.setModel(self.records)
        self.setUniformItemSizes(True)
        self.setVerticalScrollMode(QListView.ScrollPerPixel)
        self.setEditTriggers(QListView.NoEditTriggers)
        self.glide=QTimer(self)
        self.glide.setTimerType(Qt.PreciseTimer)
        self.glide.timeout.connect(self.step)

    def wheelEvent(self,e):
        if not e.angleDelta().y() or e.pixelDelta().y():
            self.glide.stop()
            return super().wheelEvent(e)
        bar=self.verticalScrollBar()
        if not self.glide.isActive():
            self.goal=bar.value()
            self.last=perf_counter()
            self.glide.start(frame_ms(self))
        self.goal=max(0,min(bar.maximum(),self.goal-e.angleDelta().y()*.72))
        e.accept()

    def step(self):
        bar=self.verticalScrollBar()
        now=perf_counter()
        if bar.isSliderDown() or not self.isVisible():
            self.glide.stop()
            return
        d=self.goal-bar.value()
        shift=d*(1-2**(-23*(now-self.last)))
        self.last=now
        if abs(d)<2 or self.goal>bar.maximum():
            bar.setValue(round(self.goal))
            self.glide.stop()
        else:
            bar.setValue(bar.value()+(max(1,round(shift)) if d>0 else min(-1,round(shift))))

    def rebuild(self,items,query):
        self.glide.stop()
        self.records.rebuild(items,query)
        self.setCurrentIndex(self.item(0))
        self.scrollToTop()

    def clear(self): self.rebuild([],'')
    def item(self,n): return self.records.index(n,0)
    def visualItemRect(self,index): return self.visualRect(index)
    def count(self): return self.records.rowCount()
    def currentRow(self): return self.currentIndex().row()
    def currentItem(self): return self.currentIndex() if self.currentIndex().isValid() else None

def frame_ms(widget):
    hz=widget.screen().refreshRate() or 60
    return max(7,round(1000/min(144,max(60,hz))))
