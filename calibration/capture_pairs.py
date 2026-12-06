import cv2, os
import config as C
from core.camera import StereoCamera

def main():
    for side in ("left", "right"):
        os.makedirs(f"{C.CALIB_DIR}/{side}", exist_ok=True)
    cam, n = StereoCamera(), 0
    while True:
        fL, fR = cam.read()
        if fL is None: break
        gL, gR = cv2.cvtColor(fL, cv2.COLOR_BGR2GRAY), cv2.cvtColor(fR, cv2.COLOR_BGR2GRAY)
        okL, cL = cv2.findChessboardCorners(gL, C.CHESSBOARD, flags=cv2.CALIB_CB_FAST_CHECK)
        okR, cR = cv2.findChessboardCorners(gR, C.CHESSBOARD, flags=cv2.CALIB_CB_FAST_CHECK)
        vL, vR = fL.copy(), fR.copy()
        cv2.drawChessboardCorners(vL, C.CHESSBOARD, cL, okL)
        cv2.drawChessboardCorners(vR, C.CHESSBOARD, cR, okR)
        cv2.putText(vL, f"saved: {n}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        preview = cv2.resize(cv2.hconcat([vL, vR]), None, fx=0.5, fy=0.5)
        cv2.imshow("L | R  (s=save, q=quit)", preview)
        k = cv2.waitKey(1) & 0xFF
        if k == ord('s') and okL and okR:
            cv2.imwrite(f"{C.CALIB_DIR}/left/{n:02d}.png", fL)
            cv2.imwrite(f"{C.CALIB_DIR}/right/{n:02d}.png", fR)
            n += 1
        elif k == ord('q'): break
    cam.release(); cv2.destroyAllWindows()

if __name__ == "__main__":
    main()