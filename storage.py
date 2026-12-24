"""Lossless in-memory storage, no clipboard data is written to disk."""
import zlib
from PySide6.QtGui import QImage
from PySide6.QtCore import Qt

class Snapshot:
    __slots__ = ("meta","blocks","raw","size","small","dpi","scale","colors","space","labels","offset")
    def __init__(self,img):
        self.meta = img.width(),img.height(),img.format(),img.bytesPerLine()
        self.dpi = img.dotsPerMeterX(),img.dotsPerMeterY()
        self.scale = img.devicePixelRatio()
        self.colors = img.colorTable()
        self.space = img.colorSpace()
        self.offset = img.offset()
        self.labels = [(key,img.text(key)) for key in img.textKeys()]
        self.small = img.scaled(112,72,Qt.KeepAspectRatio,Qt.FastTransformation)
        self.raw = None
        self.blocks = []
        self.size = 0
        data = img.constBits()
        # Bounded scratch space and fast reconstruction, even for large images.
        for start in range(0,len(data),262144):
            part = zlib.compress(data[start:start+262144],1)
            self.blocks.append(part)
            self.size += len(part)
            if (self.size >= len(data)*0.90 or
                (start == 0 and len(part)>255000)):
                self.blocks = []
                self.raw = QImage(img)
                self.size = len(data)
                break

    def __eq__(self,other):
        if not isinstance(other,Snapshot) or self.meta != other.meta:
            return False
        return (self.blocks == other.blocks and self.colors == other.colors
                and self.raw == other.raw)

    def restore(self):
        if self.raw is not None:
            return QImage(self.raw)
        w,h,fmt,stride = self.meta
        out = QImage(w,h,fmt)
        if out.isNull():
            raise MemoryError("image allocation")
        bits = out.bits()
        if stride == out.bytesPerLine():
            for n,chunk in enumerate(self.blocks):
                data = zlib.decompress(chunk)
                pos = n*262144
                bits[pos:pos+len(data)] = data
        else:
            data = b''.join(map(zlib.decompress,self.blocks))
            step = out.bytesPerLine()
            count = min(step,stride)
            for y in range(h):
                bits[y*step:y*step+count] = data[y*stride:y*stride+count]
        if self.colors:
            out.setColorTable(self.colors)
        out.setDevicePixelRatio(self.scale)
        out.setDotsPerMeterX(self.dpi[0])
        out.setDotsPerMeterY(self.dpi[1])
        out.setOffset(self.offset)
        if self.space.isValid():
            out.setColorSpace(self.space)
        for k,v in self.labels:
            out.setText(k,v)
        return out
