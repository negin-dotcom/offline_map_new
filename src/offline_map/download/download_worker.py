import os
from pathlib import Path
from urllib.request import Request, urlopen

from PyQt5.QtCore import QThread, pyqtSignal


class DownloadWorker(QThread):
    progress_changed = pyqtSignal(int)
    download_completed = pyqtSignal(str)
    download_failed = pyqtSignal(str)
    download_cancelled = pyqtSignal()

    CHUNK_SIZE = 1024 * 1024
    TIMEOUT_SECONDS = 60

    def __init__(self, url: str, destination: Path, parent=None):
        super().__init__(parent)
        self.url = url
        self.destination = Path(destination)

    def run(self):
        temporary_path = self.destination.with_name(
            self.destination.name + ".part"
        )

        try:
            self.destination.parent.mkdir(parents=True, exist_ok=True)
            request = Request(self.url)

            with urlopen(request, timeout=self.TIMEOUT_SECONDS) as response:
                content_length = response.headers.get("Content-Length")
                total_size = int(content_length) if content_length else 0
                downloaded = 0

                with temporary_path.open("wb") as output:
                    while True:
                        if self.isInterruptionRequested():
                            raise InterruptedError

                        chunk = response.read(self.CHUNK_SIZE)
                        if not chunk:
                            break

                        output.write(chunk)
                        downloaded += len(chunk)

                        if total_size:
                            percent = int(downloaded * 100 / total_size)
                            self.progress_changed.emit(min(percent, 100))

                    output.flush()
                    os.fsync(output.fileno())

            if self.isInterruptionRequested():
                raise InterruptedError

            if downloaded == 0:
                raise ValueError("The downloaded file is empty.")

            if total_size and downloaded != total_size:
                raise ValueError(
                    f"Incomplete download: received {downloaded} "
                    f"of {total_size} bytes."
                )

            os.replace(temporary_path, self.destination)
            self.progress_changed.emit(100)
            self.download_completed.emit(str(self.destination))

        except InterruptedError:
            self._remove_partial(temporary_path)
            self.download_cancelled.emit()

        except Exception as exc:
            self._remove_partial(temporary_path)
            self.download_failed.emit(str(exc))

    @staticmethod
    def _remove_partial(path: Path):
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass
