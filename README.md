# Proyek Analisis Data: MONA (Money Organizer & Navigation Assistant)

Repositori proyek *capstone* **MONA (Money Organizer & Navigation Assistant)** untuk pembersihan data keuangan personal, evaluasi anggaran berbasis aturan **50/30/20**, deteksi pengeluaran berfrekuensi tinggi (*bocor halus* / *latte factor*), serta analisis arus kas dan proyeksi pengeluaran bulanan.

## Anggota Tim (`DB16-G003`)
- **Hanna Hanifa Maulidina** (`B26B16D007`)
- **Hafiyyan Faza Pratama** (`B26B16D012`)
- **Johanes Rafael** (`B26B16D013`)

## Tautan Proyek
- **Project Plan:** [Link Dokumen Project Plan](https://docs.google.com/document/d/1-V2IcCWP_V0CRHmncvLYycoUwHaQCAHK/edit)
- **Dataset Mentah:** BudgetWise Personal Finance Dataset (`budgetwise_finance_dataset.csv`) — [Buka di Kaggle](https://www.kaggle.com/datasets/mohammedarfathr/budgetwise-personal-finance-dataset?select=budgetwise_finance_dataset.csv)
- **Google Colab Notebook:** [Buka di Google Colab](https://colab.research.google.com/drive/1PkS-5ZHtSUq8ee7uOZj9zEOMRSibQE-O)
- **Streamlit Dashboard:** [Link Streamlit](https://mona-capstone-db16-g003-f2udqnthwbqxhlfggvpjnr.streamlit.app/)
- **Presentasi (PPT):** [Buka di Canva](https://canva.link/j8u12p3vskiihl1)
- **Video Presentasi:** [Link Video Presentasi](https://youtu.be/c8sEScxbRMQ)
- **Tutorial Penggunaan Produk:** [Link Dokumen Penggunaan Produk](https://docs.google.com/document/d/17Zc9rRxJbmqlTyez_N8s9gX3xkyEs3_CNi6crbfl2wE/edit?usp=sharing)
- **Project Brief:** [Link Dokumen Project Brief](https://docs.google.com/document/d/121JkU9l3--ZwPEio7ah54OAMssX_XVCO/edit?usp=sharing&ouid=117303521817465807133&rtpof=true&sd=true)
---

## Fitur Utama
- **Data Cleaning & Feature Engineering:** Standardisasi kategori, metode pembayaran, lokasi, parsing format tanggal campuran, pembersihan nominal, penghapusan duplikat/outlier, serta pemetaan kelompok `Needs`, `Wants`, `Savings`, akhir pekan, dan periode gajian.
- **Analisis & Visualisasi (Colab & Streamlit):**
  - KPI utama (*Total Income*, *Total Expense*, *Net Cashflow*, *Saving Rate*)
  - Perbandingan proporsi aktual terhadap target **50/30/20**
  - Frekuensi vs nominal transaksi, metode pembayaran, serta pola *weekday/weekend* dan *payday*
  - Tren arus kas bulanan
  - Ringkasan interpretasi, simulasi pemangkasan kategori teratas, dan rekomendasi berbahasa baku
- **Dokumentasi Perencanaan:** *Project Plan* tim tersedia pada berkas PDF di repositori.

---

## Problem Statement & Pertanyaan Bisnis

### 1. Problem Statement (5W+1H & SMART)
- **What & Why:** Individu (khususnya mahasiswa dan perantau muda) sering kesulitan mengendalikan arus kas bulanan akibat akumulasi pengeluaran kecil berfrekuensi tinggi (*bocor halus* / *latte factor*) serta pencatatan keuangan yang pasif tanpa evaluasi standar anggaran **50/30/20**.
- **Who, Where & When:** Transaksi keuangan personal lintas kategori dan metode pembayaran (`UPI`, `Card`, `Cash`, `Bank Transfer`) pada periode **2021–2024**, terutama saat akhir pekan (*weekend*) dan periode gajian (*payday*).
- **How (SMART Goal):** Mengolah dan membersihkan dataset `budgetwise_finance_dataset.csv` menggunakan Python (`pandas`) menjadi data siap analisis untuk mengukur rasio **50/30/20**, *Saving Rate*, *Net Cashflow*, pola *bocor halus*, dan proyeksi pengeluaran bulanan.

### 2. Pertanyaan Bisnis (Rumusan Masalah)
1. **Evaluasi Aturan 50/30/20 & *Saving Rate*:** Bagaimana proporsi aktual pengeluaran dibandingkan dengan standar ideal 50/30/20 (*Needs*, *Wants*, *Savings*), serta bagaimana kondisi *Saving Rate* dan *Net Cashflow* sepanjang periode transaksi?
2. **Deteksi *"Bocor Halus"* & Pola Waktu:** Kategori pengeluaran dan metode pembayaran (`payment_mode`) mana yang paling sering memicu *bocor halus* (nominal kecil, frekuensi tinggi), serta apakah terjadi lonjakan pengeluaran pada akhir pekan (*weekend*) atau periode gajian (*payday*)?
3. **Tren Arus Kas & Proyeksi:** Bagaimana tren pergerakan pemasukan dan pengeluaran bulanan dari 2021 hingga 2024, serta berapa estimasi pengeluaran bulan berikutnya berdasarkan tren historis?

---

## Struktur Repositori
- `.devcontainer/` — Konfigurasi lingkungan pengembangan kontainer
- `.gitignore` — Aturan pengecualian berkas Git
- `DB16-G003 Tutorial Penggunaan ...` — Dokumen panduan penggunaan dashboard MONA
- `DB16_G003_Data_Preprocessing_*.ipynb` — Notebook Google Colab (*cleaning*, EDA, dan rekomendasi)
- `Presentasi_MONA_DB16-G003.pdf` — Materi presentasi *capstone*
- `Project Brief - DB16-G003.pdf` — Dokumen ringkasan proyek *capstone*
- `Project Plan - DB16G003.pdf` — Dokumen rencana proyek *capstone*
- `README.md` — Dokumentasi utama repositori
- `app.py` — Aplikasi dashboard interaktif Streamlit
- `budgetwise_finance_dataset.csv` — Dataset mentah transaksi keuangan (Kaggle: *BudgetWise Personal Finance Dataset*)
- `mona_budgetwise_cleaned.csv` — Hasil dataset yang telah dibersihkan
- `requirements.txt` — Daftar dependensi Python untuk menjalankan aplikasi
---

## Cara Menjalankan

1. *Clone* repositori ini:
   ```bash
   git clone https://github.com/hannahm-04/mona-capstone-db16-g003.git
   cd mona-capstone-db16-g003
