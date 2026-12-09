# Global Happiness Intelligence

**Implementasi Data Warehouse dan Dashboard Business Intelligence untuk Analisis Indeks Kebahagiaan Global**

## 1. Deskripsi Proyek

Global Happiness Intelligence merupakan proyek Data Warehouse dan Business Intelligence yang dikembangkan untuk menganalisis indeks kebahagiaan negara-negara di dunia berdasarkan data *World Happiness Report* dan indikator makroekonomi dari World Bank.

Proyek ini mengintegrasikan beberapa sumber data ke dalam Data Warehouse berbasis PostgreSQL. Data yang telah diolah kemudian disajikan melalui dashboard interaktif menggunakan Streamlit dan Plotly sehingga pengguna dapat melihat perbandingan, tren, serta hubungan antara indeks kebahagiaan dan faktor-faktor pendukungnya.

## 2. Tujuan Proyek

Proyek ini bertujuan untuk:

- Mengintegrasikan data World Happiness Report dan World Bank.
- Membangun Data Warehouse untuk mendukung analisis data kebahagiaan global.
- Menyediakan Data Mart untuk kebutuhan analisis berdasarkan beberapa kategori.
- Mengembangkan dashboard interaktif untuk menyajikan informasi secara visual.
- Mengevaluasi kemudahan penggunaan dashboard menggunakan metode System Usability Scale (SUS).

## 3. Sumber Data

Proyek ini menggunakan dua sumber data utama:

| Sumber Data | Keterangan |
|---|---|
| World Happiness Report | Data indeks kebahagiaan negara pada periode 2011–2025. |
| World Bank | Data indikator makroekonomi, meliputi GDP per capita, tingkat pengangguran, inflasi, dan populasi. |

Dataset World Happiness Report yang digunakan memiliki 2.116 baris dan 13 kolom. Dataset hasil integrasi memiliki 2.116 baris dan 21 kolom, dengan 2.103 baris berhasil dipetakan menggunakan kode negara ISO3.

Data yang tidak tersedia atau tidak berhasil dipetakan tetap dipertahankan sebagai nilai kosong (*NULL*) sesuai kondisi sumber data.

## 4. Proses ETL

Proses ETL dilakukan untuk mengolah dan mengintegrasikan data sebelum dimasukkan ke Data Warehouse.

Tahapan yang dilakukan meliputi:

1. **Extract:** mengambil dataset World Happiness Report dan World Bank.
2. **Transform:** melakukan pembersihan data, penyesuaian nama negara, pemetaan kode ISO3, pengolahan indikator, dan penggabungan dataset.
3. **Load:** memasukkan data hasil pengolahan ke PostgreSQL melalui tabel staging, tabel integrasi, dan tabel Data Warehouse.

Proses preprocessing dan integrasi data dilakukan menggunakan Python melalui Google Colab. Proses pemuatan dan pengelolaan database dilakukan menggunakan PostgreSQL dan pgAdmin.

## 5. Arsitektur Data Warehouse

Data Warehouse dibangun menggunakan PostgreSQL dengan nama database `dw_global_happiness`.

Struktur database terdiri dari empat schema:

- **stg_schema:** menyimpan data awal pada tahap staging.
- **int_schema:** menyimpan data hasil integrasi.
- **edw_schema:** menyimpan tabel dimensi dan tabel fakta.
- **mart_schema:** menyediakan Data Mart untuk kebutuhan analisis dashboard.

Struktur Data Warehouse menggunakan enam tabel dimensi:

- `dim_country`
- `dim_data_quality`
- `dim_date`
- `dim_happiness_band`
- `dim_income_group`
- `dim_region`

Serta empat tabel fakta:

- `fact_happiness_index`
- `fact_macroeconomics`
- `fact_public_health`
- `fact_social_governance`

Data Mart disediakan dalam empat kelompok analisis, yaitu Happiness, Governance, Macroeconomics, dan Health. Dashboard menggunakan view utama `mart_schema.vw_global_happiness_dashboard`.

## 6. Teknologi yang Digunakan

