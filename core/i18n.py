# -*- coding: utf-8 -*-
"""Bilingual localization dictionary (ID | EN) for Geo-Chat UI."""

from typing import Dict

LANG_ID = "id"
LANG_EN = "en"

TEXTS: Dict[str, Dict[str, str]] = {
    LANG_ID: {
        "status_ready": "Siap",
        "status_ready_dot": "Siap.",
        "lang_tooltip": "Pilih bahasa antarmuka (Indonesia / English)",
        "tab_chat": "Asisten",
        "tab_code": "PyQGIS",
        "tab_geodata": "GeoDATA",
        "tab_layout": "Layout",
        "tab_settings": "Pengaturan",
        "tab_about": "About",
        "hist_label": "Histori:",
        "hist_delete": "Hapus",
        "hist_delete_tip": "Hapus percakapan yang dipilih dari histori",
        "hist_current": "+ Percakapan Saat Ini",
        "hist_untitled": "Percakapan",
        "hist_loaded": "Histori dimuat: {title}",
        "hist_deleted": "Histori percakapan dihapus.",
        "cb_context": "Proyek QGIS",
        "cb_autorun": "Auto-Jalankan Kode",
        "cb_autorun_tip": (
            "Jika dicentang, blok kode Python dari AI langsung dieksekusi."
        ),
        "attach_tip": (
            "Lampirkan gambar, screenshot clipboard, atau dokumen "
            "(PDF, DOCX, CSV, JSON, dll.)"
        ),
        "btn_run_last": "Jalankan Kode Terakhir",
        "btn_new_session": "Sesi Baru",
        "btn_new_session_tip": (
            "Simpan histori saat ini dan mulai sesi percakapan baru"
        ),
        "btn_send": "Kirim",
        "speaker_me": "Saya",
        "speaker_error": "Error",
        "speaker_info": "Info",
        "speaker_exec_ok": "Eksekusi PyQGIS (Berhasil)",
        "speaker_exec_fail": "Eksekusi PyQGIS (Gagal)",
        "prompt_default_attach": "Tolong analisis lampiran ini.",
        "attach_tag": "Lampiran",
        "context_req_header": "Permintaan Pengguna:",
        "status_processing": "Erza sedang memproses...",
        "status_recv_fail": "Gagal menerima respons.",
        "info_code_detected": (
            "Kode PyQGIS terdeteksi dan dimuat ke tab 'PyQGIS'. "
            "Klik 'Jalankan Kode Terakhir' untuk mengeksekusi."
        ),
        "exec_no_stdout": "(Berhasil dijalankan tanpa output stdout)",
        "exec_unknown_err": "Error tidak diketahui.",
        "status_exec_ok": "Skrip PyQGIS berhasil dijalankan.",
        "status_exec_fail": "Eksekusi PyQGIS gagal. Lihat tab PyQGIS.",
        "status_code_copied": "Kode disalin ke clipboard.",
        "status_new_session": (
            "Sesi baru dimulai. Histori sebelumnya tersimpan."
        ),
        "menu_attach_files": "Lampirkan Gambar / Dokumen...",
        "menu_paste_ss": "Paste Screenshot dari Clipboard",
        "menu_clear_attach": "Hapus Semua Lampiran",
        "dlg_pick_attach": "Pilih Gambar atau Dokumen",
        "status_no_clip_img": "Tidak ada gambar/screenshot di clipboard.",
        "status_ss_attached": "Screenshot dari clipboard dilampirkan.",
        "status_ss_fail": "Gagal tempel screenshot: {exc}",
        "chip_remove_tip": "Klik untuk hapus lampiran: {path}",
        "code_label": "Kode PyQGIS (dapat diedit sebelum dijalankan):",
        "code_placeholder": (
            "# Kode PyQGIS dari asisten akan muncul di sini..."
        ),
        "btn_exec_qgis": "Jalankan di QGIS",
        "btn_copy_code": "Salin Kode",
        "output_label": "Output Eksekusi:",
        "lbl_language": "Bahasa (ID | EN):",
        "lbl_conn_mode": "Mode Koneksi:",
        "lbl_oc_url": "OpenCode Server URL:",
        "lbl_oc_user": "OpenCode Username:",
        "lbl_oc_cred": "OpenCode Password:",
        "ph_oc_cred": "(Opsional jika pakai Basic Auth)",
        "lbl_oc_cli": "OpenCode CLI Path:",
        "lbl_r9_url": "9Router API URL:",
        "lbl_r9_key": "9Router API Key:",
        "ph_r9_key": "sk-r9k-... (dari dashboard 9Router)",
        "lbl_gemini_key": "Gemini API Key:",
        "ph_gemini_key": "AIza... (dari Google AI Studio)",
        "lbl_gemini_login": "Login Gemini:",
        "btn_gemini_web": "Login Gemini (Buka Web AI Studio)",
        "btn_oc_auth": "Login Google via OpenCode",
        "lbl_model": "Model:",
        "model_tip": (
            "Pilih atau ketik ID model "
            "(misal: 9router/GOOGLE-FAJAR atau klik Refresh)"
        ),
        "btn_refresh": "Refresh",
        "btn_refresh_models_tip": (
            "Ambil daftar model dari 9Router / OpenCode"
        ),
        "btn_save_settings": "Simpan Pengaturan",
        "btn_test_conn": "Tes Koneksi",
        "btn_start_oc": "Jalankan 'opencode serve' (Terminal Baru)",
        "settings_hint": (
            "Tips: Pastikan 9Router berjalan (default port 20128) dan "
            "OpenCode sudah dikonfigurasi dengan provider/plugin 9Router, "
            "atau gunakan mode '9Router Direct API'."
        ),
        "status_settings_saved": "Pengaturan disimpan.",
        "status_fetching_models": (
            "Mengambil daftar model dari 9Router / OpenCode..."
        ),
        "status_models_found": "{count} model ditemukan.",
        "status_no_models": "Tidak ada model ditemukan.",
        "status_testing_conn": "Menguji koneksi...",
        "status_test_done": "Tes koneksi selesai.",
        "dlg_test_ok": "Tes Koneksi Berhasil",
        "dlg_test_fail": "Tes Koneksi Bermasalah",
        "status_aistudio_opened": (
            "Web Google AI Studio dibuka. "
            "Salin API Key ke kolom 'Gemini API Key' lalu klik Simpan."
        ),
        "dlg_oc_not_found": "OpenCode Tidak Ditemukan",
        "msg_oc_exe_missing": "Executable '{cli}' tidak ditemukan.",
        "msg_oc_serve_missing": (
            "Executable '{cli}' tidak ditemukan di PATH / npm/user.\n"
            "Silakan isi path lengkap di kolom 'OpenCode CLI Path' "
            "(misal: C:\\Users\\<user>\\AppData\\Roaming\\npm\\"
            "opencode.cmd)."
        ),
        "status_oc_auth": (
            "Menjalankan 'opencode auth login' (otomatis buka web OAuth)..."
        ),
        "dlg_oc_auth_fail": "Gagal Login OpenCode",
        "status_oc_serve": "Meluncurkan '{exe} serve' di jendela baru...",
        "dlg_oc_serve_fail": "Gagal Meluncurkan OpenCode",
        "msg_oc_serve_err": "Tidak dapat menjalankan '{exe} serve': {exc}",
        "about_ver": "Versi 1.1.5",
        "about_tab_info": "Informasi",
        "about_tab_lic": "Lisensi",
        "about_tab_comp": "Komponen",
        "about_info_html": (
            "<p><b>Geo-Chat</b> adalah plugin QGIS untuk pengolahan data "
            "spasial, analisis raster/vektor, dan manajemen layout peta "
            "standar secara interaktif. Plugin ini menghubungkan QGIS "
            "langsung dengan engine <b>OpenCode</b>, <b>9Router</b>, dan "
            "<b>API Google Gemini</b> untuk mengeksekusi skrip PyQGIS, "
            "mengunduh data geospasial DEMNAS/BATNAS/BIG/InaRISK/BMKG, serta "
            "menyusun layout peta secara otomatis dan akurat.</p>"
            "<p>Dilengkapi asisten AI bernama <b>Erza</b> yang mendukung "
            "antarmuka dwibahasa (<b>ID | EN</b>), multi-model interaktif, "
            "lampiran gambar/screenshot/dokumen (PDF, DOCX, CSV, GeoJSON), "
            "serta riwayat percakapan tersimpan.</p>"
            "<hr>"
            "<p><b>Pengembang:</b> Fajar Rahmawan<br>"
            "<b>Email:</b> <a href='mailto:fajarrahmawan@petaalam.my.id'>"
            "fajarrahmawan@petaalam.my.id</a><br>"
            "<b>Homepage / Repository:</b> "
            "<a href='https://github.com/FajarRahmawan/Geo-Chat'>"
            "github.com/FajarRahmawan/Geo-Chat</a><br>"
            "<b>Website:</b> <a href='https://www.petaalam.my.id'>"
            "www.petaalam.my.id</a></p>"
        ),
        "about_lic_text": (
            "Geo-Chat : QGIS Plugin (Version 1.1.5)\n"
            "Copyright (c) 2026 Fajar Rahmawan (Peta Alam Indonesia)\n\n"
            "Dirilis di bawah lisensi GNU GPLv2 untuk pengolahan data "
            "spasial dan kartografi di QGIS 3.22+ dan QGIS 4.x.\n"
            "Setiap penggunaan produk data BIG, BNPB InaRISK, dan BMKG "
            "mengikuti ketentuan sumber data masing-masing instansi."
        ),
        "about_comp_html": (
            "<ul>"
            "<li><b>Erza AI Assistant (ID | EN)</b> — OpenCode, 9Router, "
            "Google Gemini API</li>"
            "<li><b>PyQGIS Executor</b> — Eksekusi &amp; audit skrip "
            "QGIS 3 / QGIS 4</li>"
            "<li><b>GeoDATA</b> — BIG (DEMNAS, BATNAS, KSP PUBLIK), "
            "BNPB InaRISK, BMKG Radar</li>"
            "<li><b>Layout Peta Desa</b> — Standar PerKa BIG No. 3/2016 "
            "&amp; Grid Indonesia</li>"
            "</ul>"
        ),
        "area_label": "Area Unduhan:",
        "area_canvas": "Extent Canvas Peta Saat Ini",
        "area_layer": "Extent Layer Aktif",
        "area_indonesia": "Seluruh Indonesia",
        "big_group": "BIG - DASAR ( DEMNAS / BATNAS / INDEKS )",
        "lbl_pick_dataset": "Pilih Dataset:",
        "lbl_where": "Filter WHERE:",
        "ph_where": "Contoh: 1=1 atau NAMOBJ = 'Sleman'",
        "lbl_save_dir": "Folder Simpan:",
        "btn_dl_load": "Download & Muat ke QGIS",
        "btn_rbi": "Tambah Basemap RBI (BIG)",
        "btn_portal": "Buka Ina-Geoportal",
        "bmkg_group": "BMKG Radar Cuaca (Hujan & Petir)",
        "lbl_radar_time": "Waktu Radar:",
        "bmkg_time_placeholder": "(Klik Refresh untuk muat waktu radar...)",
        "bmkg_loading": "Memuat waktu radar BMKG...",
        "bmkg_load_fail": "Gagal muat ({err})",
        "bmkg_empty": "kosong",
        "btn_bmkg_refresh": "Refresh Waktu",
        "cb_bmkg_petir": "Sertakan data Petir 30 menit terakhir",
        "btn_bmkg_dl": "Download & Muat Radar ke QGIS",
        "legend_title": "Kategori Hujan (BMKG CMAX dBZ):",
        "rain_vlight": "Sangat Ringan",
        "rain_light": "Ringan",
        "rain_mod": "Sedang",
        "rain_heavy": "Lebat",
        "rain_vheavy": "Sangat Lebat",
        "status_ds_selected": "Dataset dipilih: {name}",
        "dlg_pick_big_dir": "Pilih Folder Simpan Data BIG",
        "dlg_pick_dataset": "Pilih dataset di daftar terlebih dahulu.",
        "dlg_invalid_area": "Area Tidak Valid",
        "status_downloading": "Mengunduh {name}...",
        "status_big_fail": "Unduhan BIG gagal.",
        "dlg_big_fail": "Download BIG Gagal",
        "status_zero_feat": "0 fitur ditemukan.",
        "dlg_big_zero": "Download BIG (0 Fitur)",
        "msg_big_zero_tip": (
            "Tips: Pastikan peta QGIS sudah di-zoom ke Indonesia "
            "(tambahkan Basemap RBI dulu) atau pilih 'Seluruh Indonesia' "
            "pada Area Unduhan."
        ),
        "msg_layer_loaded": "\nLayer otomatis dimuat ke QGIS.",
        "dlg_big_ok": "Download GeoDATA Berhasil",
        "status_bmkg_avail": "BMKG Radar: {count} waktu tersedia.",
        "msg_bmkg_pick_time": (
            "Pilih waktu radar terlebih dahulu (klik Refresh Waktu)."
        ),
        "status_bmkg_dl": "Mengunduh BMKG Radar ({label})...",
        "status_bmkg_fail": "Unduhan BMKG Radar gagal.",
        "dlg_bmkg_fail": "BMKG Radar Gagal",
        "status_bmkg_ok": "BMKG Radar ({label}) berhasil dimuat.",
        "dlg_bmkg_ok": "BMKG Radar Berhasil",
        "pd_group": "Layout Peta Desa Standar BIG (PerKa BIG No. 3/2016)",
        "lbl_paper": "Ukuran Kertas:",
        "lbl_map_type": "Jenis Peta:",
        "lbl_sheet_no": "Nomor Lembar:",
        "lbl_village": "Nama Desa:",
        "lbl_district": "Kecamatan:",
        "lbl_regency": "Kabupaten/Kota:",
        "lbl_province": "Provinsi:",
        "lbl_postal": "Kode Pos:",
        "lbl_scale": "Skala Peta:",
        "scale_auto": "Otomatis (Rekomendasi BIG)",
        "btn_check_scale": "Cek Skala",
        "btn_check_scale_tip": (
            "Hitung rekomendasi skala dari extent canvas "
            "(Zoom to Layer dulu)"
        ),
        "lbl_year": "Tahun Peta:",
        "lbl_agency": "Instansi Penyusun:",
        "lbl_signer_role": "Jabatan Pengesah:",
        "lbl_signer_name": "Nama Pengesah:",
        "lbl_logo": "Logo Pemda:",
        "ph_logo": "Kosongkan untuk memakai logo default plugin",
        "lbl_source": "Sumber Data:",
        "ph_source": "Kosongkan untuk sumber data default PerKa BIG",
        "lbl_notes": "Catatan:",
        "lbl_qpt": "Template QPT:",
        "ph_qpt": "Opsional: simpan juga sebagai .qpt",
        "cb_pd_grid": (
            "Grid DMS (biru) + UTM mT/mU (hitam) + Inset + Overview"
        ),
        "cb_pd_sym": (
            "Diagram Lokasi simetris 3x3 (relatif terhadap peta utama)"
        ),
        "btn_pd_create": "Buat Layout Peta Desa (Standar BIG)",
        "pd_info": (
            "Geometri presisi: A1 660x520 mm (peta 460x460, inset 40x40, "
            "logo 15x15) • A0 1080x810 mm (peta 750x750, inset 100x100, "
            "logo 25x25). Zoom to Layer batas desa sebelum membuat layout "
            "agar skala otomatis akurat."
        ),
        "grid_group": "Grid Peta Versi Indonesia (BT/LS + mT/mU)",
        "lbl_target_layout": "Target Layout:",
        "cb_grid_lines": "Tampilkan garis grid geografis tipis (biru)",
        "btn_apply_grid": "Terapkan Grid Indonesia ke Layout",
        "grid_info": (
            "Atas & Kanan: Geografis DMS (BT/LS) • "
            "Bawah & Kiri: UTM (mT/mU) • Dalam: Cross (+)"
        ),
        "dlg_pick_logo": "Pilih Logo Pemda",
        "dlg_save_qpt": "Simpan Template QPT",
        "status_scale_rec": "Rekomendasi skala PerKa BIG: {scale}",
        "status_layout_created": "Layout '{name}' ({paper}) dibuat.",
        "dlg_layout_fail": "Gagal Membuat Layout",
        "dlg_no_layout": "Tidak Ada Layout",
        "msg_no_layout": (
            "Belum ada Print Layout di proyek. Buat layout terlebih dahulu."
        ),
        "dlg_layout_missing": "Layout Tidak Ditemukan",
        "msg_layout_missing": "Layout '{name}' tidak ditemukan.",
        "dlg_no_map_item": "Tidak Ada Item Peta",
        "msg_no_map_item": "Layout '{name}' tidak memiliki QgsLayoutItemMap.",
        "status_grid_applied": (
            "Grid Indonesia ({geo} + {utm}) diterapkan ke '{name}'."
        ),
        "dlg_grid_applied": "Grid Indonesia Diterapkan",
        "msg_grid_applied": (
            "Grid Peta Versi Indonesia berhasil diterapkan ke '{name}':\n"
            "• Atas & Kanan: Geografis DMS ({geo})\n"
            "• Bawah & Kiri: UTM mT/mU ({utm})\n"
            "• Dalam Frame: Cross (+)"
        ),
    },
    LANG_EN: {
        "status_ready": "Ready",
        "status_ready_dot": "Ready.",
        "lang_tooltip": "Switch interface language (Indonesian / English)",
        "tab_chat": "Assistant",
        "tab_code": "PyQGIS",
        "tab_geodata": "GeoDATA",
        "tab_layout": "Layout",
        "tab_settings": "Settings",
        "tab_about": "About",
        "hist_label": "History:",
        "hist_delete": "Delete",
        "hist_delete_tip": "Delete selected conversation from history",
        "hist_current": "+ Current Conversation",
        "hist_untitled": "Conversation",
        "hist_loaded": "History loaded: {title}",
        "hist_deleted": "Conversation history deleted.",
        "cb_context": "QGIS Project",
        "cb_autorun": "Auto-Run Code",
        "cb_autorun_tip": (
            "When checked, Python code blocks from AI execute automatically."
        ),
        "attach_tip": (
            "Attach images, clipboard screenshots, or documents "
            "(PDF, DOCX, CSV, JSON, etc.)"
        ),
        "btn_run_last": "Run Last Code",
        "btn_new_session": "New Session",
        "btn_new_session_tip": (
            "Save current history and start a new conversation"
        ),
        "btn_send": "Send",
        "speaker_me": "Me",
        "speaker_error": "Error",
        "speaker_info": "Info",
        "speaker_exec_ok": "PyQGIS Execution (Success)",
        "speaker_exec_fail": "PyQGIS Execution (Failed)",
        "prompt_default_attach": "Please analyze this attachment.",
        "attach_tag": "Attachments",
        "context_req_header": "User Request:",
        "status_processing": "Erza is processing...",
        "status_recv_fail": "Failed to receive response.",
        "info_code_detected": (
            "PyQGIS code detected and loaded into 'PyQGIS' tab. "
            "Click 'Run Last Code' to execute."
        ),
        "exec_no_stdout": "(Executed successfully with no stdout output)",
        "exec_unknown_err": "Unknown error.",
        "status_exec_ok": "PyQGIS script executed successfully.",
        "status_exec_fail": "PyQGIS execution failed. Check the PyQGIS tab.",
        "status_code_copied": "Code copied to clipboard.",
        "status_new_session": "New session started. Previous history saved.",
        "menu_attach_files": "Attach Images / Documents...",
        "menu_paste_ss": "Paste Screenshot from Clipboard",
        "menu_clear_attach": "Clear All Attachments",
        "dlg_pick_attach": "Select Images or Documents",
        "status_no_clip_img": "No image/screenshot found in clipboard.",
        "status_ss_attached": "Clipboard screenshot attached.",
        "status_ss_fail": "Failed to paste screenshot: {exc}",
        "chip_remove_tip": "Click to remove attachment: {path}",
        "code_label": "PyQGIS Code (editable before execution):",
        "code_placeholder": "# PyQGIS code from assistant will appear here...",
        "btn_exec_qgis": "Run in QGIS",
        "btn_copy_code": "Copy Code",
        "output_label": "Execution Output:",
        "lbl_language": "Language (ID | EN):",
        "lbl_conn_mode": "Connection Mode:",
        "lbl_oc_url": "OpenCode Server URL:",
        "lbl_oc_user": "OpenCode Username:",
        "lbl_oc_cred": "OpenCode Password:",
        "ph_oc_cred": "(Optional if using Basic Auth)",
        "lbl_oc_cli": "OpenCode CLI Path:",
        "lbl_r9_url": "9Router API URL:",
        "lbl_r9_key": "9Router API Key:",
        "ph_r9_key": "sk-r9k-... (from 9Router dashboard)",
        "lbl_gemini_key": "Gemini API Key:",
        "ph_gemini_key": "AIza... (from Google AI Studio)",
        "lbl_gemini_login": "Gemini Login:",
        "btn_gemini_web": "Gemini Login (Open AI Studio)",
        "btn_oc_auth": "Google Login via OpenCode",
        "lbl_model": "Model:",
        "model_tip": (
            "Select or enter model ID "
            "(e.g. 9router/GOOGLE-FAJAR or click Refresh)"
        ),
        "btn_refresh": "Refresh",
        "btn_refresh_models_tip": "Fetch model list from 9Router / OpenCode",
        "btn_save_settings": "Save Settings",
        "btn_test_conn": "Test Connection",
        "btn_start_oc": "Launch 'opencode serve' (New Terminal)",
        "settings_hint": (
            "Tip: Ensure 9Router is running (default port 20128) and "
            "OpenCode is configured with 9Router provider/plugin, "
            "or use '9Router Direct API' mode."
        ),
        "status_settings_saved": "Settings saved.",
        "status_fetching_models": (
            "Fetching model list from 9Router / OpenCode..."
        ),
        "status_models_found": "{count} models found.",
        "status_no_models": "No models found.",
        "status_testing_conn": "Testing connection...",
        "status_test_done": "Connection test completed.",
        "dlg_test_ok": "Connection Successful",
        "dlg_test_fail": "Connection Issue",
        "status_aistudio_opened": (
            "Google AI Studio opened. Copy your API Key to 'Gemini API Key' "
            "and click Save Settings."
        ),
        "dlg_oc_not_found": "OpenCode Not Found",
        "msg_oc_exe_missing": "Executable '{cli}' not found.",
        "msg_oc_serve_missing": (
            "Executable '{cli}' was not found in PATH / npm/user.\n"
            "Enter the full path in 'OpenCode CLI Path' "
            "(e.g. C:\\Users\\<user>\\AppData\\Roaming\\npm\\"
            "opencode.cmd)."
        ),
        "status_oc_auth": (
            "Running 'opencode auth login' (opens OAuth web page)..."
        ),
        "dlg_oc_auth_fail": "OpenCode Login Failed",
        "status_oc_serve": "Launching '{exe} serve' in a new window...",
        "dlg_oc_serve_fail": "Failed to Launch OpenCode",
        "msg_oc_serve_err": "Unable to run '{exe} serve': {exc}",
        "about_ver": "Version 1.1.5",
        "about_tab_info": "Information",
        "about_tab_lic": "License",
        "about_tab_comp": "Components",
        "about_info_html": (
            "<p><b>Geo-Chat</b> is an interactive QGIS plugin for spatial "
            "data processing, vector/raster analysis, and standardized map "
            "layout automation. It connects QGIS directly to "
            "<b>OpenCode</b>, <b>9Router</b>, and <b>Google Gemini API</b> "
            "to run PyQGIS scripts, download BIG/BNPB InaRISK/BMKG "
            "geospatial datasets, and build accurate village map layouts.</p>"
            "<p>Powered by <b>Erza</b>, a bilingual (<b>ID | EN</b>) "
            "multi-model AI assistant supporting image, screenshot, and "
            "document attachments (PDF, DOCX, CSV, GeoJSON) with persistent "
            "conversation history.</p>"
            "<hr>"
            "<p><b>Developer:</b> Fajar Rahmawan<br>"
            "<b>Email:</b> <a href='mailto:fajarrahmawan@petaalam.my.id'>"
            "fajarrahmawan@petaalam.my.id</a><br>"
            "<b>Homepage / Repository:</b> "
            "<a href='https://github.com/FajarRahmawan/Geo-Chat'>"
            "github.com/FajarRahmawan/Geo-Chat</a><br>"
            "<b>Website:</b> <a href='https://www.petaalam.my.id'>"
            "www.petaalam.my.id</a></p>"
        ),
        "about_lic_text": (
            "Geo-Chat : QGIS Plugin (Version 1.1.5)\n"
            "Copyright (c) 2026 Fajar Rahmawan (Peta Alam Indonesia)\n\n"
            "Released under the GNU GPLv2 license for spatial data "
            "processing and cartography in QGIS 3.22+ and QGIS 4.x.\n"
            "Usage of BIG, BNPB InaRISK, and BMKG data products follows "
            "each agency's respective terms of use."
        ),
        "about_comp_html": (
            "<ul>"
            "<li><b>Erza AI Assistant (ID | EN)</b> — OpenCode, 9Router, "
            "Google Gemini API</li>"
            "<li><b>PyQGIS Executor</b> — Script audit &amp; execution for "
            "QGIS 3 / QGIS 4</li>"
            "<li><b>GeoDATA</b> — BIG (DEMNAS, BATNAS, KSP PUBLIK), "
            "BNPB InaRISK, BMKG Radar</li>"
            "<li><b>Village Map Layout</b> — PerKa BIG No. 3/2016 standard "
            "&amp; Indonesian Dual Grid</li>"
            "</ul>"
        ),
        "area_label": "Download Area:",
        "area_canvas": "Current Map Canvas Extent",
        "area_layer": "Active Layer Extent",
        "area_indonesia": "All Indonesia",
        "big_group": "BIG - BASE DATA ( DEMNAS / BATNAS / INDEX )",
        "lbl_pick_dataset": "Select Dataset:",
        "lbl_where": "WHERE Filter:",
        "ph_where": "Example: 1=1 or NAMOBJ = 'Sleman'",
        "lbl_save_dir": "Output Folder:",
        "btn_dl_load": "Download & Load to QGIS",
        "btn_rbi": "Add RBI Basemap (BIG)",
        "btn_portal": "Open Ina-Geoportal",
        "bmkg_group": "BMKG Weather Radar (Rain & Lightning)",
        "lbl_radar_time": "Radar Time:",
        "bmkg_time_placeholder": "(Click Refresh to load radar times...)",
        "bmkg_loading": "Loading BMKG radar times...",
        "bmkg_load_fail": "Load failed ({err})",
        "bmkg_empty": "empty",
        "btn_bmkg_refresh": "Refresh Time",
        "cb_bmkg_petir": "Include Lightning data (last 30 minutes)",
        "btn_bmkg_dl": "Download & Load Radar to QGIS",
        "legend_title": "Rain Category (BMKG CMAX dBZ):",
        "rain_vlight": "Very Light",
        "rain_light": "Light",
        "rain_mod": "Moderate",
        "rain_heavy": "Heavy",
        "rain_vheavy": "Very Heavy",
        "status_ds_selected": "Selected dataset: {name}",
        "dlg_pick_big_dir": "Select Output Folder for BIG Data",
        "dlg_pick_dataset": "Please select a dataset from the list first.",
        "dlg_invalid_area": "Invalid Area",
        "status_downloading": "Downloading {name}...",
        "status_big_fail": "BIG download failed.",
        "dlg_big_fail": "BIG Download Failed",
        "status_zero_feat": "0 features found.",
        "dlg_big_zero": "BIG Download (0 Features)",
        "msg_big_zero_tip": (
            "Tip: Zoom the QGIS map canvas to Indonesia (add RBI Basemap "
            "first) or select 'All Indonesia' in Download Area."
        ),
        "msg_layer_loaded": "\nLayer automatically loaded into QGIS.",
        "dlg_big_ok": "GeoDATA Download Complete",
        "status_bmkg_avail": "BMKG Radar: {count} timestamps available.",
        "msg_bmkg_pick_time": (
            "Please select a radar time first (click Refresh Time)."
        ),
        "status_bmkg_dl": "Downloading BMKG Radar ({label})...",
        "status_bmkg_fail": "BMKG Radar download failed.",
        "dlg_bmkg_fail": "BMKG Radar Failed",
        "status_bmkg_ok": "BMKG Radar ({label}) loaded successfully.",
        "dlg_bmkg_ok": "BMKG Radar Loaded",
        "pd_group": "BIG Standard Village Map Layout (PerKa BIG No. 3/2016)",
        "lbl_paper": "Paper Size:",
        "lbl_map_type": "Map Type:",
        "lbl_sheet_no": "Sheet Number:",
        "lbl_village": "Village Name:",
        "lbl_district": "Sub-district:",
        "lbl_regency": "Regency/City:",
        "lbl_province": "Province:",
        "lbl_postal": "Postal Code:",
        "lbl_scale": "Map Scale:",
        "scale_auto": "Auto (BIG Recommendation)",
        "btn_check_scale": "Check Scale",
        "btn_check_scale_tip": (
            "Calculate recommended scale from canvas extent "
            "(Zoom to Layer first)"
        ),
        "lbl_year": "Map Year:",
        "lbl_agency": "Authoring Agency:",
        "lbl_signer_role": "Approver Title:",
        "lbl_signer_name": "Approver Name:",
        "lbl_logo": "Gov. Logo:",
        "ph_logo": "Leave blank to use default plugin logo",
        "lbl_source": "Data Sources:",
        "ph_source": "Leave blank for default PerKa BIG data sources",
        "lbl_notes": "Notes:",
        "lbl_qpt": "QPT Template:",
        "ph_qpt": "Optional: also export as .qpt",
        "cb_pd_grid": (
            "DMS Grid (blue) + UTM mT/mU (black) + Inset + Overview"
        ),
        "cb_pd_sym": (
            "Symmetric 3x3 Location Diagram (relative to main map)"
        ),
        "btn_pd_create": "Create Village Map Layout (BIG Standard)",
        "pd_info": (
            "Precision geometry: A1 660x520 mm (map 460x460, inset 40x40, "
            "logo 15x15) • A0 1080x810 mm (map 750x750, inset 100x100, "
            "logo 25x25). Zoom to village boundary layer before generating "
            "for an accurate automatic scale."
        ),
        "grid_group": "Indonesian Dual Map Grid (BT/LS + mT/mU)",
        "lbl_target_layout": "Target Layout:",
        "cb_grid_lines": "Show thin geographic grid lines (blue)",
        "btn_apply_grid": "Apply Indonesian Grid to Layout",
        "grid_info": (
            "Top & Right: Geographic DMS (BT/LS) • "
            "Bottom & Left: UTM (mT/mU) • Inside: Cross (+)"
        ),
        "dlg_pick_logo": "Select Government Logo",
        "dlg_save_qpt": "Save QPT Template",
        "status_scale_rec": "PerKa BIG recommended scale: {scale}",
        "status_layout_created": "Layout '{name}' ({paper}) created.",
        "dlg_layout_fail": "Failed to Create Layout",
        "dlg_no_layout": "No Layout",
        "msg_no_layout": (
            "No Print Layout exists in this project. Create a layout first."
        ),
        "dlg_layout_missing": "Layout Not Found",
        "msg_layout_missing": "Layout '{name}' was not found.",
        "dlg_no_map_item": "No Map Item",
        "msg_no_map_item": "Layout '{name}' has no QgsLayoutItemMap.",
        "status_grid_applied": (
            "Indonesian Grid ({geo} + {utm}) applied to '{name}'."
        ),
        "dlg_grid_applied": "Indonesian Grid Applied",
        "msg_grid_applied": (
            "Indonesian Dual Map Grid applied to '{name}':\n"
            "• Top & Right: Geographic DMS ({geo})\n"
            "• Bottom & Left: UTM mT/mU ({utm})\n"
            "• Inside Frame: Cross (+)"
        ),
    },
}


def tr(lang: str, key: str, **kwargs) -> str:
    """Return localized string for lang ('id' or 'en') with fallback."""
    table = TEXTS.get(lang, TEXTS[LANG_ID])
    text = table.get(key, TEXTS[LANG_ID].get(key, key))
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text
