from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *

class FlowLayout(QLayout):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.items = []

    def addItem(self, item):
        self.items.append(item)

    def count(self):
        return len(self.items)
    
    def itemAt(self, i):
        return self.items[i] if i < len(self.items) else None
    
    def takeAt(self, i):
        if i < len(self.items):
            return self.items.pop(i)
        return None
    
    def setGeometry(self, rect):
        super().setGeometry(rect)
        if not self.items:
            return
        x = rect.x()
        y = rect.y()
        line_height = 0
        for item in self.items:
            w = item.sizeHint().width()
            h = item.sizeHint().height()
            if x + w > rect.right() and x > rect.x():
                x = rect.x()
                y += line_height + 10
                line_height = 0
            item.setGeometry(QRect(x, y, w, h))
            x += w + 10
            line_height = max(line_height, h)

    def sizeHint(self):
        return QSize(400, 300)

    def expandingDirections(self):
        return Qt.Orientations(0)


# Color card

class ColorWidget(QFrame):
    def __init__(self, hex_color, color_name="", delete_callback=None, edit_callback=None):
        super().__init__()
        self.hex_color = hex_color
        self.color_name = color_name
        self.delete_callback = delete_callback
        self.edit_callback = edit_callback
        self.copy_button = None
        self.is_copied = False
        self.initUI()
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
    
    def initUI(self):
        self.setFixedSize(260, 150)
        self.setObjectName("colorWidget")
        self.setStyleSheet(f"""
            QFrame#colorWidget {{
                background-color: {self.hex_color};
                border: 1px solid #ccc;
                border-radius: 8px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(2)
        self.copy_button = QPushButton()
        self.copy_button.setFixedSize(32, 32)
        self.update_copy_button_style()
        self.copy_button.hide()
        self.copy_button.clicked.connect(self.copy_hex_to_clipboard)
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.addStretch()
        button_layout.addWidget(self.copy_button)
        layout.addWidget(button_container)
        layout.addStretch()
        self.hex_label = QLabel(self.hex_color.upper())
        self.hex_label.setAlignment(Qt.AlignCenter)
        self.hex_label.setStyleSheet("""
            QLabel {
                color: black;
                background-color: white;
                font-weight: bold;
                font-size: 15px;
                padding: 6px 10px;
                border-radius: 4px;
                margin: 0px 10px;
            }
        """)
        layout.addWidget(self.hex_label)

    def update_copy_button_style(self):
        if self.is_copied:
            self.copy_button.setText("✓")
            self.copy_button.setStyleSheet("""
                QPushButton {
                    background-color: #4CAF50; border: 2px solid white;
                    border-radius: 16px; font-size: 18px; color: white;
                    font-weight: bold; padding: 0; margin: 0;
                }
                QPushButton:hover { background-color: #45a049; }
            """)
        else:
            self.copy_button.setText("⎘")
            self.copy_button.setStyleSheet("""
                QPushButton {
                    background-color: white; border: 1px solid rgba(0,0,0,0.2);
                    border-radius: 16px; font-size: 16px; color: #555; padding: 0; margin: 0;
                }
                QPushButton:hover {
                    background-color: #f8f9fa; border: 1px solid rgba(0,0,0,0.3); color: #333;
                }
            """)

    def enterEvent(self, event):
        if not self.is_copied:
            self.copy_button.show()
        super().enterEvent(event)

    def leaveEvent(self, event):
        if not self.is_copied and not self.copy_button.underMouse():
            self.copy_button.hide()
        super().leaveEvent(event)

    def copy_hex_to_clipboard(self):
        if self.is_copied:
            return
        QApplication.clipboard().setText(self.hex_color.upper())
        self.is_copied = True
        self.update_copy_button_style()
        self.copy_button.show()
        QTimer.singleShot(1500, self.reset_copy_state)

    def reset_copy_state(self):
        self.is_copied = False
        self.update_copy_button_style()
        if not self.underMouse():
            self.copy_button.hide()

    def set_color_name(self, color_name):
        self.color_name = color_name

    def show_context_menu(self, position):
        menu = QMenu(self)

        menu.setStyleSheet("""
                QMenu{
                    background-color: #1a1a22;
                    border: 1px solid #3a3a4a;
                    border-radius: 10px;
                    padding: 6px 0px;
                           }
                QMenu::item{
                        padding: 10px 30px 10px 15px;
                        color: #c8c8da;
                        font-family: 'Segoe UI';
                        font-size: 13px;
                        margin: 0px 6px;
                        border-radius: 6px;
                           }
                QMenu::item:selected {
                    background-color: #5D3FD3;
                    color: #ffffff;                 
                        }

                QMenu::separator {
                    height: 1px;
                    background: #2e2e3e;            
                    margin: 6px 15px;               
                        }

                QMenu::icon {
                    padding-left: 10px;
                           }
                """)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 150))

        menu.setGraphicsEffect(shadow)

        menu.addAction("Edit Hex Value", self.request_edit_hex)
        menu.addAction("Delete Color", self.request_delete)
        menu.exec(self.mapToGlobal(position))

    def request_edit_hex(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Edit Hex Value")
        dialog.setFixedSize(280, 120)
        layout = QVBoxLayout(dialog)
        row = QHBoxLayout()
        hex_input = QLineEdit(self.hex_color.upper())
        hex_input.setPlaceholderText("#RRGGBB")
        preview = QFrame()
        preview.setFixedSize(30, 30)
        preview.setStyleSheet(f"background-color: {self.hex_color}; border: 1px solid #ccc;")

        def update_preview():
            t = hex_input.text()
            if t.startswith('#') and len(t) == 7:
                try:
                    preview.setStyleSheet(f"background-color: {t}; border: 1px solid #ccc;")
                except:
                    pass

        hex_input.textChanged.connect(update_preview)
        row.addWidget(QLabel("Hex Color:"))
        row.addWidget(hex_input)
        row.addWidget(preview)
        layout.addLayout(row)
        btn_row = QHBoxLayout()
        save_btn = QPushButton("Save")
        cancel_btn = QPushButton("Cancel")
        btn_row.addWidget(save_btn)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

        def save():
            new_hex = hex_input.text().strip().upper()
            if new_hex.startswith('#') and len(new_hex) == 7:
                old_hex = self.hex_color
                self.hex_color = new_hex
                self.setStyleSheet(f"QFrame#colorWidget {{ background-color: {new_hex}; border: 1px solid #ccc; border-radius: 8px; }}")
                self.hex_label.setText(new_hex)
                if self.edit_callback:
                    self.edit_callback(self, old_hex, new_hex)
                dialog.accept()

        save_btn.clicked.connect(save)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def request_delete(self):
        reply = QMessageBox.question(
            self, "Delete Color", f"Delete '{self.hex_color.upper()}'?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes and self.delete_callback:
            self.delete_callback(self)


# Add color button (unchanged)

class AddColorButton(QPushButton):
    def __init__(self, click_callback):
        super().__init__()
        self.setFixedSize(130, 150)
        self.setText("+ Add Color")
        self.setStyleSheet("""
            QPushButton {
                border: 2px dashed #aaa; border-radius: 8px;
                background-color: #f8f9fa; font-size: 14px; color: #666;
            }
            QPushButton:hover { border-color: #666; background-color: #f0f0f0; }
        """)
        self.clicked.connect(click_callback)

    def sizeHint(self):
        return QSize(130, 150)


# Add palette button
class AddPaletteButton(QPushButton):
    def __init__(self, click_callback):
        super().__init__()
        self.setFixedSize(120, 110)
        self.setText("+")
        self.setStyleSheet("""
            QPushButton {
                border: 2px dashed #3a3a4a; border-radius: 10px;
                background-color: #1e1e26; font-size: 28px;
                color: #555568; font-weight: bold;
            }
            QPushButton:hover {
                border-color: #5D3FD3; background-color: #252530; color: #7c5ce8;
            }
        """)
        self.clicked.connect(click_callback)

    def sizeHint(self):
        return QSize(120, 110)


# Palette card

class PaletteWidget(QWidget):
    CARD_W  = 160
    CARD_H  = 110
    STRIP_H = 70
    FOOT_H  = 36

    def __init__(self, palette_id, name_change_callback, activate_callback,
                 delete_callback=None, name=None):
        super().__init__()
        self.palette_id           = palette_id
        self.name_change_callback = name_change_callback
        self.activate_callback    = activate_callback
        self.delete_callback      = delete_callback
        self.palette_name         = name or f"Palette {palette_id}"
        self.colors               = []
        self.is_active            = False
        self.is_editing           = False
        self.setFixedSize(self.CARD_W, self.CARD_H)
        self.setCursor(Qt.PointingHandCursor)
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Outer card frame
        self.card = QFrame()
        self.card.setFixedSize(self.CARD_W, self.CARD_H)
        self.card.setObjectName("paletteCard")
        self._apply_card_style(False)
        root.addWidget(self.card)

        card_vbox = QVBoxLayout(self.card)
        card_vbox.setContentsMargins(0, 0, 0, 0)
        card_vbox.setSpacing(0)

        # Colour strip (top portion)
        self.strip_widget = QWidget()
        self.strip_widget.setFixedHeight(self.STRIP_H)
        self.strip_widget.setStyleSheet("background: transparent;")
        self.strip_layout = QHBoxLayout(self.strip_widget)
        self.strip_layout.setContentsMargins(0, 0, 0, 0)
        self.strip_layout.setSpacing(0)
        self._rebuild_strip()
        card_vbox.addWidget(self.strip_widget)

        # Footer: name + ··· button
        footer = QWidget()
        footer.setFixedHeight(self.FOOT_H)
        footer.setStyleSheet("background: transparent;")
        footer_row = QHBoxLayout(footer)
        footer_row.setContentsMargins(10, 0, 6, 0)
        footer_row.setSpacing(4)

        self.name_label = QLabel(self.palette_name)
        self.name_label.setStyleSheet("""
            color: #c8c8da;
            font-family: 'Segoe UI';
            font-size: 11px;
            font-weight: 600;
            background: transparent;
        """)

        self.name_edit = QLineEdit(self.palette_name)
        self.name_edit.setFixedHeight(22)
        self.name_edit.hide()
        self.name_edit.setStyleSheet("""
            QLineEdit {
                color: #ffffff; background-color: #2a2a3a;
                border: 1px solid #5D3FD3; border-radius: 4px;
                font-size: 11px; padding: 1px 4px;
            }
        """)
        self.name_edit.returnPressed.connect(self.finish_editing_name)

        self.dots_btn = QPushButton("···")
        self.dots_btn.setFixedSize(22, 22)
        self.dots_btn.setCursor(Qt.PointingHandCursor)
        self.dots_btn.setStyleSheet("""
            QPushButton {
                color: #6a6a8a; background: transparent; border: none;
                font-size: 13px; font-weight: bold; padding: 0; border-radius: 4px;
            }
            QPushButton:hover { color: #b0b0cc; background-color: rgba(255,255,255,0.08); }
        """)
        self.dots_btn.clicked.connect(self._show_menu)

        footer_row.addWidget(self.name_label)
        footer_row.addWidget(self.name_edit)
        footer_row.addStretch()
        footer_row.addWidget(self.dots_btn)
        card_vbox.addWidget(footer)

    # Style
    def _apply_card_style(self, active: bool):
        border = "#5D3FD3" if active else "#2e2e3e"
        self.card.setStyleSheet(f"""
            QFrame#paletteCard {{
                background-color: #1e1e28;
                border: 2px solid {border};
                border-radius: 10px;
            }}
        """)

    def set_active(self, active: bool):
        self.is_active = active
        self._apply_card_style(active)

    # Colour strip
    def _rebuild_strip(self):
        while self.strip_layout.count():
            item = self.strip_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        display_colors = self.colors if self.colors else ["#2a2a3a"]
        n = len(display_colors)
        for i, hex_color in enumerate(display_colors):
            bar = QFrame()
            bar.setFixedHeight(self.STRIP_H)

            tl = "8px" if i == 0     else "0px"
            tr = "8px" if i == n - 1 else "0px"
            bar.setStyleSheet(f"""
                background-color: {hex_color};
                border: none;
                border-top-left-radius: {tl};
                border-top-right-radius: {tr};
            """)
            self.strip_layout.addWidget(bar)

    def add_color_bar(self, hex_color):
        if len(self.colors) == 1 and self.colors[0] == "#2a2a3a":
            self.colors.clear()
        self.colors.append(hex_color)
        self._rebuild_strip()

    def remove_color_bars(self):
        self.colors.clear()
        self._rebuild_strip()

    def update_color_bars(self, colors):
        self.colors = list(colors)
        self._rebuild_strip()

    # Menu

    def _show_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1e1e28; border: 1px solid #3a3a4e;
                border-radius: 6px; color: #d0d0e0; font-size: 12px; padding: 4px;
            }
            QMenu::item { padding: 6px 20px; border-radius: 4px; }
            QMenu::item:selected { background-color: #2e2e44; color: #ffffff; }
            QMenu::separator { height: 1px; background: #2e2e3e; margin: 3px 8px; }
        """)
        menu.addAction("✏  Rename Palette", self.start_editing_name)
        menu.addSeparator()
        menu.addAction("🗑  Delete Palette", self.request_delete)
        pos = self.dots_btn.mapToGlobal(QPoint(0, self.dots_btn.height() + 4))
        menu.exec(pos)

    def contextMenuEvent(self, event):
        self._show_menu()

    def request_delete(self):
        reply = QMessageBox.question(
            self, "Delete Palette", f"Delete '{self.palette_name}'?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes and self.delete_callback:
            self.delete_callback(self.palette_id)

    # Rename

    def start_editing_name(self):
        if self.is_editing:
            return
        self.is_editing = True
        self.name_label.hide()
        self.name_edit.setText(self.palette_name)
        self.name_edit.show()
        self.name_edit.setFocus()
        self.name_edit.selectAll()

    def finish_editing_name(self):
        new_name = self.name_edit.text().strip()
        if new_name:
            self.palette_name = new_name
            self.name_label.setText(new_name)
            self.name_change_callback(self.palette_id, new_name)
        self.name_edit.hide()
        self.name_label.show()
        self.is_editing = False

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.activate_callback(self.palette_id)
        super().mousePressEvent(event)

    # Check the active palette and returns it
    @property
    def name(self):
        return self.palette_name


# Data class
class Palette:
    def __init__(self, palette_id, name=None):
        self.id     = palette_id
        self.name   = name or f"Palette {palette_id}"
        self.colors = []
        self.widget = None


# Home page
class HomePage(QWidget):
    def __init__(self):
        super().__init__()
        self.palettes           = []
        self.current_palette_id = 1
        self.active_palette_id  = None
        self.add_color_btn      = None
        self.favorite_palettes  = []
        self.initUI()

    def initUI(self):
        self.setStyleSheet("background-color: #1a1a1b;")
        mainLayout = QVBoxLayout(self)
        mainLayout.setContentsMargins(20, 20, 20, 20)
        mainLayout.setSpacing(16)

        # Palette scroll area
        self.palette_scroll = QScrollArea()
        self.palette_scroll.setWidgetResizable(True)
        self.palette_scroll.setFixedHeight(140)
        self.palette_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.palette_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.palette_scroll.setFrameShape(QFrame.NoFrame)
        self.palette_scroll.setStyleSheet("""
            QScrollArea { background: transparent; border: none; }
            QScrollBar:horizontal {
                height: 5px; background: #1a1a1b; border-radius: 3px; margin: 0;
            }
            QScrollBar::handle:horizontal {
                background: #3a3a52; border-radius: 3px; min-width: 30px;
            }
            QScrollBar::handle:horizontal:hover { background: #5D3FD3; }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
        """)

        self.palette_container = QWidget()
        self.palette_container.setStyleSheet("background: transparent;")
        self.palette_layout = QHBoxLayout(self.palette_container)
        self.palette_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.palette_layout.setSpacing(12)
        self.palette_layout.setContentsMargins(4, 4, 16, 4)

        self.add_palette_btn = AddPaletteButton(self.add_palette)
        self.palette_layout.addWidget(self.add_palette_btn)

        self.palette_scroll.setWidget(self.palette_container)
        mainLayout.addWidget(self.palette_scroll)

        # Divider
        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setFixedHeight(1)
        div.setStyleSheet("background-color: #2a2a36; border: none;")
        mainLayout.addWidget(div)

        #Colour grid
        self.color_container = QWidget()
        self.color_container.setStyleSheet("background: transparent;")
        self.color_layout = FlowLayout(self.color_container)
        mainLayout.addWidget(self.color_container, 1)

        # Status
        self.status_label = QLabel("No palette selected")
        self.status_label.setStyleSheet("""
            color: #555568; font-family: 'Segoe UI'; font-size: 11px; background: transparent;
        """)
        mainLayout.addWidget(self.status_label)

    # Helpers

    def _add_btn_index(self):
        for i in range(self.palette_layout.count()):
            if self.palette_layout.itemAt(i).widget() == self.add_palette_btn:
                return i
        return -1

    # Palette CRUD

    def add_palette(self):
        palette = Palette(self.current_palette_id)
        self.palettes.append(palette)
        pw = PaletteWidget(
            palette.id, self.rename_palette, self.activate_palette,
            delete_callback=self.delete_palette, name=palette.name
        )
        palette.widget = pw
        idx = self._add_btn_index()
        self.palette_layout.insertWidget(idx + 1 if idx >= 0 else self.palette_layout.count(), pw)
        self.current_palette_id += 1
        self.activate_palette(palette.id)
        if self.add_color_btn is None:
            self.add_color_btn = AddColorButton(self.show_color_dialog)
            self.color_layout.addWidget(self.add_color_btn)
        self.status_label.setText(f"Active: {palette.name}")

    def add_favorite_palette(self, palette_data):
        palette_name = palette_data.get('name', 'Unknown')
        for existing in self.favorite_palettes:
            if existing.get('name') == palette_name:
                QMessageBox.information(self, "Already Exists",
                                        f"Palette '{palette_name}' is already in your collection.")
                return
        self.favorite_palettes.append(palette_data)
        palette = Palette(self.current_palette_id, palette_name)
        colors = palette_data.get('colors', [])
        for c in colors:
            palette.colors.append({'hex': c, 'name': 'Favorite Color'})
        self.palettes.append(palette)
        pw = PaletteWidget(
            palette.id, self.rename_palette, self.activate_palette,
            delete_callback=self.delete_palette, name=palette.name
        )
        palette.widget = pw
        if colors:
            pw.update_color_bars(colors)
        idx = self._add_btn_index()
        self.palette_layout.insertWidget(idx + 1 if idx >= 0 else self.palette_layout.count(), pw)
        self.current_palette_id += 1
        if self.add_color_btn is None:
            self.add_color_btn = AddColorButton(self.show_color_dialog)
            self.color_layout.addWidget(self.add_color_btn)
        self.activate_palette(palette.id)
        QMessageBox.information(self, "Palette Added",
                                f"Palette '{palette_name}' has been added to your collection!")

    def is_palette_favorite(self, palette_name):
        return any(p.get('name') == palette_name for p in self.favorite_palettes)

    def activate_palette(self, palette_id):
        for p in self.palettes:
            if p.widget:
                p.widget.set_active(False)
        self.active_palette_id = palette_id
        palette = next((p for p in self.palettes if p.id == palette_id), None)
        if palette:
            if palette.widget:
                palette.widget.set_active(True)
            self.clear_color_container()
            for cd in palette.colors:
                h = cd['hex'] if isinstance(cd, dict) else cd
                n = cd.get('name', 'Custom Color') if isinstance(cd, dict) else 'Custom Color'
                self.create_color_widget(h, n)
            if self.add_color_btn:
                self.color_layout.addWidget(self.add_color_btn)
            self.status_label.setText(f"Active: {palette.name}  ·  {len(palette.colors)} colors")

    def delete_palette(self, palette_id):
        palette = next((p for p in self.palettes if p.id == palette_id), None)
        if not palette:
            return
        if palette.widget:
            self.palette_layout.removeWidget(palette.widget)
            palette.widget.deleteLater()
        self.palettes.remove(palette)
        self.favorite_palettes = [fp for fp in self.favorite_palettes if fp.get('name') != palette.name]
        if self.active_palette_id == palette_id:
            self.active_palette_id = None
            self.clear_color_container()
            if self.palettes:
                self.activate_palette(self.palettes[-1].id)
            else:
                if self.add_color_btn:
                    self.color_layout.removeWidget(self.add_color_btn)
                    self.add_color_btn.deleteLater()
                    self.add_color_btn = None
                self.status_label.setText("No palette selected")

    def rename_palette(self, palette_id, new_name):
        palette = next((p for p in self.palettes if p.id == palette_id), None)
        if palette:
            old = palette.name
            palette.name = new_name
            for fp in self.favorite_palettes:
                if fp.get('name') == old:
                    fp['name'] = new_name
                    break
            if self.active_palette_id == palette_id:
                self.status_label.setText(f"Active: {new_name}  ·  {len(palette.colors)} colors")

    # Color CRUD

    def show_color_dialog(self):
        if self.active_palette_id is None:
            QMessageBox.warning(self, "No Palette Selected",
                                "Please select a palette first.")
            return
        palette = next((p for p in self.palettes if p.id == self.active_palette_id), None)
        if not palette:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Add Color to {palette.name}")
        dialog.setFixedSize(300, 150)
        layout = QVBoxLayout(dialog)
        row = QHBoxLayout()
        hex_input = QLineEdit()
        hex_input.setPlaceholderText("#RRGGBB")
        preview = QFrame()
        preview.setFixedSize(30, 30)
        preview.setStyleSheet("background-color: #FFFFFF; border: 1px solid #ccc;")

        def upd():
            t = hex_input.text()
            if t.startswith('#') and len(t) == 7:
                try:
                    preview.setStyleSheet(f"background-color: {t}; border: 1px solid #ccc;")
                except:
                    pass

        hex_input.textChanged.connect(upd)
        row.addWidget(QLabel("Hex Color:"))
        row.addWidget(hex_input)
        row.addWidget(preview)
        btns = QHBoxLayout()
        add_btn = QPushButton("Add")
        cancel_btn = QPushButton("Cancel")
        btns.addWidget(add_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(row)
        layout.addStretch()
        layout.addLayout(btns)

        def do_add():
            h = hex_input.text().strip().upper()
            if h.startswith('#') and len(h) == 7:
                palette.colors.append({'hex': h, 'name': 'Custom Color'})
                if palette.widget:
                    palette.widget.add_color_bar(h)
                self.create_color_widget(h, 'Custom Color')
                self.move_add_color_button_to_end()
                self.status_label.setText(f"Added color to {palette.name}")
                dialog.accept()

        add_btn.clicked.connect(do_add)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def create_color_widget(self, hex_color, color_name=""):
        cw = ColorWidget(hex_color, color_name or "Custom Color",
                         delete_callback=self.delete_color,
                         edit_callback=self.edit_color_hex)
        self.color_layout.addWidget(cw)

    def delete_color(self, color_widget):
        palette = next((p for p in self.palettes if p.id == self.active_palette_id), None)
        if palette:
            h = color_widget.hex_color.upper()
            for i, cd in enumerate(palette.colors):
                if (cd['hex'] if isinstance(cd, dict) else cd).upper() == h:
                    palette.colors.pop(i)
                    break
            all_hex = [(c['hex'] if isinstance(c, dict) else c) for c in palette.colors]
            if palette.widget:
                palette.widget.update_color_bars(all_hex) if all_hex else palette.widget.remove_color_bars()
        for i in range(self.color_layout.count()):
            item = self.color_layout.itemAt(i)
            if item and item.widget() == color_widget:
                self.color_layout.takeAt(i)
                break
        color_widget.deleteLater()

        self.color_layout.invalidate()
        self.color_container.update()

        if palette:
            self.status_label.setText(f"Active: {palette.name}  ·  {len(palette.colors)} colors")

    def edit_color_hex(self, color_widget, old_hex, new_hex):
        palette = next((p for p in self.palettes if p.id == self.active_palette_id), None)
        if not palette:
            return
        for i, cd in enumerate(palette.colors):
            if (cd['hex'] if isinstance(cd, dict) else cd).upper() == old_hex.upper():
                if isinstance(palette.colors[i], dict):
                    palette.colors[i]['hex'] = new_hex
                else:
                    palette.colors[i] = new_hex
                break
        all_hex = [(c['hex'] if isinstance(c, dict) else c) for c in palette.colors]
        if palette.widget and all_hex:
            palette.widget.update_color_bars(all_hex)

    def move_add_color_button_to_end(self):
        if not self.add_color_btn:
            return
        for i in range(self.color_layout.count()):
            item = self.color_layout.itemAt(i)
            if item and item.widget() == self.add_color_btn:
                self.color_layout.takeAt(i)
                break
        self.color_layout.addWidget(self.add_color_btn)

    def clear_color_container(self):
        to_remove = []
        for i in range(self.color_layout.count()):
            item = self.color_layout.itemAt(i)
            if item and item.widget() and item.widget() != self.add_color_btn:
                to_remove.append(i)
        for i in reversed(to_remove):
            item = self.color_layout.takeAt(i)
            if item and item.widget():
                item.widget().deleteLater()