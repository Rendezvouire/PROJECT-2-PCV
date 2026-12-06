import time

class FPSCounter:
    def __init__(self, alpha=0.1):
        self.prev, self.fps, self.a = time.perf_counter(), 0.0, alpha

    def tick(self):
        now = time.perf_counter(); dt = now - self.prev; self.prev = now
        if dt > 0:
            inst = 1.0 / dt
            self.fps = inst if self.fps == 0 else (1 - self.a) * self.fps + self.a * inst
        return self.fps