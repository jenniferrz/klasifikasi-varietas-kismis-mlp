# PROPOSAL SINGKAT PROYEK MACHINE LEARNING (TAHAP 1)

**Judul Studi Kasus:**  
Klasifikasi Varietas Kismis (*Kecimen* dan *Besni*) Berdasarkan Fitur Morfologi Menggunakan Algoritma *Multilayer Perceptron* (MLP)

**Mata Kuliah:** Machine Learning (Project-Based Learning / PjBL)  
**Dosen Pengampu:** Marisha Pertiwi, S.Tr.Kom., M.Kom.

---

## Identitas Kelompok

| Aspek | Keterangan |
| :--- | :--- |
| **Kelas** | `[Isi Kelas, misal: TI-4A]` |
| **Nomor Kelompok** | `[Isi Nomor Kelompok]` |
| **Nama Kelompok** | **Kelompok Melati** |
| **Ketua Kelompok** | `[Nama Ketua]` — `[NIM]` |
| **Anggota 2** | `[Nama Anggota 2]` — `[NIM]` |
| **Anggota 3** | `[Nama Anggota 3]` — `[NIM]` |
| **Metode Utama** | *Artificial Neural Network* — *Multilayer Perceptron* (MLP) dengan *Backpropagation* |
| **Metode Pembanding (*Baseline*)** | *Logistic Regression* |
| **Jenis Tugas** | *Supervised Learning* — Klasifikasi Biner |

---

## 1. Pendahuluan

### 1.1 Latar Belakang
Kismis merupakan salah satu komoditas pangan olahan anggur kering yang memiliki nilai ekonomi tinggi, terutama varietas *Kecimen* dan *Besni* yang banyak dibudidayakan di Turki. Kedua varietas ini memiliki karakteristik fisik dan morfologi yang memengaruhi mutu, preferensi konsumen, serta harga jual di pasar. Dalam industri pengolahan dan pengemasan hasil pertanian, pemilahan (*sorting*) varietas kismis secara manual oleh tenaga manusia memiliki keterbatasan berupa subjektivitas pengamatan, kelelahan visual, inkonsistensi hasil, dan kecepatan produksi yang terbatas.

Seiring berkembangnya teknologi visi komputer (*computer vision*) dan pembelajaran mesin (*machine learning*), karakteristik fisik biji kismis dapat diekstraksi secara otomatis menjadi fitur morfologi kuantitatif (seperti luas area, keliling, panjang sumbu utama/minor, serta eksentrisitas). Data morfologi tersebut memungkinkan sistem cerdas melakukan klasifikasi varietas kismis secara objektif, cepat, dan konsisten. Pada proyek ini, **Kelompok Melati** mengimplementasikan algoritma ***Multilayer Perceptron* (MLP)** untuk mengklasifikasikan varietas kismis *Kecimen* dan *Besni* berdasarkan 7 fitur morfologi, dengan ***Logistic Regression*** sebagai model pembanding (*baseline*).

### 1.2 Rumusan Masalah
Berdasarkan latar belakang tersebut, rumusan masalah dalam proyek ini adalah sebagai berikut:
1. Bagaimana membangun model klasifikasi biner berbasis algoritma *Multilayer Perceptron* (MLP) untuk membedakan varietas kismis *Kecimen* dan *Besni* menggunakan 7 fitur morfologi?
2. Bagaimana pengaruh tahapan pra-pemrosesan data (khususnya penskalaan fitur tanpa *data leakage*) dan penyetelan hiperparameter (*hyperparameter tuning*) terhadap kinerja model MLP?
3. Bagaimana perbandingan performa model utama MLP terhadap model pembanding *Logistic Regression* berdasarkan metrik evaluasi klasifikasi yang objektif?

