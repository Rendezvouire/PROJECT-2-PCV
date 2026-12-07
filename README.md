# *Stereo Vision Measurement*

> Pengukuran Subjek dan Objek dengan Stereo Camera: Pengolahan Citra dan Video oleh
Catherine Patricia Sindunata (5024241040)

## Tentang Proyek

*Stereo Vision Measurement* adalah program yang mengukur **ukuran sebenarnya** dari orang di dalam video beserta **objek yang dipegangnya**, menggunakan dua kamera yang bekerja seperti <u>sepasang mata manusia</u>.

Prinsipnya sederhana: benda yang **dekat** akan tampak bergeser jauh antara gambar kamera kiri dan kanan, sedangkan benda yang **jauh** hampir tidak bergeser. Pergeseran ini disebut **disparity**. Dari disparity, program bisa menghitung <u>jarak</u> sebuah benda ke kamera, dan dari jarak itu ukuran dalam piksel bisa diubah menjadi **sentimeter**.

Program ini hanya memakai **OpenCV dan NumPy**.

| Yang diukur | Hasil |
|---|---|
| Subjek (orang) | Jarak ke kamera dan **tinggi badan** |
| Objek yang dipegang | Jarak ke kamera, **panjang**, dan **lebar** |

## Demo

https://github.com/user-attachments/assets/cfaca79b-3c24-4284-8624-cbd2565b5b5c

https://github.com/user-attachments/assets/2d29d50a-5ee1-46f7-a2b6-29397a793227

https://github.com/user-attachments/assets/9ec88fcc-c936-4b82-9c9f-dba9b635b4bc

Kotak **hijau** menandai subjek, sedangkan kotak **ungu** menandai objek. Angka `Z` adalah jarak ke kamera, `T` tinggi, `P` panjang, dan `L` lebar.

Video rekaman mentah (gambar kiri | kanan berdampingan) tersimpan di folder [`data/recordings/`](data/recordings/).

## Perangkat yang Digunakan

| Item | Keterangan |
|---|---|
| Kamera | **2 kamera mono** yang dipasang berdampingan pada satu *rig*, berfungsi sebagai stereo camera |
| Resolusi | 1280 × 720 per kamera, diproses pada lebar 960 px |
| Papan catur | 9 × 6 *inner corner*, sisi kotak **2.5 cm** |
| Subjek | Tinggi badan **170 cm** |
| Objek | Kaleng **Khong Guan** merah, sisi depan **22.5 × 16.5 cm** |

## Cara Kerja

Program bekerja dalam **lima tahap** yang berurutan:

```
Kalibrasi → Rektifikasi → Disparity → Deteksi → Pengukuran
```

### 1. Kalibrasi

Sebelum bisa mengukur apa pun, program harus tahu **karakteristik kedua kamera**: seberapa besar lensanya memperbesar gambar, seberapa melengkung distorsinya, dan bagaimana posisi kamera kanan terhadap kamera kiri.

Caranya adalah dengan memotret **papan catur** dari berbagai posisi, jarak, dan sudut. Karena ukuran kotaknya diketahui (2.5 cm), program bisa mencocokkan titik-titik sudut kotak di gambar dengan ukuran aslinya.

| Langkah | Fungsi OpenCV | Hasil |
|---|---|---|
| Deteksi sudut kotak | `findChessboardCorners` + `cornerSubPix` | Koordinat sudut presisi sub-piksel |
| Kalibrasi tiap kamera | `calibrateCamera` | Matriks kamera (K) & distorsi (D) |
| Kalibrasi stereo | `stereoCalibrate` | Rotasi (R) & translasi (T) antar kamera |

**Hasil kalibrasi:**

| Parameter | Nilai | Keterangan |
|---|---|---|
| Jumlah pasangan gambar | 25 | Semuanya valid |
| RMS kamera kiri / kanan | 0.269 / 0.269 px | Sangat baik (< 0.5 px) |
| RMS stereo | 0.850 px | Dapat diterima (< 1 px) |
| Baseline | **109.8 mm** | Jarak antar kedua lensa |
| Focal length | 1226.6 px | Setelah rektifikasi |

