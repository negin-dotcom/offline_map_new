
import json
import math

from PyQt5.QtCore import QObject, QTimer


class VehicleController(QObject):

    def __init__(self, web_view):
        super().__init__()

        self.web_view = web_view

        # Coordinates use (longitude, latitude).
        self.route = [
            (56.2666, 27.1865),  # Bandar Abbas
            (55.6727, 29.4513),  # Sirjan
            (55.9930, 30.4060),  # Rafsanjan
            (54.3675, 31.8974),  # Yazd
            (53.0870, 32.8600),  # Nain
            (51.4360, 33.9850),  # Kashan
            (50.8760, 34.6400),  # Qom
            (51.3890, 35.6892),  # Tehran
        ]

        self.segment = 0
        self.progress = 0.0

        self.speed_kmh = 20000
        self.interval_ms = 50

        self.timer = QTimer(self)
        self.timer.setInterval(self.interval_ms)
        self.timer.timeout.connect(self.update_position)

    def start(self):
        if self.segment >= len(self.route) - 1:
            self.restart()

        self.send_position()
        self.timer.start()

    def pause(self):
        self.timer.stop()

    def restart(self):
        self.timer.stop()

        self.segment = 0
        self.progress = 0.0

        self.send_position()

    def haversine_distance(self, point_a, point_b):
        lon1, lat1 = point_a
        lon2, lat2 = point_b

        earth_radius = 6_371_000

        lat1 = math.radians(lat1)
        lat2 = math.radians(lat2)

        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)

        a = (
            math.sin(delta_lat / 2) ** 2
            + math.cos(lat1)
            * math.cos(lat2)
            * math.sin(delta_lon / 2) ** 2
        )

        return 2 * earth_radius * math.atan2(
            math.sqrt(a),
            math.sqrt(1 - a),
        )

    def update_position(self):
        remaining_distance = (
            self.speed_kmh / 3.6
        ) * (self.interval_ms / 1000)

        while remaining_distance > 0:

            if self.segment >= len(self.route) - 1:
                self.timer.stop()
                self.send_position(*self.route[-1])
                return

            start = self.route[self.segment]
            end = self.route[self.segment + 1]

            distance = self.haversine_distance(start, end)

            if distance == 0:
                self.segment += 1
                self.progress = 0.0
                continue

            distance_along_segment = self.progress * distance
            distance_remaining = distance - distance_along_segment

            if remaining_distance >= distance_remaining:
                remaining_distance -= distance_remaining
                self.segment += 1
                self.progress = 0.0
            else:
                self.progress += remaining_distance / distance
                remaining_distance = 0

        start = self.route[self.segment]
        end = self.route[self.segment + 1]

        longitude = start[0] + (
            end[0] - start[0]
        ) * self.progress

        latitude = start[1] + (
            end[1] - start[1]
        ) * self.progress

        self.send_position(longitude, latitude)

    def send_position(self, longitude=None, latitude=None):
        if longitude is None or latitude is None:
            longitude, latitude = self.route[self.segment]

        script = (
            "window.updateVehiclePosition("
            f"{json.dumps(longitude)}, "
            f"{json.dumps(latitude)}"
            ");"
        )

        self.web_view.page().runJavaScript(script)
