from krita import *
import os
import zipfile
from datetime import datetime

try:
    from PyQt6.QtWidgets import QMessageBox
except ImportError:
    from PyQt5.QtWidgets import QMessageBox


def extract_preview_as_new_document():
    application = Krita.instance()
    doc = application.activeDocument()
    
    if not doc:
        QMessageBox.warning(None, "Extract KRA Preview", "No active document!")
        return

    source_path = doc.fileName()
    if not source_path or not os.path.exists(source_path):
        QMessageBox.warning(None, "Extract KRA Preview", "Document is not saved.\nPlease save the .kra file first.")
        return

    ext = os.path.splitext(source_path)[1].lower()

    # Only allow .kra files
    if ext != ".kra":
        QMessageBox.warning(
            None,
            "Extract KRA Preview",
            "This script only works on Krita (.kra) files.\n\n"
            "The current document is not a .kra file."
        )
        return

    source_dir = os.path.dirname(source_path)
    base_name = os.path.splitext(os.path.basename(source_path))[0]
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")   # your preferred format
    target_filename = f"{timestamp}-{base_name}.png"
    target_path = os.path.join(source_dir, target_filename)

    try:
        print("Extracting mergedimage.png from .kra...")
        with zipfile.ZipFile(source_path, "r") as kra_zip:
            if "mergedimage.png" not in kra_zip.namelist():
                QMessageBox.warning(None, "Extract KRA Preview", "mergedimage.png not found inside the .kra file.")
                return
            with kra_zip.open("mergedimage.png") as src, open(target_path, "wb") as dst:
                dst.write(src.read())

        print(f"Preview saved to: {target_path}")

        # Open the extracted image as a new document
        new_doc = application.openDocument(target_path)
        if new_doc:
            application.activeWindow().addView(new_doc)
            print(f"Opened as new document: {target_filename}")
        else:
            QMessageBox.warning(None, "Extract KRA Preview", "Failed to open the extracted image in Krita.")

    except Exception as e:
        QMessageBox.critical(None, "Extract KRA Preview", f"An error occurred:\n\n{str(e)}")
        import traceback
        traceback.print_exc()

# Entry point (works with both Scripter and Ten Scripts)
if __name__ == "__main__":
    extract_preview_as_new_document()
else:
    extract_preview_as_new_document()
