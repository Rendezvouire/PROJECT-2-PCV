import cv2, numpy as np

FONT = cv2.FONT_HERSHEY_SIMPLEX


def draw_result(img, r, color=(0, 255, 0)):
    x, y, w, h = r["box"]
    cv2.rectangle(img, (x, y), (x + w, y + h), color, 2)
    txt = f"Z {r['Z']/1000:.2f}m  T {r['T']/10:.0f}cm  L {r['L']/10:.0f}cm"
    cv2.putText(img, txt, (x, max(y - 8, 15)), FONT, 0.45, color, 2)


def draw_object(img, r, color=(255, 0, 255)):
    box = cv2.boxPoints(r["rect"]).astype(np.int32)
    cv2.drawContours(img, [box], 0, color, 2)
    x, y = int(box[:, 0].min()), int(box[:, 1].max())
    txt = f"Obj Z {r['Z']/1000:.2f}m  P {r['P']/10:.1f}cm  L {r['L']/10:.1f}cm"
    cv2.putText(img, txt, (x, min(y + 18, img.shape[0] - 5)), FONT, 0.45, color, 2)


def draw_fps(img, fps, label=""):
    cv2.putText(img, f"{label} FPS: {fps:.1f}".strip(), (10, 25), FONT, 0.7, (0, 0, 255), 2)


def disparity_colormap(disp):
    norm = cv2.normalize(disp, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    return cv2.applyColorMap(norm, cv2.COLORMAP_JET)