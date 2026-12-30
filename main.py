"""Nimbo — локальная история буфера на время работы приложения."""
import sys
from time import perf_counter
from history import HistoryView,pack,unpack
from night import glass
import ctypes
import startup
from storage import Snapshot
from PySide6.QtGui import QActionGroup, QPalette
THEMES = {"system":"Как в Windows", "night":"NightFlow", "graphite":"Графит", "ice":"Синий лёд",
          "obsidian":"Обсидиан", "mist":"Светлый туман"}

from PySide6.QtCore import QRect
from cards import Cards
from PySide6.QtGui import QColor, QLinearGradient, QPen
from PySide6.QtCore import QSettings
from PySide6.QtGui import QPixmapCache, QPainterPath
from PySide6.QtGui import QPainter

from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QSize, QLockFile, QDir
from PySide6.QtGui import QIcon, QCursor, QPixmap, QImage, QShortcut
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QListWidget, QListWidgetItem, QLineEdit, QLabel, QMenu,
    QSystemTrayIcon, QMessageBox)

win = sys.platform == 'win32'
if win:
    user = ctypes.windll.user32


class Panel(QWidget):
    def __init__(self):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.settings = QSettings("Nimbo", "Clipboard")
        self.setMouseTracking(True)
        self.drag = None
        self.setMinimumSize(300,320)
        self.setMaximumSize(600,750)
        self.resize(self.settings.value("panelSize",QSize(352,400),type=QSize))
        # Windows can send deactivation before the tray click arrives.
        self.pending_hide = QTimer(self)
        self.pending_hide.setSingleShot(True)
        self.pending_hide.timeout.connect(self.hide_if_inactive)
        self.items = []
        self.own_sequence = None
        self.busy = False
        self.clip = QApplication.clipboard()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12,10,12,11)
        layout.setSpacing(6)
        top = QHBoxLayout()
        top.setSpacing(2)
        title = self.title = QLabel("Nimbo")
        title.setMinimumWidth(0)
        title.setObjectName("title")
        top.addWidget(title,1)
        self.book=None
        self.pad=QPushButton()
        self.pad.setCheckable(True)
        self.pad.setAccessibleName("Заметки")
        self.pad.setToolTip("Заметки (Ctrl+J)")
        self.pad.setObjectName("glyph")
        self.pad.setFixedSize(30,30)
        top.addWidget(self.pad)
        self.pad.toggled.connect(self.note_mode)
        self.zoom = QPushButton()
        self.zoom.setCheckable(True)
        self.zoom.setToolTip("Поиск по истории (Ctrl+F)")
        self.zoom.setAccessibleName("Поиск")
        self.zoom.setFixedSize(30,30)
        self.zoom.setObjectName("glyph")
        top.addWidget(self.zoom)
        self.clear = QPushButton("Очистить всё")
        self.clear.clicked.connect(self.clear_all)
        top.addWidget(self.clear)
        close = QPushButton("×")
        close.setFixedSize(30,30)
        close.setObjectName("glyph")
        close.clicked.connect(self.hide)
        top.addWidget(close)
        layout.addLayout(top)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск по истории")
        self.filter_delay=QTimer(self)
        self.filter_delay.setSingleShot(True)
        self.filter_delay.timeout.connect(self.render)
        self.search.textChanged.connect(self.query_changed)
        self.search.setClearButtonEnabled(True)
        self.search.hide()
        self.zoom.toggled.connect(self.search_mode)
        layout.addWidget(self.search)
        self.rows = HistoryView()
        self.clock=QTimer(self)
        self.clock.setTimerType(Qt.PreciseTimer)
        self.clock.setSingleShot(True)
        self.clock.timeout.connect(self.frame)
        self.started=perf_counter()
        self.cards = Cards(self)
        self.rows.setItemDelegate(self.cards)
        self.rows.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.rows.setIconSize(QSize(85,55))
        self.rows.doubleClicked.connect(self.copy_item)
        self.rows.clicked.connect(self.selected_only)
        layout.addWidget(self.rows)
        self.tip = QLabel()
        self.tip.setObjectName("tip")
        bottom = QHBoxLayout()
        bottom.setSpacing(5)
        bottom.addWidget(self.tip,1)
        self.feedback = QTimer(self)
        self.feedback.setSingleShot(True)
        self.feedback.timeout.connect(self.reset_tip)
        self.tip.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        layout.addLayout(bottom)
        self.body=layout
        QShortcut("Ctrl+J",self,activated=self.pad.toggle)
        QApplication.instance().aboutToQuit.connect(self.flush_notes)
        QShortcut('Esc',self,activated=self.escape)
        QShortcut('Ctrl+F',self,activated=lambda:self.search_mode(True))
        self.tray = QSystemTrayIcon(self)
        self.theme = self.settings.value("theme","night")
        if self.theme not in THEMES:
            self.theme = "system"
        self.light = None
        self.refresh_theme()
        self.menu = QMenu(self)
        self.menu.addAction("Открыть",self.open_panel)
        if win:
            self.menu.addAction("Память и PID",self.show_usage)
            self.autorun = self.menu.addAction("Автозапуск с Windows")
            self.autorun.setCheckable(True)
            self.autorun.setChecked(startup.registered())
            self.autorun.triggered.connect(self.set_startup)
            self.menu.addAction("Параметры панели задач",self.taskbar)
        self.pause = self.menu.addAction("Приостановить запись истории")
        self.pause.setCheckable(True)
        self.pause.toggled.connect(self.toggle)
        self.hide_after = self.menu.addAction("Скрывать после копирования")
        self.hide_after.setCheckable(True)
        self.hide_after.setChecked(self.settings.value("hideAfterCopy",False,type=bool))
        self.hide_after.toggled.connect(lambda flag:self.settings.setValue("hideAfterCopy",flag))
        themes = self.menu.addMenu("Тема")
        self.theme_group = QActionGroup(self)
        self.theme_actions = {}
        for key,label in THEMES.items():
            action = themes.addAction(label)
            action.setCheckable(True)
            self.theme_group.addAction(action)
            action.setChecked(key == self.theme)
            action.triggered.connect(lambda checked,k=key:self.select_theme(k))
            self.theme_actions[key] = action
            if key == "system":
                themes.addSeparator()
        icons = self.menu.addMenu("Значок")
        icons.addAction("Облако",lambda: self.choose("cloud"))
        icons.addAction("Планшет",lambda: self.choose("board"))
        self.menu.addAction("Очистить историю Nimbo",self.clear_all)
        self.menu.addAction("Выход",QApplication.quit)
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self.clicked)
        self.tray.show()
        self.clip.dataChanged.connect(self.capture)


        self.theme_timer = QTimer(self)
        self.theme_timer.timeout.connect(self.refresh_theme)
        QPixmapCache.setCacheLimit(512)
        self.toggle(False)

    def flush_notes(self):
        if self.book is not None:
            self.book.save()

    def note_mode(self,on):
        if on and self.book is None:
            from notes import Notebook
            self.book=Notebook(self)
            self.body.insertWidget(3,self.book,1)
        if self.book is None:
            return
        if on:
            self.zoom.setChecked(False)
            self.filter_delay.stop()
            self.cards.reset()
            self.rows.clear()
        else:
            self.flush_notes()
        self.book.setVisible(on)
        self.title.setText("Заметки" if on else "Nimbo")
        for w in (self.rows,self.tip,self.clear):
            w.setVisible(not on)
        self.zoom.setToolTip("Поиск по истории (Ctrl+F)")
        if on:
            if self.book.current is None:
                if not self.book.pages and not self.book.failed:
                    self.book.create()
                else:
                    self.book.overview()
            else:
                self.book.editor.setFocus()
        else:
            self.render()
            self.rows.setFocus()

    def search_mode(self, enabled):
        if enabled and self.pad.isChecked():
            self.pad.setChecked(False)
        if self.zoom.isChecked() != enabled:
            self.zoom.setChecked(enabled)
            return
        self.search.setVisible(enabled)
        if enabled:
            self.search.setFocus()
            self.search.selectAll()
        else:
            self.search.clear()
            self.rows.setFocus()

    def escape(self):
        if self.pad.isChecked():
            if self.book.current is not None:
                self.book.overview()
            else:
                self.pad.setChecked(False)
        elif self.zoom.isChecked():
            self.zoom.setChecked(False)
        else:
            self.hide()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.settings.setValue("panelSize",event.size())

    def edges(self,pos):
        x,y = pos.x(),pos.y()
        w,h = self.width(),self.height()
        near = 17 if min(x,w-x)<17 and min(y,h-y)<17 else 9
        return (-1 if x<near else 1 if x>=w-near else 0,
                -1 if y<near else 1 if y>=h-near else 0)

    def mousePressEvent(self,event):
        x,y = self.edges(event.position())
        if event.button()==Qt.LeftButton and (x or y):
            self.drag = (x,y,event.globalPosition().toPoint(),self.geometry())
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self,event):
        if not self.drag:
            x,y = self.edges(event.position())
            shape = (Qt.SizeFDiagCursor if x*y>0 else Qt.SizeBDiagCursor if x*y<0
                     else Qt.SizeHorCursor if x else Qt.SizeVerCursor if y else Qt.ArrowCursor)
            self.setCursor(shape)
            return
        x,y,start,r = self.drag
        delta = event.globalPosition().toPoint()-start
        area = self.screen().availableGeometry()
        maxw = area.right()-r.left()+1 if x>0 else r.right()-area.left()+1
        maxh = area.bottom()-r.top()+1 if y>0 else r.bottom()-area.top()+1
        w = max(self.minimumWidth(),min(self.maximumWidth(),maxw,r.width()+x*delta.x()))
        h = max(self.minimumHeight(),min(self.maximumHeight(),maxh,r.height()+y*delta.y()))
        self.setGeometry(r.right()-w+1 if x<0 else r.left(),
                         r.bottom()-h+1 if y<0 else r.top(),w,h)

    def mouseReleaseEvent(self,event):
        self.drag = None
        self.unsetCursor()

    def show_usage(self):
        import os
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_ = [("cb",wintypes.DWORD),("faults",wintypes.DWORD),
                        ("peak",ctypes.c_size_t),("working",ctypes.c_size_t),
                        ("other",ctypes.c_size_t*6)]
        info = Counters()
        info.cb = ctypes.sizeof(info)
        ok = ctypes.windll.psapi.GetProcessMemoryInfo(
            ctypes.c_void_p(-1),ctypes.byref(info),info.cb)
        value = f"{info.working/1048576:.1f} МБ" if ok else "нет данных"
        pics = sum(v.size + v.small.sizeInBytes() for v,_ in self.items if isinstance(v,Snapshot))
        texts=sum(sys.getsizeof(v) for v,_ in self.items if isinstance(v,(str,bytes)))
        QMessageBox.information(None,"Nimbo • Память",
            f"Процесс {Path(sys.executable).name}   ·   PID {os.getpid()}\n"
            f"Рабочий набор — {value}\nИзображения в истории — {pics/1048576:.2f} МБ\nТекст в истории — {texts/1048576:.2f} МБ\nЗаписей в истории — {len(self.items)}")

    def taskbar(self):
        import os
        os.startfile("ms-settings:taskbar")

    def set_startup(self, enabled):
        try:
            startup.register(enabled)
            self.settings.setValue("startupConfigured",True)
        except OSError as error:
            QMessageBox.warning(self,"Nimbo",str(error))
        self.autorun.setChecked(startup.registered())

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        gradient = QLinearGradient(0,0,self.width(),self.height())
        for pos,color in enumerate(self.background_colors):
            tint = QColor(color)
            tint.setAlpha(247 if pos == 0 else 240)
            gradient.setColorAt(pos,tint)
        painter.setPen(QPen(QColor(0,0,0,45) if self.light else QColor(255,255,255,50),1))
        painter.setBrush(gradient)
        painter.drawRoundedRect(self.rect().adjusted(1,1,-1,-1),16,16)
        if self.theme=="night":
            glass(painter,self.width(),self.height(),perf_counter()-self.started)
        painter.end()

    def motion(self):
        if self.theme=="night" and self.isVisible():
            self.next_frame=perf_counter()
            self.frame()
        else:
            self.clock.stop()

    def frame(self):
        if not self.isVisible() or self.theme!="night":
            return
        now=perf_counter()
        hz=min(144,max(60,self.screen().refreshRate() or 60))
        self.next_frame=max(self.next_frame+1/hz,now+0.5/hz)
        self.update()
        self.clock.start(max(1,round((self.next_frame-now)*1000)))

    def showEvent(self,event):
        super().showEvent(event)
        self.theme_timer.start(6000)
        self.motion()

    def choose(self, shape):
        self.settings.setValue("shape",shape)
        self.light = None
        self.refresh_theme()

    def select_theme(self,key):
        self.theme = key
        self.settings.setValue("theme",key)
        self.theme_actions[key].setChecked(True)
        self.light = None
        self.refresh_theme()

    def system_colors(self):
        light = False
        accent = QApplication.palette().color(QPalette.Accent)
        if win:
            import winreg
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k:
                    light = bool(winreg.QueryValueEx(k,"SystemUsesLightTheme")[0])
            except OSError:
                pass
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r"Software\Microsoft\Windows\DWM") as k:
                    v = winreg.QueryValueEx(k,"AccentColor")[0]
                    accent = QColor(v & 255,(v>>8)&255,(v>>16)&255)
            except OSError:
                pass
        return light,accent.name()

    def refresh_theme(self):
        state = self.system_colors()
        if self.light is None or self.system_state != state:
            self.system_state = state
            self.apply_theme(state[0] if self.theme=="system" else self.theme=="mist")

    def apply_theme(self, light):
        self.motion()
        self.light = light
        fg = "#17191c" if light else "#f7f7fa"
        muted = "#4a515e" if light else "#c4c9d1"
        preset = {
            "night":("#221932","#080912","#302940","#dcc5ff"),
            "graphite":("#292929","#1e1e1e","#383838","#ededed"),
            "ice":("#244e78","#0b213a","#32567a","#91e4ff"),
            "obsidian":("#101116","#050609","#1c1e26","#dabaff"),
            "mist":("#edf5ff","#cddff4","#f8fbff","#0868ca")}
        if self.theme in preset:
            bg,end,card,accent = preset[self.theme]
        else:
            c = QColor(self.system_state[1])
            def mix(base,weight):
                return QColor(*[round(b*(1-weight)+a*weight) for a,b in
                                zip(c.getRgb()[:3],QColor(base).getRgb()[:3])]).name()
            bg = mix("#f4f6fb" if light else "#26282c",0.15)
            end = mix("#edf0f5" if light else "#17191d",0.05)
            card = mix("#ffffff" if light else "#34363b",0.07)
            accent = c.name()
            if light and c.lightness()>145:
                accent = mix("#000000",0.58)
            elif not light and c.lightness()<145:
                accent = mix("#ffffff",0.58)
        self.background_colors = (bg,end)
        self.card_color,self.accent = card,accent
        hover = QColor(card).darker(106).name() if light else QColor(card).lighter(130).name()
        selected = card
        shape = "board" if self.settings.value("shape","board") == "board" else "cloud"
        tray_color = QColor("#222222" if self.system_state[0] else "#fafafa")
        icon = QIcon()
        for size in (16,20,24,32,48,64):
            pix = QPixmap(size,size)
            pix.fill(Qt.transparent)
            painter = QPainter(pix)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.scale(size/32,size/32)
            painter.setPen(QPen(tray_color,2.5,Qt.SolidLine,Qt.RoundCap))
            if shape == "board":
                painter.drawRoundedRect(5,6,22,23,3,3)
                painter.setBrush(tray_color)
                painter.drawRoundedRect(11,3,10,5,2,2)
                painter.drawLine(11,15,21,15)
                painter.drawLine(11,21,18,21)
            else:
                path = QPainterPath()
                path.moveTo(8,26)
                path.cubicTo(-1,26,-1,13,7,12)
                path.cubicTo(9,1,24,3,25,14)
                path.cubicTo(33,14,33,26,25,26)
                path.closeSubpath()
                painter.fillPath(path,tray_color)
            painter.end()
            icon.addPixmap(pix)
        glass = QPixmap(36,36)
        glass.fill(Qt.transparent)
        painter = QPainter(glass)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(fg),3,Qt.SolidLine,Qt.RoundCap))
        painter.drawEllipse(4,4,19,19)
        painter.drawLine(21,21,31,31)
        painter.end()
        page=QPixmap(40,40)
        page.fill(Qt.transparent)
        pen=QPainter(page)
        pen.setRenderHint(QPainter.Antialiasing)
        pen.setPen(QPen(QColor(fg),2.8,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
        outline=QPainterPath()
        outline.moveTo(10,4)
        outline.lineTo(30,4)
        outline.quadTo(35,4,35,9)
        outline.lineTo(35,25)
        outline.lineTo(24,36)
        outline.lineTo(10,36)
        outline.quadTo(5,36,5,31)
        outline.lineTo(5,9)
        outline.quadTo(5,4,10,4)
        outline.moveTo(24,35)
        outline.lineTo(24,29)
        outline.quadTo(24,25,28,25)
        outline.lineTo(34,25)
        pen.drawPath(outline)
        pen.drawLine(12,13,28,13)
        pen.drawLine(12,20,22,20)
        pen.end()
        self.pad.setIcon(QIcon(page))
        self.pad.setIconSize(QSize(19,19))
        self.zoom.setIcon(QIcon(glass))
        self.zoom.setIconSize(QSize(17,17))
        self.tray.setIcon(icon)
        self.setWindowIcon(icon)
        font = "Segoe UI"

        ink = "white" if light else "#132333"
        surface = "rgba(255,255,255,185)" if light else "rgba(255,255,255,16)"
        edge = "rgba(0,0,0,18)" if light else "rgba(255,255,255,23)"
        self.setStyleSheet(f"""
            QWidget {{background:transparent;color:{fg};font:10.5pt '{font}'}}
            QMenu {{background:{bg};padding:5px}}
            QMenu::item {{padding:7px 23px;border-radius:5px}}
            QPushButton,QLineEdit {{background:{surface};border:1px solid {edge};border-radius:8px;padding:8px}}
            QPushButton {{font-size:9pt;padding:6px 7px;border-radius:6px}}
            QPushButton#glyph {{background:transparent;padding:0;border:none;font-size:14pt}}
            QPushButton#glyph:hover,QPushButton#glyph:checked {{background:{surface}}}
            QPushButton:hover,QMenu::item:selected {{background:{hover}}}
            QPushButton#primary {{background:{accent};color:{ink};font-weight:600}}
            QLineEdit {{padding:9px 12px;border-bottom:2px solid {muted}}}
            QLineEdit:focus {{border-bottom:2px solid {accent}}}
            QPlainTextEdit {{background:{surface};border:1px solid {edge};border-radius:11px;padding:8px;selection-background-color:{accent};selection-color:{ink};font-size:11pt}}
            QPlainTextEdit:focus {{border:1px solid {accent}}}
            QListView {{border:none;outline:0}}
            QListWidget::item {{background:{surface};border:1px solid {edge};border-radius:10px;padding:14px;margin:3px 0px}}
            QListWidget::item:hover {{background:{hover}}}
            QListWidget::item:selected {{background:{selected};color:{fg};border-left:3px solid {accent}}}
            QLabel#title {{font-size:13pt;font-weight:600}}
            QLabel#tip {{color:{muted};font-size:9pt}}
            QScrollBar:vertical {{width:6px;background:transparent}}
            QScrollBar::handle:vertical {{background:{muted};min-height:20px;border-radius:3px}}
            QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {{height:0}}
        """)
        self.update()



    def clicked(self, reason):
        if reason not in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            return
        self.pending_hide.stop()
        if self.isVisible():
            self.hide()
        else:
            self.open_panel()

    def hide_if_inactive(self):
        if not self.isVisible() or self.isActiveWindow() or QApplication.activeModalWidget():
            return
        if win and user.GetAsyncKeyState(1) & 0x8000 and self.tray.geometry().contains(QCursor.pos()):
            self.pending_hide.start(60)
            return
        self.hide()

    def open_panel(self):
        self.pending_hide.stop()
        self.refresh_theme()
        area = (QApplication.screenAt(QCursor.pos()) or QApplication.primaryScreen()).availableGeometry()
        self.setMaximumSize(max(300,min(600,area.width()-24)),max(320,min(750,area.height()-24)))
        self.zoom.setChecked(False)
        self.move(area.right()-self.width()-10,area.bottom()-self.height()-10)
        self.search.clear()
        self.pad.setChecked(False)
        self.render()
        self.show()
        self.raise_()
        self.activateWindow()
        self.rows.setFocus()

    def hideEvent(self,event):
        self.flush_notes()
        self.clock.stop()
        self.filter_delay.stop()
        self.theme_timer.stop()
        super().hideEvent(event)
        self.cards.reset()
        self.rows.clear()
        QPixmapCache.clear()

    def changeEvent(self,event):
        super().changeEvent(event)
        if event.type() == event.Type.ActivationChange and hasattr(self, "pending_hide"):
            if self.isActiveWindow():
                self.pending_hide.stop()
            elif self.isVisible():
                self.pending_hide.start(150)

    def toggle(self,paused):
        self.tray.setToolTip("Nimbo • " + ("пауза" if paused else "история включена"))
        if self.isVisible():
            self.render()

    def capture(self):
        if self.pause.isChecked() or self.busy:
            return
        if win and self.own_sequence and user.GetClipboardSequenceNumber() == self.own_sequence:
            return
        data = self.clip.mimeData()
        if data is None:
            return
        if data.hasImage():
            value = self.clip.image()
            if value.isNull() or value.sizeInBytes() > 16000000:
                return
            value = Snapshot(value)
        elif data.hasText():
            value = data.text()
            if not value.strip() or len(value)>200000:
                return
            value=pack(value)
        else:
            return
        entry = next((e for e in self.items if e[0] == value),None)
        if entry:
            self.items.remove(entry)
        self.items.insert(0,entry or [value,False])
        if isinstance(value,Snapshot):
            size=sum(v.size+v.small.sizeInBytes() for v,_ in self.items if isinstance(v,Snapshot))
            for i in range(len(self.items)-1,-1,-1):
                if size<=24000000:
                    break
                pic,pinned=self.items[i]
                if not pinned and isinstance(pic,Snapshot):
                    size-=pic.size+pic.small.sizeInBytes()
                    self.items.pop(i)
        if self.isVisible():
            self.render()

    def query_changed(self,query):
        if len(self.items)>500 and query:
            self.filter_delay.start(110)
        else:
            self.render()

    def render(self):
        self.filter_delay.stop()
        if self.pad.isChecked():
            return
        self.clear.setEnabled(bool(self.items))
        self.cards.reset()
        self.rows.rebuild(self.items,self.search.text().casefold())
        self.feedback.stop()
        self.reset_tip()

    def reset_tip(self):
        query = self.search.text()
        self.tip.setText("На паузе" if self.pause.isChecked() else
                         "Пока пусто" if not self.items else
                         f"Найдено {self.rows.count()}" if query else f"Записей   {len(self.items)}")

    def current(self):
        row = self.rows.currentItem()
        return row.data(Qt.UserRole) if row else None

    def pin(self,i):
        self.items[i][1] = not self.items[i][1]
        self.render()

    def remove(self,i):
        self.items.pop(i)
        self.render()

    def clear_all(self):
        if not self.items:
            return
        if QMessageBox.question(self,"Nimbo","Очистить историю буфера, включая закреплённые записи? Заметки останутся.",
                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) == QMessageBox.Yes:
            self.items.clear()
            self.render()

    def selected_only(self, row):
        self.feedback.stop()
        self.reset_tip()

    def copy_item(self,row=None):
        i = row.data(Qt.UserRole) if row is not None else self.current()
        if i is None or self.busy or not 0 <= i < len(self.items):
            return
        value = unpack(self.items[i][0])
        self.busy = True
        try:
            if isinstance(value,str):
                self.clip.setText(value)
                ok = self.clip.text() == value
            else:
                value = value.restore()
                self.clip.setImage(value)
                ok = self.clip.ownsClipboard() or self.clip.image() == value
            if win and ok:
                self.own_sequence = user.GetClipboardSequenceNumber()
        finally:
            self.busy = False
        self.tip.setText("✓  Скопировано" if ok else "Повторите копирование")
        self.feedback.start(1400)
        if ok and self.hide_after.isChecked():
            self.hide()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    lock = QLockFile(QDir.tempPath()+'/nimbo-clipboard.lock')
    silent = "--background" in sys.argv
    if not lock.tryLock(100):
        if silent:
            sys.exit()
        QMessageBox.information(None,'Nimbo','Проверьте значок Nimbo возле часов.')
        sys.exit()
    app.setQuitOnLastWindowClosed(False)
    panel = Panel()
    if not silent:
        panel.open_panel()
        if win and not panel.settings.value("startupConfigured",False,type=bool):
            panel.set_startup(True)
            if panel.autorun.isChecked():
                panel.tray.showMessage("Nimbo","Автозапуск включён. Отключить его можно правой кнопкой по значку.")
    sys.exit(app.exec())
