from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
import requests

class SearchPage(QWidget):
    def __init__(self):
        super().__init__()
        self.main_window = None
        self.favorite_palettes = []
        self.setStyleSheet("background-color: #1a1a1b;")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(20)

        # Header
        header = QLabel("Search HexVault")
        header.setStyleSheet("""
            color: #f0f0f5;
            font-family: 'Segoe UI';
            font-size: 22px;
            font-weight: 700;
            letter-spacing: 0.3px;
            background: transparent;
        """)
        root.addWidget(header)

        # Search bar
        search_row = QHBoxLayout()
        search_row.setSpacing(10)

        self.searchInput = QLineEdit()
        self.searchInput.setPlaceholderText("Search palettes by name, tag or color...")
        self.searchInput.setFixedHeight(42)
        self.searchInput.returnPressed.connect(self.perform_search)
        self.searchInput.setStyleSheet("""
            QLineEdit {
                background-color: #1e1e28;
                color: #e0e0ee;
                border: 1.5px solid #2e2e40;
                border-radius: 8px;
                padding: 0 14px;
                font-family: 'Segoe UI';
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 1.5px solid #5D3FD3;
                background-color: #20202e;
            }
        """)

        search_btn = QPushButton("Search")
        search_btn.setFixedSize(100, 42)
        search_btn.setCursor(Qt.PointingHandCursor)
        search_btn.clicked.connect(self.perform_search)
        search_btn.setStyleSheet("""
            QPushButton {
                background-color: #5D3FD3;
                color: white;
                border: none;
                border-radius: 8px;
                font-family: 'Segoe UI';
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover { background-color: #6d4fe3; }
            QPushButton:pressed { background-color: #4a2fb8; }
        """)

        search_row.addWidget(self.searchInput)
        search_row.addWidget(search_btn)
        root.addLayout(search_row)

        # Divider
        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setFixedHeight(1)
        div.setStyleSheet("background-color: #2a2a36; border: none;")
        root.addWidget(div)

        # Results scroll area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setStyleSheet("""
            QScrollArea { background: transparent; border: none; }
            QScrollBar:vertical {
                width: 6px; background: #1a1a1b; border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: #3a3a52; border-radius: 3px; min-height: 30px;
            }
            QScrollBar::handle:vertical:hover { background: #5D3FD3; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)

        self.results_container = QWidget()
        self.results_container.setStyleSheet("background: transparent;")
        self.results_layout = QVBoxLayout(self.results_container)
        self.results_layout.setAlignment(Qt.AlignTop)
        self.results_layout.setSpacing(12)
        self.results_layout.setContentsMargins(0, 4, 0, 4)

        self.placeholder = self._make_placeholder()
        self.results_layout.addWidget(self.placeholder)

        self.scroll.setWidget(self.results_container)
        root.addWidget(self.scroll, 1)

    def _make_placeholder(self):
        w = QWidget()
        w.setStyleSheet("background: transparent;")
        vbox = QVBoxLayout(w)
        vbox.setAlignment(Qt.AlignCenter)
        vbox.setSpacing(10)
        icon = QLabel("⬡")
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size: 52px; color: #2a2a3a; background: transparent;")
        msg = QLabel("Search for palettes to see results")
        msg.setAlignment(Qt.AlignCenter)
        msg.setStyleSheet("color: #3a3a52; font-family: 'Segoe UI'; font-size: 13px; background: transparent;")
        vbox.addWidget(icon)
        vbox.addWidget(msg)
        return w

    def perform_search(self):
        query = self.searchInput.text().strip()
        if not query:
            return
        try:
            response = requests.get("https://hexvault-api.onrender.com/search", params={"query": query})
            if response.status_code == 200:
                self.display_results(response.json())
            else:
                QMessageBox.warning(self, "Error", "API Error Occurred.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred: {str(e)}")

    def clear_results(self):
        while self.results_layout.count():
            item = self.results_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def display_results(self, palettes):
        self.clear_results()
        if not palettes:
            self.results_layout.addWidget(self._make_placeholder())
            return
        for palette in palettes:
            card = self._make_card({
                "name":        palette.get("Name", "Unnamed"),
                "description": palette.get("Description", ""),
                "tags":        palette.get("Tags", []),
                "colors":      palette.get("Colors", []),
            })
            self.results_layout.addWidget(card)

    def _make_card(self, palette_data):
        card = QFrame()
        card.setObjectName("resultCard")
        card.setFixedHeight(120)
        card.setCursor(Qt.PointingHandCursor)
        card.setStyleSheet("""
            QFrame#resultCard {
                background-color: #1e1e28;
                border: 1.5px solid #2a2a38;
                border-radius: 12px;
            }
            QFrame#resultCard:hover {
                border: 1.5px solid #3d3052;
                background-color: #212130;
            }
        """)

        row = QHBoxLayout(card)
        row.setContentsMargins(0, 0, 16, 0)
        row.setSpacing(0)

        # Colour strip (left side with rounded left corners)
        colors = palette_data.get("colors") or ["#2a2a3a"]
        strip = QWidget()
        strip.setFixedSize(160, 120)
        strip.setStyleSheet("background: transparent;")
        strip_layout = QHBoxLayout(strip)
        strip_layout.setContentsMargins(0, 0, 0, 0)
        strip_layout.setSpacing(0)

        n = len(colors)
        for i, hex_color in enumerate(colors):
            bar = QFrame()
            bar.setFixedHeight(120)
            tl = "10px" if i == 0     else "0px"
            bl = "10px" if i == 0     else "0px"
            tr = "10px" if i == n - 1 else "0px"
            br = "10px" if i == n - 1 else "0px"
            bar.setStyleSheet(f"""
                background-color: {hex_color}; border: none;
                border-top-left-radius: {tl}; border-bottom-left-radius: {bl};
                border-top-right-radius: {tr}; border-bottom-right-radius: {br};
            """)
            strip_layout.addWidget(bar)
        row.addWidget(strip)

        # Info section
        info = QVBoxLayout()
        info.setContentsMargins(16, 12, 0, 12)
        info.setSpacing(4)

        name_lbl = QLabel(palette_data["name"])
        name_lbl.setStyleSheet("""
            color: #f0f0f8; font-family: 'Segoe UI';
            font-size: 14px; font-weight: 700; background: transparent;
        """)

        desc = palette_data.get("description", "")
        if desc:
            desc_lbl = QLabel(desc)
            desc_lbl.setWordWrap(True)
            desc_lbl.setStyleSheet("""
                color: #6a6a86; font-family: 'Segoe UI';
                font-size: 11px; background: transparent;
            """)
        else:
            desc_lbl = None

        tags = palette_data.get("tags", [])
        tag_str = "  ".join([f"#{t.strip('#')}" for t in tags[:5]])
        tag_lbl = QLabel(tag_str)
        tag_lbl.setStyleSheet("""
            color: #7c5ce8; font-family: 'Segoe UI';
            font-size: 10px; font-weight: 600; background: transparent;
        """)

        # Small colour swatches row
        swatch_row = QHBoxLayout()
        swatch_row.setSpacing(5)
        swatch_row.setContentsMargins(0, 2, 0, 0)
        for hex_color in colors[:8]:
            sw = QFrame()
            sw.setFixedSize(12, 12)
            sw.setStyleSheet(f"background-color: {hex_color}; border-radius: 3px; border: none;")
            swatch_row.addWidget(sw)
        swatch_row.addStretch()

        info.addWidget(name_lbl)
        if desc_lbl:
            info.addWidget(desc_lbl)
        info.addWidget(tag_lbl)
        info.addLayout(swatch_row)
        info.addStretch()
        row.addLayout(info, 1)

        # Action buttons
        btn_col = QVBoxLayout()
        btn_col.setContentsMargins(0, 16, 0, 16)
        btn_col.setSpacing(8)
        btn_col.setAlignment(Qt.AlignVCenter)

        detail_btn = QPushButton("View")
        detail_btn.setFixedSize(76, 30)
        detail_btn.setCursor(Qt.PointingHandCursor)
        detail_btn.setStyleSheet("""
            QPushButton {
                background-color: #252535; color: #a0a0c0;
                border: 1px solid #3a3a50; border-radius: 7px;
                font-family: 'Segoe UI'; font-size: 11px; font-weight: 600;
            }
            QPushButton:hover { background-color: #2e2e44; color: #e0e0f0; border-color: #5D3FD3; }
        """)
        detail_btn.clicked.connect(lambda _, pd=palette_data: self.open_palette_detail(pd))

        fav_btn = QPushButton("+ Save")
        fav_btn.setFixedSize(76, 30)
        fav_btn.setCursor(Qt.PointingHandCursor)
        fav_btn.setStyleSheet("""
            QPushButton {
                background-color: #5D3FD3; color: white; border: none;
                border-radius: 7px; font-family: 'Segoe UI';
                font-size: 11px; font-weight: 600;
            }
            QPushButton:hover { background-color: #6d4fe3; }
            QPushButton:pressed { background-color: #4a2fb8; }
        """)
        fav_btn.clicked.connect(lambda _, pd=palette_data.copy(): self.add_to_favorites(pd))

        btn_col.addWidget(detail_btn)
        btn_col.addWidget(fav_btn)
        row.addLayout(btn_col)

        def on_click(event, pd=palette_data):
            if event.button() == Qt.LeftButton:
                if not detail_btn.underMouse() and not fav_btn.underMouse():
                    self.open_palette_detail(pd)

        card.mousePressEvent = on_click
        return card

    def set_main_window(self, main_window):
        self.main_window = main_window

    def open_palette_detail(self, palette_data):
        from pages.palette_detail_view import PaletteDetailDialog
        parent = self.main_window if self.main_window else self.window()
        dlg = PaletteDetailDialog(parent=parent, palette=palette_data)
        dlg.exec()

    def add_to_favorites(self, palette_data):
        palette_name = palette_data.get('name', 'Unknown')
        if self.main_window is None:
            QMessageBox.warning(self, "Error", "Main window reference not found.")
            return
        if not hasattr(self.main_window, 'home_page'):
            QMessageBox.warning(self, "Error", "Home page not found in main window.")
            return
        for existing in self.favorite_palettes:
            if existing.get('name') == palette_name:
                QMessageBox.information(self, "Already Saved",
                                        f"'{palette_name}' is already in your collection.")
                return
        self.favorite_palettes.append(palette_data)
        self.main_window.home_page.add_favorite_palette(palette_data)