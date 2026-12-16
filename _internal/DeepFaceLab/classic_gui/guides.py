"""Offline Russian reference for the bundled TensorFlow desktop."""
from html import escape

from .shared_qt import (Qt, QPoint, QSize, QColor, QKeySequence, QTextCursor, QApplication,
                        QDialog, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                        QListWidgetItem, QPushButton, QShortcut, QTextBrowser, QTextEdit,
                        QToolTip, QVBoxLayout)
from .i18n import tr

from .visuals import MINT, icon

TIPS = {
    "engine": "NVIDIA / авто пробует NVDEC и при необходимости переходит на CPU. Метка на кадре показывает, что сработало. Этот выбор касается только превью.",
    "device": "«Выбор в DFL» оставляет выбор устройства в консоли. «Только CPU» отключает GPU для извлечения лиц, обучения и слияния. На странице XSeg переключатель относится только к обучению.",
    "model": "Выберите семейство модели. Для продолжения, экспорта и слияния укажите ту же архитектуру, что при обучении. Конкретное имя выбирается в консоли.",
    "fps": "Сколько кадров брать из каждой секунды SRC. Для длинного спокойного видео попробуйте 2–5 кадр/с. При быстрых поворотах сохраните все кадры. DST всегда извлекается целиком.",
    "detector": "S3FD автоматически находит лица. Ручной режим пригодится, если детектор пропускает сложные ракурсы. В нём нужно отмечать лица в окне DFL.",
    "crop": "Whole Face включает лоб. Full Face даёт более плотную обрезку. Head захватывает голову с волосами и требует XSeg для обоих наборов. Смена области сбрасывает размер.",
    "size": "Ширина и высота сохранённого лица в пикселях. Начните с 512 px или 768 px для Head. Увеличение маленького лица не восстановит детали. Разрешение модели задаётся отдельно.",
    "quality": "Качество JPEG от 1 до 100. Чем выше значение, тем меньше следов сжатия и больше файлы. Начните с 90 и проверьте глаза и контуры губ.",
    "limit": "Максимум лиц с одного кадра. «Все» снимает ограничение. Лимит 1 не гарантирует выбор нужного человека, поэтому проверьте папку aligned.",
    "interval": "Через сколько минут DFL сохраняет модель. Малый интервал уменьшает риск потери работы и увеличивает частоту записи. Для ручного сохранения нажмите S в окне превью.",
    "bitrate": "Целевой видеобитрейт в Мбит/с. При 16 Мбит/с минута видео занимает около 120 МБ без учёта звука. Увеличьте значение, если заметны блоки сжатия.",
}

ACTIONS = {
    "frames": "Извлечь кадры в data_{side}. Прежние PNG в этой папке будут удалены.",
    "faces": "Сохранить лица в data_{side}/aligned. Скопируйте прежний набор с масками перед повторным извлечением.",
    "generic": "Применить встроенную модель Whole Face. Маски записываются внутрь JPEG в data_{side}/aligned.",
    "editor": "Открыть редактор разметки для data_{side}/aligned. Обведите область, которую нужно сохранить.",
    "xseg": "Обучить XSeg на размеченных лицах SRC и DST. Веса сохраняются в xseg_model. После обучения примените их к обоим наборам.",
    "apply": "Записать маски своей обученной XSeg из xseg_model в JPEG набора data_{side}/aligned.",
    "train": "Открыть консоль DFL для создания или продолжения модели. Enter в окне предпросмотра сохраняет модель и завершает обучение.",
    "export": "Сохранить модель для инференса в папке model. Экспорт может заменить предыдущий .dfm с тем же именем.",
    "merge": "Обработать кадры DST с помощью сохранённой модели. Результаты попадут в merged и merged_mask. Экспорт DFM для этого не нужен.",
    "encode": "Собрать result.mp4 из merged, взяв частоту кадров и доступный звук из DST. Прежний файл может быть заменён.",
    "mask": "Собрать result_mask.mp4 из merged_mask без звука. Прежний файл может быть заменён.",
}


def describe(widget, message):
    widget.setAccessibleDescription(message)
    widget.setToolTip('<div style="width:290px">%s</div>' % escape(message))


