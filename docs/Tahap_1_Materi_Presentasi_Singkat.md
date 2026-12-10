# MATERI PRESENTASI SINGKAT (TAHAP 1)

**Proyek Machine Learning — Kelompok Melati**  
**Topik:** Klasifikasi Varietas Kismis (*Kecimen* dan *Besni*) Berdasarkan Fitur Morfologi Menggunakan *Multilayer Perceptron* (MLP)

---

### Slide 1: Halaman Judul & Identitas
- **Judul:** Klasifikasi Varietas Kismis (*Kecimen* dan *Besni*) Berdasarkan Fitur Morfologi Menggunakan Algoritma *Multilayer Perceptron* (MLP)
- **Kelompok:** Melati (`[Kelas]` / `[Nomor Kelompok]`)
- **Anggota:** `[Nama Ketua - NIM]`, `[Nama Anggota 2 - NIM]`, `[Nama Anggota 3 - NIM]`
- **Dosen Pengampu:** Marisha Pertiwi, S.Tr.Kom., M.Kom.

---

### Slide 2: Latar Belakang & Rumusan Masalah
- **Konteks Masalah:** Varietas kismis *Kecimen* dan *Besni* memiliki karakteristik dan nilai mutu berbeda. Penyortiran manual bersifat subjektif, lambat, dan rentan inkonsistensi.
- **Solusi Berbasis Data:** Memanfaatkan 7 fitur morfologi hasil ekstraksi citra (*Computer Vision System*) untuk klasifikasi otomatis menggunakan *Machine Learning*.
- **Pertanyaan Kunci:**
  1. Bagaimana kinerja MLP dalam membedakan varietas *Kecimen* dan *Besni*?
  2. Bagaimana dampak pra-pemrosesan (*scaling*) dan *hyperparameter tuning* terhadap akurasi/stabilitas model?
  3. Seberapa unggul MLP dibandingkan model linear *baseline* (*Logistic Regression*)?

---

### Slide 3: Tujuan & Metrik Keberhasilan
- **Tujuan:**
  - Membangun alur *supervised learning* yang *reproducible* (`RANDOM_STATE = 42`) dan bebas *data leakage*.
  - Membandingkan performa **MLP** (metode utama) dengan **Logistic Regression** (*baseline*).
  - Menyediakan demo aplikasi interaktif sederhana menggunakan **Streamlit** di tahap akhir.
- **Metrik Keberhasilan:**
  - *Accuracy*, *Precision*, *Recall*, *F1-Score*, *Confusion Matrix*, dan *ROC-AUC*.

---

### Slide 4: Pemilihan Metode (MLP vs Logistic Regression)
- **Metode Utama — *Multilayer Perceptron* (MLP):**
  - Jaringan saraf tiruan dengan *hidden layer* dan aktivasi non-linear yang dilatih dengan *Backpropagation* (Rumelhart et al., 1986).
  - Cocok untuk menangkap batas keputusan non-linear antar fitur morfologi kontinu.
- **Metode Pembanding — *Logistic Regression*:**
  - Model linear klasik sebagai *baseline* untuk menguji apakah pendekatan non-linear MLP memberikan nilai tambah performa yang nyata.

---

### Slide 5: Profil Dataset & *Data Dictionary* Awal
- **Dataset:** *Raisin Dataset* (Cinar, Koklu, & Tasdemir, 2020) — file lokal `Raisin_Dataset.xlsx` / `.arff`.
- **Ukuran & Keseimbangan:** **900 baris**, **7 fitur numerik**, **2 kelas seimbang** (450 *Kecimen*, 450 *Besni*).
- **7 Fitur Morfologi:**
  1. `Area` (luas piksel: 25.387 – 235.047)
  2. `MajorAxisLength` (sumbu utama: 225,63 – 997,29)
  3. `MinorAxisLength` (sumbu minor: 143,71 – 492,28)
  4. `Eccentricity` (kelonjongan: 0,3487 – 0,9621)
  5. `ConvexArea` (luas cembung: 26.139 – 278.217)
  6. `Extent` (rasio *bounding box*: 0,3799 – 0,8355)
  7. `Perimeter` (keliling: 619,07 – 2.697,75)
- **Etika & Aturan:** Bukan *toy dataset*, memenuhi batas minimal ($\ge 500$ baris, $\ge 5$ fitur), bebas data pribadi (sesuai UU PDP).

---

### Slide 6: Temuan Awal & Rencana Tahap 2
- **Temuan Eksplorasi Awal:**
  - Perbedaan skala sangat besar antar fitur (puluhan ribu pada `Area` vs $< 1$ pada `Eccentricity`/`Extent`) $\rightarrow$ wajib dilakukan **feature scaling** (`StandardScaler`) setelah *train-test split*.
  - Fitur dimensi ukuran berpotensi memiliki korelasi tinggi (*multicollinearity*) $\rightarrow$ akan dicek pada analisis korelasi.
- **Langkah Selanjutnya (Tahap 2):**
  - Membangun notebook EDA lengkap (distribusi, *boxplot* pencilan, *heatmap* korelasi, pemeriksaan duplikat) dan mendokumentasikan keputusan pra-pemrosesan.
