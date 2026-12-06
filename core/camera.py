import cv2
import config as C


def _open(idx, w, h):
    cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
    if not cap.isOpened():
        raise RuntimeError(f"Kamera {idx} tidak bisa dibuka")
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))  # hemat bandwidth USB
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
    cap.set(cv2.CAP_PROP_AUTOFOCUS, 0)                             # fokus jangan berubah-ubah
    return cap


class StereoCamera:
    """Sumber stereo -> frame side-by-side [kiri | kanan].
    - source str  : video rekaman (sudah side-by-side)
    - CAM_MODE dual: 2 kamera mono digabung
    - CAM_MODE sbs : 1 device side-by-side
    """
    def __init__(self, source=None):
        self.capR = None
        if isinstance(source, str):
            self.cap = cv2.VideoCapture(source)
            if not self.cap.isOpened():
                raise RuntimeError(f"Video {source} tidak bisa dibuka")
        elif C.CAM_MODE == "dual":
            self.cap = _open(C.CAM_ID_L, C.FRAME_W, C.FRAME_H)
            self.capR = _open(C.CAM_ID_R, C.FRAME_W, C.FRAME_H)
        else:
            self.cap = _open(C.CAM_ID if source is None else source, C.FRAME_W, C.FRAME_H)

    def read_raw(self):
        if self.capR is None:
            ok, f = self.cap.read()
            return f if ok else None
        # grab dulu keduanya (hampir bersamaan), baru retrieve -> sinkron
        if not (self.cap.grab() and self.capR.grab()):
            return None
        okL, fL = self.cap.retrieve()
        okR, fR = self.capR.retrieve()
        if not (okL and okR):
            return None
        if fL.shape != fR.shape:
            raise RuntimeError(f"Resolusi kiri {fL.shape} != kanan {fR.shape}, samakan FRAME_W/H")
        return cv2.hconcat([fL, fR])

    def read(self):
        frame = self.read_raw()
        if frame is None:
            return None, None
        half = frame.shape[1] // 2
        return frame[:, :half], frame[:, half:]

    def release(self):
        self.cap.release()
        if self.capR is not None:
            self.capR.release()