### 1.3 Tujuan Proyek dan Pihak yang Membutuhkan
**Tujuan Proyek:**
1. Mengimplementasikan alur kerja *machine learning* secara sistematis dan *reproducible* (`RANDOM_STATE = 42`) mulai dari eksplorasi data, pra-pemrosesan, pemodelan MLP dan *Logistic Regression*, hingga evaluasi dan interpretasi hasil.
2. Menganalisis karakteristik fitur morfologi yang paling berkontribusi dalam membedakan varietas *Kecimen* dan *Besni*, serta mengidentifikasi keterbatasan model.
3. Menghasilkan purwarupa aplikasi web interaktif berbasis **Streamlit** (`app.py`) sebagai nilai tambah untuk mendemonstrasikan prediksi varietas kismis secara langsung.

**Pihak yang Membutuhkan Hasil:**
- **Industri Pengolahan & Sortir Pangan:** Sebagai landasan sistem otomatisasi pemilahan mutu dan varietas kismis berbasis ekstraksi fitur citra.
- **Pelaku Agribisnis & Kontrol Kualitas (*Quality Control*):** Untuk meningkatkan konsistensi *grading* dan efisiensi biaya operasional.
- **Peneliti & Mahasiswa Bidang *Precision Agriculture*:** Sebagai studi referensi penerapan *neural network* pada data morfologi biji-bijian/buah kering.

### 1.4 Metrik Keberhasilan
Sesuai panduan tugas klasifikasi biner, keberhasilan proyek tidak hanya diukur dari tingginya akurasi, melainkan dari kebenaran proses (bebas *data leakage*) dan kelengkapan evaluasi menggunakan metrik:
- **Akurasi (*Accuracy*):** Proporsi prediksi benar terhadap keseluruhan data uji (sesuai karena distribusi kelas seimbang 50:50).
- **Presisi (*Precision*), *Recall*, dan *F1-Score*:** Mengukur ketepatan dan kelengkapan prediksi pada masing-masing kelas (*Kecimen* dan *Besni*).
- ***Confusion Matrix*:** Memetakan jumlah *True Positive*, *True Negative*, *False Positive*, dan *False Negative* untuk analisis kesalahan (*error analysis*).
- **ROC-AUC:** Mengukur kemampuan pemisahan probabilistik model di berbagai ambang batas (*threshold*).

---

## 2. Justifikasi Pemilihan Metode dan Studi Pustaka Awal

### 2.1 Metode Utama: *Multilayer Perceptron* (MLP)
*Multilayer Perceptron* (MLP) merupakan arsitektur *Artificial Neural Network* (ANN) bertipe *feedforward* yang terdiri atas lapisan masukan (*input layer*), satu atau lebih lapisan tersembunyi (*hidden layer*), dan lapisan keluaran (*output layer*). Setiap neuron pada lapisan tersembunyi menghitung kombinasi linear dari masukan berbobot yang kemudian dilewatkan ke fungsi aktivasi non-linear (seperti ReLU atau Tanh). Pelatihan MLP dilakukan menggunakan algoritma ***Backpropagation*** (Rumelhart, Hinton, & Williams, 1986) untuk memperbarui bobot jaringan melalui minimasi fungsi kerugian (*loss function*, seperti *binary cross-entropy*) menggunakan metode optimasi berbasis gradien.

**Alasan Pemilihan MLP:**
- Fitur morfologi kismis seluruhnya bertipe numerik kontinu dan berpotensi memiliki batas keputusan (*decision boundary*) yang non-linear akibat interaksi antar dimensi ukuran dan bentuk. MLP mampu mempelajari representasi non-linear tersebut secara fleksibel.
- Sesuai aturan proyek, MLP dipilih sebagai metode utama yang unik bagi Kelompok Melati dan diimplementasikan menggunakan pustaka `scikit-learn` (`MLPClassifier`) (Pedregosa et al., 2011), disertai pemahaman mendalam atas asumsi dan hiperparameternya (jumlah *hidden layer*, jumlah neuron, fungsi aktivasi, *learning rate*, dan parameter regularisasi $\alpha$).

### 2.2 Metode Pembanding (*Baseline*): *Logistic Regression*
*Logistic Regression* digunakan sebagai model *baseline* karena merupakan metode klasifikasi linear yang sederhana, cepat, dan mudah diinterpretasikan koefisiennya. Perbandingan antara *Logistic Regression* (linear) dan *MLP* (non-linear) memungkinkan kelompok mengevaluasi apakah kompleksitas jaringan saraf tiruan benar-benar memberikan peningkatan performa yang signifikan dibandingkan pemisah linear sederhana pada *Raisin Dataset*.

