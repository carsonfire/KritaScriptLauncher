from pathlib import Path
from krita import DockWidget, Krita

try:
    from PyQt6.QtWidgets import (
        QWidget, QVBoxLayout, QLabel, QApplication,
        QScrollArea, QPushButton, QButtonGroup, QLayout, QSizePolicy,
        QFrame
    )
    from PyQt6.QtCore import Qt, QRect, QSize, QPoint
    from PyQt6.QtGui import QPalette
except ImportError:
    from PyQt5.QtWidgets import (
        QWidget, QVBoxLayout, QLabel, QApplication,
        QScrollArea, QPushButton, QButtonGroup, QLayout, QSizePolicy,
        QFrame
    )
    from PyQt5.QtCore import Qt, QRect, QSize, QPoint
    from PyQt5.QtGui import QPalette

LAUNCHABLE_SUBDIR = "launcher"

# ---------------------------------------------------------------------
# Simple FlowLayout so category buttons can wrap
# ---------------------------------------------------------------------
class FlowLayout(QLayout):
    def __init__(self, parent=None, margin=0, spacing=-1):
        super().__init__(parent)
        self.setContentsMargins(margin, margin, margin, margin)
        self.setSpacing(spacing)
        self._items = []

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, index):
        if 0 <= index < len(self._items):
            return self._items[index]
        return None

    def takeAt(self, index):
        if 0 <= index < len(self._items):
            return self._items.pop(index)
        return None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._do_layout(QRect(0, 0, width, 0), True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._do_layout(rect, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        margin = self.contentsMargins().left()
        size += QSize(2 * margin, 2 * margin)
        return size

    def _do_layout(self, rect, test_only):
        x = rect.x()
        y = rect.y()
        line_height = 0
        spacing = self.spacing()

        for item in self._items:
            space_x = spacing
            space_y = spacing
            next_x = x + item.sizeHint().width() + space_x
            if next_x - space_x > rect.right() and line_height > 0:
                x = rect.x()
                y = y + line_height + space_y
                next_x = x + item.sizeHint().width() + space_x
                line_height = 0

            if not test_only:
                item.setGeometry(QRect(QPoint(x, y), item.sizeHint()))

            x = next_x
            line_height = max(line_height, item.sizeHint().height())

        return y + line_height - rect.y()

# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------
def run_script(rel_path: str):
    pykrita = Path(Krita.instance().getAppDataLocation()) / "pykrita"
    script_path = pykrita / rel_path

    if not script_path.is_file():
        print(f"Script not found: {script_path}")
        return

    with open(script_path, "r", encoding="utf-8") as f:
        code = f.read()

    namespace = {
        "__name__": "__main__",
        "__file__": str(script_path),
        "Krita": Krita,
    }
    exec(code, namespace)

    if "main" in namespace and callable(namespace["main"]):
        namespace["main"]()

def make_display_name(filename: str) -> str:
    stem = Path(filename).stem
    name = stem.replace("-", " ").replace("_", " ")
    return name.title()

# ---------------------------------------------------------------------
# Main Docker
# ---------------------------------------------------------------------
class ScriptLauncherDocker(DockWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Script Launcher")
        self.setObjectName("script_launcher_docker")   # reliable identifier

        main = QWidget()
        self.setWidget(main)
        self.main_layout = QVBoxLayout(main)
        self.main_layout.setContentsMargins(4, 4, 4, 4)
        self.main_layout.setSpacing(6)

        # --- Category buttons (wrapping) ---
        self.cat_widget = QWidget()
        self.cat_layout = FlowLayout(self.cat_widget, margin=0, spacing=4)
        self.cat_widget.setLayout(self.cat_layout)
        self.cat_widget.setAutoFillBackground(True)
        self.main_layout.addWidget(self.cat_widget)

        # Subtle separator line
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setFixedHeight(2)
        self.main_layout.addWidget(separator)

        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)
        self.category_buttons = {}

        # --- Scrollable script list ---
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setFrameShape(QScrollArea.Shape.NoFrame)

        self.list_container = QWidget()
        self.list_layout = QVBoxLayout(self.list_container)
        self.list_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.setSpacing(2)

        self.scroll.setWidget(self.list_container)
        self.main_layout.addWidget(self.scroll)

        self.script_labels = []
        self.categories = {}
        self.current_category = None

        self._scan_scripts()
        self._build_category_buttons()

        # Open on the first category (if any exist)
        if self.categories:
            first = next(iter(self.categories))
            self._show_category(first)
            if first in self.category_buttons:
                self.category_buttons[first].setChecked(True)

        # Theme support
        self.update_colors()
        QApplication.instance().paletteChanged.connect(self.update_colors)

    # ------------------------------------------------------------------
    def refresh(self):
        """Re-scan the launcher folder and rebuild the UI."""
        current = self.current_category

        self._scan_scripts()
        self._build_category_buttons()

        if current and current in self.categories:
            self._show_category(current)
            if current in self.category_buttons:
                self.category_buttons[current].setChecked(True)
        elif self.categories:
            first = next(iter(self.categories))
            self._show_category(first)
            if first in self.category_buttons:
                self.category_buttons[first].setChecked(True)
        else:
            # Nothing left – clear the list
            while self.list_layout.count():
                item = self.list_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            self.script_labels.clear()

        self.update_colors()
        print("Script Launcher refreshed")

    # ------------------------------------------------------------------
    
    def _ensure_structure(self):
        """Create launcher/basic/ with hello-world.py and refresh-launcher.py if missing."""
        pykrita = Path(Krita.instance().getAppDataLocation()) / "pykrita"
        launcher = pykrita / LAUNCHABLE_SUBDIR

        if launcher.is_dir():
            return  # already exists – do nothing

        basic_dir = launcher / "basic"
        basic_dir.mkdir(parents=True, exist_ok=True)

        # --- hello-world.py ---
        hello_path = basic_dir / "hello-world.py"
        hello_code = '''from krita import *

def main():
    try:
        from PyQt6.QtWidgets import QMessageBox
    except ImportError:
        from PyQt5.QtWidgets import QMessageBox

    QMessageBox.information(None, "Script Launcher", "Hello world!")
    '''
        hello_path.write_text(hello_code, encoding="utf-8")

        # --- refresh-launcher.py ---
        refresh_path = basic_dir / "refresh-launcher.py"
        refresh_code = '''from krita import Krita

def main():
    for docker in Krita.instance().dockers():
        if docker.objectName() == "script_launcher_docker":
            docker.refresh()
            return
    print("Script Launcher docker not found")
    '''
        refresh_path.write_text(refresh_code, encoding="utf-8")

        print(f"Script Launcher: created example structure at {launcher}")

    # ------------------------------------------------------------------
    def _scan_scripts(self):
        self._ensure_structure()

        pykrita = Path(Krita.instance().getAppDataLocation()) / "pykrita"
        launchable = pykrita / LAUNCHABLE_SUBDIR

        self.categories = {}

        if not launchable.is_dir():
            return

        for sub in sorted(launchable.iterdir()):
            if not sub.is_dir() or sub.name.startswith(("_", ".")):
                continue

            cat_name = sub.name.replace("-", " ").replace("_", " ").title()
            scripts = []

            for p in sorted(sub.glob("*.py")):
                if p.name.startswith(("_", ".")):
                    continue
                rel = f"{LAUNCHABLE_SUBDIR}/{sub.name}/{p.name}"
                scripts.append((make_display_name(p.name), rel))

            if scripts:
                self.categories[cat_name] = scripts

    # ------------------------------------------------------------------
    def _build_category_buttons(self):
        while self.cat_layout.count():
            item = self.cat_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.category_buttons.clear()

        for name in self.categories.keys():
            btn = QPushButton(name)
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, n=name: self._show_category(n))
            self.button_group.addButton(btn)
            self.cat_layout.addWidget(btn)
            self.category_buttons[name] = btn

    # ------------------------------------------------------------------
    def _show_category(self, name: str):
        self.current_category = name

        while self.list_layout.count():
            item = self.list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.script_labels.clear()

        scripts = self.categories.get(name, [])

        if not scripts:
            note = QLabel("<i>No scripts in this category</i>")
            note.setWordWrap(True)
            self.list_layout.addWidget(note)
        else:
            for display, rel_path in scripts:
                label = QLabel(display)
                label.setFont(QApplication.font())
                label.setCursor(Qt.CursorShape.PointingHandCursor)
                label.setToolTip(rel_path)
                label.mousePressEvent = lambda event, p=rel_path: run_script(p)
                self.list_layout.addWidget(label)
                self.script_labels.append(label)

        self.update_colors()

    # ------------------------------------------------------------------
    def update_colors(self):
        pal = QApplication.palette()
        highlight_bg = pal.color(QPalette.ColorRole.Highlight).name()
        highlight_fg = pal.color(QPalette.ColorRole.HighlightedText).name()
        text_color   = pal.color(QPalette.ColorRole.WindowText).name()
        alt_bg       = pal.color(QPalette.ColorRole.Midlight).name()

        self.cat_widget.setStyleSheet(f"background-color: {alt_bg}; border-radius: 4px;")

        style = f"""
            QLabel {{
                color: {text_color};
                padding: 5px 6px;
                border-radius: 3px;
            }}
            QLabel:hover {{
                background-color: {highlight_bg};
                color: {highlight_fg};
            }}
        """
        for label in self.script_labels:
            label.setStyleSheet(style)

        btn_style = f"""
            QPushButton {{
                padding: 3px 8px;
                border-radius: 3px;
                border: 1px solid {text_color};
            }}
            QPushButton:checked {{
                background-color: {highlight_bg};
                color: {highlight_fg};
                border: 1px solid {highlight_fg};
            }}
        """
        for btn in self.category_buttons.values():
            btn.setStyleSheet(btn_style)

    def canvasChanged(self, canvas):
        pass