Detail matriksnya tersimpan di [`results/calibration.txt`](results/calibration.txt).

### 2. Rektifikasi

Dua kamera yang dipasang manual hampir tidak mungkin sejajar sempurna. Akibatnya, titik yang sama bisa berada di **baris yang berbeda** pada gambar kiri dan kanan.

Rektifikasi "meluruskan" kedua gambar (`stereoRectify` + `remap`) sehingga titik yang sama selalu berada pada <u>baris yang sama</u>. Dengan begitu, pencarian pasangan titik cukup dilakukan secara **horizontal**.

| | Selisih baris rata-rata | Selisih baris maksimum |
|---|---|---|
| Sebelum rektifikasi | 50.78 px | 61.50 px |
| **Sesudah rektifikasi** | **0.83 px** | 5.56 px |

**Sebelum** (titik yang sama berada di garis berbeda):
![Sebelum rektifikasi](results/rectification_before.png)

**Sesudah** (titik yang sama berada di garis hijau yang sama):
![Sesudah rektifikasi](results/rectification_after.png)

### 3. *Disparity* dan Jarak

Setelah gambar lurus, program mencari seberapa jauh setiap piksel bergeser dari gambar kiri ke gambar kanan menggunakan **StereoSGBM** (*Semi-Global Block Matching*). Hasilnya berupa **disparity map**, yaitu gambar yang setiap pikselnya berisi besar pergeseran tersebut.

*Disparity* kemudian diubah menjadi jarak dengan rumus triangulasi:

$$Z = \frac{f \cdot B}{d}$$

| Simbol | Arti |
|---|---|
| Z | Jarak ke kamera (mm) |
| f | *Focal length* (px) |
| B | *Baseline* (mm) |
| d | *Disparity* (px) |

Supaya tahan terhadap *noise*, nilai d yang dipakai adalah **median** disparity di area subjek atau objek, bukan nilai satu piksel saja.

### 4. Deteksi Subjek dan Objek

**Subjek** dideteksi dengan **HOG + SVM**, detektor orang bawaan OpenCV yang mengenali pola bentuk tubuh dari arah gradien. Karena HOG sering menghasilkan beberapa kotak untuk satu orang, kotak yang tumpang tindih digabung menjadi satu. Kalau ada beberapa orang di *frame*, yang diukur hanya **subjek utama** (kotak tertinggi).

Kotak HOG selalu sedikit lebih besar dari badan, jadi program merapikannya dengan **segmentasi berbasis *disparity***: piksel yang jaraknya mirip dengan badan subjek dikumpulkan, dibersihkan dengan operasi morfologi, lalu diambil kontur terbesarnya.

**Objek** dideteksi dengan **segmentasi warna HSV**. Rentang warna merah kaleng ditentukan langsung dari video menggunakan `tools/hsv_picker.py`: cukup kotakkan area objek, dan rentang HSV dihitung otomatis.

Supaya benda merah lain di ruangan tidak ikut terdeteksi, pencarian objek dibatasi dengan dua syarat:

| Syarat | Alasan |
|---|---|
| Objek harus berada di **area badan subjek** (tanpa bagian lantai) | Objek dipegang, jadi pasti berada di dekat badan |
| Jarak objek maksimal **80 cm** dari jarak subjek | Benda di latar belakang punya jarak yang jauh berbeda |

### 5. Pengukuran

Ukuran dalam piksel diubah menjadi ukuran nyata dengan model kamera *pinhole*:

$$\text{Ukuran asli} = \frac{\text{ukuran piksel} \times Z}{f}$$

| Target | Ukuran piksel diambil dari |
|---|---|
| Tinggi subjek | Tinggi kotak hasil segmentasi badan |
| Panjang & lebar objek | Sisi terpanjang & terpendek `minAreaRect` dari kontur objek |

## Evaluasi

Hasil program (median seluruh *frame* per video) dibandingkan dengan **ukuran asli** yang diukur manual menggunakan meteran. Jarak hanya ditampilkan sebagai hasil program.

