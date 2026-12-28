
import sys

from PyQt5.QtWidgets import QApplication

from offline_map.ui.map_window import MapWindow


def main():
    app = QApplication(sys.argv)

    window = MapWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
