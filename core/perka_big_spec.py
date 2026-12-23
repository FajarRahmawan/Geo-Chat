# -*- coding: utf-8 -*-
"""Spesifikasi kartografi PerKa BIG No. 3 Tahun 2016."""

from typing import Dict


class PerKaBIGSpec:
    JENIS_PETA = [
        "PETA CITRA",
        "PETA SARANA DAN PRASARANA",
        "PETA PENUTUP LAHAN DAN PENGGUNAAN LAHAN",
        "PETA ADMINISTRASI",
    ]

    UKURAN_KERTAS: Dict[str, Dict[str, float]] = {
        "A1 Custom (660x520 mm)": {"width_mm": 660.0, "height_mm": 520.0},
        "A0 Custom Landscape": {"width_mm": 1050.0, "height_mm": 780.0},
    }

    FONT_SPECS_A1 = {
        "NAMA_DESA": {
            "family": "Arial", "size": 18, "bold": True, "color": "0,0,0"
        },
        "JUDUL_PETA": {
            "family": "Arial", "size": 12, "bold": True, "color": "0,0,0"
        },
        "NOMOR_LEMBAR": {
            "family": "Arial", "size": 10, "bold": True, "color": "0,112,192"
        },
        "SKALA_ANGKA": {
            "family": "Arial", "size": 10, "bold": True, "color": "0,0,0"
        },
        "LEGENDA": {
            "family": "Arial Narrow", "size": 8, "bold": False,
            "color": "0,0,0",
        },
        "SUMBER_DATA": {
            "family": "Arial Narrow", "size": 7, "bold": False,
            "color": "0,0,0",
        },
        "CATATAN": {
            "family": "Arial Narrow", "size": 7, "bold": False,
            "color": "0,0,0",
        },
    }

    FONT_SPECS_A0 = {
        "NAMA_DESA": {
            "family": "Arial", "size": 35, "bold": True, "color": "0,0,0"
        },
        "JUDUL_PETA": {
            "family": "Arial", "size": 22, "bold": True, "color": "0,0,0"
        },
        "NOMOR_LEMBAR": {
            "family": "Arial", "size": 18, "bold": True, "color": "0,112,192"
        },
        "SKALA_ANGKA": {
            "family": "Arial", "size": 18, "bold": True, "color": "0,0,0"
        },
        "LEGENDA": {
            "family": "Arial Narrow", "size": 14, "bold": False,
            "color": "0,0,0",
        },
        "SUMBER_DATA": {
            "family": "Arial Narrow", "size": 12, "bold": False,
            "color": "0,0,0",
        },
        "CATATAN": {
            "family": "Arial Narrow", "size": 12, "bold": False,
            "color": "0,0,0",
        },
    }

    LAYOUT_DIMENSI_A1 = {
        "kertas": {"w": 660.0, "h": 520.0},
        "neatline_luar": {
            "x": 15.0, "y": 15.0, "w": 630.0, "h": 490.0, "stroke": 0.70
        },
        "neatline_dalam": {
            "x": 25.0, "y": 25.0, "w": 470.0, "h": 470.0, "stroke": 0.50
        },
        "peta_utama": {
            "x": 30.0, "y": 30.0, "w": 460.0, "h": 460.0, "stroke": 0.50
        },
        "panel_info": {
            "x": 505.0, "y": 25.0, "w": 130.0, "h": 470.0, "stroke": 0.50
        },
        "inset_1": {"w": 40.0, "h": 40.0},
        "inset_2": {"w": 40.0, "h": 40.0},
        "logo": {"w": 15.0, "h": 15.0},
        "arah_utara": {"w": 28.0, "h": 36.0},
    }

    LAYOUT_DIMENSI_A0 = {
        "kertas": {"w": 1080.0, "h": 810.0},
        "neatline_luar": {
            "x": 15.0, "y": 15.0, "w": 1050.0, "h": 780.0, "stroke": 0.70
        },
        "neatline_dalam": {
            "x": 25.0, "y": 25.0, "w": 760.0, "h": 760.0, "stroke": 0.50
        },
        "peta_utama": {
            "x": 30.0, "y": 30.0, "w": 750.0, "h": 750.0, "stroke": 0.50
        },
        "panel_info": {
            "x": 795.0, "y": 25.0, "w": 260.0, "h": 760.0, "stroke": 0.50
        },
        "inset_1": {"w": 100.0, "h": 100.0},
        "inset_2": {"w": 100.0, "h": 100.0},
        "logo": {"w": 25.0, "h": 25.0},
        "arah_utara": {"w": 40.0, "h": 40.0},
    }

    WARNA_STANDAR = {
        "HITAM": {"rgb": (0, 0, 0)},
        "TEKS_BIRU": {"rgb": (0, 112, 192)},
        "GARIS_CYAN": {"rgb": (0, 169, 230)},
        "GRID_AZURE": {"rgb": (0, 112, 255)},
        "GRID_LINE": {"rgb": (115, 223, 255)},
        "BATAS_KECAMATAN": {"rgb": (255, 128, 0)},
        "BATAS_DESA": {"rgb": (255, 255, 0)},
        "PERAIRAN_SUNGAI": {"rgb": (0, 169, 230)},
    }
