# mona-capstone-db16-g003
MONA (Money Organizer &amp; Navigation Assistant) capstone project (Team DB16-G003): personal finance data cleaning, 50/30/20 budget analysis &amp; dashboard.

# Proyek Analisis Data: MONA (Money Organizer & Navigation Assistant)

Repositori proyek *capstone* **MONA (Money Organizer & Navigation Assistant)** untuk pembersihan data keuangan personal, evaluasi anggaran berbasis aturan **50/30/20**, deteksi pengeluaran berfrekuensi tinggi (*bocor halus* / *latte factor*), serta analisis arus kas dan proyeksi pengeluaran bulanan[cite: 4].

- **Tim:** DB16-G003[cite: 4]
- **Dataset Mentah:** BudgetWise Personal Finance Dataset (`budgetwise_finance_dataset.csv`)[Buka di Kaggle](https://www.kaggle.com/datasets/mohammedarfathr/budgetwise-personal-finance-dataset?select=budgetwise_finance_dataset.csv)
- **Google Colab Notebook:** [Buka di Google Colab](https://colab.research.google.com/drive/1PkS-5ZHtSUq8ee7uOZj9zEOMRSibQE-O#scrollTo=7WQdnn3e15SZ)
- **Periode Data:** Januari 2021 – Desember 2024[cite: 4]

---

## Problem Statement & Pertanyaan Bisnis

### 1. Problem Statement (5W+1H & SMART)
- **What & Why:** Individu (khususnya Mahasiswa dan perantau Muda) sering kesulitan mengendalikan arus kas bulanan akibat akumulasi pengeluaran kecil berfrekuensi tinggi (*bocor halus* / *latte factor*) serta pencatatan keuangan yang pasif tanpa evaluasi standar anggaran **50/30/20**[cite: 4].
- **Who, Where & When:** Transaksi keuangan personal lintas kategori dan metode pembayaran (`UPI`, `Card`, `Cash`, `Bank Transfer`) pada periode **2021–2024**, terutama saat akhir pekan (*weekend*) dan periode gajian (*payday*)[cite: 4].
- **How (SMART Goal):** Mengolah dan membersihkan dataset `budgetwise_finance_dataset.csv` menggunakan Python (`pandas`) menjadi data siap analisis untuk mengukur rasio **50/30/20**, *Saving Rate*, *Net Cashflow*, pola *bocor halus*, dan proyeksi pengeluaran bulanan[cite: 4].

### 2. Pertanyaan Bisnis (Rumusan Masalah)
1. **Evaluasi Aturan 50/30/20 & *Saving Rate*:** Bagaimana proporsi aktual pengeluaran dibandingkan dengan standar ideal 50/30/20 (*Needs*, *Wants*, *Savings*), serta bagaimana kondisi *Saving Rate* dan *Net Cashflow* sepanjang periode transaksi[cite: 4]?
2. **Deteksi *"Bocor Halus"* & Pola Waktu:** Kategori pengeluaran dan metode pembayaran (`payment_mode`) mana yang paling sering memicu *bocor halus* (nominal kecil, frekuensi tinggi), serta apakah terjadi lonjakan pengeluaran pada akhir pekan (*weekend*) atau periode gajian (*payday*)[cite: 4]?
3. **Tren Arus Kas & Proyeksi:** Bagaimana tren pergerakan pemasukan dan pengeluaran bulanan dari 2021 hingga 2024, serta berapa estimasi pengeluaran bulan berikutnya berdasarkan tren historis[cite: 4]?

---

## Ringkasan Data Wrangling & Feature Engineering

Dataset awal (`budgetwise_finance_dataset.csv`, **15.900 baris**, **9 kolom**) dibersihkan dan diperkaya melalui tahapan berikut[cite: 4]:

1. **Penghapusan Duplikasi & Kolom Tidak Relevan:** Menghapus **900 baris duplikat penuh** (sebelum menghapus ID) serta menghapus kolom `transaction_id`, `user_id`, dan `notes`[cite: 4].
2. **Standardisasi Format Teks, Tanggal, & Nominal:**
   - Menyeragamkan `transaction_type`, `category`, `payment_mode`, dan `location` serta memperbaiki *typo* dan singkatan[cite: 4].
   - Mengonversi 4 format tanggal campuran (`YYYY-MM-DD`, `MM/DD/YYYY`, `DD-MM-YY`, `DD-MM-YYYY`) menjadi `datetime64`[cite: 4].
   - Membersihkan awalan `Rs.` terlebih dahulu (agar titik tidak terbaca sebagai desimal) dan simbol mata uang lain (`₹`, `$`, `INR`) pada `amount` menjadi `float`[cite: 4].
3. **Penanganan *Missing Values* & *Inaccurate Values*:**
   - Menghapus baris dengan `date` atau `amount` kosong, lalu mengisi nilai kosong pada `category` dengan `'Others'` serta `payment_mode` dan `location` dengan `'Unknown'`[cite: 4].
   - Meng-absolutkan nilai negatif pada `amount`, menghapus nilai `0`, serta menghapus *outlier dummy* ekstrem (`999.999` dan `999.999.999`)[cite: 4].
4. **Feature Engineering:**
   - `budget_group`: Mengelompokkan transaksi menjadi `Income` (diprioritaskan lebih dulu untuk `transaction_type == 'Income'`), `Needs`, `Wants`, dan `Savings`[cite: 4].
   - `year_month`, `day_name`, `is_weekend` (`dayofweek >= 5`), dan `is_payday_period` (`day <= 5` atau `day >= 25`)[cite: 4].

**Hasil Dataset Bersih (`mona_budgetwise_cleaned.csv`):**
- **Jumlah baris:** 14.040 (11.903 `Expense` dan 2.137 `Income`)[cite: 4]
- **Jumlah kolom:** 11[cite: 4]
- **Missing values:** 0 di seluruh kolom[cite: 4]

---

## Isi Repositori

- `budgetwise_finance_dataset.csv` — Dataset keuangan personal mentah ([Raw URL GitHub](https://raw.githubusercontent.com/hannahm-04/mona-capstone-db16-g003/main/budgetwise_finance_dataset.csv))
- `mona_budgetwise_cleaned.csv` — Dataset hasil pembersihan dan *feature engineering* ([Raw URL GitHub](https://raw.githubusercontent.com/hannahm-04/mona-capstone-db16-g003/main/mona_budgetwise_cleaned.csv))[cite: 3, 4]
- `DB16_G003_Data_Preprocessing_&_Cleaning.ipynb` — *Notebook* proses *data wrangling* & *feature engineering*[cite: 3, 4]
- `requirements.txt` — Daftar *library* Python yang digunakan[cite: 3]
- `README.md` — Dokumentasi proyek[cite: 2]

---

## Cara Menjalankan

1. *Clone* repositori ini:
   ```bash
   git clone [https://github.com/hannahm-04/mona-capstone-db16-g003.git](https://github.com/hannahm-04/mona-capstone-db16-g003.git)
   cd mona-capstone-db16-g003
