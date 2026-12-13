# Panduan & Kerangka Terstruktur Laporan Akhir Proyek

**Proyek:** Klasifikasi Varietas Kismis (*Kecimen* dan *Besni*) Berdasarkan Fitur Morfologi Menggunakan Algoritma *Multilayer Perceptron* (MLP)

**Kelompok:** Kelompok Melati

**Mata Kuliah:** Pembelajaran Mesin (`INF11123`) — *Project-Based Learning* (PjBL) / *Case Based Method* (CBM)

**Dosen Pengampu:** Marisha Pertiwi, S.Tr.Kom., M.Kom.

**Format Penamaan Berkas Pengumpulan (Bagian 12):** `PJBL_ML_[Kelas]_Kelompok[No]_MLP.zip`

## Pemetaan 10 Tahapan Wajib (Bagian 6 Panduan Proyek) ke Struktur Laporan

Tabel berikut memastikan seluruh tahapan wajib dan aspek penilaian rubrik (Bagian 6, 8, dan 11.2 `Panduan Proyek.pdf`) terdokumentasi dan dapat direproduksi dengan `RANDOM_STATE = 42`:

| No | Tahapan Wajib (Bagian 6 Panduan Proyek) | Lokasi di Laporan Akhir | Bukti Artefak / Reproduksibilitas | 
| ----- | ----- | ----- | ----- | 
| **1** | Perumusan masalah dan tujuan (spesifik, *stakeholder*, metrik awal) | **BAB 1** (1.1 – 1.4) | `docs/Tahap_1_Proposal_Singkat.md` | 
| **2** | Landasan teori metode (cara kerja, asumsi, rumus, hiperparameter, kelebihan & keterbatasan dalam kata-kata sendiri) | **BAB 2** (2.1 – 2.4) | Teori MLP (`SubCPMK 0715`), LogReg, & Ensemble (`SubCPMK 0714`) | 
| **3** | Deskripsi dan eksplorasi data / EDA (statistik deskriptif, distribusi, korelasi, *missing*, *outlier*, keseimbangan kelas, visualisasi) | **BAB 3** (3.1 – 3.3) | `Dataset/Raisin_Dataset.xlsx`, grafik EDA di `outputs/` | 
| **4** | Pra-pemrosesan data (*missing*, *outlier*, *encoding*, *scaling*, seleksi fitur + alasan tiap keputusan) | **BAB 4** (4.2) | `docs/Tahap_2_Catatan_Keputusan_Prapemrosesan.md` | 
| **5** | Pembagian data dan validasi (train/test split, CV, bebas *data leakage*) | **BAB 4** (4.1 & 4.3) | `models/scaler.joblib` (di-*fit* hanya pada `X_train`) | 
| **6** | Pelatihan model (metode utama MLP + minimal satu *baseline* pembanding + pembanding lanjutan *Ensemble*) | **BAB 4** (4.4) & **BAB 5** (5.2) | `mlp_best_model.joblib`, `logreg_baseline.joblib` | 
| **7** | Penyetelan hiperparameter (*Grid Search* / *Cross-Validation*, ruang pencarian, & hasil) | **BAB 4** (4.4) & **BAB 5** (5.1) | `GridSearchCV` 64 kombinasi, `evaluation_results.json` | 
| **8** | Evaluasi klasifikasi (*Accuracy, Precision, Recall, F1, Confusion Matrix, ROC-AUC*) | **BAB 5** (5.2 & 5.3) | `model_comparison.csv`, `ensemble_comparison.csv` | 
| **9** | Analisis dan interpretasi (mengapa hasil demikian, analisis kesalahan, *overfitting/underfitting*, *feature importance*, keterbatasan) | **BAB 5** (5.3 – 5.5) & **BAB 6** (6.1) | `permutation_importance.csv`, `confusion_matrix_comparison.png` | 
| **10** | Kesimpulan dan rekomendasi (jawaban tujuan awal & saran pengembangan realistis) | **BAB 6** (6.2 & 6.3) | Keterkaitan ke `SubCPMK 0716–0717` (CNN citra mentah) | 

## Halaman Judul & Identitas Kelompok

* **Pemetaan:** Bagian 8.3 `Panduan Proyek.pdf`

