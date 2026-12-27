# RoadScope — Pastel Scrapbook Edition

Aplikasi UAP Pembelajaran Mesin — Asa Saila Rahma (202310370311201).
Versi Streamlit standalone (tanpa Flask). Menggunakan bobot CNN/MobileNetV2, validator, contoh data dan grafik dari RoadScope asli. Tidak ada training ulang atau perubahan metrik.

## Mulai di Windows (Python 3.12)
Ekstrak ZIP ke D: atau drive yang cukup luas. Buka folder RoadScope_Streamlit di VS Code. Pada terminal PowerShell baru, jika lingkungan Python proyek lain sudah aktif, jalankan `deactivate` terlebih dahulu.

```powershell
python -m pdm --version
python -m pdm use 3.12
python -m pdm install
python -m pdm run verify
python -m pdm run web
```

Buka http://localhost:8501 jika browser tidak otomatis muncul.
PDM sudah terpasang pada laptop Asa. Bila belum, jalankan `python -m pip install pdm` di Python global.
Alternatif tanpa PDM: buat virtual environment Python 3.12, install `requirements.txt`, kemudian jalankan `python -m streamlit run streamlit_app.py`.
Jika instalasi penuh memerlukan ruang, gunakan drive D: untuk project dan cache PDM serta TEMP (bukan menghapus data).

## Penggunaan
- Ringkasan: statistik dan shortcut tiga kelas.
- Analisis foto: unggah JPG, PNG, WEBP (12 MB), atau klik contoh; analisis dua model; reset; unduh hasil JSON.
- Evaluasi model: accuracy, Macro-F1, loss, grafik asli notebook, confusion matrix dan classification report.
- Dataset: galeri, pembagian, audit hash, tautan sumber.
- Metodologi: arsitektur, konfigurasi, preprocessing, validator.
- Sidebar: tiga palet, sakelar animasi. Transisi kertas sobek muncul ketika berpindah halaman; efek CSS juga menghormati reduced-motion pada perangkat. Confetti hanya pada model sepakat, bukan indikasi kebenaran. Tidak ada musik.

## Data dan evaluasi
Sumber: [Road Surface Image Dataset with Detailed Annotations — Mendeley Data v3](https://data.mendeley.com/datasets/w86hvkrzc5/3), CC BY 4.0.
Subset awal 9.000, satu duplikat identik (salju baru) dihapus. 8.999 citra valid, 6.299 latih, 1.349 validasi, 1.351 uji.

| Model | Test accuracy | Macro-F1 | Test loss |
|---|---:|---:|---:|
| CNN | 78,46% | 78,09% | 0,4797 |
| MobileNetV2 | 80,90% | 80,94% | 0,4300 |

Metrik dihitung pada test set notebook, bukan pada foto tunggal atau hanya foto yang diterima validator. Model menerima RGB 160×160 dalam rentang 0–255 dengan normalisasi internal. Urutan kelas: dry, fresh_snow, wet. CNN dilatih dari awal; MobileNetV2 memakai backbone ImageNet yang dibekukan. Validator bersifat heuristik, tidak selalu dapat membedakan semua foto non-jalan. Bukan alat penentu keselamatan berkendara.

## Deployment (target Streamlit Community Cloud)
Setelah pengujian lokal lolos, buat repo/cabang terpisah untuk versi ini. Jangan timpa repo Flask sebelum yakin.
Dorong seluruh file project (termasuk models, static, notebook, requirements.txt, .streamlit) tanpa .venv atau dataset ZIP. Dari Streamlit Community Cloud, pilih repository, branch, dan main file `streamlit_app.py` pada root project; gunakan Python 3.12 bila tersedia. Linux menggunakan tensorflow-cpu dari requirements.txt.
Setelah build selesai, uji foto pada link publik, bukan hanya halaman awal. Tambahkan URL live demo sebenarnya ke README dan spreadsheet. Kapasitas RAM, waktu startup dan paket yang tersedia di layanan menentukan keberhasilan deploy; belum dikonfirmasi.

## Struktur
- streamlit_app.py: halaman dan state Streamlit.
- inference.py: decode, resize, cache dua model, inferensi.
- road_guard.py: validator asli.
- models/: bobot dan referensi validator asli.
- static/: CSS, font berlisensi OFL, kursor, gambar contoh dan enam grafik.
- notebooks/: notebook Colab hasil pelatihan.
- verify_streamlit.py: pemeriksaan validator dan smoke test bobot asli.

## Status pengujian
Kode telah lolos kompilasi Python dan validator telah diuji pada tiga contoh dataset, file tak valid, dan gambar seragam. Lingkungan pembuat tidak menyediakan Streamlit/TensorFlow dan instalasi paket gagal, sehingga render Streamlit dan inferensi penuh belum diverifikasi di sana. Jalankan langkah verify dan web di laptop sebelum upload.
