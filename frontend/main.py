from PySide6.QtWidgets import QApplication
from main_window import MainWindow
import sys

app = QApplication(sys.argv)

window = MainWindow()
window.show()

# Check if window is actually visible
print(f"Window is visible: {window.isVisible()}")
print(f"Window geometry: {window.geometry()}")

sys.exit(app.exec())