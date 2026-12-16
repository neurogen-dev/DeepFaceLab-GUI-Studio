"""Qt-only artwork and read-only media thumbnails for Classic."""
from functools import lru_cache
import json
import os
from pathlib import Path
import re

from .shared_qt import (Qt, QPointF, QRectF, QSize, QProcess, QTimer, pyqtSignal, QColor,
                        QIcon, QPainter, QPainterPath, QPen, QPixmap, QPolygonF, QRadialGradient,
                        QSvgRenderer, QPushButton, QSizePolicy)
from .i18n import tr

from .pipeline import VIDEOS

MINT = "#63e7cc"
IRIS = "#b4a2ff"
TEXT = "#edf2f9"
MUTED = "#a1adbf"
ASSETS = Path(__file__).resolve().parent / "icons"
PATHS = {
    "reload": "M21 11a9 9 0 1 0-2 7M21 4v7h-7",
    "add": "M12 5v14M5 12h14",
    "arrow": "M4 12h16m-6 -6 6 6-6 6",
    "back": "M20 12H4m6 -6 -6 6 6 6",
    "chevron": "M6 9l6 6 6-6",
    "check": "M4 12l5 5L20 6",
    "layers": "M2 8l10-5 10 5-10 5zM2 12l10 5 10-5M2 16l10 5 10-5",
}


@lru_cache(maxsize=96)
def icon(name, color=MUTED):
    if name in PATHS:
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
               '<path d="%s" fill="none" stroke="%s" stroke-width="1.8" '
               'stroke-linecap="round" stroke-linejoin="round"/></svg>' % (PATHS[name], color))
    else:
        svg = re.sub("#[0-9a-fA-F]{6}", color, (ASSETS / (name + ".svg")).read_text())
    pix = QPixmap(64, 64)
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    QSvgRenderer(svg.encode()).render(painter)
    painter.end()
    return QIcon(pix)


def tint(color, alpha):
    c = QColor(color)
    c.setAlpha(alpha)
    return c


def portrait(p, color):
    # Half-sections of the brow, orbital rim, nose, lips and jaw. Rotate
    # the paired heads towards the centre of the workspace.
    sections = [
        (-90, 11, (13, 13, 12, 11, 9, 7, 3, -1)),
        (-85, 35, (30, 30, 30, 28, 26, 21, 13, -4)),
        (-72, 52, (49, 49, 48, 46, 41, 32, 20, -5)),
        (-51, 63, (61, 61, 60, 58, 52, 40, 25, -4)),
        (-30, 66, (63, 63, 63, 62, 58, 46, 24, -4)),
        (-19, 65, (65, 67, 68, 67, 63, 47, 22, -3)),
        (-12, 64, (64, 60, 56, 56, 54, 43, 21, -3)),
        (-6, 63, (66, 59, 55, 60, 55, 43, 21, -3)),
        (-2, 63, (69, 60, 58, 55, 55, 46, 25, -3)),
        (6, 62, (75, 64, 57, 56, 55, 49, 30, -3)),
        (16, 60, (83, 71, 60, 56, 52, 46, 30, -4)),
        (21, 59, (79, 73, 68, 56, 49, 40, 23, -6)),
        (26, 57, (66, 64, 62, 56, 47, 38, 20, -8)),
        (35, 55, (65, 67, 63, 57, 45, 34, 17, -10)),
        (40, 54, (69, 69, 65, 57, 44, 33, 15, -8)),
        (43, 53, (65, 65, 63, 56, 43, 32, 14, -6)),
        (48, 51, (68, 67, 62, 54, 42, 31, 15, 0)),
        (55, 48, (62, 62, 59, 53, 42, 32, 20, 9)),
        (68, 39, (64, 64, 62, 57, 50, 43, 34, 24)),
        (79, 24, (60, 60, 59, 58, 56, 53, 48, 39)),
        (82, 12, (53, 53, 53, 52, 51, 50, 49, 47)),
    ]
    points = []
    for j, (y, width, depths) in enumerate(sections):
        row = []
        for i in range(-7, 8):
            k = abs(i)
            x = width * (0, .14, .27, .45, .66, .83, .95, 1)[k] * (-1 if i < 0 else 1)
            z = depths[k]
            dy = {5: (2, 1, -1, -4, -3, 2, 3, 0), 7: (0, 0, 1, -3, -1, 0, 0, 0),
                  8: (0, 0, -2, 1, -4, 0, 0, 0), 11: (1, 1, -2, 0, 1, 2, 2, 0),
                  14: (0, -2, -1, 2, 0, 0, 0, 0)}.get(j)
            row.append(QPointF(x * .91 + (z - 25) * .415, y + (dy[k] if dy else 0) + z * .055))
        points.append(row)
    for j in range(1, len(points)):
        for i in range(14):
            a, b = points[j-1][i:i+2]
            d, c = points[j][i:i+2]
            if b.x() < a.x() and c.x() < d.x():
                continue
            light = (i * 17 + j * 43) % 39
            p.setPen(QPen(tint(color, 70 + light * 2), .68))
            p.setBrush(tint(color, 9 + light))
            p.drawPolygon(QPolygonF([a, b, c, d]))
            p.setPen(QPen(tint(color, 50 + light), .55))
            if (i+j) % 2:
                p.drawLine(a, c)
            else:
                p.drawLine(b, d)
    p.setPen(Qt.NoPen)
    for j, row in enumerate(points):
        for i, pt in enumerate(row):
            if (i * 11 + j * 3) % 5 == 0 or i == 7:
                p.setBrush(tint(color, 45))
                p.drawEllipse(pt, 3, 3)
                p.setBrush(QColor("#d4fff8") if color == MINT else QColor("#f0eaff"))
                p.drawEllipse(pt, 1.15, 1.15)


