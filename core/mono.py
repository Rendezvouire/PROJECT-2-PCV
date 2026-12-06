import config as C
from core.detector import trim_box

class MonoMeasurer:
    """
    ground     : Z = f * tinggi_kamera / (y_kaki - cy)  -> kamera harus sejajar lantai
    ref_height : Z = f * tinggi_referensi / h_px         -> tinggi (T) = asumsi, tidak terukur
    """
    def __init__(self, f, cy, method=C.MONO_METHOD):
        self.f, self.cy, self.method = f, cy, method

    def measure(self, box):
        x, y, w, h = trim_box(box)
        if h < 10: return None
        if self.method == "ground":
            dy = (y + h) - self.cy
            if dy <= 1: return None          # kaki di atas garis horizon -> tidak valid
            Z = self.f * C.CAM_HEIGHT_MM / dy
        else:
            Z = self.f * C.REF_HEIGHT_MM / h
        return {"Z": Z, "T": h * Z / self.f, "L": w * Z / self.f, "box": (x, y, w, h)}