### 2.3 Studi Pustaka Awal
Penelitian acuan utama yang memperkenalkan *Raisin Dataset* dilakukan oleh **Cinar, Koklu, dan Tasdemir (2020)** berjudul *"Classification of Raisin Grains Using Machine Vision and Artificial Intelligence Methods"*. Pada studi tersebut, citra dari 900 butir kismis (masing-masing 450 varietas *Kecimen* dan 450 *Besni*) diakuisisi menggunakan sistem *Computer Vision System* (CVS), lalu diekstraksi menjadi 7 fitur morfologi dan diklasifikasikan menggunakan *Logistic Regression* (LR), *Multilayer Perceptron* (MLP), dan *Support Vector Machine* (SVM). Studi tersebut menunjukkan bahwa fitur morfologi citra efektif digunakan sebagai masukan algoritma klasifikasi pembelajaran mesin untuk membedakan kedua varietas kismis.

---

## 3. Deskripsi dan Eksplorasi Awal Data

### 3.1 Identitas, Sumber, dan Kepatuhan Etika Dataset
- **Nama Dataset:** *Raisin Dataset*
- **Sumber Resmi:** Publikasi ilmiah Cinar, Koklu, & Tasdemir (2020), tersedia melalui repositori dataset Murat Koklu (`https://www.muratkoklu.com/datasets/`) dan UCI Machine Learning Repository.
- **File Lokal dalam Workspace:** `Dataset/Raisin_Dataset.xlsx`, `Dataset/Raisin_Dataset.arff`, dan `Dataset/Raisin_Dataset.txt`.
- **Tanggal Akses Lokal:** 10 Desember 2026 (tersedia langsung pada direktori proyek).
- **Lisensi / Ketentuan Penggunaan:** Terbuka untuk keperluan akademik dan penelitian dengan kewajiban sitasi terhadap publikasi Cinar et al. (2020).
- **Kepatuhan Aturan Panduan:**
  1. Merupakan data nyata hasil akuisisi sistem visi komputer (bukan *toy dataset* bawaan pustaka seperti Iris atau Titanic).
  2. Berjumlah **900 baris** dan **7 fitur** (memenuhi syarat minimal $\ge 500$ baris dan $\ge 5$ fitur).
  3. **Etika Data (UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi):** Dataset hanya berisi pengukuran fisik/morfologi butir kismis dan tidak memuat identitas pribadi maupun data sensitif apa pun.

### 3.2 *Data Dictionary* Awal dan Statistik Ringkas
Berdasarkan pemeriksaan awal terhadap struktur file dataset lokal (`Dataset/Raisin_Dataset.arff` / `.xlsx`), dataset terdiri dari 900 sampel dengan distribusi kelas seimbang sempurna (**450 *Kecimen*** dan **450 *Besni***), tanpa nilai hilang (*missing value*) pada struktur atributnya.

| No | Nama Atribut | Tipe Data | Peran | Deskripsi Fitur | Rentang Nilai (Min – Maks) | Rata-rata (*Mean*) |
| :-: | :--- | :--- | :--- | :--- | :--- | :-: |
| 1 | `Area` | Numerik (Integer) | Fitur | Jumlah piksel di dalam batas wilayah butir kismis (menggambarkan luas penampang). | 25.387 – 235.047 | 87.804,13 |
| 2 | `MajorAxisLength` | Numerik (Real) | Fitur | Panjang sumbu utama (garis terpanjang yang dapat ditarik melintasi butir kismis). | 225,63 – 997,29 | 430,93 |
| 3 | `MinorAxisLength` | Numerik (Real) | Fitur | Panjang sumbu minor (garis terpendek yang tegak lurus terhadap sumbu utama). | 143,71 – 492,28 | 254,49 |
| 4 | `Eccentricity` | Numerik (Real) | Fitur | Ukuran kelonjongan elips yang memiliki momen sama dengan bentuk kismis (nilai mendekati 1 semakin lonjong). | 0,3487 – 0,9621 | 0,7815 |
| 5 | `ConvexArea` | Numerik (Integer) | Fitur | Jumlah piksel pada poligon cembung terkecil (*convex hull*) yang melingkupi kismis. | 26.139 – 278.217 | 91.186,09 |
| 6 | `Extent` | Numerik (Real) | Fitur | Rasio antara luas area kismis terhadap total piksel pada kotak pembatas (*bounding box*). | 0,3799 – 0,8355 | 0,6995 |
| 7 | `Perimeter` | Numerik (Real) | Fitur | Panjang keliling batas luar butir kismis dalam satuan piksel. | 619,07 – 2.697,75 | 1.165,91 |
| 8 | `Class` | Kategorikal (Biner) | Target | Varietas kismis: `Kecimen` (450 sampel) dan `Besni` (450 sampel). | `{Kecimen, Besni}` | — |

