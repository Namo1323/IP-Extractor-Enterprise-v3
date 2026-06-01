
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTextEdit,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QFileDialog,
    QMessageBox,
    QCheckBox,
    QProgressBar,
    QComboBox,
    QLineEdit
)

from core.extractor import Extractor
from core.settings import load_settings, save_settings


class MainWindow(QWidget):

    def __init__(self):

        super().__init__()

        self.settings = load_settings()

        self.setWindowTitle("IP Extractor Enterprise v3")
        self.resize(1200, 850)

        self.setup_ui()
        self.load_theme()

    def setup_ui(self):

        layout = QVBoxLayout()

        title = QLabel("IP Extractor Enterprise v3")
        title.setAlignment(Qt.AlignCenter)
        title.setObjectName("title")

        layout.addWidget(title)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Live Search...")
        self.search.textChanged.connect(self.filter_results)

        layout.addWidget(self.search)

        self.textbox = QTextEdit()
        self.textbox.setPlaceholderText(
            "Paste or load TXT file..."
        )

        layout.addWidget(self.textbox)

        btns = QHBoxLayout()

        self.load_btn = QPushButton("Load TXT")
        self.load_btn.clicked.connect(self.load_file)

        self.extract_btn = QPushButton("Extract")
        self.extract_btn.clicked.connect(self.extract)

        self.theme_btn = QPushButton("Toggle Theme")
        self.theme_btn.clicked.connect(self.toggle_theme)

        btns.addWidget(self.load_btn)
        btns.addWidget(self.extract_btn)
        btns.addWidget(self.theme_btn)

        layout.addLayout(btns)

        self.ipv4 = QCheckBox("IPv4")
        self.ipv4.setChecked(True)

        self.ipv6 = QCheckBox("IPv6")
        self.port = QCheckBox("PORT")
        self.country = QCheckBox("COUNTRY")
        self.status = QCheckBox("STATUS")
        self.latency = QCheckBox("LATENCY")

        layout.addWidget(self.ipv4)
        layout.addWidget(self.ipv6)
        layout.addWidget(self.port)
        layout.addWidget(self.country)
        layout.addWidget(self.status)
        layout.addWidget(self.latency)

        self.export_type = QComboBox()
        self.export_type.addItems(["TXT", "CSV", "JSON"])

        layout.addWidget(self.export_type)

        self.progress = QProgressBar()
        layout.addWidget(self.progress)

        self.results = QListWidget()
        layout.addWidget(self.results)

        self.stats = QLabel("Results: 0")
        layout.addWidget(self.stats)

        self.setLayout(layout)

    def load_theme(self):

        theme = self.settings.get("theme", "dark")

        if theme == "dark":

            self.setStyleSheet(Path(
                "ui/dark.qss"
            ).read_text(encoding="utf-8"))

        else:

            self.setStyleSheet(Path(
                "ui/light.qss"
            ).read_text(encoding="utf-8"))

    def toggle_theme(self):

        current = self.settings["theme"]

        self.settings["theme"] = (
            "light" if current == "dark" else "dark"
        )

        save_settings(self.settings)

        self.load_theme()

    def load_file(self):

        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select TXT File",
            str(Path.cwd()),
            "Text Files (*.txt)"
        )

        if not path:
            return

        if not path.endswith(".txt"):

            QMessageBox.critical(
                self,
                "Error",
                "Only TXT supported."
            )

            return

        content = Path(path).read_text(
            encoding="utf-8"
        )

        self.textbox.setText(content)

    def extract(self):

        text = self.textbox.toPlainText()

        if not text.strip():

            QMessageBox.warning(
                self,
                "Warning",
                "No data."
            )

            return

        self.progress.setValue(20)

        options = {
            "ipv4": self.ipv4.isChecked(),
            "ipv6": self.ipv6.isChecked(),
            "port": self.port.isChecked(),
            "country": self.country.isChecked(),
            "status": self.status.isChecked(),
            "latency": self.latency.isChecked()
        }

        results = Extractor.extract(
            text,
            options
        )

        self.progress.setValue(60)

        self.results.clear()

        for row in results:

            item = " | ".join(
                str(v) for v in row.values()
            )

            QListWidgetItem(item, self.results)

        self.stats.setText(
            f"Results: {len(results)}"
        )

        export = self.export_type.currentText().lower()

        output = Path(
            f"output/results.{export}"
        )

        Extractor.export(
            results,
            output,
            export
        )

        self.progress.setValue(100)

        QMessageBox.information(
            self,
            "Saved",
            f"Saved to:\n{output}"
        )

    def filter_results(self):

        text = self.search.text().lower()

        for i in range(self.results.count()):

            item = self.results.item(i)

            item.setHidden(
                text not in item.text().lower()
            )