### Percobaan 1 — Subjek berdiri diam
| Besaran | Program (cm) | Asli (cm) | Error (cm) | Error (%) |
|:---|---:|---:|---:|---:|
| Jarak subjek | 378.6 | - | - | - |
| Tinggi subjek | 154.5 | 170.0 | -15.5 | 9.1% |
| Jarak objek | 386.7 | - | - | - |
| Panjang objek | 21.9 | 22.5 | -0.6 | 2.7% |
| Lebar objek | 16.2 | 16.5 | -0.3 | 1.7% |

### Percobaan 2 — Subjek berdiri diam, posisi lebih jauh
| Besaran | Program (cm) | Asli (cm) | Error (cm) | Error (%) |
|:---|---:|---:|---:|---:|
| Jarak subjek | 455.4 | - | - | - |
| Tinggi subjek | 170.8 | 170.0 | +0.8 | 0.5% |
| Jarak objek | 438.1 | - | - | - |
| Panjang objek | 21.3 | 22.5 | -1.2 | 5.4% |
| Lebar objek | 15.6 | 16.5 | -0.9 | 5.8% |

### Percobaan 3 — Subjek berjalan mendekati kamera
| Besaran | Program (cm) | Asli (cm) | Error (cm) | Error (%) |
|:---|---:|---:|---:|---:|
| Jarak subjek | 542.5 | - | - | - |
| Tinggi subjek | 164.5 | 170.0 | -5.5 | 3.2% |
| Jarak objek | 513.2 | - | - | - |
| Panjang objek | 21.5 | 22.5 | -1.0 | 4.6% |
| Lebar objek | 14.5 | 16.5 | -2.0 | 12.0% |

### Ringkasan
| Besaran | Rata-rata error | Jumlah percobaan |
|:---|---:|---:|
| Tinggi subjek | **4.3%** | 3 |
| Panjang objek | **4.2%** | 3 |
| Lebar objek | **6.5%** | 3 |

File hasil evaluasi asli: [`results/evaluasi.md`](results/evaluasi.md)

### Ringkasan

| Besaran | Rata-rata error |
|---|---:|
| Tinggi subjek | **4.3%** |
| Panjang objek | **4.2%** |
| Lebar objek | **6.5%** |

## Analisis

### Perbaikan dari Versi Pertama

Pada percobaan pertama, error pengukuran objek mencapai **77%**. Setelah diperiksa melalui video hasil, ternyata program mendeteksi **keset merah di lantai** sebagai objek, dan HOG juga ikut mengukur **orang lain** yang duduk di ruangan.

| Versi | Perubahan | Error panjang / lebar objek |
|---|---|---:|
| v1 | Semua orang dan semua area merah di *frame* diukur | 77.4% / 57.6% |
| v2 | Hanya subjek utama; objek dibatasi di area badan dan jarak ±80 cm | **4.2% / 6.5%** |

### Keterbatasan

| Keterbatasan | Penjelasan |
|---|---|
| **Sudut pandang kamera sempit** | Sudut pandang vertikal kamera hanya ±33°. Pada jarak ±4 m, kaki subjek keluar dari *frame*, sehingga rekaman tersebut <u>tidak digunakan</u> dalam evaluasi |
| **Jarak tidak dievaluasi** | Saat pengambilan data tidak tersedia meteran, sehingga posisi berdiri (±4.5 m dan ±5 m) hanya perkiraan. Jarak ditampilkan sebagai hasil program saja |
| **Ketelitian berkurang di jarak jauh** | Error jarak tumbuh kuadratik: ΔZ ≈ Z² / (f·B) × Δd. Selisih 1 px *disparity* setara **±20 cm** pada jarak 4.5 m |
| **Permukaan polos** | SGBM kesulitan mencocokkan area tanpa tekstur, misalnya baju terang di depan dinding putih, sehingga *disparity* di area itu bolong |
| **Dua kamera tidak 100% sinkron** | Kedua kamera adalah perangkat terpisah, jadi gerakan cepat membuat pasangan gambar sedikit tidak cocok. Ini juga menjelaskan RMS stereo yang lebih tinggi dari RMS per kamera |
| **Tebal objek tidak terukur** | Pada rekaman objek diputar, sisi objek tidak menghadap lurus ke kamera, sehingga hasilnya tidak valid |
| **FPS ±3.5** | HOG dan SGBM cukup berat untuk CPU. Karena input berupa video rekaman, FPS rendah tidak memengaruhi hasil pengukuran |