### 3.3 Temuan Awal dan Implikasi Tahap Berikutnya
1. **Perbedaan Skala Ekstrem Antar Fitur:** Fitur `Area` dan `ConvexArea` memiliki skala puluhan hingga ratusan ribu ($25.387 - 278.217$), sedangkan `Eccentricity` dan `Extent` berada di rentang $0,35 - 0,96$. Oleh karena itu, pada Tahap 2 dan 3 wajib diterapkan **penskalaan fitur** (misalnya `StandardScaler`) yang di-*fit* hanya pada data latih untuk mencegah *data leakage*, agar algoritma berbasis gradien seperti MLP dan *Logistic Regression* dapat konvergen dengan baik.
2. **Potensi Korelasi Tinggi Antar Fitur Ukuran:** Fitur `Area`, `ConvexArea`, `Perimeter`, `MajorAxisLength`, dan `MinorAxisLength` secara geometris saling berkaitan erat. Analisis korelasi, distribusi, serta deteksi pencilan (*outlier*) akan dilakukan secara menyeluruh pada **Tahap 2 (EDA dan Pra-pemrosesan)**.

---

## 4. Rencana Tahapan Kerja dan Pembagian Tugas Awal

| Tahap | Kegiatan Utama | Luaran yang Ditargetkan |
| :---: | :--- | :--- |
| **1** | Perumusan masalah, studi pustaka, eksplorasi awal data | Proposal singkat (dokumen ini) & materi presentasi singkat |
| **2** | EDA menyeluruh & perancangan pra-pemrosesan (tanpa *data leakage*) | Notebook EDA & catatan keputusan pra-pemrosesan |
| **3** | Pelatihan MLP & *baseline* Logistic Regression, *tuning* hiperparameter, evaluasi | Notebook pemodelan (`RANDOM_STATE = 42`) & tabel evaluasi |
| **4** | Analisis kesalahan, penyusunan laporan akhir (12–20 halaman), Lampiran AI | Draf laporan lengkap & perbaikan atas umpan balik |
| **5** | Pengembangan aplikasi web Streamlit (`app.py`), finalisasi repositori, & presentasi | Seluruh luaran akhir & demo model langsung |

**Rencana Pembagian Tugas (Kelompok Melati):**
- `[Nama Ketua]` (`[NIM]`): Koordinasi proyek, perumusan masalah, pemodelan MLP & *tuning*, finalisasi laporan & presentasi.
- `[Nama Anggota 2]` (`[NIM]`): Eksplorasi data (EDA), visualisasi, pra-pemrosesan data, dan penyusunan *data dictionary*.
- `[Nama Anggota 3]` (`[NIM]`): Implementasi *baseline* Logistic Regression, evaluasi metrik, pengembangan demo Streamlit (`app.py`), serta dokumentasi AI & repositori.

---

## Daftar Pustaka

Cinar, I., Koklu, M., & Tasdemir, S. (2020). Classification of raisin grains using machine vision and artificial intelligence methods. *Gazi Journal of Engineering Sciences*, 6(3), 200–209. https://doi.org/10.30855/gmbd.2020.03.03

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.

Rumelhart, D. E., Hinton, G. E., & Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature*, 323(6088), 533–536. https://doi.org/10.1038/323533a0
