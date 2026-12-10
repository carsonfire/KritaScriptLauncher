from krita import *

# Get the active document
doc = Krita.instance().activeDocument()

if doc is not None:
    # 1. Purge unused image data
    # This action ID is defined in Krita's action dictionary
    Krita.instance().action('purge_unused_image_data').trigger()
    
    # 2. Save the file
    # If the file has not been saved before, this will trigger a "Save As" dialog
    doc.save()
else:
    print("No active document found.")   