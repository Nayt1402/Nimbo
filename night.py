from math import sin,cos
from PySide6.QtGui import QLinearGradient,QColor,QPainterPath,QPen,QRadialGradient
from PySide6.QtCore import QRectF,Qt

def glass(p,w,h,t):
    p.save()
    frame=QPainterPath()
    frame.addRoundedRect(QRectF(1,1,w-2,h-2),16,16)
    p.setClipPath(frame)
    p.setPen(Qt.NoPen)
    x=w*(.46+.47*sin(.77*t))
    for cx,cy,r,c in [(x,h*(.12+.17*cos(.63*t)),w*.89,(148,104,235,114)),
                      (w-x,h*(.86+.14*sin(.85*t)),w*.81,(103,118,214,78))]:
        glow=QRadialGradient(cx,cy,r)
        glow.setColorAt(0,QColor(*c))
        glow.setColorAt(1,QColor(*c[:3],0))
        p.fillRect(QRectF(0,0,w,h),glow)
    for k in (0,1):
        p.save()
        if k:
            p.translate(w,h)
            p.rotate(180)
        a=.16+.08*sin(.88*t+k)
        path=QPainterPath()
        path.moveTo(-2,-2)
        path.lineTo(-2,h*a)
        path.cubicTo(.35*w,h*(a+.2*cos(.6*t)),.61*w,h*(a-.22*sin(.79*t)),w+2,h*(.15+.12*cos(.84*t)))
        path.lineTo(w+2,-2)
        path.closeSubpath()
        sheen=QLinearGradient(-w*.25,0,w*1.25,h*.22)
        q=.5+.3*sin(.82*t+k)
        for pos,alpha in ((0,1),(q-.19,5),(q,40),(q+.19,5),(1,1)):
            sheen.setColorAt(pos,QColor(232,227,255,alpha))
        p.fillPath(path,sheen)
        p.setPen(QPen(sheen,1.3))
        p.drawPath(path)
        p.restore()
    p.restore()
    rim=QLinearGradient(0,0,w,h)
    for pos,alpha in ((0,148),(.35,45),(.7,23),(1,98)):
        rim.setColorAt(pos,QColor(239,231,255,alpha))
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(rim,1))
    p.drawPath(frame)
