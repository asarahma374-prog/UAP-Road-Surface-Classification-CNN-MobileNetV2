# RoadScope

**Road Surface Classification — CNN & MobileNetV2**

![Python](https://img.shields.io/badge/Python-3.12-blue)
![TensorFlow](https://img.shields.io/badge/TensorFlow-Deep%20Learning-orange)
![Flask](https://img.shields.io/badge/Flask-Web%20Application-lightgrey)
![PDM](https://img.shields.io/badge/Package%20Manager-PDM-purple)

## Identitas Mahasiswa

| Keterangan | Informasi |
|---|---|
| Nama | Asa Saila Rahma |
| NIM | 202310370311201 |
| Kelas | A |
| Program Studi | Informatika |
| Universitas | Universitas Muhammadiyah Malang |
| Praktikum | Pembelajaran Mesin |
| Penugasan | Ujian Akhir Praktikum |
| Tema | Transportation |

## Judul Project

Sistem Identifikasi Kondisi Permukaan Jalan Berbasis Citra Menggunakan CNN dan MobileNetV2.

## 1. Deskripsi Project

RoadScope merupakan aplikasi berbasis web yang digunakan untuk mengidentifikasi kondisi permukaan jalan melalui citra digital. Sistem ini membandingkan dua model deep learning, yaitu Convolutional Neural Network (CNN) dan MobileNetV2.

Pengguna dapat mengunggah foto permukaan jalan, melihat hasil prediksi kedua model, membandingkan probabilitas setiap kelas, serta mempelajari hasil evaluasi model.

## 2. Tujuan Project

- Mengimplementasikan klasifikasi citra menggunakan CNN dan MobileNetV2.
- Mengidentifikasi tiga kondisi permukaan jalan.
- Membandingkan performa kedua model.
- Mengimplementasikan model deep learning dalam aplikasi berbasis web.
- Menyajikan hasil prediksi dan evaluasi melalui dashboard interaktif.

## 3. Dataset

Dataset yang digunakan adalah Road Surface Condition Dataset yang tersedia secara publik melalui Mendeley Data.

**Sumber dataset:**

https://data.mendeley.com/datasets/w86hvkrzc5/3

### Distribusi Data Awal

| Kelas | Keterangan | Jumlah |
|---|---|---:|
| Dry | Jalan kering | 3.000 |
| Wet | Jalan basah | 3.000 |
| Fresh Snow | Jalan tertutup salju baru | 3.000 |
| **Total** | | **9.000** |

Data diambil menggunakan random sampling dengan seed 42. Setelah pemeriksaan duplikasi, satu citra duplikat dihapus sehingga jumlah data yang digunakan menjadi 8.999 citra.

### Pembagian Dataset

| Subset | Jumlah |
|---|---:|
| Training | 6.299 |
| Validation | 1.349 |
| Testing | 1.351 |
| **Total** | **8.999** |

Pembagian data menggunakan proporsi sekitar 70% training, 15% validation, dan 15% testing dengan pendekatan stratified split.
### Notebook Google Colab

Proses pengolahan dataset, pelatihan CNN dan MobileNetV2, serta evaluasi model tersedia pada notebook berikut:

[📓 Lihat Notebook Training dan Evaluasi](notebooks/UAP_Road_Surface_CNN_MobileNetV2_Colab.ipynb)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/asarahma374-prog/UAP-Road-Surface-Classification-CNN-MobileNetV2/blob/main/notebooks/UAP_Road_Surface_CNN_MobileNetV2_Colab.ipynb)


## 4. Metode

### Convolutional Neural Network (CNN)

CNN digunakan sebagai model pembanding yang dilatih dari awal untuk mempelajari karakteristik visual permukaan jalan, seperti warna, tekstur, dan pola citra.

### MobileNetV2

MobileNetV2 menggunakan pendekatan transfer learning dengan bobot pretrained ImageNet untuk memanfaatkan fitur visual yang telah dipelajari sebelumnya.

Kedua model menerima citra RGB berukuran 160 x 160 piksel. Normalisasi citra telah diintegrasikan ke dalam model.

## 5. Alur Sistem

1. Pengguna mengunggah citra.
2. Sistem melakukan validasi awal citra.
3. Citra yang lolos validasi diproses menjadi input model.
4. CNN dan MobileNetV2 melakukan prediksi.
5. Sistem menampilkan kelas dan probabilitas prediksi.
6. Hasil kedua model dibandingkan melalui dashboard.

## 6. Hasil Evaluasi

| Model | Accuracy | Macro F1-Score | Test Loss |
|---|---:|---:|---:|
| CNN | 78,46% | 78,09% | 0,4797 |
| **MobileNetV2** | **80,90%** | **80,94%** | **0,4300** |

MobileNetV2 memperoleh akurasi lebih tinggi sebesar 2,44 poin persentase dibandingkan CNN pada data pengujian.

### Confusion Matrix CNN

![CNN Confusion Matrix](static/evaluation/cnn_matrix.png)

### Confusion Matrix MobileNetV2

![MobileNetV2 Confusion Matrix](static/evaluation/mobile_matrix.png)

### Grafik Training CNN

![CNN Accuracy](static/evaluation/cnn_accuracy.png)

![CNN Loss](static/evaluation/cnn_loss.png)

### Grafik Training MobileNetV2

![MobileNetV2 Accuracy](static/evaluation/mobile_accuracy.png)

![MobileNetV2 Loss](static/evaluation/mobile_loss.png)

## 7. Fitur Dashboard

| Halaman | Fungsi |
|---|---|
| Ringkasan | Menampilkan informasi umum project dan performa model. |
| Analisis Foto | Mengunggah citra dan membandingkan hasil prediksi kedua model. |
| Evaluasi Model | Menampilkan metrik evaluasi, grafik training, dan confusion matrix. |
| Dataset & Audit | Menampilkan sumber, distribusi, pembagian, dan audit dataset. |
| Metodologi | Menjelaskan pendekatan dan alur kerja sistem. |

Fitur tambahan:

- Validasi awal citra menggunakan referensi karakteristik permukaan jalan.
- Perbandingan prediksi CNN dan MobileNetV2.
- Visualisasi probabilitas setiap kelas.
- Indikator kesepakatan kedua model.
- Contoh citra untuk pengujian.
- Dashboard multipage dengan tema pastel.
- Animasi dan navigasi interaktif.
### Dokumentasi Tampilan Dashboard

#### Halaman Ringkasan

![Ringkasan RoadScope](docs/screenshots/ringkasan.png)

#### Analisis Jalan Kering

![Analisis Kering](docs/screenshots/analisis_kering.png)

#### Analisis Jalan Basah

![Analisis Basah](docs/screenshots/analisis_basah.png)

#### Analisis Salju Baru

![Analisis Salju](docs/screenshots/analisis_salju.png)

#### Halaman Evaluasi Model

![Evaluasi Model](docs/screenshots/evaluasi.png)

#### Halaman Dataset dan Audit

![Dataset dan Audit](docs/screenshots/dataset.png)

#### Halaman Metodologi

![Metodologi](docs/screenshots/metodologi.png)


## 8. Teknologi

- Python 3.12
- TensorFlow dan Keras
- Flask
- NumPy
- Pillow
- HTML
- CSS
- JavaScript
- PDM
- Google Colab

## 9. Struktur Project

```text
RoadScope/
├── models/
│   ├── final_cnn.keras
│   ├── final_mobilenetv2.keras
│   ├── guard_metadata.json
│   └── road_reference.npz
├── static/
│   ├── cursors/
│   ├── evaluation/
│   ├── examples/
│   ├── fonts/
│   ├── app.js
│   ├── pages.js
│   ├── pages.css
│   └── style.css
├── templates/
│   ├── analysis.html
│   ├── base.html
│   ├── dataset.html
│   ├── evaluation.html
│   ├── index.html
│   └── methodology.html
├── tools/
│   └── build_reference.py
├── app.py
├── road_guard.py
├── verify_roadscope.py
├── pyproject.toml
├── pdm.lock
├── .gitignore
└── README.md
```

## 10. Instalasi dan Penggunaan

Pastikan Python 3.12 dan Git telah terinstal.

### Clone Repository

```bash
git clone https://github.com/asarahma374-prog/UAP-Road-Surface-Classification-CNN-MobileNetV2.git
cd UAP-Road-Surface-Classification-CNN-MobileNetV2
```

### Instalasi PDM

```bash
python -m pip install pdm
```

### Konfigurasi Environment

```bash
python -m pdm use 3.12
python -m pdm install
```

### Menjalankan Aplikasi

```bash
python -m pdm run web
```

Buka alamat berikut melalui browser:

http://127.0.0.1:5000

Model yang telah dilatih tersedia di folder `models`, sehingga pengguna tidak perlu melakukan training ulang untuk menjalankan aplikasi.

### Pengujian Model

```bash
python -m pdm run python verify_roadscope.py
```

## 11. Keterbatasan Sistem

- Model hanya dilatih untuk mengenali tiga kondisi permukaan jalan.
- Kondisi pencahayaan, sudut pengambilan gambar, dan kualitas citra dapat memengaruhi hasil prediksi.
- CNN dan MobileNetV2 dapat menghasilkan prediksi yang berbeda.
- Validasi awal citra tidak menjamin seluruh gambar di luar kategori jalan dapat ditolak.
- Aplikasi merupakan prototype akademik dan bukan alat penentu keselamatan berkendara.

## 12. Kesimpulan

Berdasarkan hasil pengujian, MobileNetV2 memperoleh performa lebih baik dibandingkan CNN dengan accuracy sebesar 80,90% dan macro F1-score sebesar 80,94%.

Kedua model berhasil diintegrasikan ke dalam aplikasi RoadScope untuk melakukan klasifikasi kondisi permukaan jalan dan menyajikan hasil perbandingan secara interaktif.

---

**RoadScope — Ujian Akhir Praktikum Pembelajaran Mesin 2026**

Dikembangkan oleh Asa Saila Rahma | Informatika | Universitas Muhammadiyah Malang.