def backdrop(p, w, h, color, face):
    centre = QPointF(w / 2, h * .5)
    grad = QRadialGradient(centre, max(w * .59, h * .7))
    grad.setColorAt(0, QColor("#164944" if color == MINT else "#392f61"))
    grad.setColorAt(1, QColor("#101921" if color == MINT else "#181829"))
    p.fillRect(QRectF(0, 0, w, h), grad)
    p.save()
    p.translate(centre)
    p.setPen(QPen(tint(color, 21), .65))
    for x in range(0, w // 2 + 1, 24):
        for xx in {x, -x}:
            p.drawLine(xx, -h, xx, h)
    for y in range(0, h // 2 + 1, 24):
        for yy in {y, -y}:
            p.drawLine(-w, yy, w, yy)
    if color == IRIS:
        p.scale(-1, 1)
    scale = min(h / 205., w / 255.)
    p.scale(scale, scale)
    p.setBrush(Qt.NoBrush)
    for r in (98, 117, 146):
        p.setPen(QPen(tint(color, 44), .75))
        p.drawEllipse(QPointF(), r, r)
    for n in range(90):
        p.rotate(4)
        p.setPen(QPen(tint(color, 100 if n % 3 == 0 else 46), .9))
        p.drawLine(112 if n % 3 == 0 else 115, 0, 117, 0)
    if face:
        portrait(p, color)
    p.restore()


def nvidia_allowed():
    return os.environ.get("CUDA_VISIBLE_DEVICES", "auto").strip() not in ("", "-1")


def cuvid_args(metadata):
    """Scale in the bundled CUVID decoder before transferring a frame to Qt."""
    try:
        stream = json.loads(metadata)["streams"][0]
        codec = stream["codec_name"]
        width, height = int(stream["width"]), int(stream["height"])
    except (ValueError, TypeError, KeyError, IndexError):
        return []
    if codec not in ("h264", "hevc", "vp9", "vp8", "mpeg2video", "mpeg4") or min(width, height) < 2:
        return []
    args = ["-c:v", ("mpeg2" if codec == "mpeg2video" else codec) + "_cuvid"]
    scale = min(960 / width, 540 / height)
    if scale < 1:
        w, h = (max(2, 2 * round(n * scale / 2)) for n in (width, height))
        args += ["-resize", "%dx%d" % (w, h)]
    return args


class Preview(QPushButton):
    dropped = pyqtSignal(Path)

    def __init__(self, side, selectable=False, glyph="faces"):
        super().__init__()
        self.color = MINT if side == "src" else IRIS
        self.selectable = selectable
        self.glyph = glyph
        self.setAcceptDrops(selectable)
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setObjectName("clip" if selectable else "sample")
        self.setMaximumHeight(340 if selectable else 230)
        self.setAccessibleName((tr("Выбрать видео ") if selectable else tr("Открыть папку ")) + side.upper())
        self.path = None
        self.picture = QPixmap()
        self.art = None
        self.art_ratio = 0
        self.dragging = False
        self.phase = None
        self.engine = ""
        self.decoder = QProcess(self)
        self.decoder.finished.connect(self.decoded)
        self.decoder.errorOccurred.connect(self.failed)
        self.timeout = QTimer(self, singleShot=True, interval=12000)
        self.timeout.timeout.connect(self.decoder.kill)

    def stop(self):
        self.phase = None
        self.timeout.stop()
        if self.decoder.state() != QProcess.NotRunning:
            self.decoder.kill()
            self.decoder.waitForFinished(1000)

    def load(self, path, ffmpeg=None, nvidia=True):
        self.stop()
        self.path = path
        self.engine = ""
        self.picture = QPixmap()
        self.update()
        if not path:
            return
        if ffmpeg and ffmpeg.is_file() and path.is_file():
            self.ffmpeg = ffmpeg
            probe = ffmpeg.with_name("ffprobe.exe")
            if nvidia and nvidia_allowed() and probe.is_file():
                self.phase = "probe"
                self.timeout.start(5000)
                self.decoder.start(str(probe), ["-v", "error", "-protocol_whitelist", "file,pipe",
                    "-select_streams", "v:0", "-show_entries", "stream=codec_name,width,height",
                    "-of", "json", str(path)])
            else:
                self.decode()

    def decode(self, cuvid=None):
        self.phase = "NVDEC" if cuvid else "CPU"
        args = ["-nostdin", "-v", "error", "-protocol_whitelist", "file,pipe"]
        args += cuvid or ["-hwaccel", "none", "-threads", "1"]
        args += ["-i", str(self.path), "-map", "0:v:0", "-frames:v", "1", "-an", "-sn"]
        if not cuvid:
            args += ["-vf", "scale=960:540:force_original_aspect_ratio=decrease"]
        self.timeout.start(7000 if cuvid else 12000)
        self.decoder.start(str(self.ffmpeg), args + ["-threads", "1", "-f", "image2pipe",
                                                     "-vcodec", "png", "pipe:1"])

    def failed(self, error):
        if error == QProcess.FailedToStart:
            self.decoded(1, QProcess.CrashExit)

    def decoded(self, code, status):
        self.timeout.stop()
        output = self.decoder.readAllStandardOutput()
        self.decoder.readAllStandardError()
        phase, self.phase = self.phase, None
        if not phase:
            return
        ok = not code and status == QProcess.NormalExit
        if phase == "probe":
            self.decode(cuvid_args(bytes(output)) if ok else [])
            return
        if ok and self.picture.loadFromData(output, "PNG"):
            self.engine = phase
        elif phase == "NVDEC":
            self.decode()
            return
        self.update()

    @staticmethod
    def local_video(event):
        urls = event.mimeData().urls()
        if len(urls) == 1 and urls[0].isLocalFile():
            path = Path(urls[0].toLocalFile())
            if path.suffix.lower() in VIDEOS and path.is_file():
                return path

    def dragEnterEvent(self, event):
        if self.local_video(event):
            event.acceptProposedAction()
            self.dragging = True
            self.update()

    def dragLeaveEvent(self, event):
        self.dragging = False
        self.update()

    def dropEvent(self, event):
        self.dragging = False
        path = self.local_video(event)
        if path:
            self.dropped.emit(path)
            event.acceptProposedAction()
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        w, h = self.width(), self.height()
        box = QRectF(1, 1, w-2, h-2)
        clip = QPainterPath()
        clip.addRoundedRect(box, 10, 10)
        p.setClipPath(clip)
        if self.picture.isNull():
            ratio = self.devicePixelRatioF()
            if self.art_ratio != ratio or self.art.size() != QSize(round(w * ratio), round(h * ratio)):
                self.art_ratio = ratio
                self.art = QPixmap(round(w * ratio), round(h * ratio))
                self.art.setDevicePixelRatio(ratio)
                bg = QPainter(self.art)
                bg.setRenderHint(QPainter.Antialiasing)
                backdrop(bg, w, h, self.color, self.selectable)
                if not self.selectable:
                    size = min(62, h // 2)
                    icon(self.glyph, self.color).paint(
                        bg, (w-size)//2, (h-size)//2, size, size)
                bg.end()
            p.drawPixmap(0, 0, self.art)
        else:
            p.fillRect(box, QColor("#090e14"))
            pic = self.picture.scaled(w, h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            p.drawPixmap((w-pic.width())//2, (h-pic.height())//2, pic)
        active = self.dragging or self.underMouse() or self.hasFocus()
        if active:
            p.fillRect(box, tint(self.color, 19))
        p.setPen(QPen(tint(self.color, 190), 1.5))
        for x, dx in ((17, 13), (w-17, -13)):
            for y, dy in ((17, 13), (h-17, -13)):
                p.drawLine(x, y, x+dx, y)
                p.drawLine(x, y, x, y+dy)
        if self.engine:
            badge = QRectF(w-95, h-48, 70, 25)
            p.setBrush(QColor("#d5121822"))
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(badge, 6, 6)
            p.setPen(QColor(self.color))
            p.drawText(badge, Qt.AlignCenter, self.engine)
        if self.path and self.picture.isNull():
            p.setPen(QColor(TEXT))
            p.fillRect(0, h//2-18, w, 36, QColor("#e5141b28"))
            p.drawText(self.rect(), Qt.AlignCenter, tr("Загрузка…") if self.phase else tr("Нет предпросмотра"))
        p.setClipping(False)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(tint(self.color, 245 if active else 68), 1.7 if active else 1))
        p.drawPath(clip)
