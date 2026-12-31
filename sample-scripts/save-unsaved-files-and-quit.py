from krita import Krita, QTimer, QApplication, QDialogButtonBox

app = Krita.instance()

# Save all open documents
# for doc in app.documents():
#     if doc.fileName():
#         doc.save()

for doc in app.documents():
    # Check if the file has unsaved changes AND already has a file path
    if doc.modified() and doc.fileName():
        doc.save()
    elif doc.modified() and not doc.fileName():
        # Optional: handle brand-new, never-saved files (e.g., prompt or auto-name)
        print(f"Skipping untitled document: {doc.name()}")

# Auto-dismiss any "are you sure?" dialog that might still appear
def dismiss_dialog():
    dialog = QApplication.activeModalWidget()
    if dialog:
        button_box = dialog.findChild(QDialogButtonBox)
        if button_box:
            cancel_button = button_box.button(QDialogButtonBox.StandardButton.Cancel)
            if cancel_button:
                cancel_button.click()

QTimer.singleShot(0, dismiss_dialog)

# Trigger the quit action
app.action('file_quit').trigger()   
