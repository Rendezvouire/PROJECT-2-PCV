import cv2, numpy as np
import config as C
from core.detector import trim_box

K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))


def clip_box(box, shape):
    H, W = shape[:2]
    x, y, w, h = box
    x, y = max(x, 0), max(y, 0)
    return x, y, min(w, W - x), min(h, H - y)


class StereoMeasurer:
    def __init__(self, f, B):
        self.f, self.B = f, B

    # ---------- subjek (orang) ----------
    def measure(self, disp, box):
        x, y, w, h = clip_box(box, disp.shape)
        if w < 10 or h < 10:
            return None
        roi = disp[y:y + h, x:x + w]
        core = roi[h // 4:3 * h // 4, w // 3:2 * w // 3]   # tengah badan
        v = core[core > 0]
        if v.size < 50:
            return None
        d = float(np.median(v))
        bx, by, bw, bh = self._refine(roi, d, h) or trim_box((0, 0, w, h))
        Z = self.f * self.B / d                              # mm
        return {"Z": Z, "T": bh * Z / self.f, "L": bw * Z / self.f,
                "box": (x + bx, y + by, bw, bh)}

    def _refine(self, roi, d, h):
        """Segmentasi badan dari disparity -> bounding rect silhouette."""
        mask = ((np.abs(roi - d) < C.DISP_TOL * d) & (roi > 0)).astype(np.uint8) * 255
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, K)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, K, iterations=2)
        cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not cnts:
            return None
        r = cv2.boundingRect(max(cnts, key=cv2.contourArea))
        return r if r[3] > 0.5 * h else None

    # ---------- objek yang dipegang ----------
    def measure_object(self, disp, mask, rect):
        inner = cv2.erode(mask, K, iterations=1)             # hindari tepi (campur background)
        v = disp[(inner > 0) & (disp > 0)]
        if v.size < 30:
            return None
        d = float(np.median(v))
        Z = self.f * self.B / d                              # mm
        (_, _), (w, h), _ = rect
        return {"Z": Z, "P": max(w, h) * Z / self.f, "L": min(w, h) * Z / self.f, "rect": rect}