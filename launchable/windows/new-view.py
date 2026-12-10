from krita import Krita
from PyQt6.QtCore import QTimer, Qt          # change to PyQt6.QtCore if needed
from PyQt6.QtWidgets import QApplication, QMdiArea


app = Krita.instance()
doc = app.activeDocument()
window = app.activeWindow()
pan_action = app.action("PanTool")

if doc is None:
    print("No active document")
else:
    # Create a second view of the current document
    window.addView(doc)

    # Tile all subwindows (same as Window → Tile)
    tile_action = app.action("windows_tile")
    if tile_action:
        tile_action.trigger()
    else:
        # Fallback if the action name ever changes
        for a in app.actions():
            if a.objectName() == "windows_tile" or a.text().replace("&", "") == "Tile":
                a.trigger()
                break

if not pan_action:
    print("PanTool action not found")
else:
    window = app.activeWindow()
    qwin = window.qwindow()
    mdi = qwin.findChild(QMdiArea)

    if not mdi:
        print("Could not find MDI area")
    else:
        subwindows = mdi.subWindowList()
        print(f"Found {len(subwindows)} subwindow(s)")

        original_sub = mdi.activeSubWindow()
        delay = 180          # adjust if needed

        def activate_and_set_tool(sub, index):
            mdi.setActiveSubWindow(sub)
            sub.raise_()
            sub.activateWindow()
            
            try:
                sub.setFocus(Qt.FocusReason.OtherFocusReason)  # PyQt6
            except AttributeError:
                sub.setFocus(Qt.OtherFocusReason)              # PyQt5
            
            QApplication.processEvents()
            pan_action.trigger()
            print(f"  > set Pan on view {index+1}")

        for i, sub in enumerate(subwindows):
            QTimer.singleShot(i * delay,
                              lambda s=sub, idx=i: activate_and_set_tool(s, idx))

        if original_sub:
            QTimer.singleShot(len(subwindows) * delay + 250,
                              lambda: mdi.setActiveSubWindow(original_sub))

        print("Scheduled tool change for all views")
