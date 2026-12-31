from krita import *

try:
    from PyQt6.QtWidgets import QInputDialog
except ImportError:
    from PyQt5.QtWidgets import QInputDialog

app = Krita.instance()
doc = app.activeDocument()

if doc:
    # Open a popup dialog asking for the layer name
    layer_name, ok = QInputDialog.getText(None, "New Paint Layer", "Enter layer name:")
    
    # If the user clicked OK and typed a name
    if ok and layer_name.strip():
        new_layer = doc.createNode(layer_name.strip(), "paintlayer")
        root = doc.rootNode()
        
        # Add the new layer above the currently active layer (or at the top)
        active_node = doc.activeNode()
        parent = active_node.parentNode() if active_node else root
        parent.addChildNode(new_layer, active_node)
        
        # Make the new layer active and update the canvas
        doc.setActiveNode(new_layer)
        doc.refreshProjection()
