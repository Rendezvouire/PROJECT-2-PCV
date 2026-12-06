import cv2
import config as C

class StereoCamera:
    """Sumber stereo side-by-side: index kamera (int) atau path video rekaman (str)."""
    def __init__(self, source=None, w=C.FRAME_W, h=C.FRAME_H):
        source = C.CAM_ID if source is None else source
        self.is_file = isinstance(source, str)
        if self.is_file:
            self.cap = cv2.VideoCapture(source)
        else:
            self.cap = cv2.VideoCapture(source, cv2.CAP_DSHOW)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
        if not self.cap.isOpened():
            raise RuntimeError(f"Sumber {source} tidak bisa dibuka")

    def read_raw(self):
        ok, frame = self.cap.read()
        return frame if ok else None

    def read(self):
        frame = self.read_raw()
        if frame is None: return None, None
        half = frame.shape[1] // 2
        return frame[:, :half], frame[:, half:]

    def release(self):
        self.cap.release()