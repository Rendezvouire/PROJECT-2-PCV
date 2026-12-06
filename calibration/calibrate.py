import cv2, glob, os, numpy as np
import config as C


def draw_lines(img, step=40):
    for y in range(0, img.shape[0], step):
        cv2.line(img, (0, y), (img.shape[1], y), (0, 255, 0), 1)
    return img


def main():
    objp = np.zeros((C.CHESSBOARD[0] * C.CHESSBOARD[1], 3), np.float32)
    objp[:, :2] = np.mgrid[0:C.CHESSBOARD[0], 0:C.CHESSBOARD[1]].T.reshape(-1, 2) * C.SQUARE_MM
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 1e-3)

    obj, ptsL, ptsR, valid = [], [], [], []
    pairs = zip(sorted(glob.glob(f"{C.CALIB_DIR}/left/*.png")),
                sorted(glob.glob(f"{C.CALIB_DIR}/right/*.png")))
    for fL, fR in pairs:
        gL, gR = cv2.imread(fL, 0), cv2.imread(fR, 0)
        okL, cL = cv2.findChessboardCorners(gL, C.CHESSBOARD)
        okR, cR = cv2.findChessboardCorners(gR, C.CHESSBOARD)
        if okL and okR:
            obj.append(objp)
            valid.append((fL, fR))
            ptsL.append(cv2.cornerSubPix(gL, cL, (11, 11), (-1, -1), crit))
            ptsR.append(cv2.cornerSubPix(gR, cR, (11, 11), (-1, -1), crit))
    if len(obj) < 10:
        raise SystemExit(f"Pasangan valid cuma {len(obj)}, ambil minimal 15.")
    size = gL.shape[::-1]

    # 1) kalibrasi tiap kamera, 2) kalibrasi stereo, 3) rektifikasi
    eL, K1, D1, _, _ = cv2.calibrateCamera(obj, ptsL, size, None, None)
    eR, K2, D2, _, _ = cv2.calibrateCamera(obj, ptsR, size, None, None)
    eS, K1, D1, K2, D2, R, T, E, F = cv2.stereoCalibrate(
        obj, ptsL, ptsR, K1, D1, K2, D2, size, criteria=crit, flags=cv2.CALIB_FIX_INTRINSIC)
    R1, R2, P1, P2, Q, _, _ = cv2.stereoRectify(K1, D1, K2, D2, size, R, T, alpha=0)

    # bukti numerik: selisih baris (y) corner kiri vs kanan, sebelum & sesudah rektifikasi
    dy_raw = np.concatenate([np.abs(pL[:, 0, 1] - pR[:, 0, 1]) for pL, pR in zip(ptsL, ptsR)])
    dy_rect = []
    for pL, pR in zip(ptsL, ptsR):
        rL = cv2.undistortPoints(pL, K1, D1, R=R1, P=P1)
        rR = cv2.undistortPoints(pR, K2, D2, R=R2, P=P2)
        dy_rect.append(np.abs(rL[:, 0, 1] - rR[:, 0, 1]))
    dy_rect = np.concatenate(dy_rect)

    summary = [
        f"Pasangan valid          : {len(obj)}",
        f"RMS kiri / kanan        : {eL:.3f} / {eR:.3f} px",
        f"RMS stereo              : {eS:.3f} px",
        f"Baseline                : {np.linalg.norm(T):.1f} mm",
        f"Focal length (rectified): {P1[0, 0]:.1f} px",
        f"Selisih baris SEBELUM   : rata-rata {dy_raw.mean():.2f} px, maks {dy_raw.max():.2f} px",
        f"Selisih baris SESUDAH   : rata-rata {dy_rect.mean():.2f} px, maks {dy_rect.max():.2f} px",
    ]
    print("\n".join(summary))
    if T[0, 0] > 0:
        print("[!] Kamera kiri & kanan TERTUKAR. Tukar CAM_ID_L dan CAM_ID_R, lalu ambil ulang foto kalibrasi.")

    os.makedirs(os.path.dirname(C.CALIB_FILE), exist_ok=True)
    os.makedirs(C.RESULTS_DIR, exist_ok=True)
    np.savez(C.CALIB_FILE, K1=K1, D1=D1, K2=K2, D2=D2, R=R, T=T,
             R1=R1, R2=R2, P1=P1, P2=P2, Q=Q, size=size)
    with open(f"{C.RESULTS_DIR}/calibration.txt", "w") as f:
        f.write("\n".join(summary) + f"\n\nK1=\n{K1}\nD1={D1.ravel()}\nK2=\n{K2}\nD2={D2.ravel()}"
                f"\nR=\n{R}\nT={T.ravel()}\n")

    # bukti visual: gambar sebelum & sesudah rektifikasi dengan garis horizontal
    rawL, rawR = cv2.imread(valid[0][0]), cv2.imread(valid[0][1])
    m1 = cv2.initUndistortRectifyMap(K1, D1, R1, P1, size, cv2.CV_16SC2)
    m2 = cv2.initUndistortRectifyMap(K2, D2, R2, P2, size, cv2.CV_16SC2)
    before = draw_lines(cv2.hconcat([rawL, rawR]))
    after = draw_lines(cv2.hconcat([cv2.remap(rawL, *m1, cv2.INTER_LINEAR),
                                    cv2.remap(rawR, *m2, cv2.INTER_LINEAR)]))
    cv2.imwrite(f"{C.RESULTS_DIR}/rectification_before.png", before)
    cv2.imwrite(f"{C.RESULTS_DIR}/rectification_after.png", after)
    print(f"Tersimpan: {C.CALIB_FILE}, {C.RESULTS_DIR}/calibration.txt, rectification_*.png")
    cv2.imshow("Sesudah rektifikasi (titik sama harus segaris)", after)
    cv2.waitKey(0)


if __name__ == "__main__":
    main()