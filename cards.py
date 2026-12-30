"""One animated action area shared by the visible clipboard cards."""
from PySide6.QtCore import Qt, QRect, QVariantAnimation, QEasingCurve, QEvent
from PySide6.QtGui import QPainter, QPen, QColor, QPolygonF
from PySide6.QtCore import QPointF
from PySide6.QtGui import QTextLayout, QTextOption, QFontMetrics

def preview_lines(text,font,width):
    # Qt uses UTF-16 offsets. Keep glyphs intact when slicing emoji.
    text = text[:4096]
    raw = text.encode("utf-16-le")
    layout = QTextLayout(text,font)
    opt = QTextOption()
    opt.setWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
    layout.setTextOption(opt)
    metrics = QFontMetrics(font)
    layout.beginLayout()
    lines = []
    for n in range(3):
        line = layout.createLine()
        if not line.isValid():
            break
        line.setLineWidth(width)
        start = 2*line.textStart()
        end = start+2*line.textLength()
        part = raw[start:end].decode("utf-16-le").rstrip()
        if n == 2 and end < len(raw):
            part = metrics.elidedText(raw[start:].decode("utf-16-le"),Qt.ElideRight,width)
        lines.append(part)
    layout.endLayout()
    return lines

from PySide6.QtWidgets import QStyledItemDelegate, QStyle, QToolTip

class Cards(QStyledItemDelegate):
    def __init__(self, panel):
        super().__init__(panel.rows)
        self.panel = panel
        self.view = panel.rows
        self.view.viewport().installEventFilter(self)
        self.view.setMouseTracking(True)
        self.anim = QVariantAnimation(self)
        self.anim.setDuration(170)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.valueChanged.connect(self.slide)
        self.reset()

    def sizeHint(self,option,index):
        from PySide6.QtCore import QSize
        return QSize(100,max(76,3*self.view.fontMetrics().height()+24))

    def reset(self):
        self.lines={}
        self.anim.stop()
        self.active = -1
        self.width = 0
        self.pressed = None
        self.view.viewport().update()

    def slide(self, value):
        self.width = int(value)
        self.view.viewport().update()

    def toggle(self, row):
        closing = self.active == row and self.anim.endValue() == 74
        self.anim.stop()
        if self.active != row:
            self.width = 0
        self.active = row
        self.anim.setStartValue(self.width)
        self.anim.setEndValue(0 if closing else 74)
        self.anim.start()

    def parts(self, rect, row):
        width = self.width if self.active == row else 0
        box = rect.adjusted(1,3,-1-width,-3)
        return (box, QRect(box.right()-38,box.top()+1,38,36),
                QRect(box.right()-38,box.bottom()-36,38,36),
                QRect(box.right()+7,box.top(),max(0,width-6),box.height()))

    def eventFilter(self, obj, e):
        if e.type() not in (QEvent.MouseButtonPress, QEvent.MouseButtonRelease,
                            QEvent.MouseButtonDblClick, QEvent.ToolTip):
            return False
        pos = e.pos()
        index = self.view.indexAt(pos)
        if not index.isValid():
            self.pressed = None
            return False
        i = index.data(Qt.UserRole)
        box, dots, pin, trash = self.parts(self.view.visualRect(index),index.row())
        action = 'dots' if dots.contains(pos) else 'pin' if pin.contains(pos) else 'trash' if trash.contains(pos) else None
        if e.type() == QEvent.ToolTip:
            if action:
                text = {'dots':'Действия', 'pin':'Открепить' if self.panel.items[i][1] else 'Закрепить',
                        'trash':'Удалить эту запись'}[action]
                QToolTip.showText(e.globalPos(),text,obj)
                return True
            return False
        if e.button() != Qt.LeftButton:
            return False
        if e.type() == QEvent.MouseButtonRelease:
            pressed, self.pressed = self.pressed, None
            if action and pressed == (i,action):
                if action == 'dots':
                    self.toggle(index.row())
                elif action == 'pin':
                    self.panel.pin(i)
                elif trash.width() >= 65:
                    self.panel.remove(i)
            return bool(pressed or action)
        self.pressed = (i,action) if action else None
        if not action and self.width:
            self.reset()
        return bool(action)

    def paint(self,p,opt,index):
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        light = self.panel.light
        ink = QColor('#202020' if light else '#f7f7f7')
        accent = QColor(self.panel.accent)
        box,dots,pin,trash = self.parts(opt.rect,index.row())
        chosen = opt.state & QStyle.State_Selected
        p.setPen(QPen(accent if chosen else QColor(128,128,128,50),1))
        if self.panel.theme=="night":
            p.setBrush(QColor(241,232,255,32 if chosen else 24 if opt.state & QStyle.State_MouseOver else 14))
            p.setPen(QPen(QColor(220,193,255,184) if chosen else QColor(246,236,255,46),1))
        else:
            p.setBrush(QColor(self.panel.card_color))
        p.drawRoundedRect(box,9,9)
        p.setPen(ink)
        area = box.adjusted(13,8,-43,-8)
        p.save()
        p.setClipRect(area)
        if index.data(Qt.DecorationRole):
            index.data(Qt.DecorationRole).paint(p,area,Qt.AlignLeft|Qt.AlignVCenter)
        else:
            p.setFont(opt.font)
            key=(index.row(),area.width(),opt.font.key())
            if key not in self.lines:
                if len(self.lines)>=32:
                    self.lines.clear()
                self.lines[key]=preview_lines(index.data(),opt.font,area.width()-1)
            lines=self.lines[key]
            h = p.fontMetrics().height()
            y = area.top()+max(0,(area.height()-len(lines)*h)//2)
            for line in lines:
                p.drawText(area.left(),y+p.fontMetrics().ascent(),line)
                y += h
        p.restore()
        p.setBrush(ink)
        p.setPen(Qt.NoPen)
        for dx in (-5,0,5):
            p.drawEllipse(QPointF(dots.center())+QPointF(dx,0),1.25,1.25)
        pinned = self.panel.items[index.data(Qt.UserRole)][1]
        p.save()
        p.translate(pin.center())
        p.rotate(42)
        p.setPen(QPen(accent if pinned else ink,1.4))
        p.setBrush(accent if pinned else Qt.NoBrush)
        p.drawPolygon(QPolygonF([QPointF(x,y) for x,y in [(-5,-7),(5,-7),(3,-5),(3,0),(6,3),(-6,3),(-3,0),(-3,-5)]]))
        p.drawLine(0,3,0,9)
        p.restore()
        if trash.width()>1:
            p.setClipRect(trash)
            p.setBrush(QColor(255,255,255,170 if light else 25))
            p.setPen(QPen(ink,1.4))
            p.drawRoundedRect(trash.adjusted(1,1,-1,-1),8,8)
            p.translate(trash.center())
            p.drawRoundedRect(-6,-5,12,14,2,2)
            for x in (-2,2):
                p.drawLine(x,-2,x,6)
            p.drawLine(-8,-5,8,-5)
            p.drawLine(-3,-8,3,-8)
        p.restore()
