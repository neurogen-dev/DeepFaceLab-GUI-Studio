"""Classic DFL desktop. Launch under python_common with setenv.bat."""
import os
from pathlib import Path
import subprocess
import sys

from PyQt5.QtCore import Qt, QUrl, QSize
from PyQt5.QtGui import QDesktopServices, QIcon, QFontDatabase
from PyQt5.QtWidgets import (
    QApplication, QComboBox, QFrame, QHBoxLayout, QLabel,
    QMessageBox, QPushButton, QVBoxLayout, QWidget,
)

from .pipeline import ROOT, command
from .desktop import ClassicViews, Choice
from .i18n import NAMES, preferred, register_fonts, tr, use_language

ICONS = Path(__file__).resolve().parent / "icons"
STEPS = (
    ("video", "Видео и кадры", "Выберите исходное и целевое видео. Готовые кадры можно сразу положить в data_src и data_dst.",
     (("frames/src", "Извлечь кадры SRC"), ("frames/dst", "Извлечь кадры DST"))),
    ("faces", "Лица", "Используйте S3FD или выделите лица вручную. Проверьте папки aligned и уберите лишние лица перед обучением.",
     (("faces/src", "Извлечь лица SRC"), ("faces/dst", "Извлечь лица DST"))),
    ("diamond", "Маски XSeg", "Для Whole Face можно применить готовую маску. Для Head подготовьте XSeg на обоих наборах.",
     (("generic/src", "Готовая маска SRC"), ("generic/dst", "Готовая маска DST"),
      ("editor/src", "Редактор SRC"), ("editor/dst", "Редактор DST"),
      ("xseg", "Обучить XSeg"), ("apply/src", "Своя маска SRC"), ("apply/dst", "Своя маска DST"))),
    ("train", "Обучение", "Выберите архитектуру. В окне DFL задайте имя новой модели или продолжите обучение сохранённой. Для выхода с сохранением нажмите Enter в окне предпросмотра.",
     (("train", "Начать или продолжить"),)),
    ("export", "Экспорт DFM", "Для работы в DeepFaceLive и Rope выберите обученную модель в консоли. Готовый .dfm появится в папке model. Для создания видео переходите к следующему шагу.",
     (("export", "Экспортировать .dfm"),)),
    ("merge", "Слияние", "Совместите предсказания модели с кадрами DST. Настройте границы маски и цвет в штатном окне Merger.",
     (("merge", "Выполнить слияние"),)),
    ("save", "Готовое видео", "Соберите result.mp4 из обработанных кадров. Частота кадров и звук берутся из видео DST. Маску можно сохранить отдельно.",
     (("encode", "Собрать MP4"), ("mask", "Сохранить видео маски"))),
)


def label(text, name=""):
    widget = QLabel(text)
    widget.setObjectName(name)
    widget.setWordWrap(True)
    widget.setTextFormat(Qt.PlainText)
    return widget


def button(text, callback, name="", icon=None):
    item = QPushButton(text)
    item.setObjectName(name)
    item.clicked.connect(callback)
    item.setCursor(Qt.PointingHandCursor)
    if icon:
        item.setIcon(QIcon(str(ICONS / (icon + ".svg"))))
        item.setIconSize(QSize(21, 21))
    return item


def column(parent, margin=0, spacing=12):
    layout = QVBoxLayout(parent)
    layout.setContentsMargins(margin, margin, margin, margin)
    layout.setSpacing(spacing)
    return layout


