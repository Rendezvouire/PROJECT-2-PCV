import csv, os, time
import config as C


class CSVLogger:
    # A = tinggi (subjek) / panjang (objek), B = lebar
    FIELDS = ["time", "mode", "target", "Z_mm", "A_mm", "B_mm", "fps"]

    def __init__(self, name):
        os.makedirs(C.RESULTS_DIR, exist_ok=True)
        self.path = f"{C.RESULTS_DIR}/{name}_{time.strftime('%Y%m%d_%H%M%S')}.csv"
        self.f = open(self.path, "w", newline="")
        self.w = csv.writer(self.f)
        self.w.writerow(self.FIELDS)

    def log(self, mode, target, r, fps):
        a = r["T"] if "T" in r else r["P"]
        self.w.writerow([f"{time.time():.3f}", mode, target,
                         f"{r['Z']:.1f}", f"{a:.1f}", f"{r['L']:.1f}", f"{fps:.1f}"])

    def close(self):
        self.f.close()
        print(f"Log tersimpan: {self.path}")