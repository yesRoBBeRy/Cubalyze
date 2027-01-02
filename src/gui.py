import sys
import pandas as pd
from parser import Parser
from metrics import Metrics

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
        super().__init__()

        Parser()
        metrics = Metrics()

        self.solves_df = metrics.df
        self.session_df = metrics.session_df
        self.sitting_df = metrics.sitting_df

        print(self.solves_df.shape)
        print(self.session_df.shape)
        print(self.sitting_df.shape)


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
        


def format_time(ms: float) -> str:
    if pd.isna(ms) : return "-"

    seconds = ms / 1000

    if seconds >= 60:
        mins = int(seconds // 60)
        seconds = seconds - mins * 60
        return f"{mins}:{seconds:05.2f}"
    else:
        return f"{seconds:.2f}"

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())



