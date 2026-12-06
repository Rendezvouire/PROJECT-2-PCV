import cv2
from core.detector import PeopleDetector
from core.fps import FPSCounter

cap, det, fps = cv2.VideoCapture(0), PeopleDetector(), FPSCounter()
while True:
    ok, frame = cap.read()
    if not ok: break
    frame = cv2.resize(frame, (640, int(frame.shape[0] * 640 / frame.shape[1])))
    for x, y, w, h in det.detect(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)):
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
    cv2.putText(frame, f"FPS: {fps.tick():.1f}", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    cv2.imshow("Test HOG (q=keluar)", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'): break
cap.release(); cv2.destroyAllWindows()