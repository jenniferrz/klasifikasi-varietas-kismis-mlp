# Klasifikasi Varietas Kismis (*Kecimen* dan *Besni*) Berdasarkan Fitur Morfologi Menggunakan *Multilayer Perceptron* (MLP)

**Kelompok Melati** — Tugas *Project-Based Learning* (PjBL) Mata Kuliah Machine Learning  
**Dosen Pengampu:** Marisha Pertiwi, S.Tr.Kom., M.Kom.

---

## 1. Deskripsi Singkat Studi Kasus & Dataset
Proyek ini membangun sistem klasifikasi biner (*Supervised Learning*) untuk membedakan dua varietas kismis asal Turki, yaitu **Kecimen** (`0`) dan **Besni** (`1`), berdasarkan **7 fitur morfologi kuantitatif** hasil ekstraksi citra (*Computer Vision System*).

- **Dataset:** *Raisin Dataset* ([Dataset/Raisin_Dataset.xlsx](Dataset/Raisin_Dataset.xlsx))
- **Ukuran Data:** 900 baris × 8 kolom (450 sampel *Kecimen* dan 450 sampel *Besni*, 0 *missing values*, 0 duplikat)
- **Fitur Morfologi:** `Area`, `MajorAxisLength`, `MinorAxisLength`, `Eccentricity`, `ConvexArea`, `Extent`, `Perimeter`
- **Referensi Dataset:** Cinar, I., Koklu, M., & Tasdemir, S. (2020). *Classification of raisin grains using machine vision and artificial intelligence methods*. Gazi Journal of Engineering Sciences, 6(3), 200–209. https://doi.org/10.30855/gmbd.2020.03.03
- **Reproducibility:** Seluruh pembagian data (*Stratified 80:20*), validasi silang (*5-Fold StratifiedKFold*), pelatihan model, dan *permutation importance* menggunakan `RANDOM_STATE = 42` serta `StandardScaler` yang di-*fit* hanya pada data latih (bebas *data leakage*).

---

## 2. Ringkasan Hasil Evaluasi Model

Model utama **Multilayer Perceptron (`MLPClassifier`)** disetel menggunakan `GridSearchCV` (64 kombinasi parameter × 5-fold CV) menghasilkan konfigurasi terbaik:
`hidden_layer_sizes=(128, 64)`, `activation='tanh'`, `alpha=0.001`, `learning_rate_init=0.01` (*5-Fold CV ROC-AUC* = **`0.9213`**, mengungguli *baseline* Logistic Regression *5-Fold CV ROC-AUC* = **`0.9169`**).

Evaluasi pada data uji (`180 sampel`):

| Model | Train Acc | Test Acc | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression (Baseline)** | 0.8569 | **0.9222** | 0.9419 | 0.9000 | **0.9205** | **0.9590** |
| **MLP (Default)** | 0.8597 | **0.9222** | **0.9634** | 0.8778 | 0.9186 | 0.9552 |
| **MLP Tuned (Best Model)** | 0.8583 | 0.9167 | 0.9213 | **0.9111** | 0.9162 | 0.9569 |

- **Analisis Fitur (*Permutation Importance*):** Fitur `Perimeter` merupakan pembeda paling dominan (`Mean Drop ROC-AUC = 0.2650`, `Mean Drop Accuracy = 0.2700`), diikuti `ConvexArea` (`0.0402`), `MajorAxisLength` (`0.0306`), dan `MinorAxisLength` (`0.0216`).

---

## 3. Struktur Folder Proyek

```text
├── Dataset/
│   ├── Raisin_Dataset.xlsx
│   ├── Raisin_Dataset.arff
│   └── Raisin_Dataset.txt
├── docs/
│   ├── Tahap_1_Proposal_Singkat.md
│   ├── Tahap_1_Materi_Presentasi_Singkat.md
│   ├── Tahap_2_Catatan_Keputusan_Prapemrosesan.md
│   ├── Tahap_3_Hasil_Pemodelan_dan_Evaluasi.md
│   └── Laporan_Akhir_PjBL_Kelompok_Melati.pdf
├── models/
│   ├── scaler.joblib
│   ├── logreg_baseline.joblib
│   ├── mlp_best_model.joblib
│   ├── model_comparison.csv
│   ├── permutation_importance.csv
│   └── evaluation_results.json
├── notebooks/
│   └── notebook_mlp_raisin.ipynb
├── outputs/
│   ├── confusion_matrix_comparison.png
│   ├── roc_curve_comparison.png
│   ├── mlp_loss_curve.png
│   └── permutation_feature_importance.png
├── app.py
├── README.md
└── requirements.txt
```

---

## 4. Panduan Instalasi & Menjalankan Proyek

### A. Instalasi Dependensi
Pastikan Python 3.11 atau 3.12 sudah terpasang, lalu jalankan:
```bash
pip install -r requirements.txt
```

### B. Menjalankan Aplikasi Web Streamlit
Dari direktori utama proyek, jalankan perintah berikut:
```bash
streamlit run app.py
```
Aplikasi akan terbuka di browser pada `http://localhost:8501` dengan 3 tab utama:
1. **Prediksi Satuan (Demo Interaktif)** — dilengkapi *preset* contoh *Kecimen*, *Besni*, serta perbandingan langsung MLP Tuned vs Logistic Regression.
2. **Prediksi Massal (Batch CSV / Excel)** — mendukung unggah file, unduh *template* 10 sampel, dan unduh hasil prediksi `.csv`.
3. **Performa & Interpretasi Model** — menampilkan tabel evaluasi, *permutation importance*, dan 4 grafik analisis.

### C. Menjalankan Ulang Notebook Eksperimen
```bash
jupyter nbconvert --to notebook --execute --inplace notebooks/notebook_mlp_raisin.ipynb
```
