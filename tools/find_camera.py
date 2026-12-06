import cv2
import config as C

for i in range(5):
    cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
    if not cap.isOpened():
        continue
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, C.FRAME_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, C.FRAME_H)
    ok, f = cap.read()
    if ok:
        print(f"index {i}: {f.shape[1]}x{f.shape[0]}")
        cv2.imshow(f"index {i} - tekan tombol apa saja", cv2.resize(f, None, fx=0.5, fy=0.5))
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    else:
        print(f"index {i}: terbuka tapi gagal baca frame")
    cap.release()
print("Selesai. Pilih index yang menampilkan 2 gambar berdampingan -> isi CAM_ID di config.py")