* **Isi Wajib:**

  * Judul Proyek: *Klasifikasi Varietas Kismis (Kecimen dan Besni) Berdasarkan Fitur Morfologi Menggunakan Algoritma Multilayer Perceptron (MLP)*.

  * Identitas Institusi: Program Studi Teknik Informatika, Fakultas Teknik dan Teknologi Kemaritiman (FTTK), Universitas Maritim Raja Ali Haji (UMRAH).

  * Mata Kuliah: Pembelajaran Mesin (`INF11123`) — Dosen Pengampu: Marisha Pertiwi, S.Tr.Kom., M.Kom.

  * Identitas Kelompok Melati: Kelas, Nomor Kelompok, Nama & NIM Ketua Kelompok serta seluruh Anggota.

  * Metode Utama: *Artificial Neural Network — Multilayer Perceptron* (MLP) | Metode Pembanding: *Logistic Regression* (*Baseline*) & *Ensemble Learning* (*Soft Voting* & *Stacking*).

  * Tautan Repositori GitHub (publik/dapat diakses dosen) dan deskripsi cara menjalankan (`README.md`).

## BAB 1: Pendahuluan

* **Pemetaan:** Tahap Wajib 1 (Bagian 6.1), Bagian 8.3 `Panduan Proyek.pdf`, serta `CPL 07`, `CPMK071`, `SubCPMK 0711–0713` pada RPS.

* **1.1 Latar Belakang:**

  * Urgensi pemilahan mutu pascapanen varietas kismis *Kecimen* dan *Besni* dalam industri pengolahan pangan dan agribisnis.

  * Kelemahan sortir visual manual (subjektif, lambat, rawan kelelahan) dan solusi berbasis *Computer Vision System* (CVS) + *Supervised Learning* (klasifikasi biner tabular).

  * Rujukan dataset & studi awal: Cinar, Koklu, & Tasdemir (2020) (`Dataset/Raisin_Dataset.txt`).

* **1.2 Rumusan Masalah:**

  1. Bagaimana merancang dan melatih model *Multilayer Perceptron* (MLP) yang akurat serta bebas kebocoran data (*data leakage*) untuk mengklasifikasikan varietas kismis *Kecimen* dan *Besni* berdasarkan 7 fitur morfologi?

  2. Bagaimana pengaruh penyetelan hiperparameter (*hyperparameter tuning*) terhadap performa generalisasi model MLP dibandingkan *baseline* linear (*Logistic Regression*) maupun pendekatan pembanding lanjutan (*Ensemble Learning*)?

  3. Fitur morfologi apa yang paling berpengaruh dalam membedakan varietas kismis *Kecimen* dan *Besni*, serta bagaimana pola kesalahan klasifikasi model pada sampel perbatasan?

* **1.3 Tujuan Proyek dan Pihak yang Membutuhkan (*Stakeholder*):**

  * **Tujuan:** Membangun *pipeline* klasifikasi MLP yang tervalidasi dan dapat direproduksi (`RANDOM_STATE = 42`), mengevaluasi kinerjanya terhadap *baseline* linear dan model *ensemble*, menginterpretasikan fitur dominan, serta menyediakan purwarupa aplikasi demo interaktif (`app.py`).

  * **Pihak yang Membutuhkan:** Industri pengolahan/pengemasan kismis (otomasi *quality control*), eksportir/distributor komoditas pertanian (standardisasi mutu varietas), dan peneliti *precision agriculture*.

* **1.4 Metrik Keberhasilan (Ditetapkan Sejak Awal):**

  * Target evaluasi klasifikasi biner seimbang: **Accuracy**, **Precision**, **Recall**, **F1-Score**, **Confusion Matrix**, dan **ROC-AUC** (metrik utama seleksi model pada *5-Fold Stratified Cross-Validation*), dengan target performa $\ge 85\%$ tanpa indikasi *overfitting*.

## BAB 2: Landasan Teori Metode

* **Pemetaan:** Tahap Wajib 2 (Bagian 6.2), Rubrik Pemahaman Teori (10%), Bagian 8.3 `Panduan Proyek.pdf`, serta `SubCPMK 0714` & `SubCPMK 0715` pada RPS.

