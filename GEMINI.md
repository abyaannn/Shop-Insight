# GEMINI.md — Aturan Proyek Capstone, Sempro & PHKM (`Project_PHKM`)

Aturan ini berlaku otomatis untuk seluruh percakapan di workspace `/Users/abyandaffiapriansyah/Desktop/Project_PHKM`.

---

## 1. Identitas Akademik, Tim & Pembagian Peran

- **Mahasiswa (Pemilik Fokus Individu):** Abyan Daffi Apriansyah (`41523010196`), Program Studi Teknik Informatika, Fakultas Ilmu Komputer, Universitas Mercu Buana, Jakarta.
- **Dosen Pembimbing:** Ibu Ida Farida *(gelar akademik & NIDN/NUPTK dilengkapi oleh mahasiswa pada Halaman Persetujuan & Pengesahan)*.
- **Dosen Pengampu Kelas Capstone:** Bapak Sabar Rudiarto, M.Kom.
- **Pejabat Resmi Template UMB/Fasilkom 2026:**
  - Rektor: `Prof. Dr. Andi Adriansyah, M.Eng.`
  - Dekan Fasilkom: `Dr. Bambang Jokonowo, S.Si., MTI`
  - Ketua Prodi TI: `Wawan Gunawan, S.Kom., M.T., M.Kom.`
- **Tim Capstone Project (3 Modul Terpadu):**
  1. **Agung Ramadany (`41523010197`)** — Klasifikasi Risiko Pembatalan (*Random Forest Tuned + Balanced*, 62 fitur pra-checkout, anti-leakage: `ROC-AUC = 0.7497`, `CV 5-Fold = 0.7697 ± 0.0199`, `Accuracy = 80.89%`, `Recall = 50.18%`, `n_train = 16.678`, `n_test = 4.170`; di notebook Colab `sklearn 1.6.1`: `ROC-AUC = 0.7494`, `Accuracy = 83.86%`, `Recall = 46.47%`).
  2. **Hisam Abdullah (`41523010201`)** — Segmentasi Profil Transaksi (*K-Means Clustering*, `K = 4`, Capping P99 + `log1p` + `StandardScaler` + PCA 2D: `Silhouette = 0.4447`, `DBI = 0.9207`, `n = 17.594`).
  3. **Abyan Daffi Apriansyah (`41523010196`)** — **Fokus Individu:** Prediksi Penjualan Mingguan Multi-Kategori Berbasis *Extreme Gradient Boosting* (*XGBoost `log1p`*) untuk Perencanaan Persediaan.

---

## 2. Judul Resmi & Batasan Ruang Lingkup

- **Judul Proposal Penelitian (Individu — siap lanjut Skripsi/TA):**
  *Pengembangan Model Prediksi Penjualan Mingguan Multi-Kategori E-Commerce Berbasis Extreme Gradient Boosting (XGBoost) untuk Perencanaan Persediaan*
- **Judul Payung Capstone Project (Kelompok):**
  *Pengembangan Model Data Science untuk Analisis Perilaku dan Prediksi Aktivitas Konsumen pada Platform E-Commerce*
- **Batasan Scope Sempro + PHKM:**
  - Fokus **1 model utama yaitu XGBoost (`XGBRegressor` dengan target `log1p`)**.
  - **Jangan** menambahkan eksperimen komparasi multi-algoritma untuk Sempro maupun PHKM; komparasi multi-algoritma dicatat hanya sebagai rencana pengembangan lanjutan pada tahap Skripsi/Tugas Akhir.

---

## 3. Kebijakan Luaran Sosialisasi Prodi TI UMB (11 Desember 2026)

Luaran akademik dibagi menjadi **3 berkas berbeda**:
1. **Proposal Penelitian (Individu — Bab I–IV):**
   - Mengacu `docs/templates/Template_Proposal_Penelitian_TI_2026.docx` (Halaman Sampul, Judul, Pernyataan, Turnitin Draft Coach™, Persetujuan, Pengesahan, Kata Pengantar, Abstrak/Abstract, Daftar Isi/Tabel/Gambar/Lampiran, Bab I–IV, Daftar Pustaka, Lampiran 1 Kartu Asistensi).
   - Berkas aktif: `docs/Proposal_Penelitian_Lengkap_BAB1_BAB4_Abyan_41523010196.docx` dan `docs/Referensi_Proposal_Abyan_APA7.ris` (dibangun lewat `docs/scripts/build_proposal_docx.py` & `docs/scripts/generate_bab3_diagrams.py`).
