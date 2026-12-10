from krita import *

try:
    from PyQt6.QtWidgets import QMdiArea
except ImportError:
    from PyQt5.QtWidgets import QMdiArea

app = Krita.instance()
qwin = app.activeWindow().qwindow()
mdi = qwin.findChild(QMdiArea)

if mdi:
    for sub in mdi.subWindowList():
        sub.showMaximized()