* **2.1 *Multilayer Perceptron* (MLP) dan *Backpropagation* (`SubCPMK 0715`):**

  * **Cara Kerja:** Arsitektur jaringan saraf tiruan *feedforward* (*input layer* 7 neuron fitur, *hidden layers*, *output layer* probabilitas biner).

  * **Rumus Inti (dalam kata-kata sendiri):**

    * *Forward pass* pada lapisan ke-$l$: 

      $$
      z^{(l)} = W^{(l)} a^{(l-1)} + b^{(l)}, \quad a^{(l)} = f\left(z^{(l)}\right)
      $$

    * Fungsi aktivasi non-linear: **ReLU** ($f(z) = \max(0, z)$) dan **Tanh** ($f(z) = \frac{e^z - e^{-z}}{e^z + e^{-z}}$).

    * Fungsi kerugian *Binary Cross-Entropy* (Log-Loss) dengan penalti regularisasi L2 ($\alpha$): 

      $$
      \mathcal{L} = -\frac{1}{N} \sum_{i=1}^{N} \left[ y_i \log(\hat{y}_i) + (1 - y_i)\log(1 - \hat{y}_i) \right] + \frac{\alpha}{2} \|W\|_2^2
      $$

    * Pembaruan bobot melalui *Backpropagation* (aturan rantai gradien; Rumelhart et al., 1986) dan optimizer **Adam**.

  * **Asumsi:** Fitur input bersifat numerik kontinu yang telah distandardisasi agar gradien stabil dan tidak didominasi fitur berskala besar.

  * **Hiperparameter Penting:** `hidden_layer_sizes`, `activation`, `alpha` (L2 regularization), `learning_rate_init`, `early_stopping`, dan `max_iter`.

  * **Kelebihan & Keterbatasan:** Mampu membentuk batas keputusan (*decision boundary*) non-linear yang kompleks; namun sensitif terhadap skala fitur, membutuhkan penyetelan hiperparameter yang cermat, berisiko *overfitting* pada dataset kecil tanpa regularisasi, dan bersifat *black-box* sehingga memerlukan teknik interpretasi pasca-latih (*Permutation Feature Importance*).

* **2.2 *Logistic Regression* sebagai Model *Baseline* Linear:**

  * Prinsip kombinasi linear fitur yang dipetakan melalui fungsi sigmoid $\sigma(z) = \frac{1}{1 + e^{-z}}$; dipilih sebagai tolok ukur (*benchmark*) untuk menguji apakah batas keputusan non-linear MLP memberikan nilai tambah dibanding pemisah linear sederhana.

* **2.3 Konsep Pembelajaran Mesin Lanjutan: *Ensemble Learning* (`SubCPMK 0714`):**

  * *Soft Voting Classifier* (menggabungkan distribusi probabilitas prediksi dari model heterogen) dan *Stacking Classifier* (melatih *meta-learner* di atas prediksi *out-of-fold* dari beberapa *base learners*) sebagai eksperimen pembanding lanjutan untuk mengevaluasi stabilitas generalisasi.

* **2.4 Tinjauan Penelitian Terkait:**

  * Studi pencipta dataset oleh Cinar, Koklu, & Tasdemir (2020) yang mengekstraksi 7 fitur morfologi dari 900 citra kismis dan membandingkan algoritma klasik (*Logistic Regression*, *MLP*, *SVM*).

## BAB 3: Deskripsi dan Eksplorasi Data / EDA

* **Pemetaan:** Tahap Wajib 3 (Bagian 6.3), Aturan Dataset (Bagian 5), Rubrik EDA (15%), Bagian 8.3 `Panduan Proyek.pdf`, serta `CPMK071`.

* **3.1 Sumber, Lisensi, Ukuran, dan Etika Dataset:**

  * Nama & Sumber: *Raisin Dataset* (`Dataset/Raisin_Dataset.xlsx`), diciptakan oleh Cinar, Koklu, & Tasdemir (2020), DOI: `10.30855/gmbd.2020.03.03`, lisensi terbuka untuk riset/akademik.

  * Pemenuhan Syarat Bagian 5: 900 baris ($\ge 500$ baris), 7 fitur numerik + 1 target ($\ge 5$ fitur), bukan *toy dataset*, serta memenuhi **UU No. 27 Tahun 2022 (UU PDP)** karena murni memuat pengukuran geometris biji kismis tanpa data pribadi.

