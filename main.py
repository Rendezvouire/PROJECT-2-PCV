import argparse, os, time, cv2
import config as C
from core.camera import StereoCamera
from core.rectify import Rectifier
from core.disparity import DisparityEstimator
from core.detector import PeopleDetector
from core.measure import StereoMeasurer
from core.mono import MonoMeasurer
from core.fps import FPSCounter
from utils.draw import draw_result, draw_fps, disparity_colormap
from utils.logger import CSVLogger

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["stereo", "mono", "compare"], default="stereo")
    ap.add_argument("--log", action="store_true", help="simpan hasil ke CSV")
    ap.add_argument("--source", default=None, help="path video rekaman; kosong = kamera live")
    args = ap.parse_args()
    use_stereo = args.mode in ("stereo", "compare")
    use_mono = args.mode in ("mono", "compare")

    cam, rect, det = StereoCamera(args.source), Rectifier(), PeopleDetector()
    depth = DisparityEstimator() if use_stereo else None
    stereo = StereoMeasurer(rect.f, rect.B)
    mono = MonoMeasurer(rect.f, rect.cy)
    fps = FPSCounter()
    tag = os.path.splitext(os.path.basename(args.source))[0] if args.source else "live"
    log = CSVLogger(f"{args.mode}_{tag}") if args.log else None
    print(f"Mode {args.mode} | f={rect.f:.1f}px  B={rect.B:.1f}mm | q=keluar, s=screenshot")

    while True:
        fL, fR = cam.read()
        if fL is None: break
        L, R = rect(fL, fR)
        gL = cv2.cvtColor(L, cv2.COLOR_BGR2GRAY)
        boxes = det.detect(gL)
        views, rows, disp = [], [], None

        if use_stereo:
            disp = depth.compute(gL, cv2.cvtColor(R, cv2.COLOR_BGR2GRAY))
            vis = L.copy()
            for b in boxes:
                r = stereo.measure(disp, b)
                if r: draw_result(vis, r, (0, 255, 0)); rows.append(("stereo", r))
            views.append(("STEREO", vis))

        if use_mono:
            vis = L.copy()
            for b in boxes:
                r = mono.measure(b)
                if r: draw_result(vis, r, (255, 128, 0)); rows.append(("mono", r))
            views.append(("MONO", vis))

        f = fps.tick()
        for label, v in views: draw_fps(v, f, label)
        if log:
            for mode, r in rows: log.log(mode, r, f)

        out = cv2.hconcat([v for _, v in views])
        cv2.imshow("Hasil", out)
        if disp is not None: cv2.imshow("Disparity", disparity_colormap(disp))

        k = cv2.waitKey(1) & 0xFF
        if k == ord('q'): break
        if k == ord('p'): cv2.waitKey(0)
        if k == ord('s'):
            os.makedirs(C.RESULTS_DIR, exist_ok=True)
            cv2.imwrite(f"{C.RESULTS_DIR}/shot_{time.strftime('%H%M%S')}.png", out)

    cam.release(); cv2.destroyAllWindows()
    if log: log.close()

if __name__ == "__main__":
    main()