2. **Laporan Capstone Project (Kelompok — 1 Berkas Utuh, Bab I–V):**
   - Mengacu `docs/templates/Template_Capstone_Project_TI_2026.docx` dan `docs/templates/PPT_Perubahan_Format_Pasca_Sempro_Capstone.pptx`.
   - Menggabungkan ketiga modul tim secara utuh, memuat subbab `1.5 Analisis Permasalahan` (*Manufakturabilitas, Sustainibilitas, Karakteristik Produk*), `1.6 Skenario Pemanfaatan Produk`, *Use Case Diagram* gabungan, *Sequence Diagram* (*Boundary–Controller–Entity*), serta `4.4.1–4.4.2` (*Alternatif Solusi & Solusi yang Dipilih*).
3. **PPT Sempro (Kelompok):** Sidang Sempro dilaksanakan daring berkelompok (nilai Sempro = nilai UAS Capstone).

---

## 4. Linimasa Resmi Proyek (4 Bulan: Okt 2026 – Jan 2027, Tanpa Februari)

- **30 Okt 2026 (Okt M4):** Bimbingan 1 (judul awal *Analisis Sentimen Mobile JKN*) → pembimbing menyarankan ganti topik.
- **Nov M1–M3:** Eksplorasi topik pengganti & revisi judul.
- **27 Nov 2026 (Nov M4):** Bimbingan 2 → penetapan judul final e-commerce multi-kategori, pengumpulan & audit dataset 24 bulan, pelatihan awal XGBoost & prototipe (`src/train_models.py`, `app.py`), studi literatur.
- **9 Des 2026 (Des M2):** Bimbingan 3 → evaluasi Bab I–II (9 catatan revisi Bu Ida).
- **11 Des 2026 (Des M2):** Sosialisasi perubahan format luaran Capstone Prodi TI.
- **16 Des 2026 (Des M3):** Bimbingan 4 → peninjauan revisi Bab I–II, draf Bab III–IV, serta rencana web dashboard Laravel.
- **Des M3–M4:** Pengembangan dashboard Laravel, uji kemiripan Turnitin Draft Coach™, pemenuhan ULT Logbook (`≥5x` bimbingan), & pendaftaran Sempro.
- **7 Jan 2027 (Jan M1):** Pelaksanaan Pameran Hasil Karya Mahasiswa (**PHKM**).
- **Jan M1–M4:** Pelaksanaan Seminar Proposal (daring, tanggal tentatif menunggu jadwal Prodi), revisi pascasidang, & finalisasi Laporan Capstone.

---

## 5. Sumber Data & Angka Terverifikasi (Source of Truth)

