
from pathlib import Path

from PyQt5.QtCore import QTimer, QUrl, Qt
from PyQt5.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from PyQt5.QtWebEngineWidgets import QWebEngineView

from offline_map.time_recorder import TimeRecorder
from offline_map.vehicle_controller import VehicleController


class MapWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Offline Map - Vehicle Tracking")
        self.resize(1400, 900)

        # Main container
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Top toolbar
        toolbar = QFrame()
        toolbar.setFixedHeight(58)
        toolbar.setStyleSheet("""
            QFrame {
                background-color: #202936;
                border: none;
            }
            QPushButton {
                background-color: #34445a;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 18px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #455b75;
            }
            QPushButton:disabled {
                background-color: #303943;
                color: #777777;
            }
            QLabel {
                color: white;
            }
        """)

        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(12, 6, 12, 6)
        toolbar_layout.setSpacing(10)

        # Application title
        title_label = QLabel("OFFLINE MAP")
        title_label.setStyleSheet("""
            font-size: 15px;
            font-weight: bold;
            letter-spacing: 1px;
        """)
        toolbar_layout.addWidget(title_label)

        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.VLine)
        separator.setStyleSheet(
            "color: #526174;"
        )
        toolbar_layout.addWidget(separator)

        # Controls
        self.start_button = QPushButton("Start")
        self.pause_button = QPushButton("Pause")
        self.restart_button = QPushButton("Restart")

        toolbar_layout.addWidget(self.start_button)
        toolbar_layout.addWidget(self.pause_button)
        toolbar_layout.addWidget(self.restart_button)

        # Push timer to the right
        toolbar_layout.addStretch()

        # Stopwatch label
        timer_caption = QLabel("ELAPSED TIME")
        timer_caption.setStyleSheet("""
            color: #aab8c8;
            font-size: 10px;
            font-weight: bold;
        """)
        toolbar_layout.addWidget(timer_caption)

        self.time_label = QLabel("00:00:00")
        self.time_label.setAlignment(
            Qt.AlignCenter
        )
        self.time_label.setMinimumWidth(100)
        self.time_label.setStyleSheet("""
            background-color: #111923;
            color: #64dca0;
            border-radius: 5px;
            padding: 7px 10px;
            font-family: Consolas;
            font-size: 17px;
            font-weight: bold;
        """)
        toolbar_layout.addWidget(self.time_label)

        main_layout.addWidget(toolbar)

        # Map view takes all remaining space
        self.web_view = QWebEngineView()
        self.web_view.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )
        main_layout.addWidget(self.web_view, 1)

        # Vehicle controller
        self.vehicle_controller = VehicleController(
            self.web_view
        )

        # Stopwatch
        self.time_recorder = TimeRecorder()

        self.clock_timer = QTimer(self)
        self.clock_timer.setInterval(1000)
        self.clock_timer.timeout.connect(
            self.update_clock
        )

        # Connect buttons
        self.start_button.clicked.connect(
            self.start_recording
        )
        self.pause_button.clicked.connect(
            self.pause_recording
        )
        self.restart_button.clicked.connect(
            self.restart_recording
        )

        # Wait until map is ready
        self.set_controls_enabled(False)

        self.web_view.loadFinished.connect(
            self.on_map_loaded
        )

        map_path = (
            Path(__file__).parent.parent
            / "map"
            / "map.html"
        )

        self.web_view.load(
            QUrl.fromLocalFile(
                str(map_path.resolve())
            )
        )

    def set_controls_enabled(self, enabled):
        self.start_button.setEnabled(enabled)
        self.pause_button.setEnabled(enabled)
        self.restart_button.setEnabled(enabled)

    def on_map_loaded(self, success):
        if not success:
            print("Failed to load map.html")
            return

        print("Map HTML loaded.")
        self.check_map_ready()
        self.add_city_points()

    def check_map_ready(self):
        self.web_view.page().runJavaScript(
            "window.mapReady === true",
            self.on_map_ready_check
        )

    def on_map_ready_check(self, ready):
        if ready:
            print("Map is ready.")
            self.set_controls_enabled(True)
            self.vehicle_controller.restart()
        else:
            QTimer.singleShot(
                200,
                self.check_map_ready
            )

    def start_recording(self):
        self.time_recorder.start()
        self.vehicle_controller.start()

        self.clock_timer.start()
        self.update_clock()

    def pause_recording(self):
        self.time_recorder.pause()
        self.vehicle_controller.pause()

        self.clock_timer.stop()
        self.update_clock()

    def restart_recording(self):
        self.time_recorder.reset()
        self.time_recorder.start()

        self.vehicle_controller.restart()
        self.vehicle_controller.start()

        self.clock_timer.start()
        self.update_clock()

    def update_clock(self):
        self.time_label.setText(
            self.time_recorder.formatted_time()
        )

    def closeEvent(self, event):
        self.clock_timer.stop()
        self.vehicle_controller.pause()
        super().closeEvent(event)

    def add_city_points(self):
        CITY_POINTS = {
            "Tehran": (51.3890, 35.6892),
            "Mashhad": (59.6062, 36.2972),
            "Isfahan": (51.6670, 32.6546),
            "Shiraz": (52.5311, 29.5918),
        }

        import json

        for name, (longitude, latitude) in CITY_POINTS.items():

            arguments = json.dumps([
                name,
                longitude,
                latitude,
            ])

            javascript = (
                f"window.addFixedPointFromPython(...{arguments});"
            )

            self.web_view.page().runJavaScript(javascript)
