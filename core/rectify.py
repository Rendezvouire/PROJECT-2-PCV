import cv2, numpy as np
import config as C

class Rectifier:
    def __init__(self, path=C.CALIB_FILE, work_w=C.WORK_W):
        c = np.load(path)
        self.size = tuple(int(v) for v in c["size"])
        self.mL = cv2.initUndistortRectifyMap(c["K1"], c["D1"], c["R1"], c["P1"], self.size, cv2.CV_16SC2)
        self.mR = cv2.initUndistortRectifyMap(c["K2"], c["D2"], c["R2"], c["P2"], self.size, cv2.CV_16SC2)
        self.S = work_w / self.size[0]              # skala kerja
        self.f = c["P1"][0, 0] * self.S             # focal length (px, skala kerja)
        self.cx = c["P1"][0, 2] * self.S
        self.cy = c["P1"][1, 2] * self.S
        self.B = abs(c["P2"][0, 3] / c["P2"][0, 0]) # baseline (mm)

    def __call__(self, fL, fR):
        if (fL.shape[1], fL.shape[0]) != self.size:
            raise ValueError(f"Ukuran frame {fL.shape[1]}x{fL.shape[0]} != kalibrasi {self.size}")
        L = cv2.remap(fL, *self.mL, cv2.INTER_LINEAR)
        R = cv2.remap(fR, *self.mR, cv2.INTER_LINEAR)
        L = cv2.resize(L, None, fx=self.S, fy=self.S)
        R = cv2.resize(R, None, fx=self.S, fy=self.S)
        return L, R