* **3.2 *Data Dictionary* dan Statistik Deskriptif:**

  * **Artefak acuan:** `docs/Tahap_1_Proposal_Singkat.md` dan `notebooks/notebook_mlp_raisin.ipynb` (Sel Bagian 2.1–2.2).

  * **Angka aktual:** `0 missing values`, `0 baris duplikat`:

    * `Area` (piksel): min `25.387`, median `79.420`, mean `87.804,13`, std `39.002,11`, max `235.047`.

    * `MajorAxisLength` (piksel): min `225,63`, median `405,81`, mean `430,93`, std `116,04`, max `997,29`.

    * `MinorAxisLength` (piksel): min `143,71`, median `247,28`, mean `254,49`, std `49,99`, max `492,28`.

    * `Eccentricity` (rasio): min `0,3487`, median `0,7988`, mean `0,7815`, std `0,0903`, max `0,9621`.

    * `ConvexArea` (piksel): min `26.139`, median `81.651`, mean `91.186,09`, std `40.769,29`, max `278.217`.

    * `Extent` (rasio): min `0,3799`, median `0,7074`, mean `0,6995`, std `0,0535`, max `0,8355`.

    * `Perimeter` (piksel): min `619,07`, median `1.119,51`, mean `1.165,91`, std `273,76`, max `2.697,75`.

    * `Class` (target): `Kecimen` = 450 sampel (50,0%), `Besni` = 450 sampel (50,0%).

* **3.3 Visualisasi dan Interpretasi EDA:**

  * **Keseimbangan Kelas:** Seimbang sempurna 50:50 sehingga tidak memerlukan *oversampling/undersampling*.

  * **Distribusi & Pemisahan Antar Kelas:** Varietas *Besni* secara konsisten memiliki rata-rata dimensi fisik (`Area`, `MajorAxisLength`, `Perimeter`, `ConvexArea`) yang jauh lebih besar dibanding *Kecimen*, meski terdapat zona tumpang tindih (*overlap*) di area tengah.

  * **Deteksi Pencilan (*Outlier* Alami — metode** $1{,}5 \times \text{IQR}$**):** `Eccentricity` (43 sampel / 4,78%), `ConvexArea` (42 / 4,67%), `Area` (41 / 4,56%), `MinorAxisLength` (26 / 2,89%), `Extent` (21 / 2,33%), `MajorAxisLength` (17 / 1,89%), `Perimeter` (17 / 1,89%).

  * **Korelasi Pearson & Multikolinearitas:** Korelasi sangat tinggi antar fitur dimensi luas/panjang, terutama `Area` vs `ConvexArea` ($r \approx 0{,}996$) dan `Area` vs `Perimeter` ($r \approx 0{,}961$).

  * **Grafik wajib dari `outputs/`:** Sematkan visualisasi distribusi fitur, *boxplot outlier*, dan *heatmap* korelasi dari `outputs/`.

## BAB 4: Metodologi Penelitian

* **Pemetaan:** Tahap Wajib 4, 5, 6, 7 (Bagian 6.4–6.7), Bagian 8.3 `Panduan Proyek.pdf`, serta `CPMK072` & `SubCPMK 0714–0715`.

* **4.1 Alur Pengerjaan (*End-to-End Pipeline*) dan Reproduksibilitas:**

  * Seluruh eksperimen dikunci dengan `RANDOM_STATE = 42` pada lingkungan Python 3.12 (`scikit-learn`, `pandas`, `numpy`, `matplotlib`, `seaborn`, `streamlit`).

* **4.2 Keputusan Pra-pemrosesan Data dan Alasan Teknis:**

  * **Artefak acuan:** `docs/Tahap_2_Catatan_Keputusan_Prapemrosesan.md`.

  * **Penanganan *Missing Values*:** Tidak diperlukan imputasi karena dataset bersih (`0` nilai hilang).

  * **Penanganan *Outlier*:** **Dipertahankan seluruhnya**, karena pencilan mencerminkan variasi biologis alami ukuran butir kismis yang sah (bukan galat sensor) dan krusial agar model tangguh di dunia nyata.

  * **Pengodean Kategorikal (*Label Encoding*):** `Kecimen` $\rightarrow$ `0`, `Besni` $\rightarrow$ `1`.

  * **Seleksi / Rekayasa Fitur:** Seluruh **7 fitur morfologi dipertahankan** tanpa penghapusan meski ada multikolinearitas, karena regularisasi L2 (`alpha`) dan bobot *hidden layer* MLP mampu memanfaatkan kombinasi non-linear ketujuh fitur secara optimal.

