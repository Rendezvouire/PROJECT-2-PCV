import cv2, numpy as np
import config as C

class PeopleDetector:
    def __init__(self):
        self.hog = cv2.HOGDescriptor()
        self.hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

    def detect(self, gray):
        boxes, wts = self.hog.detectMultiScale(
            gray, winStride=C.HOG_WIN_STRIDE, padding=C.HOG_PADDING, scale=C.HOG_SCALE)
        rects = [list(map(int, b)) for b, s in zip(boxes, np.ravel(wts)) if s >= C.HOG_CONF]
        if not rects: return []
        rects, _ = cv2.groupRectangles(rects + rects, 1, 0.2)   # gabung box yang tumpang tindih
        return [tuple(r) for r in rects]

def trim_box(box):
    """Buang margin bawaan window HOG supaya box pas dengan badan."""
    x, y, w, h = box
    dx, dy = int(w * C.HOG_TRIM_X), int(h * C.HOG_TRIM_Y)
    return x + dx, y + dy, w - 2 * dx, h - 2 * dy