import sys
import pandas as pd

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QComboBox,
)

class MainWindow(QMainWindow):
    def __init__(self):
        pass


def format_time(ms: float) -> str:
    seconds = ms / 1000
    if seconds >= 60:
        mins = int(seconds // 60)
        seconds = seconds - mins * 60
        return f"{mins}:{seconds:.2f}"
    else:
        return f"{seconds:.2f}"

if __name__ == "__main__":
    app = MainWindow()