- **Dataset Wajib:** Kaggle *Indonesia E-Commerce Sales & Shipping 2023–2025* (BakiTacos) pada workspace sebelah `../Dataset_PHKM` (`1 Des 2023 – 30 Nov 2025`, 24 bulan).
- **Dataset Terlarang:** `indonesia_umkm_ecommerce_consumer_behavior_enriched_2026.csv` **dilarang digunakan** (hasil audit forensik membuktikan data 100% sintetis/acak, ulasan bertentangan dengan kategori, timestamp tidak berurutan, serta tidak memuat kolom kuantitas & status batal).
- **Angka Empiris Wajib Sinkron (`src/train_models.py` & `data/dashboard_data.json`):**
  - Data mentah: `26.258` baris item mentah | `20.848` pesanan unik (`17.768` selesai, `2.830` batal / `13,57%`) | `38` kategori produk.
  - Audit & pembersihan: pemulihan `1.980` pesanan unik tanpa tanggal (`2.434` baris item: `1.527` Des 2024 + `907` Jul 2025) melalui kolom *Waktu Pesanan Dibuat*; penyaringan `32` kolom tambahan bermuatan PII pada berkas Sept 2024.
  - Data aktif selesai: `22.733` baris item | `44.783` unit terjual | total revenue selesai `Rp 1.045.550.734`.
  - Panel Top-10 kategori: `105` minggu kalender → `97` minggu efektif (pasca inisialisasi `lag_8`/`roll_8`) = `970` observasi (`780` latih, `190` uji; split kronologis kuantil waktu `80:20`, periode uji `2025-07-27`–`2025-11-30`, proyeksi rekursif 4 minggu `2025-12-07`–`2025-12-28`).
  - `11` fitur prediktor (`shift(1)`): `cat_id`, `month`, `week`, `lag_1`, `lag_2`, `lag_3`, `lag_4`, `lag_8`, `roll_4`, `roll_8`, `std_4`.
  - Konfigurasi `XGBRegressor`: `n_estimators=150`, `max_depth=3`, `learning_rate=0.05`, `subsample=0.85`, `colsample_bytree=0.85`, `reg_alpha=0.5`, `reg_lambda=1.5`, `random_state=42`, `objective="reg:squarederror"`.
  - Metrik evaluasi awal kronologis: `R² = 0,6471`, `MAE = 19,25`, `RMSE = 30,71`.
  - *Feature importance* teratas: `Rolling Mean 8 Minggu (30,7%)`, `Lag 1 Minggu Lalu (21,2%)`, `Rolling Mean 4 Minggu (10,1%)`, `Volatilitas / Std 4 Minggu (7,1%)`, `Lag 2 Minggu Lalu (6,6%)`, `Kategori Produk (6,5%)`.
  - Faktor pengali promo tanggal kembar (`+13%`): hari normal rata-rata `59,5` unit/hari vs hari tanggal kembar `113,04` unit/hari → `Δpromo = (6 × 59,5 + 113,04) / (7 × 59,5) − 1 ≈ 0,1285 ≈ +13%`. Rentang `safety stock`: `5%–40%`.

---

## 6. Aturan Penulisan Akademik & 9 Standar Ibu Ida Farida

1. **Sinkronisasi Angka 100%:** Setiap angka, metrik, jumlah baris, nama fitur, dan tanggal di laporan atau dashboard **wajib** cocok dengan `data/dashboard_data.json` dan `src/train_models.py`. Dilarang keras mengarang atau menebak angka.
2. **Simetri Perumusan & Tujuan:** Butir Perumusan Masalah (`1.2`) dan Tujuan Penelitian (`1.3`) wajib berpasangan **1-ke-1** (`4` butir).
3. **Tanpa "Kontribusi Individu" di Proposal Individu:** Pembagian tugas tim tidak dimasukkan ke Proposal Penelitian Individu (dimasukkan ke Laporan Capstone Kelompok).
4. **Jumlah Dataset Eksplisit di Batasan 1:** Selalu cantumkan angka populasi dan sampel lengkap (`26.258` baris item, `20.848` pesanan unik, `38` kategori, panel `970` observasi `780/190`).
5. **Penomoran Persamaan Rata Kanan:** Setiap rumus matematis wajib bernomor rata kanan seperti `(2.1)`–`(2.8)`.
6. **Tabel Polos Hitam-Putih Tanpa Warna:** Semua tabel laporan Word wajib **0 `<w:shd>`** (tanpa shading/warna latar), tanpa `<w:tblpPr>`, garis border hitam polos, dan caption tabel **tidak miring** (`Caption` tegas).
7. **Standar Referensi APA 7th & Anti-Halusinasi Sitasi:** Proposal minimal memuat `15` jurnal 5 tahun terakhir (`2022–2026`) termasuk minimal `1` jurnal UMB (*Journal Collabits* wajib memakai URL OJS aktif `https://publikasi.mercubuana.ac.id/index.php/collabits/article/view/37651` karena DOI-nya belum aktif di Crossref). Setiap tambahan referensi wajib diverifikasi hidup (`HTTP 200` / Crossref OK) sebelum ditulis.
8. **Gaya Bahasa Akademik Natural:** Hindari pola AI mencolok—gunakan **0 em-dash (`—`)** di prosa laporan Word, hindari kalimat bombastis seperti brosur, dan jaga agar setiap subbab mudah dipahami dan dipertanggungjawabkan secara lisan saat sidang.
9. **Integritas Pipeline ML:** Seluruh fitur `lag`/`rolling` wajib digeser (`shift(1)`), pemisahan wajib kronologis tanpa pengacakan, dan kolom PII wajib disaring sebelum pemodelan atau ekspor JSON.

