from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from pages.homepage import HomePage
from pages.searchpage import SearchPage


class SidebarButton(QPushButton):
    def __init__(self, icon_char, label, parent=None):
        super().__init__(parent)
        self.icon_char = icon_char
        self.label_text = label
        self.setCheckable(True)
        self.setFixedHeight(52)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.NoFocus)
        self._apply_style(False)

    def _apply_style(self, active: bool):
        if active:
            self.setStyleSheet("""
                QPushButton {
                    background-color: #2a2040;
                    border: none;
                    border-left: 3px solid #5D3FD3;
                    border-radius: 0px;
                    text-align: left;
                    padding-left: 20px;
                    color: #ffffff;
                    font-family: 'Segoe UI';
                    font-size: 13px;
                    font-weight: 600;
                    letter-spacing: 0.3px;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    border: none;
                    border-left: 3px solid transparent;
                    border-radius: 0px;
                    text-align: left;
                    padding-left: 20px;
                    color: #8a8a9a;
                    font-family: 'Segoe UI';
                    font-size: 13px;
                    font-weight: 500;
                    letter-spacing: 0.3px;
                }
                QPushButton:hover {
                    background-color: #222028;
                    color: #c8c8d8;
                    border-left: 3px solid #3d2d8a;
                }
            """)

    def setActive(self, active: bool):
        self._apply_style(active)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Draw icon
        icon_font = QFont("Segoe UI Emoji", 15)
        painter.setFont(icon_font)
        if self.isChecked():
            painter.setPen(QColor("#9b7ff5"))
        else:
            painter.setPen(QColor("#5a5a6e"))

        icon_rect = QRect(20, 0, 30, self.height())
        painter.drawText(icon_rect, Qt.AlignVCenter | Qt.AlignLeft, self.icon_char)

        # Draw label
        label_font = QFont("Segoe UI", 12)
        label_font.setWeight(QFont.DemiBold if self.isChecked() else QFont.Medium)
        painter.setFont(label_font)

        if self.isChecked():
            painter.setPen(QColor("#ffffff"))
        else:
            painter.setPen(QColor("#8a8a9a"))

        label_rect = QRect(54, 0, self.width() - 60, self.height())
        painter.drawText(label_rect, Qt.AlignVCenter | Qt.AlignLeft, self.label_text)


class Sidebar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(210)
        self.setStyleSheet("background-color: #141418; border-right: 1px solid #2a2a32;")
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── Logo / App name ──
        logo_widget = QWidget()
        logo_widget.setFixedHeight(72)
        logo_widget.setStyleSheet("background-color: #141418; border-bottom: 1px solid #2a2a32;")
        logo_layout = QHBoxLayout(logo_widget)
        logo_layout.setContentsMargins(20, 0, 16, 0)

        hex_icon = QLabel("⬡")
        hex_icon.setStyleSheet("""
            color: #7c5ce8;
            font-size: 22px;
            background: transparent;
            padding: 0;
        """)

        app_name = QLabel("HexVault")
        app_name.setStyleSheet("""
            color: #f0f0f5;
            font-family: 'Segoe UI';
            font-size: 17px;
            font-weight: 700;
            letter-spacing: 0.5px;
            background: transparent;
        """)

        logo_layout.addWidget(hex_icon)
        logo_layout.addWidget(app_name)
        logo_layout.addStretch()
        layout.addWidget(logo_widget)

        # ── Section label ──
        nav_label = QLabel("NAVIGATION")
        nav_label.setContentsMargins(24, 20, 0, 8)
        nav_label.setStyleSheet("""
            color: #44445a;
            font-family: 'Segoe UI';
            font-size: 9px;
            font-weight: 700;
            letter-spacing: 2px;
            background: transparent;
        """)
        layout.addWidget(nav_label)

        # ── Nav buttons ──
        self.home_btn    = SidebarButton("⌂", "Home")
        self.search_btn  = SidebarButton(">", "Search")

        self.buttons = [self.home_btn, self.search_btn]
        for btn in self.buttons:
            layout.addWidget(btn)

        layout.addStretch()

        # ── Divider ──
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet("color: #2a2a32; background-color: #2a2a32; margin: 0 16px;")
        divider.setFixedHeight(1)
        layout.addWidget(divider)

        # ── Version tag ──
        version = QLabel("v1.0.0")
        version.setAlignment(Qt.AlignCenter)
        version.setContentsMargins(0, 10, 0, 16)
        version.setStyleSheet("""
            color: #35354a;
            font-family: 'Segoe UI';
            font-size: 10px;
            letter-spacing: 1px;
            background: transparent;
        """)
        layout.addWidget(version)

    def set_active(self, index: int):
        for i, btn in enumerate(self.buttons):
            btn.setChecked(i == index)
            btn.setActive(i == index)
            btn.update()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("HexVault")
        self.setWindowIcon(QIcon("logo.png"))
        self.resize(1000, 680)
        self.setMinimumSize(800, 560)
        self.setStyleSheet("background-color: #1a1a1b;")

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ── Sidebar ──
        self.sidebar = Sidebar()
        main_layout.addWidget(self.sidebar)

        # ── Stacked pages ──
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background-color: #1a1a1b;")

        self.home_page    = HomePage()
        self.search_page  = SearchPage()

        self.search_page.set_main_window(self)

        self.stack.addWidget(self.home_page)    
        self.stack.addWidget(self.search_page)  

        main_layout.addWidget(self.stack, 1)

        # ── Wire up buttons ──
        self.sidebar.home_btn.clicked.connect(lambda: self._switch(0))
        self.sidebar.search_btn.clicked.connect(lambda: self._switch(1))

        # Default active
        self._switch(0)

    def _switch(self, index: int):
        self.stack.setCurrentIndex(index)
        self.sidebar.set_active(index)