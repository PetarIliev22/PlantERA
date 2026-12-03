from enum import Enum
from ui.common.PySide6_Qt import *
from utils.paths import resource_path
from config.config_loader import load_config
from utils.overlay import show_overlay, remove_overlay

texts = load_config("boot_dialog.json")

class BootState(Enum):
    WAITING = "waiting"
    SUCCESS = "success"
    FAILED = "failed"

class BootDialog(QDialog):
    cancelling = Signal(bool)

    def __init__(self, parent, port, on_connected, on_log=None):
        super().__init__(parent)

        from services.device.device_service import DeviceService

        self.overlay = None

        self.setWindowFlags(
            Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setModal(True)
        self.setFixedSize(460, 450)

        self.on_log = on_log
        self.port = port
        self.button_action = None
        self.on_connected = on_connected
        self.cancelled = False

        self.cancel_timer = QTimer(self)
        self.cancel_timer.setInterval(50)
        self.cancel_timer.timeout.connect(self.finish_cancel)

        self.service = DeviceService()
        self.service.detected.connect(self.device_detected)
        self.service.failed.connect(self.connection_failed)

        self.create_ui()
        self.set_state(BootState.WAITING)
        self.service.start(self.port)

    def create_ui(self):
        self.card = QFrame(self)
        self.card.setObjectName("bootCard")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(self.card)

        layout = QVBoxLayout(self.card)
        layout.setContentsMargins(30, 28, 30, 28)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        self.boot_image = QLabel()
        self.boot_image.setObjectName("bootImage")
        self.boot_image.setFixedSize(320, 150)
        self.boot_image.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.title_label = QLabel()
        self.title_label.setObjectName("bootTitle")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.description = QLabel()
        self.description.setObjectName("bootDescription")
        self.description.setWordWrap(True)
        self.description.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.status_label = QLabel()
        self.status_label.setObjectName("bootStatus")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.button = QPushButton()
        self.button.setObjectName("bootButton")
        self.button.setFixedSize(110, 36)

        layout.addSpacing(18)

        layout.addWidget(
            self.boot_image,
            alignment=Qt.AlignmentFlag.AlignHCenter
        )
        layout.addSpacing(16)

        layout.addWidget(self.title_label)
        layout.addSpacing(10)

        layout.addWidget(self.description)
        layout.addSpacing(20)

        layout.addWidget(self.status_label)
        layout.addSpacing(20)

        layout.addWidget(
            self.button,
            alignment=Qt.AlignmentFlag.AlignHCenter
        )

    def set_state(self, state):
        self.state = state

        data = texts[state.value]
        image_path = resource_path(*data["image"].split("/"))

        pixmap = QPixmap(str(image_path))
        dpr = self.boot_image.devicePixelRatioF()

        scaled = pixmap.scaled(
            round(280 * dpr),
            round(150 * dpr),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        scaled.setDevicePixelRatio(dpr)
        self.boot_image.setPixmap(scaled)

        self.title_label.setText(data["title"])
        self.description.setText(data["description"])
        self.status_label.setText(data["status"])
        self.status_label.setProperty("state", state.value)

        self.button.setText(data.get("button", "Cancel"))

        actions = {
            BootState.WAITING: self.reject,
            BootState.SUCCESS: self.accept,
            BootState.FAILED: self.try_again,
        }

        self.set_button_action(actions[state])

        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)

    def device_detected(self, info):
        if self.cancelled:
            return

        self.set_state(BootState.SUCCESS)
        self.on_connected(info)

    def connection_failed(self):
        if self.cancelled:
            return

        self.set_state(BootState.FAILED)

        if self.on_log:
            self.on_log("connection_failed", "ERROR", {"port": self.port})

    def try_again(self):
        if not self.service.start(self.port):
            return

        self.set_state(BootState.WAITING)

        if self.on_log:
            self.on_log("retry_connection", "INFO", {"port": self.port})

    def reject(self):
        if self.state is BootState.SUCCESS:
            self.accept()
        else:
            self.cancel()

    def cancel(self):
        if self.cancelled:
            return

        self.cancelled = True
        self.button.setEnabled(False)

        self.cancelling.emit(True)
        self.hide()

        self.service.stop()

        if self.on_log:
            self.on_log("connection_cancelling", "WARNING", {"port": self.port})

        if self.service.is_running:
            self.cancel_timer.start()
        else:
            self.finish_cancel()

    def finish_cancel(self):
        if self.service.is_running:
            return

        self.cancel_timer.stop()
        self.cancelling.emit(False)

        if self.on_log:
            self.on_log("connection_cancelled", "WARNING", {"port": self.port})

        super().reject()

    def set_button_action(self, action):
        if self.button_action is not None:
            self.button.clicked.disconnect(self.button_action)

        self.button.clicked.connect(action)
        self.button_action = action

    def showEvent(self, event):
        super().showEvent(event)

        if self.overlay is None and self.parentWidget():
            self.overlay = show_overlay(self.parentWidget().window())

        self.raise_()

    def hideEvent(self, event):
        remove_overlay(self.overlay)
        self.overlay = None

        super().hideEvent(event)