import argparse, os, time, cv2
import config as C
from core.camera import StereoCamera
from core.rectify import Rectifier
from core.disparity import DisparityEstimator
from core.detector import PeopleDetector
from core.object_detector import ObjectDetector
from core.measure import StereoMeasurer
from core.mono import MonoMeasurer
from core.fps import FPSCounter
from utils.draw import draw_result, draw_object, draw_fps, disparity_colormap
from utils.logger import CSVLogger

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["stereo", "mono", "compare"], default="stereo")
    ap.add_argument("--source", default=None, help="path video rekaman; kosong = kamera live")
    ap.add_argument("--log", action="store_true", help="simpan hasil ke CSV")
    ap.add_argument("--save", action="store_true", help="simpan video hasil anotasi (.mp4)")
    args = ap.parse_args()
    use_stereo = args.mode in ("stereo", "compare")
    use_mono = args.mode in ("mono", "compare")

    cam, rect, det = StereoCamera(args.source), Rectifier(), PeopleDetector()
    objdet = ObjectDetector()
    depth = DisparityEstimator() if use_stereo else None
    stereo = StereoMeasurer(rect.f, rect.B)
    mono = MonoMeasurer(rect.f, rect.cy)
    fps = FPSCounter()
    tag = os.path.splitext(os.path.basename(args.source))[0] if args.source else "live"
    log = CSVLogger(f"{args.mode}_{tag}") if args.log else None
    src_fps = cam.cap.get(cv2.CAP_PROP_FPS) or 20
    writer = None

    if use_stereo and not objdet.ok:
        print(f"[!] {C.HSV_FILE} belum ada -> objek tidak diukur. Jalankan: python -m tools.hsv_picker")
    print(f"Mode {args.mode} | f={rect.f:.1f}px  B={rect.B:.1f}mm | q=keluar, p=pause, s=screenshot")

    while True:
        fL, fR = cam.read()
        if fL is None:
            break
        L, R = rect(fL, fR)
        gL = cv2.cvtColor(L, cv2.COLOR_BGR2GRAY)
        boxes = det.detect(gL)
        views, rows, disp = [], [], None

        main_box = max(boxes, key=lambda b: b[3]) if boxes else None   # subjek utama = box tertinggi

        if use_stereo:
            disp = depth.compute(gL, cv2.cvtColor(R, cv2.COLOR_BGR2GRAY))
            vis = L.copy()
            subj = stereo.measure(disp, main_box) if main_box else None
            if subj:
                draw_result(vis, subj)
                rows.append(("stereo", "subject", subj))
                if objdet.ok:
                    o = objdet.detect(L, [main_box])
                    if o:
                        r = stereo.measure_object(disp, *o)
                        if r and abs(r["Z"] - subj["Z"]) < C.OBJ_MAX_DZ:
                            draw_object(vis, r)
                            rows.append(("stereo", "object", r))
            views.append(("STEREO", vis))

        if use_mono:
            vis = L.copy()
            r = mono.measure(main_box) if main_box else None
            if r:
                draw_result(vis, r, (255, 128, 0))
                rows.append(("mono", "subject", r))
            views.append(("MONO", vis))

        f = fps.tick()
        for label, v in views:
            draw_fps(v, f, label)
        if log:
            for mode, target, r in rows:
                log.log(mode, target, r, f)

        out = cv2.hconcat([v for _, v in views])
        if args.save:
            if writer is None:
                os.makedirs(C.RESULTS_DIR, exist_ok=True)
                vpath = f"{C.RESULTS_DIR}/{args.mode}_{tag}.mp4"
                writer = cv2.VideoWriter(vpath, cv2.VideoWriter_fourcc(*"mp4v"),
                                         src_fps, (out.shape[1], out.shape[0]))
            writer.write(out)

        cv2.imshow("Hasil", out)
        if disp is not None:
            cv2.imshow("Disparity", disparity_colormap(disp))

        k = cv2.waitKey(1) & 0xFF
        if k == ord('q'):
            break
        if k == ord('p'):
            cv2.waitKey(0)
        if k == ord('s'):
            os.makedirs(C.RESULTS_DIR, exist_ok=True)
            cv2.imwrite(f"{C.RESULTS_DIR}/shot_{time.strftime('%H%M%S')}.png", out)

    cam.release()
    cv2.destroyAllWindows()
    if writer:
        writer.release()
        print(f"Video tersimpan: {vpath}")
    if log:
        log.close()


if __name__ == "__main__":
    main()