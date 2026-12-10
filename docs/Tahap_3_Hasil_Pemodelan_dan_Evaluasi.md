# Hasil Pemodelan, *Hyperparameter Tuning*, dan Evaluasi (Tahap 3)

**Proyek:** Klasifikasi Varietas Kismis (*Kecimen* dan *Besni*) Berdasarkan Fitur Morfologi Menggunakan *Multilayer Perceptron* (MLP)  
**Kelompok:** Kelompok Melati  
**Notebook Terkait:** [notebook_mlp_raisin.ipynb](../notebooks/notebook_mlp_raisin.ipynb)  
**Seed Reproducibility:** `RANDOM_STATE = 42`

---

## 1. Hasil *Hyperparameter Tuning* (`GridSearchCV` 5-Fold Stratified CV)

Pencarian dilakukan pada **64 kombinasi parameter** ($\text{4 hidden\_layer\_sizes} \times \text{2 activation} \times \text{4 alpha} \times \text{2 learning\_rate\_init}$) dengan skema `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` dan metrik optimasi `roc_auc`:

- **Kombinasi Terbaik (`best_params_`):**
  - `hidden_layer_sizes`: `(128, 64)`
  - `activation`: `'tanh'`
  - `alpha`: `0.001`
  - `learning_rate_init`: `0.01`
- **Skor Terbaik 5-Fold CV ROC-AUC (`best_score_`):** **`0.9213`** (mengungguli *baseline* Logistic Regression 5-Fold CV ROC-AUC = **`0.9169`**)
- **Konvergensi (*Early Stopping*):** Berhenti otomatis pada **epoch ke-31**.

---

## 2. Tabel Komparasi Performa pada Data Uji (`X_test_scaled`, 180 Sampel)

| Model | Train Accuracy | Test Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression (Baseline)** | 0.8569 | **0.9222** | 0.9419 | 0.9000 | **0.9205** | **0.9590** |
| **MLP (Default)** | 0.8597 | **0.9222** | **0.9634** | 0.8778 | 0.9186 | 0.9552 |
| **MLP Tuned (Best Model)** | 0.8583 | 0.9167 | 0.9213 | **0.9111** | 0.9162 | 0.9569 |

---

## 3. Analisis Kesalahan (*Confusion Matrix*) & Analisis Teknis

- **Logistic Regression (Baseline):** `TN = 85`, `FP = 5`, `FN = 9`, `TP = 81` (total **14 kesalahan** dari 180 data uji).
- **MLP Tuned (Best Model):** `TN = 83`, `FP = 7`, `FN = 8`, `TP = 82` (total **15 kesalahan** dari 180 data uji).

**Interpretasi Teknis:**
1. **Perbandingan MLP vs *Baseline* Linear:** Pada validasi silang 5-fold pada data latih (720 sampel), **MLP Tuned (`0.9213`) mengungguli Logistic Regression (`0.9169`)**. Namun pada satu kali *hold-out test split* (180 sampel), kedua model memiliki performa yang sangat berdekatan (selisih hanya 1 butir kismis: 14 vs 15 kesalahan, atau $0{,}56\%$). Hal ini menunjukkan bahwa fitur morfologi pada *Raisin Dataset* sebagian besar sudah hampir dapat dipisahkan secara linear (*nearly linearly separable*), sehingga *Logistic Regression* menjadi *baseline* yang sangat kompetitif.
2. **Keunggulan *Recall* pada MLP Tuned:** `MLP Tuned` mencatat nilai **Recall tertinggi (`0.9111`, FN = 8)** dibandingkan *Logistic Regression* (`0.9000`, FN = 9) dan *MLP Default* (`0.8778`), sehingga paling efektif meminimalkan kegagalan deteksi varietas *Besni* (`1`).
3. **Bebas *Overfitting*:** Akurasi data latih (`0.8569`–`0.8597`) tidak melampaui akurasi data uji (`0.9167`–`0.9222`), dan kurva *loss* MLP konvergen stabil hingga epoch ke-31 berkat *early stopping* dan regularisasi L2 (`alpha = 0.001`).

---

## 4. Artefak Tersimpan (`models/` dan `outputs/`)
- **Model & Scaler (`models/`):** `scaler.joblib`, `logreg_baseline.joblib`, `mlp_best_model.joblib`, `model_comparison.csv`, `evaluation_results.json`.
- **Visualisasi (`outputs/`):** `confusion_matrix_comparison.png`, `roc_curve_comparison.png`, `mlp_loss_curve.png`.
- **Kesiapan Tahap 4:** Seluruh artefak, angka metrik terverifikasi, dan grafik siap digunakan untuk penyusunan Laporan Akhir (12–20 halaman) beserta Lampiran Pernyataan Penggunaan AI pada **Tahap 4**.
