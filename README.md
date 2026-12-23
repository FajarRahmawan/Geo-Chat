<p align="center">
  <img src="resources/geochat_about_logo.png" alt="Geo-Chat Logo" width="460">
</p>

<h1 align="center">Geo-Chat — QGIS AI Assistant</h1>

<p align="center">
  <img src="https://img.shields.io/badge/QGIS-3.22%2B%20%7C%204.x-589632?style=for-the-badge&logo=qgis&logoColor=white" alt="QGIS">
  <img src="https://img.shields.io/badge/Version-1.1.5-0284C7?style=for-the-badge" alt="Version">
  <img src="https://img.shields.io/badge/Language-ID%20%7C%20EN-0D9488?style=for-the-badge" alt="Language">
  <img src="https://img.shields.io/badge/License-GPL--2.0--or--later-F59E0B?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/Python-PyQGIS-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="PyQGIS">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/AI%20Engine-OpenCode%20%7C%209Router%20%7C%20Gemini-7C3AED?style=flat-square" alt="AI Engine">
  <img src="https://img.shields.io/badge/GeoDATA-BIG%20%7C%20BNPB%20InaRISK%20%7C%20BMKG-0D9488?style=flat-square" alt="GeoDATA">
  <img src="https://img.shields.io/badge/Kartografi-PerKa%20BIG%20No.%203%2F2016-DC2626?style=flat-square" alt="PerKa BIG">
</p>

<p align="center">
  <strong>[EN]</strong> Interactive bilingual (<strong>ID | EN</strong>) QGIS plugin powered by AI assistant <strong>Erza</strong> for <strong>PyQGIS</strong> spatial data processing, national geospatial data download (<strong>BIG</strong>, <strong>BNPB InaRISK</strong>, <strong>BMKG</strong>), and standardized <strong>PerKa BIG No. 3/2016 Village Map Layout</strong> generation with <strong>Indonesian Dual Coordinate Grid</strong>.<br><br>
  <strong>[ID]</strong> Plugin QGIS interaktif dwibahasa (<strong>ID | EN</strong>) dengan asisten AI <strong>Erza</strong> untuk otomatisasi <strong>PyQGIS</strong>, pengunduhan data geospasial nasional (<strong>BIG</strong>, <strong>BNPB InaRISK</strong>, dan <strong>BMKG</strong>), serta generator <strong>Layout Peta Desa</strong> standar <strong>PerKa BIG No. 3/2016</strong> lengkap dengan <strong>Grid Ganda Indonesia</strong>.
</p>

---

## Overview (English)

**Geo-Chat** supports **QGIS 3.22+** and **QGIS 4.x** (Qt5 & Qt6 compatible) with instant **ID | EN** language switching in the header and Settings tab:

1. **Assistant (`Erza`)**: Real-time QGIS project context awareness (CRS, canvas extent, vector/raster layers, fields), multimodal attachments (images, clipboard screenshots, PDF, DOCX, CSV, GeoJSON), persistent chat history, and one-click PyQGIS execution.
2. **PyQGIS Editor & Executor**: Dedicated Python editor with preloaded `iface`, `qgis.core`, `processing`, and internal layout/geodata helpers plus `stdout`/`stderr` output console.
3. **GeoDATA Downloader**: Download BIG base/thematic layers (DEMNAS, BATNAS, RBI Basemap, 7 KSP public categories), BNPB InaRISK disaster risk rasters, and BMKG CMAX weather radar & 30-minute lightning data directly into QGIS.
4. **Layout Generator**: Standardized **PerKa BIG No. 3/2016 Village Map Layout** (`A1`/`A0` Custom & ISO) and one-click **Indonesian Dual Map Grid** (Top/Right Geographic DMS + Bottom/Left UTM + Cross `+`).
5. **Settings & Multi-Backend**: Connect via **OpenCode HTTP Server**, **OpenCode CLI**, **9Router Direct API**, or **Google Gemini Direct API**.

