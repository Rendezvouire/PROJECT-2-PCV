import cv2, os, sys
from core.camera import StereoCamera

def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "rec"
    os.makedirs("data/recordings", exist_ok=True)
    cam = StereoCamera()
    frame = cam.read_raw()
    if frame is None: raise SystemExit("Kamera tidak terbaca")
    h, w = frame.shape[:2]
    fps = cam.cap.get(cv2.CAP_PROP_FPS) or 30
    out, n = None, 0
    print("r = mulai/stop rekam, q = keluar")
    while True:
        frame = cam.read_raw()
        if frame is None: break
        if out: out.write(frame)
        vis = cv2.resize(frame, None, fx=0.5, fy=0.5)
        cv2.putText(vis, f"REC {name}_{n:02d}" if out else "STANDBY", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255) if out else (200, 200, 200), 2)
        cv2.imshow("Recorder (r=rekam, q=keluar)", vis)
        k = cv2.waitKey(1) & 0xFF
        if k == ord('r'):
            if out:
                out.release(); out = None; print(f"tersimpan: {path}")
            else:
                n += 1; path = f"data/recordings/{name}_{n:02d}.avi"
                out = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"MJPG"), fps, (w, h))
        elif k == ord('q'): break
    if out: out.release(); print(f"tersimpan: {path}")
    cam.release(); cv2.destroyAllWindows()

if __name__ == "__main__":
    main()