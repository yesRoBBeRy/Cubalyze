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
        self.label = QLabel("Session :")
        self.session_combo = QComboBox()
        self.top_bar.addWidget(self.label)
        self.top_bar.addWidget(self.session_combo)

        self.vbox_glob.addLayout(self.top_bar)

        for _, row in self.session_df.iterrows():
            self.session_combo.addItem(str(row["session_name"]), row["session_id"])

        #Dictionnary containing the key and its corresponding labels
        self.stats_labels = [
            ("solve_count", QLabel("Solves")),
            ("dnf_count", QLabel("DNFs")),
            ("sitting_count" , QLabel("Sittings")),
            ("best_single" , QLabel("Best Single")),
            ("best_ao5" , QLabel("Best ao5")),
            ("best_ao12" , QLabel("Best ao12")),
            ("best_ao100" , QLabel("Best ao100")),
            ("median" , QLabel("Median")),
            ("iqr" , QLabel("IQR"))
        ]

        self.stats_grid = QGridLayout()

        self.values = {}

        #Initial populating of the grid
        for col, (key, title) in enumerate(self.stats_labels):
            title_q = QLabel(title)
            value = QLabel("-")
            self.stats_grid.addWidget(title, 0, col)
            self.stats_grid.addWidget(value, 1, col)
            self.values[key] = value
            

        self.vbox_glob.addLayout(self.stats_grid)


        self.session_combo.currentIndexChanged.connect(self.update_session)

    def update_session(self):
        times = {"best_single", "best_ao5", "best_ao12", "best_ao100", "median", "iqr"}



        session_id = self.session_combo.currentData()
        session_row = self.session_df.iloc[session_id]

        for key, value in self.values.items():
            curr = session_row.get(key)
            if key in times:
                curr = format_time(curr)
            value.setText(str(curr))
            self.values[key] = value
            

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



