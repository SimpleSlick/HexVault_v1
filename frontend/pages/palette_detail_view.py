from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from pages.homepage import FlowLayout, ColorWidget

class PaletteDetailDialog(QDialog):
    def __init__(self, parent=None, palette=None):
        super().__init__(parent)
        self.palette = palette or {}
        self.setWindowTitle(self.palette.get("name", "Palette"))
        self.setModal(True)
        
        # Keeping your requested window button logic
        self.setWindowFlags(
            Qt.Dialog | 
            Qt.CustomizeWindowHint | 
            Qt.WindowTitleHint | 
            Qt.WindowCloseButtonHint
        )
        
        # Setting a fixed size to prevent cutoffs and disable maximize
        self.setFixedSize(900, 680) 
        
        # Global styling for the Dialog to match your "Midnight" theme
        self.setStyleSheet("""
            QDialog { 
                background-color: #1A1A1B; 
            }
            QLabel { 
                color: #FFFFFF; 
            }
            QPushButton { 
                background-color: #2D2D30; 
                color: #E0E0E0; 
                border: 1px solid #3F3F46;
                border-radius: 6px; 
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover { 
                background-color: #3F3F46; 
                border: 1px solid #5D3FD3;
            }
        """)
        
        self._build_ui()

    def _build_ui(self):
        # Base layout
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 30, 30, 30)
        root.setSpacing(15)

        # Header Section: Title
        title = QLabel(self.palette.get("name", "Untitled"))
        title.setFont(QFont("Segoe UI", 26, QFont.Bold))
        root.addWidget(title)

        # Description Section
        desc_text = self.palette.get("description", "")
        desc = QLabel(desc_text)
        desc.setWordWrap(True)
        desc.setFont(QFont("Segoe UI", 11))
        desc.setStyleSheet("color: #B0B0B0; line-height: 150%;")
        root.addWidget(desc)

        # Hybrid Tagging System (Domain + Niche)
        tags = self.palette.get("tags", [])
        if tags:
            tag_wrapper = QWidget()
            tag_layout = QHBoxLayout(tag_wrapper)
            tag_layout.setContentsMargins(0, 10, 0, 10)
            tag_layout.setSpacing(10)

            for i, tag_text in enumerate(tags):
                clean_tag = tag_text.strip("#")
                label = QLabel(clean_tag)
                label.setFont(QFont("Segoe UI", 9))
                
                if i == 0:
                    # Domain Tag: Vibrant Purple (Matches image_b81d3f.png)
                    label.setStyleSheet("""
                        background-color: #5D3FD3; color: white; 
                        padding: 6px 14px; border-radius: 4px; font-weight: bold;
                    """)
                else:
                    # Niche Tag: Subtle Outline (Matches image_b82c62.png)
                    label.setStyleSheet("""
                        border: 1px solid #444; color: #999; 
                        padding: 5px 12px; border-radius: 4px;
                    """)
                tag_layout.addWidget(label)
            
            tag_layout.addStretch()
            root.addWidget(tag_wrapper)

        root.addSpacing(10)

        # 4. Color Display Area (The Scrollable part to fix the cutoff)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background: transparent;")
        
        color_container = QWidget()
        color_layout = FlowLayout(color_container)
        
        colors = self.palette.get("colors", [])
        for hex_color in colors:
            cw = ColorWidget(hex_color)
            # Add a small shadow/border effect to individual widgets if needed
            color_layout.addWidget(cw)

        scroll.setWidget(color_container)
        root.addWidget(scroll)

        # 5. Bottom Action Bar
        root.addSpacing(20)
        btn_row = QHBoxLayout()
        btn_row.addStretch()

        fav_btn = QPushButton("Add to Favorites")
        fav_btn.setCursor(Qt.PointingHandCursor)
        fav_btn.clicked.connect(self._add_to_favorites)
        btn_row.addWidget(fav_btn)

        cust_btn = QPushButton("Customize")
        cust_btn.setCursor(Qt.PointingHandCursor)
        cust_btn.clicked.connect(self._customize)
        btn_row.addWidget(cust_btn)

        root.addLayout(btn_row)

    def _add_to_favorites(self):
        parent_window = self.parent()
        if parent_window and hasattr(parent_window, "home_page"):
            home_page = parent_window.home_page
            palette_name = self.palette.get("name")
            if home_page.is_palette_favorite(palette_name):
                QMessageBox.information(self, "Already Exists", f"'{palette_name}' is already in your collection.")
                return
            home_page.add_favorite_palette(self.palette)
            self.accept()
        else:
            QMessageBox.warning(self, "Error", "Main window connection lost.")

    def _customize(self):
        # Placeholder for future customization logic
        pass