from pathlib import Path

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QComboBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
)

from offline_map.download.download_worker import DownloadWorker


class DownloadDialog(QDialog):
    def __init__(self, download_options: dict, download_dir: Path, parent=None):
        super().__init__(parent)

        self.download_options = download_options
        self.download_dir = Path(download_dir)
        self.worker = None
        self.close_when_finished = False
        self.download_succeeded = False

        self.setWindowTitle("Download Map Data")
        self.setMinimumWidth(480)
        self._build_ui()
        self._populate_options()

    def _build_ui(self):
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Select the data file to download:"))

        self.map_selector = QComboBox()
        layout.addWidget(self.map_selector)

        self.file_label = QLabel()
        self.file_label.setWordWrap(True)
        layout.addWidget(self.file_label)

        self.status_label = QLabel("Ready.")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        buttons = QHBoxLayout()
        self.download_button = QPushButton("Download")
        self.cancel_button = QPushButton("Cancel")
        buttons.addWidget(self.download_button)
        buttons.addWidget(self.cancel_button)
        layout.addLayout(buttons)

        self.download_button.clicked.connect(self.start_download)
        self.cancel_button.clicked.connect(self.cancel_or_close)
        self.map_selector.currentIndexChanged.connect(self._update_file_info)

    def _populate_options(self):
        self.map_selector.addItems(list(self.download_options))
        self._update_file_info()

    def _update_file_info(self):
        name = self.map_selector.currentText()
        if not name:
            self.file_label.setText("No download options available.")
            self.download_button.setEnabled(False)
            return

        option = self.download_options[name]
        destination = self.download_dir / option["filename"]
        self.file_label.setText(f"File: {option['filename']}\nSaved to: {destination}")

    def start_download(self):
        if self.worker is not None:
            return

        option_name = self.map_selector.currentText()
        if not option_name:
            return

        option = self.download_options[option_name]
        destination = self.download_dir / option["filename"]

        if destination.exists() and destination.stat().st_size > 0:
            answer = QMessageBox.question(
                self,
                "File Already Exists",
                f"{destination.name} already exists. Download it again?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if answer != QMessageBox.Yes:
                return

        self.progress_bar.setValue(0)
        self.status_label.setText("Connecting...")
        self.map_selector.setEnabled(False)
        self.download_button.setEnabled(False)
        self.cancel_button.setEnabled(True)

        self.worker = DownloadWorker(option["url"], destination, self)
        self.worker.progress_changed.connect(self.progress_bar.setValue)
        self.worker.progress_changed.connect(
            lambda value: self.status_label.setText(f"Downloading... {value}%")
        )
        self.worker.download_completed.connect(self._on_completed)
        self.worker.download_failed.connect(self._on_failed)
        self.worker.download_cancelled.connect(self._on_cancelled)
        self.worker.finished.connect(self._on_worker_finished)
        self.worker.start()

    def _on_completed(self, file_path):
        self.download_succeeded = True
        self.progress_bar.setValue(100)
        self.status_label.setText(f"Download completed: {Path(file_path).name}")
        self.file_label.setText(f"Saved to: {file_path}")
        self.download_button.setText("Downloaded")
        self.cancel_button.setText("Close")

    def _on_failed(self, error):
        self.status_label.setText("Download failed.")
        QMessageBox.critical(self, "Download Error", error)

    def _on_cancelled(self):
        self.status_label.setText("Download cancelled.")
        self.cancel_button.setText("Close")

    def _on_worker_finished(self):
        self.worker = None
        self.map_selector.setEnabled(True)
        self.download_button.setEnabled(not self.download_succeeded)
        self.cancel_button.setEnabled(True)
        if self.close_when_finished:
            self.reject()

    def cancel_or_close(self):
        if self.worker is not None and self.worker.isRunning():
            self.status_label.setText("Cancelling download...")
            self.cancel_button.setEnabled(False)
            self.worker.requestInterruption()
            return
        self.reject()

    def closeEvent(self, event):
        if self.worker is not None and self.worker.isRunning():
            self.close_when_finished = True
            self.status_label.setText("Cancelling download before closing...")
            self.worker.requestInterruption()
            event.ignore()
            return
        event.accept()
