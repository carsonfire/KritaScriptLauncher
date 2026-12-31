
from krita import Krita

try:
    from PyQt6.QtWidgets import QMdiArea
    HISTORY_ORDER = QMdiArea.WindowOrder.ActivationHistoryOrder
except ImportError:
    from PyQt5.QtWidgets import QMdiArea
    HISTORY_ORDER = QMdiArea.ActivationHistoryOrder

app = Krita.instance()
qwin = app.activeWindow().qwindow()
mdi = qwin.findChild(QMdiArea)

if mdi:
    # Order from most recently active to oldest so your current document sits in front
    subwindows = list(reversed(mdi.subWindowList(HISTORY_ORDER)))
    if subwindows:
        area_rect = mdi.viewport().rect()
        
        x, y = 0, 0
        offset = 30  # Pixel step between cascaded title bars
        size_ratio = 0.80  # 80% of the available workspace width and height
        
        width = int(area_rect.width() * size_ratio)
        height = int(area_rect.height() * size_ratio)

        for sub in subwindows:
            sub.showNormal()  # Ensure it isn't maximized or minimized
            sub.setGeometry(x, y, width, height)
            
            # Step right and down, clamping so windows stay inside the workspace
            x = min(area_rect.width() - width, x + offset)
            y = min(area_rect.height() - height, y + offset)
            
        # Bring the top-left window to the front and give it focus
        mdi.setActiveSubWindow(subwindows[0])

