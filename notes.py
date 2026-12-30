"""Private per-user notes, separate from the transient clipboard."""
import json
import os
from pathlib import Path
from PySide6.QtCore import Qt,QSaveFile,QIODevice,QTimer,QStandardPaths,QSize
from PySide6.QtGui import QShortcut
from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,
    QPlainTextEdit,QListWidget,QListWidgetItem,QMessageBox)

class Notebook(QWidget):
    def __init__(self,parent,location=None):
        super().__init__(parent)
        self.file=Path(location) if location else Path(os.environ.get('LOCALAPPDATA') or QStandardPaths.writableLocation(QStandardPaths.GenericDataLocation))/'Nimbo'/'notes.json'
        self.pages=[]
        self.current=None
        self.dirty=False
        self.failed=False
        self.timer=QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.save)
        layout=QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        layout.setSpacing(6)
        tools=QHBoxLayout()
        self.back=QPushButton('‹  Все')
        self.back.clicked.connect(self.overview)
        self.count=QLabel()
        self.count.setObjectName('tip')
        self.new=QPushButton('+  Заметка')
        self.new.clicked.connect(self.create)
        self.copy=QPushButton('Копировать')
        self.copy.clicked.connect(self.copy_page)
        self.delete=QPushButton('Удалить')
        self.delete.clicked.connect(self.remove)
        tools.addWidget(self.back)
        tools.addWidget(self.count,1)
        for w in (self.new,self.copy,self.delete):
            tools.addWidget(w)
        layout.addLayout(tools)
        self.list=QListWidget()
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setTextElideMode(Qt.ElideRight)
        self.list.itemClicked.connect(lambda item:self.edit(self.list.row(item)))
        self.list.itemActivated.connect(lambda item:self.edit(self.list.row(item)))
        layout.addWidget(self.list,1)
        self.editor=QPlainTextEdit()
        self.editor.setPlaceholderText('Первая строка станет названием…')
        self.editor.setTabChangesFocus(True)
        self.editor.textChanged.connect(self.changed)
        layout.addWidget(self.editor,1)
        self.status=QLabel()
        self.status.setObjectName('tip')
        self.status.setWordWrap(True)
        self.status.setToolTip(str(self.file))
        layout.addWidget(self.status)
        QShortcut('Ctrl+N',self,activated=self.create,context=Qt.WidgetWithChildrenShortcut)
        QShortcut('Ctrl+S',self,activated=self.save,context=Qt.WidgetWithChildrenShortcut)
        self.load()

    def load(self):
        try:
            d=json.loads(self.file.read_text(encoding='utf-8'))
            if not isinstance(d,list) or not all(isinstance(v,str) for v in d):
                raise ValueError()
            self.pages=d
        except FileNotFoundError:
            pass
        except (ValueError,OSError):
            self.failed=True
            self.new.setDisabled(True)
            self.status.setText('Не удалось открыть заметки. Файл сохранён без изменений.')
        self.overview()

    def save(self):
        self.timer.stop()
        if self.failed or not self.dirty:
            return not self.failed
        try:
            self.file.parent.mkdir(parents=True,exist_ok=True)
            data=json.dumps(self.pages,ensure_ascii=False).encode('utf-8')
            f=QSaveFile(str(self.file))
            if not f.open(QIODevice.WriteOnly) or f.write(data)!=len(data) or not f.commit():
                raise OSError(f.errorString())
        except (OSError,ValueError) as e:
            self.status.setText('Не сохранено · Ctrl+S для повтора')
            self.status.setToolTip(str(e))
            return False
        self.status.setToolTip(str(self.file))
        self.dirty=False
        self.status.setText('Сохранено на этом компьютере')
        return True

    def changed(self):
        if self.current is None:
            return
        self.pages[self.current]=self.editor.toPlainText()
        self.dirty=True
        self.status.setText('Сохраняю…')
        self.timer.start(320)

    def mode(self,writing):
        for w in (self.editor,self.copy,self.delete,self.back):
            w.setVisible(writing)
        for w in (self.list,self.new):
            w.setVisible(not writing)

    def overview(self):
        if self.dirty and not self.save():
            return
        self.current=None
        self.editor.clear()
        self.mode(False)
        self.list.clear()
        self.count.setText('Заметки  ·  '+str(len(self.pages)))
        for text in self.pages:
            title=text.strip().partition('\n')[0][:120] or 'Без названия'
            item=QListWidgetItem(title)
            item.setSizeHint(QSize(100,58))
            self.list.addItem(item)
        if not self.failed:
            self.status.setText('Ctrl+N   Новая заметка' if self.pages else 'Нажми «+ Заметка», чтобы начать')
        self.list.setFocus()

    def edit(self,i):
        if self.current is not None or not 0<=i<len(self.pages):
            return
        self.mode(True)
        self.count.clear()
        self.editor.setPlainText(self.pages[i])
        self.current=i
        self.status.setText('Сохранено на этом компьютере' if self.pages[i] else 'Автосохранение включено')
        self.editor.setFocus()

    def create(self):
        if self.failed or not self.save():
            return
        self.current=None
        self.pages.insert(0,'')
        self.edit(0)
        self.dirty=True
        self.timer.start(320)

    def copy_page(self):
        if self.current is not None and self.pages[self.current]:
            from PySide6.QtWidgets import QApplication
            QApplication.clipboard().setText(self.pages[self.current])
            if self.save():
                self.status.setText('Скопировано')

    def remove(self):
        if self.current is None or QMessageBox.question(self,'Nimbo','Удалить эту заметку?',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:
            return
        i=self.current
        old=self.pages.pop(i)
        self.dirty=True
        if not self.save():
            self.pages.insert(i,old)
            return
        self.overview()
