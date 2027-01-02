import sys
import pandas as pd
from parser import Parser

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
    def __init__(self, solves_df, session_df, sitting_df):
        super().__init__()

        self.solves_df = solves_df
        self.session_df = session_df
        self.sitting_df = sitting_df


        self.setWindowTitle("Cubalyze")
        self.resize(900, 600)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.vbox_glob = QVBoxLayout(self.central_widget)

        self.top_bar = QHBoxLayout()
        self.label = QLabel("Sessions :")
        self.session_combo = QComboBox()
        self.top_bar.addWidget(self.label)
        self.top_bar.addWidget(self.session_combo)

        self.vbox_glob.addLayout(self.top_bar)
        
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
    app = QApplication(sys.argv)

    Parser()

    window = MainWindow(1,2,3)
    window.show()
    sys.exit(app.exec())



