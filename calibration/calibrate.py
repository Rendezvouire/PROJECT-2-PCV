import cv2, glob, numpy as np
import config as C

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
            obj.append(objp); valid.append((fL, fR))
            ptsL.append(cv2.cornerSubPix(gL, cL, (11, 11), (-1, -1), crit))
            ptsR.append(cv2.cornerSubPix(gR, cR, (11, 11), (-1, -1), crit))
    if len(obj) < 10:
        raise SystemExit(f"Pasangan valid cuma {len(obj)}, ambil minimal 15.")
    size = gL.shape[::-1]

    eL, K1, D1, _, _ = cv2.calibrateCamera(obj, ptsL, size, None, None)
    eR, K2, D2, _, _ = cv2.calibrateCamera(obj, ptsR, size, None, None)
    eS, K1, D1, K2, D2, R, T, E, F = cv2.stereoCalibrate(
        obj, ptsL, ptsR, K1, D1, K2, D2, size, criteria=crit, flags=cv2.CALIB_FIX_INTRINSIC)
    R1, R2, P1, P2, Q, _, _ = cv2.stereoRectify(K1, D1, K2, D2, size, R, T, alpha=0)

    print(f"Pasangan valid : {len(obj)}")
    print(f"RMS kiri/kanan : {eL:.3f} / {eR:.3f} px")
    print(f"RMS stereo     : {eS:.3f} px   (bagus < 0.5)")
    print(f"Baseline       : {np.linalg.norm(T):.1f} mm")
    np.savez(C.CALIB_FILE, K1=K1, D1=D1, K2=K2, D2=D2, R=R, T=T,
             R1=R1, R2=R2, P1=P1, P2=P2, Q=Q, size=size)
    print(f"Tersimpan di {C.CALIB_FILE}")

    # cek visual rektifikasi
    m1 = cv2.initUndistortRectifyMap(K1, D1, R1, P1, size, cv2.CV_16SC2)
    m2 = cv2.initUndistortRectifyMap(K2, D2, R2, P2, size, cv2.CV_16SC2)
    iL = cv2.remap(cv2.imread(valid[0][0]), *m1, cv2.INTER_LINEAR)
    iR = cv2.remap(cv2.imread(valid[0][1]), *m2, cv2.INTER_LINEAR)
    vis = cv2.hconcat([iL, iR])
    for y in range(0, vis.shape[0], 40):
        cv2.line(vis, (0, y), (vis.shape[1], y), (0, 255, 0), 1)
    cv2.imshow("Rectified (titik sama harus segaris)", vis); cv2.waitKey(0)

if __name__ == "__main__":
    main()