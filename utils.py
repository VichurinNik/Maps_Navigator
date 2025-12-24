import os
from PyQt6.QtWidgets import QMessageBox


def cleanup_temp_files():
    temp_files = ["route.html", "temp_map.html"]

    for file in temp_files:
        if os.path.exists(file):
            try:
                os.remove(file)
            except Exception as e:
                print(f"Не удалось удалить файл {file}: {e}")


def show_error_dialog(parent, title, message):
    QMessageBox.critical(parent, title, message)