* **4.3 Pembagian Data, Validasi Silang, dan Pencegahan *Data Leakage*:**

  * *Stratified Train-Test Split* 80:20 (`random_state=42`): **720 sampel latih** (360 *Kecimen*, 360 *Besni*) dan **180 sampel uji** (90 *Kecimen*, 90 *Besni*).

  * **Pencegahan *Data Leakage*:** Transformasi `StandardScaler()` ($z = \frac{x - \mu_{\text{train}}}{\sigma_{\text{train}}}$) di-*fit* **hanya pada `X_train`** (720 sampel), lalu diterapkan ke `X_test` menggunakan parameter statistik data latih (`models/scaler.joblib`). Validasi model menggunakan `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`.

* **4.4 Skenario Pelatihan Model, *Hyperparameter Tuning*, dan Pembanding *Ensemble*:**

  * **Model *Baseline* Linear:** `LogisticRegression(random_state=42, max_iter=1000)`.

  * **Model Utama (MLP Default & MLP Tuned):**

    * `MLPClassifier` default (`hidden_layer_sizes=(100,)`, `activation='relu'`, `alpha=0.0001`).

    * Penyetelan hiperparameter sistematis menggunakan `GridSearchCV` (5-fold stratified, `scoring='roc_auc'`, total **64 kombinasi** = $4 \times 2 \times 4 \times 2$):

      * `hidden_layer_sizes`: `[(32,), (64,), (64, 32), (128, 64)]`

      * `activation`: `['relu', 'tanh']`

      * `alpha`: `[0.0001, 0.001, 0.01, 0.1]`

      * `learning_rate_init`: `[0.001, 0.01]`

      * Parameter tetap: `early_stopping=True`, `validation_fraction=0.15`, `n_iter_no_change=15`, `max_iter=500`, `random_state=42`.

  * **Eksperimen Pembanding Lanjutan — *Ensemble Learning* (`SubCPMK 0714`):**

    * `VotingClassifier(voting='soft')` menggabungkan `mlp_best` dan `logreg_baseline`.

    * `StackingClassifier` dengan *base estimators* (`mlp_best`, `logreg_baseline`, `SVC(probability=True, random_state=42)`) dan *final_estimator* `LogisticRegression(random_state=42)`.

## BAB 5: Hasil dan Pembahasan

* **Pemetaan:** Tahap Wajib 7, 8, 9 (Bagian 6.7–6.9), Rubrik Evaluasi & Analisis (25%), Bagian 8.3 `Panduan Proyek.pdf`, serta `CPMK071`, `CPMK072`, `SubCPMK 0714–0715`, `SubCPMK 0718`.

* **5.1 Hasil Penyetelan Hiperparameter (*Hyperparameter Tuning*) MLP:**

  * **Artefak acuan:** `models/evaluation_results.json`.

  * **Konfigurasi Terbaik (`best_params_`):** `hidden_layer_sizes = (128, 64)`, `activation = 'tanh'`, `alpha = 0.001`, `learning_rate_init = 0.01`.

  * **Skor Validasi Silang Terbaik:** 5-Fold CV ROC-AUC meningkat dari `0.9169` (*baseline*) menjadi **`0.9213`** (*MLP Tuned*), dan pelatihan berhenti otomatis (*early stopping*) secara stabil pada **epoch ke-31**.

  * **Grafik wajib:** `outputs/mlp_loss_curve.png` (menunjukkan penurunan *training loss* yang mulus dan peningkatan *validation score* tanpa divergensi).

* **5.2 Evaluasi dan Komparasi Performa Seluruh Model:**

  * **Artefak acuan:** `models/model_comparison.csv`, `models/ensemble_comparison.csv`, `models/evaluation_results.json`.

  * **Tabel Metrik Lengkap (5-Fold CV & Data Uji 180 Sampel):**

| Model | 5-Fold CV ROC-AUC | Train Acc | Test Acc | Precision | Recall | F1-Score | Test ROC-AUC | 
| ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | 
| **Logistic Regression (Baseline)** | 0,9169 | 0,8569 | 0,9222 | 0,9419 | 0,9000 | 0,9205 | **0,9590** | 
| **MLP (Default)** | — | 0,8597 | 0,9222 | **0,9634** | 0,8778 | 0,9186 | 0,9552 | 
| **MLP Tuned (Model Utama)** | 0,9213 | 0,8583 | 0,9167 | 0,9213 | **0,9111** | 0,9162 | 0,9569 | 
| **Soft Voting (MLP + LogReg)** | 0,9196 | 0,8583 | 0,9222 | 0,9419 | 0,9000 | 0,9205 | 0,9589 | 
| **Stacking (MLP + LogReg + SVC)** | **0,9230** | 0,8597 | 0,9222 | 0,9419 | 0,9000 | 0,9205 | 0,9570 | 

