from ui.common.PySide6_Qt import *
from PySide6.QtWidgets import QCheckBox
from PySide6.QtGui import QPainter, QColor

class ToggleSwitch(QCheckBox):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFixedSize(44, 24)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggled.connect(self.update)

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)

        painter.fillRect(self.rect(), QColor("#F8FAFC"))

        if self.isEnabled():
            color = "#1687F8" if self.isChecked() else "#CBD5E1"
        else:
            color = "#A5CDF5" if self.isChecked() else "#E2E8F0"

        painter.setBrush(QColor(color))
        painter.drawRoundedRect(0, 0, 44, 24, 12, 12)

        x = 23 if self.isChecked() else 3

        painter.setBrush(QColor("#FFFFFF"))
        painter.drawEllipse(x, 3, 18, 18)

        painter.end()