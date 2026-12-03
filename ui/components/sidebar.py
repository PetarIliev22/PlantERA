from ui.common.PySide6_Qt import *
from utils.paths import resource_path
from config.config_loader import load_config
from utils.svg_icons import svg_icon
from ui.components.sidebar_profile import SidebarProfile
from config.version import APP_VERSION

sidebar = load_config("sidebar.json")["sidebar"]

class Sidebar(QFrame):
    page_changed = Signal(str)

    def __init__(self, parent, permissions, full_access=False):
        super().__init__(parent)

        self.pages = sidebar
        self.active_name = None

        self.setObjectName("sidebar")
        self.setFixedWidth(260)
        self.create_ui()
        self.set_permissions(permissions, full_access)

    def create_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 0, 15, 20)
        layout.setSpacing(10)

        logo = QLabel()
        logo.setObjectName("sidebarLogo")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setFixedHeight(90)

        pixmap = QPixmap(
            str(resource_path(
                "assets", "img", "logo", "plantera_full_logo.png"
            ))
        )

        dpr = logo.devicePixelRatioF()
        scaled = pixmap.scaled(
            round(210 * dpr),
            round(90 * dpr),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        scaled.setDevicePixelRatio(dpr)
        logo.setPixmap(scaled)

        layout.addWidget(logo)
        layout.addSpacing(20)
            
        self.indicator = QFrame(self)
        self.indicator.setObjectName("activeIndicator")
        self.indicator.setFixedSize(4, 54)
        self.indicator.move(0, 118)
        self.indicator.setVisible(bool(self.pages))

        self.buttons = {}

        for index, item in enumerate(self.pages):
            name = item["name"]
            active = name == self.active_name

            button = QPushButton("  " + item["text"], self)

            button.setObjectName("sidebarButton")
            button.setProperty("active", active)
            button.setProperty("icon_name", item["icon"])
            button.setFixedHeight(54)

            color = "#FFFFFF" if active else "#64748B"
            button.setIcon(svg_icon(item["icon"], color, 18))
            button.setIconSize(QSize(18, 18))
            button.setCursor(Qt.CursorShape.PointingHandCursor)

            button.clicked.connect(
                lambda checked=False, page=name: self.set_active(page)
            )

            self.buttons[name] = button
            layout.addWidget(button)

            opacity = QGraphicsOpacityEffect(button)
            button.setGraphicsEffect(opacity)
            opacity.setOpacity(0.0)

            animation = QPropertyAnimation(opacity, b"opacity", button)
            animation.setDuration(900)
            animation.setStartValue(0.0)
            animation.setEndValue(1.0)
            animation.setEasingCurve(QEasingCurve.Type.OutCubic)

            button.fade_animation = animation

            QTimer.singleShot(
                index * 70,
                animation.start
            )

        layout.addStretch()
        self.profile = SidebarProfile(self)
        layout.addWidget(self.profile)
        layout.addSpacing(10)
        
        footer = QLabel(f"© 2026 PLANTERA® Software • v{APP_VERSION}")
        footer.setObjectName("sidebarFooter")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(footer)
        self.indicator.raise_()

    def get_icon(self, icon_name):
        return QIcon(
            str(resource_path("assets", "img", "icons", icon_name))
        )

    def update_button(self, name, active):
        button = self.buttons[name]

        button.setProperty("active", active)

        color = "#FFFFFF" if active else "#64748B"
        button.setIcon(
            svg_icon(button.property("icon_name"), color, 20)
        )

        button.style().unpolish(button)
        button.style().polish(button)
        button.update()

    def set_active(self, name):
        button = self.buttons.get(name)

        if not button or not button.isEnabled() or name == self.active_name:
            return

        if self.active_name in self.buttons:
            self.update_button(self.active_name, False)

        self.active_name = name
        self.update_button(name, True)
        self.indicator.move(0, button.mapTo(self, QPoint(0, 0)).y())
        self.page_changed.emit(name)
        
    def set_permissions(self, permissions, full_access=False):
        allowed = [
            item["name"] for item in self.pages
            if full_access or item["name"] in permissions
        ]

        if self.active_name not in allowed:
            self.active_name = next(iter(allowed), None)

        for name, button in self.buttons.items():
            enabled = name in allowed
            button.setVisible(enabled)
            button.setEnabled(enabled)
            self.update_button(name, name == self.active_name)

        self.indicator.setVisible(bool(allowed))
        self.layout().activate()

        if self.active_name:
            button = self.buttons[self.active_name]
            self.indicator.move(0, button.mapTo(self, QPoint(0, 0)).y())
