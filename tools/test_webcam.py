import cv2, numpy as np
from core.detector import PeopleDetector
from core.object_detector import ObjectDetector
from core.fps import FPSCounter

cap, det, obj, fps = cv2.VideoCapture(0), PeopleDetector(), ObjectDetector(), FPSCounter()
if not obj.ok:
    print("[!] data/hsv_range.json belum ada -> jalankan dulu: python -m tools.hsv_picker --source webcam")

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.resize(frame, (640, int(frame.shape[0] * 640 / frame.shape[1])))
    boxes = det.detect(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
    for x, y, w, h in boxes:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
    if obj.ok:
        o = obj.detect(frame, boxes)
        if o:
            _, rect = o
            box = cv2.boxPoints(rect).astype(np.int32)
            cv2.drawContours(frame, [box], 0, (255, 0, 255), 2)
            w, h = rect[1]
            cv2.putText(frame, f"obj {max(w, h):.0f}x{min(w, h):.0f} px", (int(box[:, 0].min()),
                        int(box[:, 1].max()) + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 255), 2)
    cv2.putText(frame, f"FPS: {fps.tick():.1f}", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    cv2.imshow("Test HOG + Objek (q=keluar)", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
cap.release()
cv2.destroyAllWindows()