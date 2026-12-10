# Catatan Keputusan EDA dan Pra-pemrosesan (Tahap 2)

**Proyek:** Klasifikasi Varietas Kismis (*Kecimen* dan *Besni*) Berdasarkan Fitur Morfologi Menggunakan *Multilayer Perceptron* (MLP)  
**Kelompok:** Kelompok Melati  
**Notebook Terkait:** [notebook_mlp_raisin.ipynb](../notebooks/notebook_mlp_raisin.ipynb)  
**Seed Reproducibility:** `RANDOM_STATE = 42`

---

## 1. Ringkasan Temuan EDA (*Exploratory Data Analysis*)

1. **Struktur & Kualitas Data:**
   - Dataset lokal (`../Dataset/Raisin_Dataset.xlsx`) terdiri atas **900 baris × 8 kolom** (7 fitur numerik dan 1 kolom target `Class`).
   - **Missing values:** 0 pada seluruh kolom.
   - **Baris duplikat:** 0 duplikat.
   - **Tipe data:** `Area` & `ConvexArea` bertipe `int64`; `MajorAxisLength`, `MinorAxisLength`, `Eccentricity`, `Extent`, dan `Perimeter` bertipe `float64`; `Class` bertipe string (`Kecimen`, `Besni`).
2. **Keseimbangan Kelas:**
   - Distribusi kelas seimbang sempurna: **450 `Kecimen` (50,0%)** dan **450 `Besni` (50,0%)**.
3. **Perbedaan Skala & Karakteristik Antar Varietas:**
   - Varietas `Besni` secara rata-rata memiliki ukuran jauh lebih besar (`Area` rata-rata 112.194,79 vs 63.413,47 pada `Kecimen`; `Perimeter` 1.348,13 vs 983,69) dan lebih lonjong (`Eccentricity` 0,8211 vs 0,7420).
   - Skala antar fitur sangat berbeda (puluhan hingga ratusan ribu pada `Area`/`ConvexArea` vs $0{,}35 - 0{,}96$ pada `Eccentricity`/`Extent`).
4. **Analisis *Outlier* Alami (Metode $1{,}5 \times \text{IQR}$):**
   - `Area`: 41 (4,56%), `MajorAxisLength`: 17 (1,89%), `MinorAxisLength`: 26 (2,89%), `Eccentricity`: 43 (4,78%), `ConvexArea`: 42 (4,67%), `Extent`: 21 (2,33%), `Perimeter`: 17 (1,89%).
5. **Korelasi Antar Fitur:**
   - Fitur dimensi ukuran (`Area`, `ConvexArea`, `Perimeter`, `MajorAxisLength`, `MinorAxisLength`) saling berkorelasi positif sangat tinggi, sedangkan `Extent` relatif independen terhadap fitur ukuran.

---

## 2. Catatan Keputusan Pra-pemrosesan

| Aspek | Keputusan | Alasan Teknis |
| :--- | :--- | :--- |
| **Data Cleaning (*Missing* & Duplikat)** | Tidak ada penghapusan maupun imputasi | Data bersih (0 *missing values*, 0 duplikat). |
| **Penanganan *Outlier*** | Dipertahankan apa adanya | Merupakan variasi morfologi alami butir kismis (terutama varietas *Besni* berukuran besar), bukan galat pencatatan/sensor. |
| **Seleksi Fitur** | Mempertahankan seluruh 7 fitur | Dimensi sudah ringkas (7 fitur); arsitektur MLP dan Logistic Regression dengan regularisasi L2 mampu menangani multikolinearitas tanpa mengorbankan informasi. |
| **Label Encoding** | `Kecimen` $\rightarrow$ `0`, `Besni` $\rightarrow$ `1` | Pemetaan eksplisit agar deterministik dan mudah ditafsirkan pada metrik klasifikasi biner. |
| **Pembagian Data (*Data Splitting*)** | *Stratified Train-Test Split* 80:20 (`random_state=42`) | Menghasilkan 720 data latih (360:360) dan 180 data uji (90:90) dengan proporsi kelas tetap seimbang dan hasil *reproducible*. |
| **Penskalaan Fitur (*Scaling*)** | `StandardScaler` (*fit* **hanya** pada `X_train`) | Menyamakan skala fitur agar optimasi gradien MLP & Logistic Regression stabil dan konvergen cepat, sekaligus mencegah *data leakage* dari `X_test`. |