| Teknologi | Kegunaan |
|---|---|
| Python | Pemrosesan dan integrasi data |
| Google Colab | Lingkungan preprocessing dan ETL |
| Pandas dan NumPy | Pengolahan data |
| PostgreSQL | Penyimpanan Data Warehouse |
| pgAdmin | Pengelolaan database dan query SQL |
| Streamlit | Pengembangan dashboard interaktif |
| Plotly | Visualisasi data |
| GitHub | Penyimpanan kode dan dokumentasi proyek |

## 7. Fitur Dashboard

Dashboard Global Happiness Intelligence memiliki lima menu utama:

1. **Ringkasan Global:** menampilkan gambaran umum indeks kebahagiaan global.
2. **Tren Kebahagiaan:** menampilkan perubahan indeks kebahagiaan berdasarkan tahun dan negara.
3. **Ekonomi & Sosial:** menyajikan analisis indikator ekonomi dan sosial.
4. **Jelajahi Data:** menyediakan eksplorasi data berdasarkan negara dan kategori.
5. **Kualitas Data & Lineage:** menampilkan informasi kualitas data dan alur pengolahan data.

Dashboard juga menyediakan filter tahun, wilayah, kelompok pendapatan, dan negara untuk membantu pengguna melakukan eksplorasi data.

## 8. Evaluasi Dashboard Menggunakan SUS

Evaluasi dashboard dilakukan menggunakan metode *System Usability Scale* (SUS) melalui dua putaran pengujian dengan 21 responden pada setiap putaran.

Hasil pengujian menunjukkan:

| Versi Dashboard | Rata-rata Skor SUS |
|---|---:|
| V1 | 74,17 |
| V2 | 79,76 |

Terdapat peningkatan rata-rata sebesar 5,60 poin pada versi V2 dibandingkan versi V1. Hasil tersebut digunakan sebagai bahan evaluasi penyempurnaan antarmuka dashboard.

## 9. Menjalankan Dashboard

Untuk menjalankan dashboard secara lokal, pastikan Python, PostgreSQL, dan kebutuhan library telah tersedia.

Langkah menjalankan aplikasi:

1. Clone repository GitHub.
2. Masuk ke direktori proyek.
3. Buat dan aktifkan virtual environment.
4. Instal library yang dibutuhkan.
5. Siapkan koneksi ke database PostgreSQL sesuai konfigurasi pada aplikasi.
6. Jalankan dashboard menggunakan Streamlit.

Contoh perintah pada Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Pastikan database `dw_global_happiness` beserta struktur dan data yang dibutuhkan sudah tersedia sebelum menjalankan dashboard.

Konfigurasi koneksi database disimpan secara lokal dan tidak disertakan dalam repository publik. Jangan mengunggah file `.env` atau informasi kredensial database ke GitHub.

## 10. Deployment Dashboard

Dashboard dapat diakses melalui tautan berikut:

- **Dashboard V1:** https://global-happiness-dashboard.streamlit.app
- **Dashboard V2:** https://global-happiness-dashboard-v2.streamlit.app

Versi V2 merupakan versi hasil penyempurnaan berdasarkan evaluasi dashboard versi sebelumnya.

## 11. Batasan Implementasi

Beberapa proses dalam proyek masih dilakukan secara manual, terutama pelaksanaan preprocessing, pemuatan data, dan pembaruan Data Warehouse.

Orkestrasi ETL otomatis menggunakan Apache Airflow, penyimpanan cloud menggunakan AWS S3/RDS, pencatatan log terpusat, backup otomatis, dan pengujian pemulihan bencana belum diimplementasikan dalam proyek ini.

Selain itu, ketersediaan data antarnegara dan antartahun masih bergantung pada kelengkapan sumber data yang digunakan. Hasil analisis digunakan untuk melihat pola dan keterkaitan data, bukan untuk menyimpulkan hubungan sebab-akibat.

## 12. Dokumentasi Proyek

Repository ini menyediakan kode sumber dashboard, notebook preprocessing, dataset, dan dokumentasi pendukung pengembangan Data Warehouse dan Business Intelligence.

---

**Global Happiness Intelligence**  
Proyek Ujian Akhir Semester (UAS)  
Mata Kuliah Kecerdasan Bisnis  
Program Studi Teknologi Informasi  
Universitas Lambung Mangkurat