---

## 7. Arsitektur Target Aplikasi Web PHKM (**Shop Insight** — Laravel, Target 7 Jan 2027)

- **Nama Resmi Brand/Website:** **Shop Insight** *(pastikan tidak menggunakan typo "Shop Inside" atau nama lama "E-Com Analytics" pada aplikasi web Laravel)*.
- **Prototipe Awal (Tetap Dipertahankan sebagai Referensi):** `app.py` (Streamlit) dan `web_static/` (HTML/CSS/JS).
- **Target Produksi PHKM:** 1 aplikasi **Laravel MVC modular** (`web_laravel/`) untuk platform **Shop Insight** yang membaca keluaran pipeline Python (`data/dashboard_data.json` dan/atau SQLite/MySQL Laravel) dengan controller terpisah agar batas kontribusi individu terlihat jelas:
  - `OverviewController` — Ringkasan Eksekutif & Audit Data/PII 24 bulan
  - `CancellationController` — Modul 1 (Agung Ramadany: Random Forest)
  - `SegmentationController` — Modul 2 (Hisam Abdullah: K-Means)
  - `ForecastController` — **Modul 3 (Fokus Individu Abyan: XGBoost 10 kategori, proyeksi 4 minggu, kalkulator restok safety stock 5%–40% + promo +13%, feature importance)**
- **Prinsip Kode Laravel:** Kode bersih, modular, mudah dipahami baris demi baris saat demo/sidang (hindari file raksasa satu halaman dan teks pemasaran AI).
- **Toolchain Terpasang:** `PHP 8.3`, `Composer`, `Node v22 / npm`, `Python 3.12` (`.venv` untuk `xgboost`/`pandas`/`scikit-learn` dan system Python `PIL`/`matplotlib`).

---

## 8. Peta Berkas Utama

- `src/train_models.py` — Pipeline pelatihan 3 model + generator `data/dashboard_data.json` & `web_static/data.js`.
- `data/dashboard_data.json` — Kontrak data utama (*source of truth*) untuk dashboard & laporan.
- `docs/templates/` — Template resmi Prodi TI UMB 2026 (`Proposal`, `Capstone`, `PPT Perubahan Format`, `Catatan Sosialisasi`).
- `docs/scripts/generate_bab3_diagrams.py` & `docs/scripts/build_proposal_docx.py` — Skrip pembangkit diagram 300 DPI (`docs/diagrams/`) serta dokumen `.docx` + `.ris` Proposal Penelitian (`docs/`).
- **Notebook Final Tim (`notebooks/`):**
  - `notebooks/XGBoost_Penjualan.ipynb` — Notebook final Modul 3 (Abyan Daffi Apriansyah, `41523010196`): eksperimen individu XGBoost, audit PII/tanggal, anti-data-leakage, dan kalkulator restok (Google Colab: `https://colab.research.google.com/drive/1rrS8mqCvx4oVinchbno6t6U0rtpj-eGs`).
  - `notebooks/Klasifikasi risiko pembatalan.ipynb` — Notebook final Modul 1 (Agung Ramadany, `41523010197`): Random Forest 62 fitur pra-checkout, audit data leakage, perbandingan Baseline / SMOTE / Tuned + Balanced, serta Stratified 5-Fold CV.
  - `notebooks/K-Means.ipynb` — Notebook final Modul 2 (Hisam Abdullah, `41523010201`): K-Means `K = 4`, capping outlier persentil ke-99, `log1p + StandardScaler`, evaluasi multi-metrik `K = 2..10`, serta proyeksi PCA 2D.
- `.agents/skills/` — Skill `proposal-docx-workflow`, `xgboost-pipeline-eval`, dan `sidang-simulator`.
