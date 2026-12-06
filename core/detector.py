import cv2, numpy as np
import config as C


class PeopleDetector:
    def __init__(self):
        self.hog = cv2.HOGDescriptor()
        self.hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

    def detect(self, gray):
        boxes, wts = self.hog.detectMultiScale(
            gray, winStride=C.HOG_WIN_STRIDE, padding=C.HOG_PADDING, scale=C.HOG_SCALE)
        keep = [(b, s) for b, s in zip(boxes, np.ravel(wts)) if s >= C.HOG_CONF]
        if not keep:
            return []
        return merge_boxes([b for b, _ in keep], [s for _, s in keep])


def merge_boxes(rects, scores, thr=C.HOG_MERGE):
    """Gabung box yang overlap (intersection / luas box terkecil > thr), rata-rata berbobot skor."""
    r, s = np.array(rects, float), np.array(scores, float)
    used, out = np.zeros(len(r), bool), []
    for i in s.argsort()[::-1]:
        if used[i]:
            continue
        x1 = np.maximum(r[i, 0], r[:, 0])
        y1 = np.maximum(r[i, 1], r[:, 1])
        x2 = np.minimum(r[i, 0] + r[i, 2], r[:, 0] + r[:, 2])
        y2 = np.minimum(r[i, 1] + r[i, 3], r[:, 1] + r[:, 3])
        inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
        amin = np.minimum(r[i, 2] * r[i, 3], r[:, 2] * r[:, 3])
        grp = ~used & (inter / amin > thr)
        used |= grp
        box = (r[grp] * s[grp, None]).sum(0) / s[grp].sum()
        out.append(tuple(int(round(v)) for v in box))
    return out


def trim_box(box):
    """Buang margin bawaan window HOG supaya box pas dengan badan."""
    x, y, w, h = box
    dx, dy = int(w * C.HOG_TRIM_X), int(h * C.HOG_TRIM_Y)
    return x + dx, y + dy, w - 2 * dx, h - 2 * dy