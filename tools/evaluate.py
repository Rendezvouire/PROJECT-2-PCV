import csv, glob, json, os, re
import numpy as np
import config as C


def summarize(path):
    """Median per (mode, target) seluruh frame -> cm."""
    groups = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            groups.setdefault((r["mode"], r["target"]), []).append(
                [float(r["Z_mm"]), float(r["A_mm"]), float(r["B_mm"])])
    return {k: (np.median(np.array(v), axis=0) / 10, len(v)) for k, v in groups.items()}


def row(name, meas, true):
    e = meas - true
    return f"| {name} | {meas:.1f} | {true:.1f} | {e:+.1f} | {abs(e) / true * 100:.1f}% |"


def main():
    with open(C.GT_FILE, encoding="utf-8") as f:
        gt = json.load(f)
    lines, errs = [], {}
    for path in sorted(glob.glob(f"{C.RESULTS_DIR}/*.csv")):
        base = os.path.basename(path)[:-4]                 # stereo_d300_01_20261206_203000
        tag = base.split("_", 1)[1].rsplit("_", 2)[0]      # d300_01
        dist = re.match(r"d(\d+)", tag)                    # jarak tanda lantai (cm)
        obj_gt = dict(gt["object"])
        for key, ov in gt.get("object_override", {}).items():
            if key in tag:
                obj_gt.update(ov)

        lines += [f"\n### {tag} ({base})",
                  "| Besaran | Program (cm) | Asli (cm) | Error (cm) | Error (%) |",
                  "|---|---|---|---|---|"]
        for (mode, target), ((Z, A, B), n) in summarize(path).items():
            items = []
            if target == "subject":
                if dist:
                    items.append((f"Jarak subjek [{mode}]", Z, float(dist.group(1))))
                items.append((f"Tinggi subjek [{mode}]", A, gt["subject_height_cm"]))
            else:
                lines.append(f"| Jarak objek [{mode}] | {Z:.1f} | - | - | - |")
                items += [(f"Panjang objek [{mode}]", A, obj_gt["panjang_cm"]),
                          (f"Lebar objek [{mode}]", B, obj_gt["lebar_cm"])]
            for name, meas, true in items:
                lines.append(row(name, meas, true))
                errs.setdefault(name, []).append(abs(meas - true) / true * 100)

    lines += ["\n### Ringkasan", "| Besaran | Rata-rata error (%) | Jumlah video |", "|---|---|---|"]
    lines += [f"| {k} | {np.mean(v):.1f}% | {len(v)} |" for k, v in errs.items()]
    text = "## Evaluasi\n" + "\n".join(lines) + "\n"
    print(text)
    with open(f"{C.RESULTS_DIR}/evaluasi.md", "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Tersimpan: {C.RESULTS_DIR}/evaluasi.md (tinggal copy ke README)")


if __name__ == "__main__":
    main()