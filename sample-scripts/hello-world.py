from krita import *

def main():
    try:
        from PyQt6.QtWidgets import QMessageBox
    except ImportError:
        from PyQt5.QtWidgets import QMessageBox

    QMessageBox.information(None, "Script Launcher", "Hello world!")
    