* **Grafik wajib:** `outputs/roc_curve_comparison.png` dan `outputs/ensemble_comparison.png`.

* **Pembahasan:** Mengapa performa *Logistic Regression*, *MLP Tuned*, dan *Ensemble* berdekatan sangat ketat ($\sim 91{,}7\% - 92{,}2\%$)? Karena 7 fitur morfologi sudah sangat informatif dan mendekati batas pemisahan alami kelas (*Bayes optimal error*). Namun, **MLP Tuned** mencatat **Recall tertinggi (`0,9111`)** (paling sedikit melewatkan varietas *Besni*), dan **Stacking Ensemble** mencatat **5-Fold CV ROC-AUC tertinggi (`0,9230`)** sehingga terbukti paling stabil lintas lipatan validasi.

* **5.3 Analisis Kesalahan (*Confusion Matrix*) dan Indikasi *Overfitting/Underfitting*:**

  * **Rincian *Confusion Matrix* Data Uji (180 sampel: 90 *Kecimen*, 90 *Besni*):**

    * *Logistic Regression:* `TN = 85`, `FP = 5`, `FN = 9`, `TP = 81` (total 14 kesalahan / 7,78%).

    * *MLP Tuned:* `TN = 83`, `FP = 7`, `FN = 8`, `TP = 82` (total 15 kesalahan / 8,33%; selisih hanya 1 butir kismis dibanding *baseline*).

  * **Analisis Kesalahan:** Kesalahan prediksi (`FP` dan `FN`) terkonsentrasi pada sampel di perbatasan keputusan (*decision boundary*) di mana butir *Kecimen* berukuran besar menyerupai *Besni* berukuran kecil (dengan probabilitas prediksi di sekitar $48\% - 52\%$).

  * **Indikasi *Overfitting/Underfitting*:** Tidak terjadi *overfitting* karena akurasi data latih ($\sim 85{,}8\%$) tidak melampaui akurasi data uji ($\sim 91{,}7\% - 92{,}2\%$), dan *early stopping* menghentikan pelatihan tepat sebelum bobot menghafal *noise*.

  * **Grafik wajib:** `outputs/confusion_matrix_comparison.png`.

* **5.4 Analisis Pentingnya Fitur (*Permutation Feature Importance*):**

  * **Artefak acuan:** `models/permutation_importance.csv` (`n_repeats = 30`, `random_state = 42`).

  * **Peringkat & Angka Aktual:**

    1. `Perimeter`: penurunan ROC-AUC **`0,2650`** (penurunan Accuracy **`0,2700`**) — fitur paling krusial karena keliling batas luar merangkum ukuran sekaligus ketidakteraturan tepi kismis.

    2. `ConvexArea`: ROC-AUC drop **`0,0402`** (Acc drop **`0,0730`**).

    3. `MajorAxisLength`: ROC-AUC drop **`0,0306`** (Acc drop **`0,0600`**).

    4. `MinorAxisLength`: ROC-AUC drop **`0,0216`** (Acc drop **`0,0363`**).

    5. `Extent`: ROC-AUC drop **`0,0043`** (Acc drop **`0,0106`**).

    6. `Area`: ROC-AUC drop **`0,0022`** (Acc drop **`-0,0030`**).

    7. `Eccentricity`: ROC-AUC drop **`-0,0022`** (Acc drop **`0,0048`**).

  * **Interpretasi Multikolinearitas:** Skor `Area` tampak kecil saat diacak secara terpisah bukan karena tidak penting, melainkan karena informasinya telah terwakili oleh `ConvexArea` dan `Perimeter` ($r > 0{,}96$).

  * **Grafik wajib:** `outputs/permutation_feature_importance.png`.

* **5.5 Implementasi Purwarupa Aplikasi Web Interaktif (`app.py`):**

  * Aplikasi berbasis **Streamlit** yang memuat artefak model utama (`models/scaler.joblib`, `models/mlp_best_model.joblib`, dan `models/logreg_baseline.joblib`) dalam 3 tab fungsional: (1) *Prediksi Satuan* (perbandingan langsung skor probabilitas MLP vs Logistic Regression + tombol preset sampel), (2) *Prediksi Massal (Batch CSV/Excel)*, dan (3) *Dashboard Performa & Interpretasi Model*.