## Kontrol

| Input | Fungsi |
|---|---|
| `P` | Pause / lanjutkan video |
| `S` | Simpan *screenshot* ke folder `results/` |
| `Q` | Keluar dari program |

**Kontrol pada tools pendukung:**

| Tool | Input | Fungsi |
|---|---|---|
| `capture_pairs` | `S` / `Q` | Simpan pasangan gambar papan catur / keluar |
| `record` | `R` / `Q` | Mulai-berhenti merekam / keluar |
| `hsv_picker` | `Spasi` / `R` / `S` / `Q` | Pause / pilih area objek / simpan rentang HSV / keluar |

## Struktur Proyek

```
PROJECT-2-PCV/
├── main.py                 # program utama
├── config.py               # semua parameter
├── calibration/
│   ├── capture_pairs.py    # ambil gambar papan catur
│   └── calibrate.py        # kalibrasi & rektifikasi
├── core/
│   ├── camera.py           # baca 2 kamera / video
│   ├── rectify.py          # rektifikasi gambar
│   ├── disparity.py        # StereoSGBM
│   ├── detector.py         # HOG people detector
│   ├── object_detector.py  # segmentasi warna HSV
│   ├── measure.py          # hitung jarak & ukuran
│   └── fps.py              # penghitung FPS
├── tools/
│   ├── find_camera.py      # cari index kamera
│   ├── record.py           # rekam video stereo
│   ├── hsv_picker.py       # tentukan warna objek
│   └── evaluate.py         # bandingkan dengan ukuran asli
├── utils/
│   ├── draw.py             # gambar kotak & teks
│   └── logger.py           # simpan hasil ke CSV
├── data/                   # gambar kalibrasi, rekaman, ground truth
├── results/                # bukti kalibrasi & hasil evaluasi
└── README.md
```

## Instalasi

**Kebutuhan:** Python 3.10+, stereo camera (atau 2 kamera mono yang dipasang berdampingan), dan papan catur untuk kalibrasi.

```bash
# 1. Clone repository
git clone https://github.com/Rendezvouire/PROJECT-2-PCV.git
cd PROJECT-2-PCV

# 2. Install library
pip install "opencv-python<5" numpy
```

Catatan: Gunakan **OpenCV 4.x**. Mulai OpenCV 5, `HOGDescriptor` dipindahkan ke modul *contrib* sehingga tidak tersedia di paket `opencv-python` biasa.

## Cara Menjalankan

**Mengukur dari video rekaman** (cukup langkah ini kalau data kalibrasi sudah ada):

```bash
python main.py --source data/recordings/Percobaan_1.avi --log --save
python -m tools.evaluate
```

**Dari awal dengan kamera sendiri:**

```bash
# 1. Cari index kamera, lalu isi CAM_ID_L & CAM_ID_R di config.py
python -m tools.find_camera

# 2. Kalibrasi
python -m calibration.capture_pairs
python -m calibration.calibrate

# 3. Rekam video
python -m tools.record Percobaan_1.avi

# 4. Tentukan warna objek
python -m tools.hsv_picker --source data/recordings/Percobaan_1.avi

# 5. Ukur dan evaluasi
python main.py --source data/recordings/Percobaan_1.avi --log --save
python -m tools.evaluate
```

Catatan: Jalankan semua perintah dari **dalam folder proyek**, dan gunakan `python -m` untuk file di dalam subfolder supaya `config.py` bisa terbaca.

## Teknologi

- **Python** — bahasa pemrograman
- **OpenCV** — kalibrasi & rektifikasi kamera, StereoSGBM, HOG *people detector*, segmentasi warna, morfologi, kontur, dan tampilan
- **NumPy** — operasi *array*, *mask*, dan perhitungan statistik
