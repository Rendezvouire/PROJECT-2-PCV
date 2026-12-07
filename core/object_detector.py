import cv2, json, os, numpy as np
import config as C

K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

def hsv_mask(hsv, lo, hi):
    """inRange yang mendukung hue melingkar (merah): kalau H lo > H hi, ambil 2 rentang."""
    lo, hi = np.array(lo, np.uint8), np.array(hi, np.uint8)
    if lo[0] <= hi[0]:
        return cv2.inRange(hsv, lo, hi)
    m1 = cv2.inRange(hsv, lo, np.array([179, hi[1], hi[2]], np.uint8))
    m2 = cv2.inRange(hsv, np.array([0, lo[1], lo[2]], np.uint8), hi)
    return m1 | m2

class ObjectDetector:
    def __init__(self, path=C.HSV_FILE):
        self.ok = os.path.exists(path)
        if self.ok:
            with open(path) as f:
                d = json.load(f)
            self.lo, self.hi = d["lower"], d["upper"]

    def detect(self, bgr, person_boxes=None):
        """Return (mask_objek, minAreaRect) atau None."""
        if C.OBJ_NEAR_PERSON and not person_boxes:
            return None                                  # tanpa subjek -> jangan cari objek
        hsv = cv2.cvtColor(cv2.GaussianBlur(bgr, (5, 5), 0), cv2.COLOR_BGR2HSV)
        m = hsv_mask(hsv, self.lo, self.hi)
        if C.OBJ_NEAR_PERSON:
            region = np.zeros_like(m)
            for x, y, w, h in person_boxes:              # area badan, tanpa 15% bawah (lantai)
                dx = int(0.3 * w)
                cv2.rectangle(region, (x - dx, y), (x + w + dx, y + int(0.85 * h)), 255, -1)
            m &= region
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, K)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, K, iterations=2)
        cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not cnts:
            return None
        c = max(cnts, key=cv2.contourArea)
        if cv2.contourArea(c) < C.OBJ_MIN_AREA:
            return None
        filled = np.zeros_like(m)
        cv2.drawContours(filled, [c], -1, 255, -1)
        return filled, cv2.minAreaRect(c)