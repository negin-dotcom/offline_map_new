
import time


class TimeRecorder:
    def __init__(self):
        self.start_time = None
        self.elapsed_before_pause = 0.0
        self.running = False

    def start(self):
        if self.running:
            return

        self.start_time = time.monotonic()
        self.running = True

    def pause(self):
        if not self.running:
            return

        self.elapsed_before_pause += (
            time.monotonic() - self.start_time
        )
        self.running = False

    def reset(self):
        self.start_time = None
        self.elapsed_before_pause = 0.0
        self.running = False

    def elapsed(self):
        if self.running:
            return (
                self.elapsed_before_pause
                + time.monotonic() - self.start_time
            )

        return self.elapsed_before_pause

    def formatted_time(self):
        seconds = int(self.elapsed())
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        return f"{hours:02}:{minutes:02}:{seconds:02}"
