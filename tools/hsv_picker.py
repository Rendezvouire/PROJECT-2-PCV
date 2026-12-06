import argparse, cv2, json, os, numpy as np
import config as C
from core.object_detector import hsv_mask

NAMES = ["H lo", "S lo", "V lo", "H hi", "S hi", "V hi"]
MAXS = [179, 255, 255, 179, 255, 255]
INIT = [0, 80, 80, 179, 255, 255]


def auto_range(hsv):
    """Hitung rentang HSV dari area objek yang dipilih (persentil 5-95%)."""
    h, s, v = [hsv[..., i].ravel().astype(int) for i in range(3)]
    lo_h, hi_h = np.percentile(h, [5, 95])
    sh_lo, sh_hi = np.percentile((h + 90) % 180, [5, 95])
    if sh_hi - sh_lo < hi_h - lo_h:              # merah: hue melingkar 179 -> 0
        lo_h, hi_h = (sh_lo - 90 - 5) % 180, (sh_hi - 90 + 5) % 180
    else:
        lo_h, hi_h = max(lo_h - 5, 0), min(hi_h + 5, 179)
    lo_s = max(np.percentile(s, 5) - 30, 0)
    lo_v = max(np.percentile(v, 5) - 40, 0)
    return [int(lo_h), int(lo_s), int(lo_v)], [int(hi_h), 255, 255]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=None,
                    help="path video stereo | 'webcam' (webcam laptop) | kosong = stereo cam live")
    args = ap.parse_args()
    if args.source == "webcam":
        cap = cv2.VideoCapture(0)
        grab, stereo, is_file = (lambda: cap.read()[1]), False, False
    else:
        from core.camera import StereoCamera
        cam = StereoCamera(args.source)
        cap = cam.cap
        grab, stereo, is_file = cam.read_raw, True, args.source is not None

    W = "HSV Picker"
    cv2.namedWindow(W); cv2.namedWindow("Kontrol", cv2.WINDOW_NORMAL)
    for n, m, i in zip(NAMES, MAXS, INIT):
        cv2.createTrackbar(n, "Kontrol", i, m, lambda x: None)
    paused, frame = False, None
    print("spasi=pause  r=pilih objek (drag lalu Enter)  s=simpan  q=keluar")

    while True:
        if not paused or frame is None:
            raw = grab()
            if raw is None:
                if is_file:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                break
            if stereo:
                raw = raw[:, :raw.shape[1] // 2]          # pakai gambar kiri
            frame = cv2.resize(raw, (C.WORK_W, int(raw.shape[0] * C.WORK_W / raw.shape[1])))

        hsv = cv2.cvtColor(cv2.GaussianBlur(frame, (5, 5), 0), cv2.COLOR_BGR2HSV)
        vals = [cv2.getTrackbarPos(n, "Kontrol") for n in NAMES]
        mask = hsv_mask(hsv, vals[:3], vals[3:])
        view = cv2.hconcat([frame, cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)]); cv2.imshow(W, cv2.resize(view, None, fx=0.5, fy=0.5))

        k = cv2.waitKey(30) & 0xFF
        if k == ord(' '):
            paused = not paused
        elif k == ord('r'):
            x, y, w, h = cv2.selectROI("Pilih objek", frame, showCrosshair=False)
            cv2.destroyWindow("Pilih objek")
            if w and h:
                lo, hi = auto_range(hsv[y:y + h, x:x + w])
                for n, v in zip(NAMES, lo + hi):
                    cv2.setTrackbarPos(n, "Kontrol", v)
        elif k == ord('s'):
            os.makedirs(os.path.dirname(C.HSV_FILE), exist_ok=True)
            with open(C.HSV_FILE, "w") as f:
                json.dump({"lower": vals[:3], "upper": vals[3:]}, f)
            print(f"Tersimpan {C.HSV_FILE}: lower={vals[:3]} upper={vals[3:]}")
        elif k == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()