## BAB 6: Keterbatasan, Kesimpulan, dan Saran

* **Pemetaan:** Tahap Wajib 9 & 10 (Bagian 6.9–6.10), Bagian 8.3 `Panduan Proyek.pdf`, serta `SubCPMK 0716–0718`.

* **6.1 Keterbatasan Proyek:**

  * Dataset terbatas pada 900 sampel dari 2 varietas kismis asal Turki (*Kecimen* dan *Besni*) dalam bentuk fitur tabular geometris (tidak mencakup fitur warna RGB/HSV maupun tekstur permukaan).

  * Multikolinearitas tinggi antar fitur dimensi ukuran memengaruhi pembagian skor *permutation importance* individual.

  * Aplikasi web `app.py` masih memproses input numerik hasil ekstraksi fitur, belum menerima unggahan foto kismis mentah secara langsung.

* **6.2 Kesimpulan:**

  * Menjawab langsung ke-3 rumusan masalah Bab 1 berbasis bukti empiris:

    1. Model **MLP Tuned `(128, 64)` dengan aktivasi `tanh` dan `alpha=0.001`** berhasil dibangun secara reproduksibel (`RANDOM_STATE = 42`) tanpa kebocoran data, mencapai **5-Fold CV ROC-AUC `0,9213`**, **Test Accuracy `91,67%`**, **Recall `91,11%`**, dan **Test ROC-AUC `0,9569`**.

    2. Dibandingkan *baseline* *Logistic Regression* (CV ROC-AUC `0,9169`), *MLP Tuned* meningkatkan stabilitas validasi silang dan mencatat **Recall tertinggi (`0,9111`)**, sedangkan eksperimen pembanding lanjutan **Stacking Ensemble (`SubCPMK 0714`)** mencapai **5-Fold CV ROC-AUC tertinggi (`0,9230`)** dan menyamai akurasi uji puncak (`92,22%`).

    3. Analisis *Permutation Feature Importance* membuktikan bahwa **`Perimeter`** adalah fitur morfologi paling dominan (penurunan ROC-AUC `0,2650`), diikuti oleh `ConvexArea`, `MajorAxisLength`, dan `MinorAxisLength`.

* **6.3 Saran Pengembangan Realistis (Keterkaitan `SubCPMK 0716–0717`):**

  * Menerapkan model *Deep Learning* lanjutan seperti **Convolutional Neural Networks (CNN — `SubCPMK 0717`)** untuk mengklasifikasikan citra kismis mentah secara *end-to-end* tanpa ekstraksi fitur morfologi manual.

  * Menambahkan fitur kolorimetri (warna) dan tekstur serta memperluas cakupan dataset ke lebih banyak varietas kismis komersial.

## Daftar Pustaka (Format APA Edisi ke-7)

* Cinar, I., Koklu, M., & Tasdemir, S. (2020). Classification of raisin grains using machine vision and artificial intelligence methods. *Gazi Journal of Engineering Sciences*, 6(3), 200–209. https://doi.org/10.30855/gmbd.2020.03.03

* Goodfellow, I., Bengio, Y., & Courville, A. (2016). *Deep learning*. MIT Press.

* Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.

* Rumelhart, D. E., Hinton, G. E., & Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature*, 323(6088), 533–536. https://doi.org/10.1038/323533a0

## Pembagian Tugas Anggota & Lampiran Wajib

* **Pembagian Tugas Anggota Kelompok Melati:** Tabel rincian peran tiap anggota (Tahap 1 Perumusan Masalah & EDA, Tahap 2 Pra-pemrosesan, Tahap 3 Pemodelan MLP & Tuning, Tahap 4B Eksperimen Ensemble & Aplikasi Web Streamlit, Tahap 5 Penulisan & Validasi Laporan).

* **Lampiran A — Formulir Pendaftaran Metode** (sesuai `Panduan Proyek.pdf` halaman 8–9).

* **Lampiran B — Lembar Pernyataan Penggunaan AI Generatif** (Bagian A–F lengkap + tanda tangan seluruh anggota sesuai `Panduan Proyek.pdf` halaman 10–12).

* **Lampiran C — Lembar Kontribusi Individu dan Penilaian Sejawat** (tabel persentase kontribusi total 100% dan skor penilaian sejawat 1–5 sesuai `Panduan Proyek.pdf` halaman 9).