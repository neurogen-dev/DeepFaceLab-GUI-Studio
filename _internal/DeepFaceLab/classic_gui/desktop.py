"""Workspace views for the original interactive DFL tools (Python 3.7 / Qt 5)."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PyQt5.QtCore import Qt, QTimer, QSize, QElapsedTimer, QUrl
from PyQt5.QtGui import QDesktopServices
from PyQt5.QtGui import QImageReader, QPainter, QPixmap
from PyQt5.QtWidgets import (QComboBox, QFileDialog, QFrame, QHBoxLayout, QLabel,
                             QProgressBar, QPushButton, QScrollArea, QShortcut,
                             QSizePolicy, QSpinBox, QVBoxLayout, QWidget)

from .pipeline import MODELS, VIDEOS, inventory
from .guides import ACTIONS, TIPS, Guide, describe, helper
from .i18n import tr
from .visuals import IRIS, MINT, MUTED, Preview, icon, nvidia_allowed

SIDES = (("src", "Исходное видео"), ("dst", "Целевое видео"))
GROUPS = {0: "Подготовка", 3: "Модель", 5: "Результат"}
INTRO = (
    "SRC задаёт внешность, DST — мимику, движение и сцену.",
    "Выберите область лица и извлеките изображения для обучения.",
    "Маски отделяют лицо от фона. Этот этап можно пропустить для Whole Face.",
    "Создайте модель или продолжите обучение с сохранённой итерации.",
    "Подготовьте модель для DeepFaceLive и Rope.",
    "Перенесите лицо на кадры DST и настройте результат в окне Merger.",
    "Соберите обработанные кадры с исходной частотой и звуком DST.",
)


def text(value, role="muted", wrap=False):
    widget = QLabel(value)
    widget.setTextFormat(Qt.PlainText)
    widget.setObjectName(role)
    widget.setWordWrap(wrap)
    if role in ("src", "dst", "key"):
        widget.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
    if wrap:
        widget.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
    return widget


def pictogram(name, color=MUTED, size=20):
    item = text("")
    item.setPixmap(icon(name, color).pixmap(size, size))
    item.setFixedSize(size, size)
    return item


def button(title, callback, glyph=None, role="flat", color=MUTED):
    btn = QPushButton(title)
    btn.setObjectName(role)
    btn.setCursor(Qt.PointingHandCursor)
    btn.clicked.connect(callback)
    if glyph:
        btn.setIcon(icon(glyph, color))
        btn.setIconSize(QSize(19, 19))
    return btn


def box(parent=None, gap=12, margin=0, horizontal=False):
    layout = (QHBoxLayout if horizontal else QVBoxLayout)(parent)
    layout.setContentsMargins(margin, margin, margin, margin)
    layout.setSpacing(gap)
    return layout


def row(layout, gap=10):
    line = box(gap=gap, horizontal=True)
    layout.addLayout(line)
    return line


def panel(layout, role="panel", margin=20, stretch=0):
    frame = QFrame()
    frame.setObjectName(role)
    layout.addWidget(frame, stretch)
    return box(frame, 14, margin)


def rule(layout):
    line = QFrame()
    line.setObjectName("line")
    line.setFixedHeight(1)
    layout.addWidget(line)


class Choice(QComboBox):
    def paintEvent(self, event):
        super().paintEvent(event)
        icon("chevron").paint(QPainter(self), 6 if self.isRightToLeft() else self.width()-26,
                              (self.height()-16)//2, 16, 16)


def choice(items):
    widget = Choice()
    for name, value in items:
        widget.addItem(name, value)
    widget.setCursor(Qt.PointingHandCursor)
    return widget


def spin(value, low, high, suffix="", special=""):
    widget = QSpinBox()
    widget.setRange(low, high)
    widget.setSuffix(suffix)
    widget.setSpecialValueText(special)
    widget.setValue(value)
    return widget


def field(line, title, control, key):
    group = box(gap=6)
    caption = row(group, 3)
    caption.addWidget(text(title, "caption"))
    caption.addWidget(helper(control, key, title))
    caption.addStretch()
    control.setAccessibleName(title)
    group.addWidget(control)
    line.addLayout(group, 1)
    return control


def metric(line, side, title):
    line.addWidget(text(side.upper(), side))
    line.addWidget(text(title, "section"))
    line.addStretch()


class Elided(QLabel):
    def __init__(self):
        super().__init__()
        self.setObjectName("filename")
        self.setTextFormat(Qt.PlainText)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.value = ""

    def display(self, value, detail=""):
        self.value = value
        self.setToolTip(detail or value)
        self.setText(self.fontMetrics().elidedText(value, Qt.ElideMiddle, max(1, self.width()-2)))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.display(self.value, self.toolTip())


class ClassicViews:
    def build_classic(self, steps):
        self.steps = steps
        self.setObjectName("classic")
        self.nav, self.actions, self.counts, self.files = [], {}, {}, {}
        self.previews, self.samples, self.manual = {}, {}, set()
        self.media_titles = {}
        self.models = {m: [] for m in MODELS}
        self.closed = False
        self.elapsed = QElapsedTimer()
        self.reader = ThreadPoolExecutor(max_workers=1)
        self.pending = None
        self.refresh_again = False
        layout = box(self, 0, horizontal=True)
        self.sidebar(layout)
        body = box(gap=0)
        layout.addLayout(body, 1)
        self.toolbar(body)
        rule(body)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        body.addWidget(self.scroll, 1)
        canvas = QWidget()
        self.scroll.setWidget(canvas)
        main = self.main_layout = box(canvas, 18)
        main.setContentsMargins(32, 24, 32, 22)
        header = box(gap=5)
        main.addLayout(header)
        self.title = text("", "title")
        self.hint = text("", "subtitle", True)
        header.addWidget(self.title)
        header.addWidget(self.hint)
        self.pages = QWidget()
        main.addWidget(self.pages, 1)
        stack = box(self.pages, 0)
        self.views = []
        for build in (self.media, self.faces, self.masks, self.training,
                      self.export, self.merge, self.output):
            page = QWidget()
            stack.addWidget(page)
            self.views.append(page)
            build(box(page, 16))
        rule(body)
        self.footer(body)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.scan_timer = QTimer(self, interval=75)
        self.scan_timer.timeout.connect(self.finish_refresh)
        self.show_step(0)
        self.adjust_width()
        self.refresh()

    def sidebar(self, layout):
        rail = QFrame()
        rail.setObjectName("rail")
        rail.setFixedWidth(223)
        layout.addWidget(rail)
        menu = box(rail, 4)
        menu.setContentsMargins(13, 20, 13, 16)
        brand = row(menu, 10)
        brand.addSpacing(7)
        mark = pictogram("layers", MINT, 38)
        brand.addWidget(mark)
        names = box(gap=1)
        names.addWidget(text("DFL Studio", "brand"))
        names.addWidget(text("Classic   /   TensorFlow", "caption"))
        brand.addLayout(names, 1)
        menu.addSpacing(8)
        for i, (glyph, title, _, _) in enumerate(self.steps):
            if i in GROUPS:
                menu.addSpacing(9)
                menu.addWidget(text("   " + tr(GROUPS[i]).upper(), "group"))
            item = button("  " + title, lambda _, n=i: self.show_step(n), glyph, "nav")
            item.setCheckable(True)
            describe(item, self.steps[i][2] + "  Alt+" + str(i+1))
            item.setShortcut("Alt+" + str(i+1))
            menu.addWidget(item)
            self.nav.append(item)
        menu.addStretch()
        rule(menu)
        if not (self.root / "DeepAscension Studio (Torch).bat").is_file():
            link = button("Portable · Boosty", lambda *_: QDesktopServices.openUrl(
                QUrl("https://boosty.to/neurogen")), "spark", "nav")
            link.setToolTip("Boosty · neurogen  /  https://boosty.to/neurogen")
            menu.addWidget(link)
        menu.addSpacing(6)
        menu.addWidget(self.folder(".", tr("Рабочая папка"), "nav"))
        self.disk = QProgressBar()
        self.disk.setTextVisible(False)
        self.disk.setFixedHeight(4)
        line = row(menu)
        line.addSpacing(6)
        line.addWidget(self.disk)
        line.addSpacing(6)
        self.free = text("", "caption")
        menu.addWidget(self.free)

    def toolbar(self, layout):
        line = row(layout)
        line.setContentsMargins(32, 12, 26, 12)
        self.trail = text("", "muted")
        self.counter = text("", "accent")
        line.addWidget(self.trail)
        line.addWidget(self.counter)
        line.addStretch()
        self.preview_label = text(tr("Превью"), "caption")
        line.addWidget(self.preview_label)
        self.engine = choice([(tr("NVIDIA / авто"), True), (tr("Только CPU"), False)])
        if not nvidia_allowed():
            self.engine.setCurrentIndex(1)
            self.engine.setDisabled(True)
        self.engine.setAccessibleName(tr("Декодер предпросмотра"))
        describe(self.engine, tr(TIPS["engine"]))
        self.engine.currentIndexChanged.connect(self.reload_previews)
        line.addWidget(self.engine)
        self.device = choice([(tr("Выбор в DFL"), False), (tr("Только CPU"), True)])
        describe(self.device, tr(TIPS["device"]))
        self.device.setAccessibleName(tr("Устройство"))
        line.addWidget(self.device)
        self.model = choice([(m, m) for m in MODELS])
        self.model.setAccessibleName(tr("Архитектура"))
        describe(self.model, tr(TIPS["model"]))
        self.model.currentIndexChanged.connect(self.model_changed)
        line.addWidget(self.model)
        line.addWidget(self.language_combo)
        refresh = button("", self.refresh, "reload", "tool")
        refresh.setToolTip(tr("Обновить файлы и счётчики (F5)"))
        refresh.setAccessibleName(tr("Обновить"))
        refresh.setShortcut("F5")
        line.addWidget(refresh)
        help_btn = button(tr("  Справка"), self.help, "help", "tool")
        self.help_btn = help_btn
        help_btn.setAccessibleName(tr("Справка"))
        help_btn.setToolTip(tr("Руководство по текущему шагу и поиск по справке (F1)"))
        self.help_key = QShortcut("F1", self, self.help)
        line.addWidget(help_btn)

    def footer(self, layout):
        line = row(layout, 12)
        line.setContentsMargins(30, 14, 30, 14)
        self.signal = text("", "dot")
        self.signal.setFixedSize(8, 8)
        line.addWidget(self.signal)
        self.status = Elided()
        self.status.setObjectName("footnote")
        self.status.display(tr("Готово к работе"))
        line.addWidget(self.status, 1)
        self.back = button("", lambda: self.show_step(self.index-1), "back")
        self.back.setToolTip(tr("Назад"))
        self.back.setAccessibleName(tr("Назад"))
        line.addWidget(self.back)
        self.next = button("", lambda: self.show_step(self.index+1), "arrow", "next", MINT)
        line.addWidget(self.next)

    def folder(self, sub, title="", role="tool"):
        path = self.work / sub
        item = button(("  " + title) if title else "", lambda: self.open_folder(path), "folder", role)
        item.setToolTip(str(path))
        item.setAccessibleName(tr("Открыть ") + sub)
        return item

    def count(self, line, sub, prefix):
        value = text("…", "caption")
        self.counts.setdefault(sub, []).append((value, prefix))
        line.addWidget(value)
        return value

    def action(self, layout, key, title, role="primary", glyph="play"):
        color = "#102424" if role in ("primary", "violet") else MUTED
        btn = button("  " + title, lambda: self.run_action(key), glyph, role, color)
        kind, _, side = key.partition("/")
        describe(btn, tr(ACTIONS[kind]).format(side=side))
        self.actions[key] = btn
        layout.addWidget(btn)
        return btn

    def media(self, content):
        cards = row(content, 18)
        for side, title in SIDES:
            card = panel(cards, margin=18, stretch=1)
            card.setSpacing(12)
            top = row(card)
            top.addWidget(text(side.upper(), side))
            self.media_titles[side] = text(tr(title), "section")
            top.addWidget(self.media_titles[side])
            top.addStretch()
            top.addWidget(self.folder("data_" + side))
            view = Preview(side, True)
            view.clicked.connect(lambda _, k=side: self.pick(k))
            view.dropped.connect(lambda path, k=side: self.select_video(k, path))
            view.setToolTip(tr("Нажмите или перетащите сюда видео"))
            self.previews[side] = view
            card.addWidget(view, 1)
            file_line = row(card, 7)
            pick = button(tr("  Выбрать видео"), lambda _, k=side: self.pick(k), "add", "flat")
            file_line.addWidget(pick)
            self.files[side] = Elided()
            self.files[side].display(tr("или перетащите сюда"))
            file_line.addWidget(self.files[side], 1)
            rule(card)
            params = row(card)
            params.addWidget(text(tr("Частота"), "muted"))
            params.addStretch()
            if side == "src":
                self.fps = choice([(tr("Все кадры"), 0)] + [(str(n)+tr(" кадр/с"), n) for n in (1, 2, 5, 10, 15, 24)])
                params.insertWidget(1, helper(self.fps, "fps", tr("Частота SRC")))
                params.addWidget(self.fps)
            else:
                params.addWidget(text(tr("Все кадры"), "value"))
            count = row(card)
            self.count(count, "data_"+side, tr("Кадры"))
            count.addStretch()
            count.addWidget(text("PNG", "caption"))
            self.action(card, "frames/"+side, tr("Извлечь кадры"), "primary" if side == "src" else "violet", "video")
        note = self.note(content, "folder", tr("Уже есть кадры?"), tr("Поместите их в data_src и data_dst и переходите к шагу «Лица»."))
        note.addWidget(button(tr("  Быстрый старт"), lambda: self.open_guide(0), "spark", "next", MINT))

    def note(self, content, glyph, heading, description):
        group = panel(content, "note", 14)
        line = row(group, 12)
        line.addWidget(pictogram(glyph, MINT, 23))
        labels = box(gap=3)
        labels.addWidget(text(heading, "strong"))
        labels.addWidget(text(description, "muted", True))
        line.addLayout(labels, 1)
        return line

    def faces(self, content):
        panel_box = panel(content, margin=16)
        fields = row(panel_box, 12)
        self.detector = field(fields, tr("Детектор"), choice([("S3FD", "s3fd"), (tr("Вручную"), "manual")]), "detector")
        self.crop = field(fields, tr("Область"), choice([("Whole Face", "whole_face"), ("Full Face", "full_face"), ("Head", "head")]), "crop")
        self.size = field(fields, tr("Размер"), spin(512, 256, 2048, " px"), "size")
        self.size.setSingleStep(64)
        self.quality = field(fields, "JPEG", spin(90, 1, 100, " %"), "quality")
        self.limit = field(fields, tr("Лимит лиц"), spin(0, 0, 999, special=tr("Все")), "limit")
        fields.setStretch(0, 12)
        fields.setStretch(1, 14)
        for i in (2, 3, 4):
            fields.setStretch(i, 10)
        self.crop.currentIndexChanged.connect(self.crop_changed)
        self.crop_tip = text("", "caption", True)
        panel_box.addWidget(self.crop_tip)
        self.crop_changed()
        cards = row(content, 18)
        for side, _ in SIDES:
            folder = "data_"+side
            card = panel(cards, margin=16, stretch=1)
            line = row(card)
            metric(line, side, tr("Лица"))
            line.addWidget(self.folder(folder+"/aligned", "aligned"))
            view = Preview(side)
            self.samples[folder+"/aligned"] = view
            view.clicked.connect(lambda _, f=folder: self.open_folder(self.work / f / "aligned"))
            view.setToolTip(tr("Открыть папку aligned"))
            card.addWidget(view, 1)
            stats = row(card)
            self.count(stats, folder, tr("Кадры"))
            stats.addStretch()
            self.count(stats, folder+"/aligned", tr("Лица"))
            self.action(card, "faces/"+side, tr("Извлечь лица"), "primary" if side == "src" else "violet", "faces")

    def crop_changed(self):
        mode = self.crop.currentData()
        self.size.setValue(768 if mode == "head" else 512)
        self.crop_tip.setText({"whole_face": tr("Всё лицо со лбом. Подходит для готовой маски XSeg."),
                               "full_face": tr("Плотное кадрирование лица. Проверьте границы на обоих наборах."),
                               "head": tr("Вся голова с волосами. Потребуются маски XSeg для SRC и DST.")}[mode])

    def datasets(self, content):
        cards = row(content, 14)
        for side, _ in SIDES:
            folder = "data_" + side + "/aligned"
            card = panel(cards, margin=13, stretch=1)
            line = row(card)
            line.addWidget(text(side.upper(), side))
            self.count(line, folder, tr("Лица"))
            line.addStretch()
            line.addWidget(self.folder(folder))

    def masks(self, content):
        self.datasets(content)
        group = panel(content)
        group.addWidget(text(tr("Готовая маска"), "section"))
        group.addWidget(text(tr("Примените встроенную модель XSeg к лицам Whole Face."), "muted", True))
        line = row(group)
        for side, _ in SIDES:
            self.action(line, "generic/"+side, tr("Применить к ")+side.upper(), "primary" if side == "src" else "violet", "diamond")
        custom = panel(content)
        top = row(custom)
        top.addWidget(text(tr("Своя маска"), "section"))
        top.addStretch()
        top.addWidget(self.folder("xseg_model", "xseg_model"))
        for i, (key, description) in enumerate((("editor", tr("Разметьте лица")), ("xseg", tr("Обучите XSeg")), ("apply", tr("Примените маски")))):
            rule(custom)
            line = row(custom)
            line.addWidget(text("0"+str(i+1), "accent"))
            line.addWidget(text(description, "strong"), 1)
            if key == "xseg":
                self.action(line, key, tr("Обучить XSeg"), "flat", "train")
            else:
                for side, _ in SIDES:
                    self.action(line, key+"/"+side, side.upper(), "flat", "faces" if i == 0 else "diamond")
        content.addStretch()

    def model_header(self, layout, key):
        line = row(layout)
        line.addWidget(pictogram("layers", MINT, 26))
        title = text("", "section")
        line.addWidget(title)
        line.addStretch()
        line.addWidget(self.folder("model", "model"))
        value = Elided()
        layout.addWidget(value)
        self.model_labels[key] = (title, value)

    def model_changed(self):
        model = self.model.currentText()
        data = self.models[model]
        for step, (title, value) in self.model_labels.items():
            title.setText(model)
            if data:
                value.display(tr("Сохранено моделей   %d     /     %s") % (len(data), data[0]), "\n".join(data))
            elif step == "train":
                value.display(tr("Новая модель   /   Задайте имя в консоли DFL"))
            else:
                value.display(tr("Нет сохранённой модели ") + model + tr(" в workspace/model"))

    def training(self, content):
        self.model_labels = {}
        self.datasets(content)
        settings = panel(content)
        self.model_header(settings, "train")
        rule(settings)
        line = row(settings)
        line.addWidget(text(tr("Автосохранение"), "strong"))
        line.addStretch()
        self.interval = spin(25, 1, 1440, tr(" мин"))
        self.interval.setAccessibleName(tr("Интервал сохранения"))
        line.insertWidget(1, helper(self.interval, "interval", tr("Автосохранение")))
        line.addWidget(self.interval)
        settings.addWidget(text(tr("Имя модели, разрешение, размер пакета и другие параметры задаются в консоли DFL."), "muted", True))
        self.action(settings, "train", tr("Начать или продолжить обучение"), glyph="train")
        keys = panel(content, "note", 16)
        keys.addWidget(text(tr("Управление в окне предпросмотра"), "strong"))
        for pairs in ((("S", tr("Сохранить")), ("B", tr("Резервная копия"))),
                      (("P", tr("Обновить превью")), ("Enter", tr("Сохранить и выйти")))):
            line = row(keys)
            for key, hint in pairs:
                line.addWidget(text(key, "key"))
                line.addWidget(text(hint, "muted"), 1)
        content.addStretch()

    def export(self, content):
        card = panel(content)
        self.model_header(card, "export")
        rule(card)
        line = row(card)
        line.addWidget(text("DFM", "src"))
        line.addWidget(text("DeepFaceLive   /   Rope", "section"))
        card.addWidget(text(tr("Выберите имя модели в консоли. Для совместимости оставьте квантование выключенным."), "muted", True))
        self.action(card, "export", tr("Экспортировать .dfm"), glyph="export")
        results = panel(content)
        line = row(results)
        line.addWidget(text(tr("Файлы экспорта"), "section"))
        line.addStretch()
        line.addWidget(self.folder("model", tr("Открыть папку")))
        self.exports = Elided()
        results.addWidget(self.exports)
        self.note(content, "merge", tr("Хотите собрать видео?"), tr("Для слияния с кадрами DST можно использовать обученную модель напрямую."))
        content.addStretch()

    def merge(self, content):
        card = panel(content)
        self.model_header(card, "merge")
        rule(card)
        for folder, title in (("data_dst", tr("Кадры DST")), ("data_dst/aligned", tr("Лица DST"))):
            line = row(card)
            line.addWidget(text(title, "strong"))
            line.addStretch()
            self.count(line, folder, tr("Файлы"))
            line.addWidget(self.folder(folder))
        self.action(card, "merge", tr("Открыть Merger"), glyph="merge")
        self.note(content, "settings", tr("Проверьте границы маски"), tr("В интерактивном режиме настройте цвет и размытие, затем обработайте всю последовательность."))
        line = row(content)
        line.addWidget(self.folder("data_dst/merged", tr("Кадры слияния"), "flat"))
        line.addWidget(self.folder("data_dst/merged_mask", tr("Маски"), "flat"))
        content.addStretch()

    def output(self, content):
        reference = panel(content, margin=15)
        line = row(reference)
        line.addWidget(text("DST", "dst"))
        self.reference = Elided()
        self.reference.display(tr("Выберите видео для частоты кадров и звука"))
        line.addWidget(self.reference, 1)
        line.addWidget(button(tr("  Выбрать видео"), lambda: self.pick("dst"), "video"))
        cards = row(content, 16)
        for name, key, title in (("merged", "encode", "result.mp4"), ("merged_mask", "mask", "result_mask.mp4")):
            folder = "data_dst/" + name
            card = panel(cards, stretch=1)
            line = row(card)
            line.addWidget(text(title, "section"))
            line.addStretch()
            line.addWidget(self.folder(folder))
            view = Preview("src" if key == "encode" else "dst", glyph="video" if key == "encode" else "diamond")
            view.clicked.connect(lambda _, f=folder: self.open_folder(self.work / f))
            view.setToolTip(tr("Открыть ") + folder)
            self.samples[folder] = view
            card.addWidget(view, 1)
            line = row(card)
            self.count(line, folder, tr("Кадры"))
            line.addStretch()
            if key == "encode":
                self.bitrate = spin(16, 1, 999, tr(" Мбит/с"))
                self.bitrate.setAccessibleName(tr("Битрейт"))
                line.addWidget(helper(self.bitrate, "bitrate", tr("Битрейт видео")))
                line.addWidget(self.bitrate)
            else:
                line.addWidget(text(tr("Без потерь"), "value"))
            self.action(card, key, tr("Собрать MP4") if key == "encode" else tr("Сохранить маску"),
                        "primary" if key == "encode" else "violet", "save")
        content.addWidget(self.folder(".", tr("Открыть папку результатов"), "flat"))

    def show_step(self, index):
        if not 0 <= index < len(self.steps):
            return
        self.index = index
        self.trail.setText(tr(GROUPS[max(i for i in GROUPS if i <= index)]) + "    /")
        self.counter.setText(tr("Шаг %02d из %02d") % (index+1, len(self.steps)))
        self.title.setText(self.steps[index][1])
        self.hint.setText(tr(INTRO[index]))
        self.back.setVisible(index > 0)
        self.next.setVisible(index < len(self.steps)-1)
        self.next.setIcon(icon("back" if self.isRightToLeft() else "arrow", MINT))
        self.back.setIcon(icon("arrow" if self.isRightToLeft() else "back"))
        if index < len(self.steps)-1:
            self.next.setText("  " + self.steps[index+1][1])
        self.preview_label.setVisible(index == 0 and self.width() >= 1080)
        self.engine.setVisible(index == 0)
        self.model.setVisible(index in (3, 4, 5))
        self.device.setVisible(index in (1, 2, 3, 5))
        for i, (item, view) in enumerate(zip(self.nav, self.views)):
            item.setChecked(i == index)
            item.setIcon(icon(self.steps[i][0], MINT if i == index else MUTED))
            view.setVisible(i == index)
        self.scroll.verticalScrollBar().setValue(0)
        self.show_samples()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if not hasattr(self, "main_layout"):
            return
        self.adjust_width()

    def adjust_width(self):
        compact = self.width() < 1080
        pad = 16 if compact else 32
        self.main_layout.setContentsMargins(pad, 16 if self.height() < 765 else 24, pad, 20)
        self.preview_label.setVisible(self.index == 0 and not compact)
        self.trail.setVisible(self.width() >= 1180)
        self.counter.setVisible(self.width() >= 1000)
        self.help_btn.setText("" if compact else tr("  Справка"))
        for side, title in SIDES:
            heading = tr(title)
            if compact:
                heading = title.split()[0] if self.language == "ru" else tr("Видео")
            self.media_titles[side].setText(heading)
            if not self.videos.get(side):
                self.files[side].display(tr("Перетащить") if compact else tr("или перетащите сюда"))

    def help(self):
        self.open_guide(self.index + 1)

    def open_guide(self, topic):
        if not hasattr(self, "guide"):
            self.guide = Guide(self)
        self.guide.show_topic(topic)

    def pick(self, side):
        path, _ = QFileDialog.getOpenFileName(self, side.upper(), str(self.work),
                                              tr("Видео (") + " ".join("*"+e for e in sorted(VIDEOS)) + ")")
        if path:
            self.select_video(side, Path(path))

    def select_video(self, side, path, manual=True):
        if manual:
            self.manual.add(side)
        if path:
            self.videos[side] = path
        else:
            self.videos.pop(side, None)
        self.previews[side].load(path, self.root / "_internal" / "ffmpeg" / "ffmpeg.exe",
                                 self.engine.currentData())
        self.files[side].display(path.name if path else tr("или перетащите сюда"), str(path or ""))
        if side == "dst":
            self.reference.display(path.name if path else tr("Выберите видео DST"), str(path or ""))

    def reload_previews(self):
        for side, path in list(self.videos.items()):
            self.select_video(side, path, False)

    def refresh(self):
        if self.closed:
            return
        if self.pending is not None:
            self.refresh_again = True
            return
        for key, _ in SIDES:
            if key not in self.manual:
                matches = [p for p in self.work.glob("data_"+key+".*") if p.suffix.lower() in VIDEOS and p.is_file()]
                path = matches[0] if len(matches) == 1 else None
                if self.videos.get(key) != path:
                    self.select_video(key, path, False)
        self.pending = self.reader.submit(inventory, self.work)
        self.scan_timer.start()

    def finish_refresh(self):
        if not self.pending.done():
            return
        self.scan_timer.stop()
        future, self.pending = self.pending, None
        try:
            counts, samples, packed, self.models, exports, disk = future.result()
        except OSError as exc:
            self.status.display(tr("Ошибка чтения папки"), str(exc))
            return
        self.sample_paths = samples
        self.show_samples()
        self.model_changed()
        self.disk.setValue(round(100 * disk.used / max(1, disk.total)))
        self.free.setText(tr("  Свободно %.1f ГБ") % (disk.free / 1024**3))
        self.disk.setToolTip(tr("Занято %d%%") % self.disk.value())
        for sub, fields in self.counts.items():
            for label, prefix in fields:
                label.setText(prefix + "   " + (tr("архив") if sub in packed and not counts[sub]
                                                else format(counts[sub], ",").replace(",", " ")))
        self.exports.display("     /     ".join(exports) if exports else tr("В папке model пока нет файлов .dfm"),
                             "\n".join(exports))
        if self.refresh_again:
            self.refresh_again = False
            self.refresh()

    def show_samples(self):
        for folder, view in self.samples.items():
            if not view.isVisibleTo(self.pages):
                continue
            path = getattr(self, "sample_paths", {}).get(folder)
            view.load(path)
            if path:
                reader = QImageReader(str(path))
                size = reader.size()
                if size.isValid() and size.width() * size.height() <= 50000000:
                    reader.setScaledSize(size.scaled(800, 450, Qt.KeepAspectRatio))
                    view.picture = QPixmap.fromImage(reader.read())
                    view.update()

    def options(self):
        return dict(fps=self.fps.currentData(), detector=self.detector.currentData(),
                    face_type=self.crop.currentData(), size=self.size.value(), quality=self.quality.value(),
                    limit=self.limit.value(), interval=self.interval.value(), cpu=self.device.currentData(),
                    bitrate=self.bitrate.value())

    def job_state(self, active):
        self.pages.setDisabled(active)
        self.model.setDisabled(active)
        self.language_combo.setDisabled(active)
        self.device.setDisabled(active)
        self.engine.setDisabled(active or not nvidia_allowed())
        if active:
            self.elapsed.start()
            self.timer.start(600)
        else:
            self.timer.stop()
            self.refresh()

    def shutdown(self):
        self.closed = True
        if hasattr(self, "guide"):
            self.guide.close()
        self.scan_timer.stop()
        self.reader.shutdown(wait=False)
        for view in self.previews.values():
            view.stop()