def helper(control, key, title, message=None):
    """Offer the same text on hover, keyboard focus plus Space, and click."""
    message = message or TIPS[key]
    describe(control, tr(message))
    btn = QPushButton()
    btn.setObjectName("helper")
    btn.setAccessibleName(tr("Подсказка · ") + title)
    btn.setFixedSize(18, 18)
    btn.setIcon(icon("help", MINT))
    btn.setIconSize(QSize(16, 16))
    btn.setCursor(Qt.WhatsThisCursor)
    describe(btn, tr(message))
    btn.clicked.connect(lambda: QToolTip.showText(
        btn.mapToGlobal(QPoint(0, btn.height())), btn.toolTip(), btn))
    return btn


# Article order matches the seven workflow steps, with reference topics after them.
ARTICLES = (
    ("От видео до результата", (
        ("Подготовьте материал", "Возьмите два коротких ролика. Для SRC важны резкие кадры с разными выражениями и поворотами головы. DST задаёт сцену, движение и звук."),
        ("Соберите два набора", "На шаге 1 извлеките кадры SRC и DST. На шаге 2 попробуйте S3FD, Whole Face и 512 px. Откройте обе папки aligned, проверьте ракурсы и уберите из набора посторонние лица."),
        ("Проверьте маски и начните обучение", "Для Whole Face можно начать с готовой маски XSeg. На шаге 4 выберите архитектуру, создайте модель в консоли и следите за превью. Для выхода с сохранением нажмите Enter в окне превью."),
        ("Выберите результат", "Для DeepFaceLive или Rope переходите к экспорту DFM на шаге 5. Для готового ролика сразу переходите к слиянию на шаге 6, затем соберите MP4 на шаге 7."),
    ), "Уже есть папки aligned с лицами DFL? Скопируйте их в data_src и data_dst внутри workspace. После проверки наборов можно сразу перейти к маскам или обучению."),
    ("Выбор видео и частоты кадров", (
        ("Укажите SRC и DST", "Перетащите ролики в карточки или нажмите «Выбрать видео». Чтобы Classic нашёл видео при следующем запуске, оставьте в workspace по одному файлу с именами data_src и data_dst, например data_src.mp4."),
        ("Настройте частоту SRC", TIPS["fps"]),
        ("Проверьте декодер", TIPS["engine"]),
        ("Извлеките две последовательности", "Запустите извлечение сначала для одного видео, затем для другого. Откройте папки data_src и data_dst значком папки. Нажмите F5, если счётчики не обновились."),
    ), "Перед повторным извлечением скопируйте нужные PNG. Замена ролика в карточке не заменяет старые кадры и лица в workspace."),
    ("Как получить чистый набор лиц", (
        ("Выберите детектор", TIPS["detector"]),
        ("Согласуйте область SRC и DST", TIPS["crop"]),
        ("Задайте размер", TIPS["size"]),
        ("Выберите качество JPEG", TIPS["quality"]),
        ("Ограничьте число лиц при необходимости", TIPS["limit"]),
        ("Проверьте результат", "Извлеките лица для обеих сторон. В aligned просмотрите фронтальные кадры, профили, закрытые глаза, повороты и перекрытия. Уберите из рабочего набора ложные срабатывания и смазанные дубли."),
    ), "DFL хранит разметку и маски внутри JPEG. Обычное пересохранение в фоторедакторе может удалить эти данные. Перед повторным извлечением сделайте копии aligned."),
    ("Готовая маска или своя XSeg", (
        ("Начните с готовой модели для Whole Face", "Нажмите «Применить к SRC», дождитесь завершения, затем повторите для DST. Проверьте границы на сложных кадрах. Для Head подготовьте свою разметку на обеих сторонах."),
        ("Для своей модели разметьте примеры", "Откройте редакторы SRC и DST по очереди. Обведите нужную область на разных ракурсах. Включите примеры с волосами, руками и очками. Придерживайтесь одного правила для границ маски."),
        ("Обучите XSeg", "Выберите «Обучить XSeg» и следуйте вопросам DFL. Проверьте, как маска повторяет контур. Сохраните модель в xseg_model перед выходом."),
        ("Примените свои веса", "В строке «Примените маски» по очереди выберите SRC и DST. Само обучение не записывает предсказанные маски во все изображения."),
    ), "Редактор и применение масок меняют JPEG в aligned. Сделайте копию обоих наборов. Распакованные JPEG нужны даже при наличии faceset.pak."),
    ("Новая модель и продолжение", (
        ("Проверьте оба набора", "Нужны лица SRC и DST с разметкой DFL. Счётчик показывает файлы, но не проверяет их содержимое. Проверьте несколько примеров перед длинным запуском."),
        ("Выберите архитектуру", TIPS["model"] + " В Classic доступны SAEHD, AMP, ME и Q512."),
        ("Запустите обучение", "В консоли выберите существующее имя или создайте новое. Сверьте имя, путь и номер итерации. Batch size — число примеров за шаг. Если видеопамяти не хватает, уменьшите его при следующем запуске."),
        ("Следите за результатом", "Сравнивайте контуры лица, глаза и рот при разных поворотах в предпросмотре. Нажмите P для обновления. Одно значение ошибки не показывает качество всех ракурсов."),
        ("Сохраните работу", TIPS["interval"] + " Клавиша B создаёт резервную копию. Enter в окне превью сохраняет модель и завершает обучение."),
    ), "Чтобы продолжить позже, сохраните весь комплект файлов модели в workspace/model, включая .dat и .npy. Для продолжения обучения одного .dfm недостаточно."),
    ("Экспорт для DeepFaceLive и Rope", (
        ("Найдите сохранённую модель", "После сохранения и выхода из обучения нажмите F5. Выберите ту же архитектуру вверху. Если модель не найдена, проверьте комплект .dat и .npy в workspace/model."),
        ("Создайте DFM", "Нажмите «Экспортировать .dfm» и проверьте путь. Выберите нужное имя в консоли. Если DFL предлагает квантование, для совместимости оставьте его выключенным."),
        ("Подключите файл", "Проверьте дату нового .dfm в model. Для DeepFaceLive скопируйте его в каталог моделей DFM своей установки и выберите в Face swap (DFM). Для Rope используйте каталог dfl_models."),
        ("Проверьте результат", "Откройте модель в программе инференса. Проверьте маску, цвет лица и повороты головы на коротком фрагменте."),
    ), "Сохраните копию предыдущего .dfm, если он ещё нужен. Для сборки обычного видео экспорт можно пропустить."),
    ("Слияние с кадрами DST", (
        ("Сверьте входные данные", "В data_dst должны находиться исходные кадры, в data_dst/aligned — соответствующие им лица с метаданными. Выберите архитектуру обученной модели."),
        ("Откройте Merger", "Нажмите «Открыть Merger», подтвердите папки и укажите имя модели в консоли. Для визуальной настройки выберите интерактивный режим, когда DFL его предложит."),
        ("Настройте переходы", "Проверьте анфас, профиль и кадр с перекрытием. Если виден шов, скорректируйте границу и размытие маски. Сравните оттенки лица и шеи при разном освещении."),
        ("Обработайте последовательность", "Завершите обработку всех кадров. Проверьте начало и конец в data_dst/merged и маски в merged_mask. Затем перейдите к сборке видео."),
    ), "Перед новым запуском сохраните нужные результаты из merged и merged_mask. Файлы в этих папках могут быть заменены."),
    ("Сборка ролика и маски", (
        ("Укажите исходный DST", "Выберите тот же ролик, из которого извлекали кадры DST. Он задаёт частоту кадров и служит источником звука при наличии аудиодорожки."),
        ("Проверьте кадры слияния", "Откройте merged, проверьте порядок и количество кадров. При пропусках вернитесь к слиянию. Не смешивайте результаты разных роликов."),
        ("Выберите битрейт", TIPS["bitrate"]),
        ("Соберите MP4", "Нажмите «Собрать MP4». Откройте workspace/result.mp4 и проверьте синхронность звука в начале и конце. «Сохранить маску» создаёт отдельный result_mask.mp4 из merged_mask без звука."),
    ), "Предыдущие result.mp4 и result_mask.mp4 могут быть заменены. Скопируйте их заранее и не выбирайте эти файлы как входной DST."),
    ("Если что-то пошло не так", (
        ("Нет превью или отображается CPU", "Выберите «Только CPU» в разделе превью и откройте файл заново. В режиме NVIDIA / авто неподдерживаемый кодек или драйвер приводит к переходу на CPU. Это не меняет устройство обучения."),
        ("Счётчики пустые", "Нажмите F5. Проверьте, что открыли workspace этой копии Classic. Для извлечения лиц нужны кадры в data_src и data_dst. Для масок нужны JPEG с метаданными в aligned."),
        ("Не найдена модель", "Сверьте архитектуру и имя файла, например demo_SAEHD_data.dat. Проверьте веса рядом с ним. Веса XSeg должны находиться в xseg_model. Файлы .pt открываются в Torch Studio."),
        ("Не хватает видеопамяти, OOM", "Уменьшите batch size в настройках DFL и закройте другие задачи на GPU, если это возможно. " + TIPS["device"]),
        ("Окно ждёт ответа", "Переключитесь в консоль DFL и прочитайте последний вопрос. Ввод параметров и управление превью происходят в разных окнах. Пока идёт задача, повторный запуск заблокирован."),
        ("Нет звука или он отстаёт", "Проверьте наличие звука в оригинале DST и полноту merged. Убедитесь, что открыли result.mp4. Видео маски собирается без аудио."),
    ), "После завершения процесса всегда проверяйте файлы в папке назначения. Код выхода сам по себе не подтверждает качество результата."),
    ("Управление с клавиатуры", (
        ("Classic", "F1 открывает справку для текущего шага. F5 обновляет сведения о файлах. Alt + 1–7 переключает этапы. Tab переводит фокус, пробел нажимает выбранную кнопку."),
        ("Справка", "Ctrl + F переводит курсор в поиск. Стрелки вверх и вниз в списке меняют тему. Esc закрывает справку."),
        ("Окно предпросмотра DFL", "S — сохранить, B — резервная копия, P — обновить, пробел — следующий вид, L — изменить диапазон графика. Enter сохраняет и завершает обучение."),
    ), "Клавиши обучения работают в активном окне предпросмотра DFL. В консоли Enter подтверждает ответ на текущий вопрос."),
)


