"""Use the binding already loaded by the current desktop, never load both."""
import sys

if "PySide6.QtWidgets" in sys.modules:
    from PySide6.QtCore import Qt, QPoint, QPointF, QRectF, QSize, QProcess, QTimer, Signal as pyqtSignal
    from PySide6.QtGui import (QColor, QIcon, QKeySequence, QPainter, QPainterPath, QPen,
                               QPixmap, QPolygonF, QRadialGradient, QShortcut, QTextCursor)
    from PySide6.QtSvg import QSvgRenderer
    from PySide6.QtWidgets import (QApplication, QDialog, QFrame, QHBoxLayout, QLabel,
                                   QLineEdit, QListWidget, QListWidgetItem, QPushButton,
                                   QSizePolicy, QTextBrowser, QTextEdit, QToolTip, QVBoxLayout)
else:
    from PyQt5.QtCore import Qt, QPoint, QPointF, QRectF, QSize, QProcess, QTimer, pyqtSignal
    from PyQt5.QtGui import (QColor, QIcon, QKeySequence, QPainter, QPainterPath, QPen,
                             QPixmap, QPolygonF, QRadialGradient, QTextCursor)
    from PyQt5.QtSvg import QSvgRenderer
    from PyQt5.QtWidgets import (QApplication, QDialog, QFrame, QHBoxLayout, QLabel,
                                 QLineEdit, QListWidget, QListWidgetItem, QPushButton,
                                 QShortcut, QSizePolicy, QTextBrowser, QTextEdit, QToolTip, QVBoxLayout)
