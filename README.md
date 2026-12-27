
# RoadScope

## Sistem Identifikasi Kondisi Permukaan Jalan Berbasis Citra Menggunakan CNN dan MobileNetV2

Proyek Ujian Akhir Praktikum Pembelajaran Mesin 2026.

| Identitas | Keterangan |
|---|---|
| Nama | Asa Saila Rahma |
| NIM | 202310370311201 |
| Program Studi | Informatika |
| Universitas | Universitas Muhammadiyah Malang |
| Kelas | A |
| Tema | Transportation |

## Live Demo

Aplikasi dapat diakses secara online melalui:

[**Buka Aplikasi RoadScope**](https://roadscope-uap.streamlit.app)

## 1. Deskripsi Proyek

RoadScope merupakan aplikasi berbasis web yang digunakan untuk mengidentifikasi kondisi permukaan jalan melalui citra digital menggunakan metode deep learning.

Sistem mengklasifikasikan gambar ke dalam tiga kategori:

- **Dry:** permukaan jalan kering.
- **Wet:** permukaan jalan basah.
- **Fresh Snow:** permukaan jalan yang tertutup salju baru.

Proyek ini menggunakan dua model, yaitu Convolutional Neural Network (CNN) dan MobileNetV2, untuk membandingkan kemampuan masing-masing model dalam melakukan klasifikasi citra.

Dashboard dikembangkan menggunakan Streamlit dengan konsep RoadScope - An Interactive Road Trip Experience, yang menggabungkan tema pastel scrapbook, navigasi perjalanan interaktif, ilustrasi lanskap, dan animasi.

## 2. Tujuan Proyek

- Mengimplementasikan deep learning untuk klasifikasi kondisi permukaan jalan.
- Membandingkan performa CNN dan MobileNetV2.
- Menganalisis hasil klasifikasi berdasarkan accuracy, macro F1-score, loss, dan confusion matrix.
- Mengembangkan aplikasi berbasis web yang interaktif dan mudah digunakan.

## 3. Dataset

Dataset yang digunakan berasal dari Mendeley Data.

- **Nama:** Road Surface Image Dataset with Detailed Annotations
- **Penulis:** Tong Zhao dan Yintao Wei
- **Lisensi:** CC BY 4.0
- **Jumlah kelas:** 3
- **Jumlah sampel awal:** 9.000 citra

[Sumber Dataset Mendeley](https://data.mendeley.com/datasets/w86hvkrzc5/3)

### Distribusi Data Awal

| Kelas | Jumlah Citra |
|---|---:|
| Dry | 3.000 |
| Wet | 3.000 |
| Fresh Snow | 3.000 |
| **Total** | **9.000** |

### Audit Dataset

Pemeriksaan dataset dilakukan untuk memastikan citra dapat digunakan dalam proses pelatihan.

| Pemeriksaan | Hasil |
|---|---:|
| Citra awal | 9.000 |
| Citra rusak | 0 |
| Duplikat identik | 1 |
| Citra setelah pembersihan | 8.999 |

Pemeriksaan duplikat identik dilakukan menggunakan SHA-256. Satu citra duplikat pada kelas Fresh Snow dihapus sebelum pembagian dataset.

### Pembagian Dataset

Dataset dibagi secara stratified dengan proporsi sekitar 70% training, 15% validation, dan 15% testing.

| Kelas | Training | Validation | Testing | Total |
|---|---:|---:|---:|---:|
| Dry | 2.100 | 450 | 450 | 3.000 |
| Wet | 2.100 | 450 | 450 | 3.000 |
| Fresh Snow | 2.099 | 449 | 451 | 2.999 |
| **Total** | **6.299** | **1.349** | **1.351** | **8.999** |

## 4. Preprocessing dan Augmentasi

Tahapan persiapan data meliputi:

1. Pemeriksaan citra rusak dan duplikat identik.
2. Pembagian dataset secara stratified.
3. Konversi citra ke format RGB.
4. Resize citra menjadi 160 x 160 piksel.
5. Normalisasi sesuai kebutuhan masing-masing model.
6. Augmentasi pada data training.

Augmentasi yang digunakan meliputi horizontal flip, random rotation, dan random zoom.

Data validation dan testing tidak diberikan augmentasi acak.

## 5. Model Deep Learning

### Convolutional Neural Network (CNN)

CNN merupakan model deep learning yang digunakan untuk mengekstraksi karakteristik visual dari citra, seperti tekstur, pola, dan bentuk.

Model CNN pada proyek ini dilatih dari awal menggunakan dataset kondisi permukaan jalan.

### MobileNetV2

MobileNetV2 merupakan arsitektur deep learning yang dirancang untuk pemrosesan citra secara efisien.

Model ini menggunakan pendekatan transfer learning dengan bobot awal ImageNet. Backbone dibekukan dan bagian klasifikasi dilatih untuk mengenali tiga kelas kondisi permukaan jalan.

### Konfigurasi Pelatihan

| Parameter | CNN | MobileNetV2 |
|---|---|---|
| Input Size | 160 x 160 RGB | 160 x 160 RGB |
| Optimizer | Adam | Adam |
| Learning Rate | 0.001 | 0.001 |
| Batch Size | 32 | 32 |
| Maksimum Epoch | 15 | 15 |
| Early Stopping | Patience 3 | Patience 3 |
| Loss Function | Sparse Categorical Crossentropy | Sparse Categorical Crossentropy |
| Random Seed | 42 | 42 |

## 6. Hasil Evaluasi

Evaluasi dilakukan menggunakan 1.351 citra testing yang tidak digunakan dalam pelatihan model.

| Model | Accuracy | Macro F1-Score | Test Loss |
|---|---:|---:|---:|
| CNN | 78,46% | 78,09% | 0,4797 |
| MobileNetV2 | **80,90%** | **80,94%** | **0,4300** |

### Analisis Hasil

Berdasarkan hasil pengujian, MobileNetV2 memperoleh accuracy sebesar 80,90%, sedangkan CNN memperoleh accuracy sebesar 78,46%.

MobileNetV2 menghasilkan accuracy yang lebih tinggi sebesar 2,44 poin persentase dibandingkan CNN. MobileNetV2 juga memperoleh macro F1-score yang lebih tinggi dan test loss yang lebih rendah.

Hasil tersebut menunjukkan bahwa MobileNetV2 memiliki performa yang lebih baik pada konfigurasi eksperimen dan dataset yang digunakan dalam proyek ini.

Grafik training, validation, confusion matrix, dan hasil evaluasi lainnya tersedia pada halaman Evaluasi Model di dashboard.

## 7. Fitur Aplikasi

RoadScope memiliki lima halaman utama:

### Ringkasan

Menampilkan informasi proyek, statistik dataset, dan ringkasan hasil evaluasi kedua model.

### Analisis Foto

- Upload gambar dalam format JPG, PNG, atau WEBP.
- Pemilihan contoh citra dari tiga kelas.
- Pemeriksaan awal terhadap gambar masukan.
- Prediksi menggunakan CNN dan MobileNetV2.
- Visualisasi probabilitas setiap kelas.
- Perbandingan hasil prediksi kedua model.
- Unduh hasil prediksi dalam format JSON.

### Evaluasi Model

Menampilkan accuracy, macro F1-score, loss, grafik pelatihan, dan confusion matrix.

### Dataset

Menampilkan informasi sumber dataset, distribusi kelas, pembagian data, dan hasil audit dataset.

### Metodologi

Menjelaskan arsitektur model, konfigurasi pelatihan, preprocessing, dan mekanisme prediksi.

Dashboard juga dilengkapi pilihan palet warna, animasi transisi halaman, efek scanning gambar, dan animasi hasil prediksi.

## 8. Teknologi yang Digunakan

- Python 3.12
- TensorFlow dan Keras
- Streamlit
- NumPy
- Pandas
- Pillow
- HTML, CSS, SVG, dan JavaScript
- PDM
- Google Colab
- Git dan GitHub
- Streamlit Community Cloud

## 9. Instalasi dan Menjalankan Program

Pastikan Python 3.12 dan Git telah terpasang.

### Clone Repository

```bash
git clone https://github.com/asarahma374-prog/UAP-Road-Surface-Classification-CNN-MobileNetV2.git
```

### Masuk ke Folder Project

```bash
cd UAP-Road-Surface-Classification-CNN-MobileNetV2
```

### Instalasi PDM

```bash
python -m pip install pdm
```

### Instalasi Dependencies

```bash
python -m pdm use 3.12
python -m pdm install
```

### Pengujian Model

```bash
python -m pdm run verify
```

### Menjalankan Dashboard

```bash
python -m pdm run web
```

Akses aplikasi melalui:

http://localhost:8501

## 10. Struktur Repository

```text
RoadScope/
├── .streamlit/
├── models/
│   ├── final_cnn.keras
│   ├── final_mobilenetv2.keras
│   ├── guard_metadata.json
│   └── road_reference.npz
├── notebooks/
├── static/
├── tools/
├── inference.py
├── road_guard.py
├── streamlit_app.py
├── verify_streamlit.py
├── requirements.txt
├── pyproject.toml
├── pdm.lock
└── README.md
```

## 11. Notebook Pelatihan

Proses preprocessing, pelatihan, dan evaluasi model dilakukan menggunakan Google Colab.

[**Lihat Notebook Pelatihan**](notebooks/UAP_Road_Surface_CNN_MobileNetV2_Colab.ipynb)

## 12. Deployment

Aplikasi di-deploy menggunakan Streamlit Community Cloud yang terhubung dengan repository GitHub.

| Konfigurasi | Keterangan |
|---|---|
| Framework | Streamlit |
| Platform | Streamlit Community Cloud |
| Python | 3.12 |
| Branch | main |
| Main File | streamlit_app.py |

[**Akses RoadScope secara online**](https://roadscope-uap.streamlit.app)

## 13. Keterbatasan Sistem

- Sistem hanya mengenali tiga kelas kondisi permukaan jalan.
- Hasil prediksi dipengaruhi kualitas, pencahayaan, dan karakteristik citra.
- Validator gambar tidak menjamin seluruh citra non-jalan dapat ditolak.
- Probabilitas prediksi bukan merupakan jaminan bahwa hasil klasifikasi benar.
- Pemeriksaan SHA-256 hanya mendeteksi duplikat identik, bukan seluruh citra yang mirip.
- Sistem merupakan proyek akademik dan tidak digunakan sebagai penentu keselamatan berkendara.

## 14. Kesimpulan

RoadScope berhasil mengimplementasikan CNN dan MobileNetV2 untuk mengklasifikasikan tiga kondisi permukaan jalan.

Berdasarkan hasil evaluasi, MobileNetV2 memperoleh performa yang lebih baik dengan accuracy sebesar 80,90% dan macro F1-score sebesar 80,94%.

Kedua model diintegrasikan ke dalam dashboard Streamlit sehingga pengguna dapat melakukan klasifikasi citra dan membandingkan hasil prediksi secara langsung melalui aplikasi berbasis web.

---

**Asa Saila Rahma — 202310370311201**

Ujian Akhir Praktikum Pembelajaran Mesin 2026

Informatika — Universitas Muhammadiyah Malang