def normalized(value):
    return value.casefold().replace("ё", "е")


class Guide(QDialog):
    def __init__(self, studio, articles=ARTICLES, steps=None, navigate=None, product="CLASSIC"):
        super().__init__(studio)
        self.steps = steps if steps is not None else studio.steps
        self.navigate = navigate or studio.show_step
        self.product = product
        self.articles = [(tr(title), [(tr(head), tr(body)) for head, body in items], tr(note))
                         for title, items, note in articles]
        self.setObjectName("guide")
        self.setWindowTitle(tr("Справка и руководства · DFL Studio"))
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setMinimumSize(720, 470)
        self.setLayoutDirection(studio.layoutDirection())
        area = QApplication.primaryScreen().availableGeometry()
        self.resize(min(980, area.width()-48), min(710, area.height()-72))
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        rail = QFrame()
        rail.setObjectName("topics")
        rail.setFixedWidth(235)
        layout.addWidget(rail)
        menu = QVBoxLayout(rail)
        menu.setContentsMargins(14, 20, 14, 16)
        menu.setSpacing(13)
        heading = QLabel(tr("Руководства"))
        heading.setObjectName("guideTitle")
        menu.addWidget(heading)
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("Поиск по справке"))
        self.search.setAccessibleName(tr("Поиск по справке"))
        self.search.setClearButtonEnabled(True)
        menu.addWidget(self.search)
        self.listing = QListWidget()
        self.listing.setAccessibleName(tr("Темы"))
        self.listing.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.listing.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.listing.setIconSize(QSize(18, 18))
        menu.addWidget(self.listing, 1)
        links = [("spark", tr("Быстрый старт"))] + [(s[0], s[1]) for s in self.steps]
        links += [("help", tr("Частые проблемы")), ("grid", tr("Клавиши"))]
        self.index_text = []
        for (glyph, name), (title, items, note) in zip(links, self.articles):
            QListWidgetItem(icon(glyph, MINT), name, self.listing)
            self.index_text.append(normalized(" ".join([name, title, note] + [v for pair in items for v in pair])))
        self.count = QLabel()
        self.count.setObjectName("caption")
        menu.addWidget(self.count)
        body = QVBoxLayout()
        body.setContentsMargins(24, 22, 24, 20)
        body.setSpacing(12)
        layout.addLayout(body, 1)
        self.section = QLabel()
        self.section.setObjectName("accent")
        body.addWidget(self.section)
        self.article = QTextBrowser()
        self.article.setAccessibleName(tr("Текст руководства"))
        self.article.setFrameShape(QFrame.NoFrame)
        self.article.setOpenLinks(False)
        self.article.setOpenExternalLinks(False)
        body.addWidget(self.article, 1)
        bottom = QHBoxLayout()
        body.addLayout(bottom)
        self.jump = QPushButton()
        self.jump.setIcon(icon("arrow", MINT))
        self.jump.setObjectName("next")
        self.jump.clicked.connect(self.open_step)
        bottom.addWidget(self.jump)
        bottom.addStretch()
        close = QPushButton(tr("Закрыть"))
        close.clicked.connect(self.close)
        bottom.addWidget(close)
        for btn in (self.jump, close):
            btn.setCursor(Qt.PointingHandCursor)
            btn.setAutoDefault(False)
        self.listing.currentRowChanged.connect(self.render)
        self.search.textChanged.connect(self.filter_topics)
        QShortcut(QKeySequence.Find, self, self.focus_search)
        self.filter_topics("")

    def focus_search(self):
        self.search.setFocus()
        self.search.selectAll()

    def show_topic(self, number):
        self.search.clear()
        self.listing.setCurrentRow(number)
        self.render(number)
        self.show()
        self.raise_()
        self.activateWindow()
        self.listing.setFocus()

    def filter_topics(self, value):
        terms = normalized(value).split()
        matches = []
        for i, contents in enumerate(self.index_text):
            visible = all(word in contents for word in terms)
            self.listing.item(i).setHidden(not visible)
            if visible:
                matches.append(i)
        self.count.setText(tr("Темы   %d / %d      Ctrl + F") % (len(matches), len(self.articles)))
        if self.listing.currentRow() not in matches:
            self.listing.setCurrentRow(matches[0] if matches else -1)
        self.render(self.listing.currentRow())

    def render(self, number):
        if number < 0:
            self.section.setText(tr("ПОИСК"))
            self.article.setExtraSelections([])
            self.article.setPlainText(tr("Тем не найдено. Попробуйте «маски», «битрейт» или «DFM»."))
            self.jump.hide()
            return
        title, items, note = self.articles[number]
        step = 1 <= number <= len(self.steps)
        self.section.setText(tr("ШАГ  %02d   /   %s") % (number, self.steps[number-1][1].upper())
                             if step else self.product + "   /   " + self.listing.item(number).text().upper())
        self.jump.setVisible(step or number == 0)
        if step or number == 0:
            self.jump.setText(tr("  К шагу «%s»") % self.steps[max(0, number-1)][1])
        parts = ['<h1 style="font-size:23px;margin-top:0">%s</h1>' % escape(title)]
        for n, (heading, body) in enumerate(items, 1):
            parts.append('<p style="font-size:16px;margin-top:16px;margin-bottom:4px">'
                         '<b><span style="color:#63e7cc">%02d &nbsp;</span>%s</b></p>'
                         '<p style="color:#c3cedd;font-size:14px;margin-top:0">%s</p>'
                         % (n, escape(heading), escape(body)))
        parts.append('<p style="color:#c5b7ff;font-size:14px;margin-top:18px">'
                     '<b>%s</b><br>%s</p>' % (escape(tr("На заметку")), escape(note)))
        html = "".join(parts)
        if self.isRightToLeft():
            html = html.replace("<p ", '<p dir="rtl" ').replace("<h1 ", '<h1 dir="rtl" ')
        self.article.setHtml(html)
        self.article.verticalScrollBar().setValue(0)
        self.highlight()

    def highlight(self):
        # The reference contains plain BMP text. Search the rendered text so
        # input never becomes a regular expression or part of the HTML.
        text = normalized(self.article.toPlainText())
        matches = []
        for term in set(normalized(self.search.text()).split()):
            offset = text.find(term)
            while offset >= 0:
                item = QTextEdit.ExtraSelection()
                item.cursor = QTextCursor(self.article.document())
                item.cursor.setPosition(offset)
                item.cursor.setPosition(offset + len(term), QTextCursor.KeepAnchor)
                item.format.setBackground(QColor("#5be3c6"))
                item.format.setForeground(QColor("#101319"))
                matches.append(item)
                offset = text.find(term, offset + len(term))
        self.article.setExtraSelections(matches)
        if matches:
            first = min(matches, key=lambda match: match.cursor.selectionStart())
            y = self.article.cursorRect(first.cursor).top()
            if y > self.article.viewport().height() - 70:
                self.article.verticalScrollBar().setValue(y - 42)

    def open_step(self):
        number = self.listing.currentRow()
        if 0 <= number <= len(self.steps):
            self.navigate(max(0, number-1))
            self.close()