class Studio(ClassicViews, QWidget):
    def __init__(self, classic=False, root=ROOT):
        super().__init__()
        self.classic = classic
        self.language = preferred()
        use_language(self.language)
        self.root = root
        self.work = root / "workspace"
        self.process = None
        self.videos = {}
        self.setWindowTitle("DeepFaceLab Studio · Classic" if classic else "DeepFaceLab Studio")
        if classic:
            area = QApplication.primaryScreen().availableGeometry()
            self.setMinimumSize(880, 590)
            self.resize(min(1200, area.width()-36), min(810, area.height()-72))
        else:
            self.resize(880, 480)
            self.setMinimumSize(750, 440)
        self.build_window()

    def build_window(self):
        self.setProperty("rtl", self.language == "ar")
        self.setLayoutDirection(Qt.RightToLeft if self.language == "ar" else Qt.LeftToRight)
        self.language_combo = Choice()
        self.language_combo.setObjectName("languages")
        self.language_combo.setLayoutDirection(Qt.LeftToRight)
        self.language_combo.setCursor(Qt.PointingHandCursor)
        self.language_combo.setAccessibleName(tr("Язык интерфейса"))
        for code, name in NAMES.items():
            self.language_combo.addItem(name, code)
        self.language_combo.setCurrentIndex(self.language_combo.findData(self.language))
        self.language_combo.currentIndexChanged.connect(self.switch_language)
        if self.classic:
            self.build_classic([(glyph, tr(name), tr(hint), actions) for glyph, name, hint, actions in STEPS])
        else:
            self.build_chooser()

    def switch_language(self):
        code = self.language_combo.currentData()
        if self.process or code == self.language:
            return
        saved = {}
        if self.classic:
            page = self.index
            videos = self.videos.copy()
            manual = self.manual.copy()
            for field in ("engine", "model", "device", "fps", "detector", "crop",
                          "size", "limit", "quality", "interval", "bitrate"):
                widget = getattr(self, field)
                saved[field] = widget.currentIndex() if isinstance(widget, QComboBox) else widget.value()
            self.shutdown()
            for timer in (self.timer, self.scan_timer):
                timer.stop()
                timer.deleteLater()
            if hasattr(self, "guide"):
                self.guide.deleteLater()
                del self.guide
            self.help_key.setEnabled(False)
            self.help_key.deleteLater()
        self.language = code
        stored = use_language(code, persist=True)
        old = QWidget()
        old.setLayout(self.layout())
        old.deleteLater()
        self.setUpdatesEnabled(False)
        try:
            self.build_window()
            if self.classic:
                for field, value in saved.items():
                    widget = getattr(self, field)
                    if isinstance(widget, QComboBox):
                        widget.setCurrentIndex(value)
                    else:
                        widget.setValue(value)
                for side, path in videos.items():
                    self.select_video(side, path, side in manual)
                self.show_step(page)
            if not stored:
                self.language_combo.setToolTip(str(self.language) + " · " + tr("Ошибка чтения папки"))
        finally:
            self.setUpdatesEnabled(True)

    def build_chooser(self):
        panel = column(self, 34, 14)
        self.setObjectName("chooser")
        toolbar = QHBoxLayout()
        toolbar.addWidget(label("NEUROGEN    /    PORTABLE", "accent"), 1)
        toolbar.addWidget(self.language_combo)
        panel.addLayout(toolbar)
        panel.addWidget(label("DeepFaceLab Studio", "title"))
        panel.addWidget(label(tr("Выберите среду для работы над проектом."), "muted"))
        row = QHBoxLayout()
        row.setSpacing(16)
        panel.addLayout(row, 1)
        for engine, name, detail, description, icon in (
            ("Torch", "Studio", "PyTorch   /   Python 3.13", tr("Подготовка лиц, обучение, экспорт DFM и обработка видео."), "spark"),
            ("Classic", "Classic", "TensorFlow   /   Python 3.7", tr("Классический процесс DFL с пошаговой навигацией и редактором XSeg."), "faces"),
        ):
            card = QFrame()
            card.setObjectName("card")
            layout = column(card, 22)
            layout.addWidget(label(detail, "accent"))
            layout.addWidget(label(name, "heading"))
            layout.addWidget(label(description, "muted"), 1)
            layout.addWidget(button(tr("Открыть ") + name, lambda _, e=engine: self.open_engine(e),
                                    "primary" if engine == "Torch" else "", icon))
            row.addWidget(card, 1)

    def open_engine(self, engine):
        path = self.root / ("DeepAscension Studio (" + engine + ").bat")
        try:
            os.startfile(str(path))
        except OSError as exc:
            QMessageBox.warning(self, "Studio", str(exc))
            return
        self.close()

    def open_folder(self, path):
        try:
            path.mkdir(parents=True, exist_ok=True)
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))
        except OSError as exc:
            QMessageBox.warning(self, "DFL", str(exc))

    def run_action(self, action):
        if self.process:
            return
        try:
            args, targets, note = command(self.root, action, self.model.currentText(), self.videos, self.options())
            detail = note + "\n\n" + "\n".join(map(str, targets)) + tr("\n\nПродолжить?")
            if QMessageBox.question(self, self.title.text(), detail, QMessageBox.Yes | QMessageBox.No,
                                    QMessageBox.No) != QMessageBox.Yes:
                return
            self.work.mkdir(exist_ok=True)
            for path in targets:
                if path.suffix != ".mp4":
                    path.mkdir(parents=True, exist_ok=True)
            self.process = subprocess.Popen(
                [sys.executable, str(self.root / "_internal" / "DeepFaceLab" / "main.py")] + args,
                cwd=str(self.root), creationflags=subprocess.CREATE_NEW_CONSOLE,
            )
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, "DFL", str(exc))
            return
        self.job_name = next(tr(name) for step in STEPS for key, name in step[3] if key == action)
        self.job_state(True)
        self.poll()

    def poll(self):
        code = self.process.poll()
        if code is None:
            minutes, seconds = divmod(self.elapsed.elapsed() // 1000, 60)
            self.status.display(tr("%s    %02d:%02d    /    Продолжите в окне DFL") % (self.job_name, minutes, seconds))
            return
        self.process = None
        self.job_state(False)
        self.status.display(tr("DFL завершил работу. Проверьте результат.") if code == 0 else tr("Ошибка DFL. Код выхода %s.") % code)

    def closeEvent(self, event):
        if self.process and self.process.poll() is None:
            QMessageBox.information(self, "DFL", tr("Сначала завершите текущий процесс в окне DFL."))
            event.ignore()
        else:
            if hasattr(self, "reader"):
                self.shutdown()
            event.accept()


def configure_style(app):
    font = Path(__file__).resolve().parents[1] / "XSegEditor" / "gfx" / "fonts" / "NotoSans-Medium.ttf"
    families = QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont(str(font)))
    style = Path(__file__).with_name("studio.qss").read_text(encoding="utf-8")
    if families:
        style = style.replace("Segoe UI", families[0])
    register_fonts(QFontDatabase)
    app.setStyle("Fusion")
    app.setStyleSheet(style)


def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    app = QApplication(sys.argv[:1])
    configure_style(app)
    window = Studio("--classic" in sys.argv or not (ROOT / "DeepAscension Studio (Torch).bat").is_file())
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
