import csv, glob, json, os
import numpy as np
import config as C

HDR = ["Besaran", "Program (cm)", "Asli (cm)", "Error (cm)", "Error (%)"]
SUM_HDR = ["Besaran", "Rata-rata error", "Jumlah video"]
ORDER = [("stereo", "subject"), ("mono", "subject"), ("stereo", "object")]


def summarize(path):
    """Median per (mode, target) seluruh frame -> cm."""
    groups = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            groups.setdefault((r["mode"], r["target"]), []).append(
                [float(r["Z_mm"]), float(r["A_mm"]), float(r["B_mm"])])
    return {k: np.median(np.array(v), axis=0) / 10 for k, v in groups.items()}


def collect():
    with open(C.GT_FILE, encoding="utf-8") as f:
        gt = json.load(f)
    results, errs = [], {}
    for path in sorted(glob.glob(f"{C.RESULTS_DIR}/*.csv")):
        base = os.path.basename(path)[:-4]                 # stereo_d450_01_20261207_170056
        tag = base.split("_", 1)[1].rsplit("_", 2)[0]      # d450_01
        obj_gt = dict(gt["object"])
        for key, ov in gt.get("object_override", {}).items():
            if key in tag:
                obj_gt.update(ov)

        s = summarize(path)
        rows = []
        for key in ORDER + [k for k in s if k not in ORDER]:
            if key not in s:
                continue
            mode, target = key
            Z, A, B = s[key]
            if target == "subject":
                rows += [(f"Jarak subjek [{mode}]", Z, None),
                         (f"Tinggi subjek [{mode}]", A, gt["subject_height_cm"])]
            else:
                rows += [(f"Jarak objek [{mode}]", Z, None),
                         (f"Panjang objek [{mode}]", A, obj_gt["panjang_cm"]),
                         (f"Lebar objek [{mode}]", B, obj_gt["lebar_cm"])]

        table = []
        for name, meas, true in rows:
            if true is None:                               # jarak: tanpa nilai asli
                table.append([name, f"{meas:.1f}", "-", "-", "-"])
            else:
                e = meas - true
                p = abs(e) / true * 100
                table.append([name, f"{meas:.1f}", f"{true:.1f}", f"{e:+.1f}", f"{p:.1f}%"])
                errs.setdefault(name, []).append(p)
        results.append((tag, table))

    summary = [[k, f"{np.mean(v):.1f}%", str(len(v))] for k, v in errs.items()]
    return results, summary


def fmt_terminal(header, rows):
    w = [max(len(r[i]) for r in [header] + rows) for i in range(len(header))]
    line = "+" + "+".join("-" * (x + 2) for x in w) + "+"
    out = [line, "| " + " | ".join(h.ljust(w[i]) for i, h in enumerate(header)) + " |", line]
    for r in rows:
        out.append("| " + " | ".join(c.ljust(w[i]) if i == 0 else c.rjust(w[i])
                                     for i, c in enumerate(r)) + " |")
    out.append(line)
    return "\n".join(out)


def fmt_md(header, rows):
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join([":---"] + ["---:"] * (len(header) - 1)) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def main():
    results, summary = collect()
    for tag, table in results:
        print(f"\n[{tag}]")
        print(fmt_terminal(HDR, table))
    print("\n[RINGKASAN]")
    print(fmt_terminal(SUM_HDR, summary))

    md = ["## Evaluasi", ""]
    for tag, table in results:
        md += [f"### {tag}", fmt_md(HDR, table), ""]
    md += ["### Ringkasan", fmt_md(SUM_HDR, summary), ""]
    with open(f"{C.RESULTS_DIR}/evaluasi.md", "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(f"\nTersimpan: {C.RESULTS_DIR}/evaluasi.md (siap ditempel ke README)")


if __name__ == "__main__":
    main()