- **Plugin Homepage & Repository**: [https://github.com/FajarRahmawan/Geo-Chat](https://github.com/FajarRahmawan/Geo-Chat)
- **Issue Tracker**: [https://github.com/FajarRahmawan/Geo-Chat/issues](https://github.com/FajarRahmawan/Geo-Chat/issues)

---

> [!TIP]
> **Geo-Chat** mendukung **QGIS 3.22+** hingga **QGIS 4.x** dengan pilihan bahasa **ID | EN** langsung dari tombol header maupun tab **Pengaturan / Settings**.

## Fitur Utama

### 1. Asisten AI Interaktif (**Erza**)
![Badge](https://img.shields.io/badge/Tab-Asisten-0D9488?style=flat-square)

- **Konteks Proyek QGIS Otomatis**: Membaca informasi proyek aktif secara real-time (CRS, extent canvas, skala, daftar layer vektor/raster, tipe geometri, jumlah fitur, serta daftar field atribut).
- **Lampiran Multimodal**: Mendukung lampiran gambar/screenshot (pilih file, tempel langsung dari clipboard, atau drag-and-drop) serta dokumen (`PDF`, `DOCX`, `CSV`, `TSV`, `JSON`, `GeoJSON`, `PY`, `XML`, `QML`, `SLD`, `SQL`, `PRJ`, `WKT`, `TXT`, `MD`).
- **Riwayat Percakapan Persisten**: Menyimpan hingga 100 sesi percakapan secara otomatis di profil QGIS, lengkap dengan fitur pencarian/muat ulang sesi dan mulai sesi baru.
- **Eksekusi Cepat**: Opsi **Jalankan Kode Terakhir** atau mode **Auto-Jalankan Kode** untuk mengeksekusi blok skrip PyQGIS langsung dari jawaban AI.

### 2. Editor & Eksekutor PyQGIS
![Badge](https://img.shields.io/badge/Tab-PyQGIS-2563EB?style=flat-square)

- **Ekstraksi Kode Otomatis**: Blok kode Python dari respons asisten AI otomatis diekstrak ke editor terdedikasi agar dapat diperiksa atau dimodifikasi sebelum dijalankan.
- **Namespace Siap Pakai**: Sudah memuat `iface`, `qgis.core`, `qgis.utils`, `processing`, serta modul internal Geo-Chat (`peta_desa_layout`, `indonesia_grid`, `perka_big_spec`, `big_downloader`).
- **Log Output Terpisah**: Menampilkan `stdout`, `stderr`, dan pesan error secara rapi di panel output eksekusi untuk memudahkan audit dan debugging.

### 3. Pengunduh Data Geospasial (**GeoDATA**)
![Badge](https://img.shields.io/badge/Tab-GeoDATA-059669?style=flat-square)

Mendukung pemilihan area unduhan berdasarkan **Extent Canvas Peta Saat Ini**, **Extent Layer Aktif**, atau **Seluruh Indonesia**, lengkap dengan filter atribut **WHERE** dan pemuatan layer otomatis ke QGIS.

- **Data Dasar & Tematik BIG**:
  - **Elevasi & Batimetri**: DEMNAS (GeoTIFF & Indeks Tile) serta BATNAS (GeoTIFF & Indeks Hipsografi Laut 1:500.000).
  - **Basemap**: Penambahan langsung layer **Basemap RBI (Rupabumi Indonesia)**.
  - **Katalog Tematik Publik (7 Kategori)**:
    1. Batas Wilayah (Provinsi, Kabupaten/Kota, Kecamatan, Desa, Batas Darat/Laut Negara, Panas Bumi)
    2. Kawasan Khusus & Transmigrasi (KEK, Kawasan Industri, Permukiman Kumuh, Objek Vital Nasional)
    3. Kehutanan (Kawasan Hutan, Hutan Adat, HTR, PPHD, Pelepasan Kawasan, Rawan Erosi)
    4. Perencanaan Ruang (RTR KSN, RTRW Provinsi/Kabupaten/Kota, RTRWN, RPJMN, RKP, PITTI, RTRL)
    5. Perizinan & Pertanahan
    6. Sarana & Prasarana
    7. Sumber Daya Alam & Lingkungan (Penutup Lahan, Geologi, DAS, Gambut, Rawan Bencana, Lahan Baku Sawah, Mangrove, Terumbu Karang, Patahan Aktif, dll.)
- **Data Risiko Bencana BNPB (InaRISK)**:
  - Unduh potongan raster **Indeks Bahaya**, **Indeks Kerentanan**, dan **Indeks Risiko** (Banjir, Banjir Bandang, Tanah Longsor, Gempa Bumi, Tsunami, Gunung Api, Likuefaksi, Kekeringan, Karhutla, Cuaca Ekstrem, Gelombang Ekstrem/Abrasi, Multi-Bahaya, dll.).
- **BMKG Radar Cuaca & Petir**:
  - Memuat daftar waktu pengamatan radar cuaca terbaru (**CMAX dBZ**) dalam waktu WIB, unduh citra radar tergeoreferensi, dan muat otomatis ke QGIS.
  - Opsi menyertakan data **Sambaran Petir 30 Menit Terakhir** lengkap dengan simbologi otomatis.

| Kategori Hujan (BMKG CMAX dBZ) | Indikator Warna | Rentang Reflektivitas |
| :--- | :---: | :--- |
| **Sangat Ringan** | ![#07FEF6](https://img.shields.io/badge/-5--15%20dBZ-0095FF?style=flat-square) | 5 – 15 dBZ |
| **Ringan** | ![#00C703](https://img.shields.io/badge/-20--30%20dBZ-00C703?style=flat-square) | 20 – 30 dBZ |
| **Sedang** | ![#FFC801](https://img.shields.io/badge/-35--40%20dBZ-FFC801?style=flat-square) | 35 – 40 dBZ |
| **Lebat** | ![#FF7707](https://img.shields.io/badge/-45--50%20dBZ-FF7707?style=flat-square) | 45 – 50 dBZ |
| **Sangat Lebat** | ![#C90002](https://img.shields.io/badge/-55--70%20dBZ-C90002?style=flat-square) | 55 – 70 dBZ |

> [!NOTE]
> Alamat layanan peta internal (BIG, BNPB, dan BMKG) dikelola langsung di dalam plugin. Penggunaan setiap produk data mengikuti ketentuan dan hak cipta masing-masing instansi penyedia data.

### 4. Generator Layout Peta Desa (**PerKa BIG No. 3/2016**)
![Badge](https://img.shields.io/badge/Tab-Layout-DC2626?style=flat-square)

- **Pilihan Ukuran Kertas Presisi**:
  - `A1 Custom` (660 × 520 mm — area peta 460 × 460 mm, inset 40 × 40 mm, logo 15 × 15 mm)
  - `A1 Real / ISO` (841 × 594 mm)
  - `A0 Custom Plotter` (1080 × 810 mm — area peta 750 × 750 mm, inset 100 × 100 mm, logo 25 × 25 mm)
  - `A0 Real / ISO` (1189 × 841 mm)
- **Tema Peta Desa Lengkap**: Peta Citra Desa, Peta Sarana dan Prasarana Desa, Peta Penutup / Penggunaan Lahan Desa, Peta Batas Administrasi Desa, serta tema kustom.
- **Rekomendasi Skala Otomatis**: Fitur **Cek Skala** menghitung rekomendasi skala sesuai standar PerKa BIG (`1:2.500`, `1:5.000`, `1:10.000`, `1:25.000`, atau otomatis dari extent canvas).
- **Kelengkapan Kartografi Standar**: Neatline luar/dalam, panel informasi, logo Pemda kustom, arah utara, skala batang & angka, legenda, diagram lokasi simetris 3×3 / inset + overview, sumber data, catatan, blok pengesahan, serta opsi ekspor template `.qpt`.

### 5. Grid Peta Ganda Versi Indonesia
![Badge](https://img.shields.io/badge/Kartografi-Dual%20Grid-7C3AED?style=flat-square)

Dapat diterapkan ke layout mana saja di proyek QGIS hanya dengan satu klik:
- **Sisi Atas & Kanan**: Koordinat Geografis **DMS** (`BT` / `BB` dan `LU` / `LS`) dengan garis grid biru opsional.
- **Sisi Bawah & Kiri**: Koordinat Proyeksi **UTM** (`mT` / `mU`) dengan deteksi zona UTM Indonesia otomatis.
- **Bagian Dalam Peta**: Simbol perpotongan **Cross (`+`)** dengan interval otomatis yang proporsional terhadap skala peta.

### 6. Multi-Backend Koneksi AI
![Badge](https://img.shields.io/badge/Tab-Pengaturan-475569?style=flat-square)

| Mode Koneksi | Deskripsi | Kebutuhan |
| :--- | :--- | :--- |
| **OpenCode HTTP Server** | Koneksi ke server lokal/remote OpenCode (`opencode serve`) | Server OpenCode aktif + optional Basic Auth |
| **OpenCode CLI** | Eksekusi langsung melalui executable CLI OpenCode | OpenCode CLI terpasang di sistem |
| **9Router Direct API** | Koneksi langsung ke endpoint OpenAI-compatible 9Router | Server 9Router aktif + API Key 9Router |
| **Gemini Direct API** | Koneksi langsung ke Google Gemini API (mendukung lampiran PDF biner & gambar) | Google Gemini API Key (Google AI Studio) |

Dilengkapi tombol **Refresh Model**, **Tes Koneksi**, pintasan **Login Gemini (AI Studio)**, **Login Google via OpenCode**, serta peluncur cepat **`opencode serve`**.

---

## Output & Format Data

### Tab GeoDATA

| Sumber | Tipe | Format File | Folder Output Default |
| :--- | :--- | :--- | :--- |
| **BIG — KSP Publik & Indeks** | Vektor | `.geojson` | `~/Desktop/GeoDATA/BIG/<KATEGORI>/` |
| **BIG — DEMNAS & BATNAS** | Raster | `.tif` (GeoTIFF) | `~/Desktop/GeoDATA/BIG/SUMBER_DAYA_ALAM_DAN_LINGKUNGAN/` |
| **BIG — Basemap RBI** | Tile Layer | Layer QGIS aktif | Dimuat langsung ke kanvas QGIS |
| **BNPB — InaRISK** | Raster | `.tif` (GeoTIFF) | `~/Desktop/GeoDATA/BNPB/RISIKO_BENCANA/` |
| **BMKG — Radar Cuaca** | Raster | `.png` + `.pgw` + `.prj` | `~/Desktop/GeoDATA/BMKG/RADAR_HUJAN/` |
| **BMKG — Petir (30 Menit)** | Vektor | `.geojson` | `~/Desktop/GeoDATA/BMKG/PETIR/` |

### Tab Layout

| Tipe | Output | Deskripsi |
| :--- | :--- | :--- |
| Print Layout | Layout di QGIS Project | Layout Peta Desa standar PerKa BIG No. 3/2016 siap cetak/ekspor PDF & gambar |
| Template | `*.qpt` (opsional) | Template layout QGIS yang dapat digunakan kembali pada proyek lain |

---

## Kebutuhan Sistem

- **QGIS 3.22 atau lebih baru**, atau **QGIS 4.x**
- Salah satu backend AI aktif: **OpenCode**, **9Router**, atau **Google Gemini API Key**
- Koneksi internet untuk layanan AI cloud dan pengunduhan **GeoDATA**
- *(Opsional)* Pustaka Python `pypdf` untuk ekstraksi teks PDF pada mode non-Gemini

## Instalasi

1. Unduh file `.zip` rilis terbaru dari halaman [Releases](https://github.com/FajarRahmawan/Geo-Chat/releases).
2. Buka **QGIS** → menu **Plugins** → **Manage and Install Plugins...**
3. Pilih tab **Install from ZIP** → arahkan ke file `.zip` yang sudah diunduh → klik **Install Plugin**.
4. Aktifkan plugin **Geo-Chat** dan buka melalui ikon toolbar atau menu **Plugins → Geo Chat**.

> [!IMPORTANT]
> **Keamanan & Privasi**: Seluruh komunikasi jaringan menggunakan verifikasi sertifikat TLS. API key dan kredensial hanya disimpan secara lokal di `QSettings` QGIS pada perangkat pengguna dan tidak pernah dibundel di dalam kode sumber plugin.

## Pengembang

**Fajar Rahmawan** — [PETA ALAM INDONESIA](https://www.petaalam.my.id)

Laporkan bug atau ajukan saran fitur melalui [GitHub Issues](https://github.com/FajarRahmawan/Geo-Chat/issues).

## Lisensi

Dirilis di bawah lisensi **GPL-2.0-or-later**. Lihat file [`LICENSE`](LICENSE) untuk detail lengkap.
