# -*- coding: utf-8 -*-
"""Generator Layout Peta Desa standar PerKa BIG No. 3/2016."""

import logging
import math
import os
from dataclasses import asdict, dataclass
from typing import Dict, Tuple

from qgis.core import (
    QgsApplication,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsDistanceArea,
    QgsFillSymbol,
    QgsLayoutItem,
    QgsLayoutItemLabel,
    QgsLayoutItemLegend,
    QgsLayoutItemMap,
    QgsLayoutItemMapGrid,
    QgsLayoutItemPage,
    QgsLayoutItemPicture,
    QgsLayoutItemScaleBar,
    QgsLayoutItemShape,
    QgsLayoutPoint,
    QgsLayoutSize,
    QgsLegendStyle,
    QgsLineSymbol,
    QgsPointXY,
    QgsPrintLayout,
    QgsProject,
    QgsReadWriteContext,
    QgsRectangle,
    QgsScaleBarSettings,
    QgsUnitTypes,
)
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QFont

from .perka_big_spec import PerKaBIGSpec

LOGGER = logging.getLogger("OCAsisten.PetaDesaLayout")

_LAYOUT_MM = getattr(
    QgsUnitTypes, "LayoutUnit", QgsUnitTypes
).LayoutMillimeters
_DISTANCE_M = getattr(
    QgsUnitTypes, "DistanceUnit", QgsUnitTypes
).DistanceMeters
_SHAPE_RECT = getattr(
    QgsLayoutItemShape, "Shape", QgsLayoutItemShape
).Rectangle
_PIC_ZOOM = getattr(
    QgsLayoutItemPicture, "ResizeMode", QgsLayoutItemPicture
).Zoom
_REF_MIDDLE = getattr(QgsLayoutItem, "ReferencePoint", QgsLayoutItem).Middle
_GRID_ANN_FMT_CUSTOM = getattr(
    QgsLayoutItemMapGrid, "AnnotationFormat", QgsLayoutItemMapGrid
).CustomFormat
_GRID_ANN_POS_OUTSIDE = getattr(
    QgsLayoutItemMapGrid, "AnnotationPosition", QgsLayoutItemMapGrid
).OutsideMapFrame
_GRID_SIDE_TOP = getattr(
    QgsLayoutItemMapGrid, "BorderSide", QgsLayoutItemMapGrid
).Top
_GRID_SIDE_BOTTOM = getattr(
    QgsLayoutItemMapGrid, "BorderSide", QgsLayoutItemMapGrid
).Bottom
_GRID_SIDE_LEFT = getattr(
    QgsLayoutItemMapGrid, "BorderSide", QgsLayoutItemMapGrid
).Left
_GRID_SIDE_RIGHT = getattr(
    QgsLayoutItemMapGrid, "BorderSide", QgsLayoutItemMapGrid
).Right
_GRID_DIR_H = getattr(
    QgsLayoutItemMapGrid, "AnnotationDirection", QgsLayoutItemMapGrid
).Horizontal
_GRID_DIR_V = getattr(
    QgsLayoutItemMapGrid, "AnnotationDirection", QgsLayoutItemMapGrid
).Vertical
_GRID_FRAME_INTERIOR = getattr(
    QgsLayoutItemMapGrid, "FrameStyle", QgsLayoutItemMapGrid
).InteriorTicks
_GRID_FRAME_EXTERIOR = getattr(
    QgsLayoutItemMapGrid, "FrameStyle", QgsLayoutItemMapGrid
).ExteriorTicks
_GRID_STYLE_CROSS = getattr(
    QgsLayoutItemMapGrid, "GridStyle", QgsLayoutItemMapGrid
).Cross
_GRID_DISPLAY_HIDE = getattr(
    QgsLayoutItemMapGrid, "DisplayMode", QgsLayoutItemMapGrid
).HideAll
_GRID_DISPLAY_SHOW = getattr(
    QgsLayoutItemMapGrid, "DisplayMode", QgsLayoutItemMapGrid
).ShowAll
_SCALE_SEG_FIXED = getattr(
    QgsScaleBarSettings, "SegmentSizeMode", QgsScaleBarSettings
).SegmentSizeFixed
_LEGEND_STYLE = getattr(QgsLegendStyle, "Style", QgsLegendStyle)


PAPER_SIZES_MM: Dict[str, Tuple[float, float]] = {
    "A0": (1189.0, 841.0),
    "A1": (841.0, 594.0),
    "A3": (420.0, 297.0),
    "A4": (297.0, 210.0),
}

PAPER_LAYOUT_OPTIONS: Dict[str, Tuple[float, float, bool, bool]] = {
    "A1 Custom": (660.0, 520.0, False, False),
    "A1 Real": (841.0, 594.0, False, True),
    "A0 Custom": (1080.0, 810.0, True, False),
    "A0 Real": (1189.0, 841.0, True, True),
}

PAPER_OPTION_LABELS: Dict[str, str] = {
    "A1 Custom": "A1 Custom (660x520 mm)",
    "A1 Real": "A1 Real/ISO (841x594 mm)",
    "A0 Custom": "A0 Custom Plotter (1050x780 mm isi)",
    "A0 Real": "A0 Real/ISO (1189x841 mm)",
}

PETA_DESA_THEMES = [
    "PETA CITRA DESA",
    "PETA SARANA DAN PRASARANA DESA",
    "PETA PENUTUP / PENGGUNAAN LAHAN DESA",
    "PETA BATAS ADMINISTRASI DESA",
] + PerKaBIGSpec.JENIS_PETA

DEFAULT_SUMBER_DATA = (
    ":  1. Peta Rupa Bumi Indonesia (RBI) Tematik 1:25.000\n"
    "   2. Citra Satelit Resolusi Tinggi (CSRT) SRGI 2013\n"
    "   3. Batas Desa Delimitasi PerKa BIG 3/2016\n"
    "   4. DEMNAS Badan Informasi Geospasial"
)

DEFAULT_CATATAN = (
    ": Batas peta tidak dapat dijadikan acuan hukum\n"
    "  sebenarnya di lapangan."
)


@dataclass
class PetaDesaConfig:
    layout_name: str = ""
    paper_size: str = "A1"
    paper_variant: str = "Custom"
    theme: str = "PETA CITRA DESA"
    desa: str = ""
    kecamatan: str = ""
    kabupaten: str = ""
    provinsi: str = "NAMA PROVINSI"
    tahun: str = "2026"
    instansi: str = "Pemerintah Desa"
    sumber_data: str = ""
    scale: int = 0
    add_grid: bool = True
    open_designer: bool = True
    nama_desa: str = ""
    nama_kecamatan: str = ""
    nama_kabupaten: str = ""
    nama_provinsi: str = ""
    kode_pos: str = ""
    nomor_lembar: str = ".................."
    jenis_peta: str = ""
    ukuran_kertas: str = ""
    skala_utama: int = 0
    instansi_penyusun: str = ""
    jabatan_pengesah: str = "Kepala Desa"
    nama_pengesah: str = "[NAMA KEPALA DESA]"
    logo_path: str = ""
    grid_simetris: bool = True
    catatan: str = ""
    output_qpt: str = ""


def _as_dict(config) -> dict:
    if isinstance(config, PetaDesaConfig):
        return asdict(config)
    if config is None:
        return {}
    return dict(config)


def _resolve_paper(data: dict) -> Tuple[float, float, bool, bool, bool]:
    raw = str(data.get("ukuran_kertas") or "").strip()
    if raw:
        for key, (pw, ph, is_a0, is_real) in PAPER_LAYOUT_OPTIONS.items():
            matched = (
                raw == key
                or raw == PAPER_OPTION_LABELS[key]
                or raw.startswith(key)
            )
            if matched:
                return pw, ph, is_a0, is_real, False

    paper = str(data.get("paper_size") or "A1").upper()
    variant = str(data.get("paper_variant") or "Custom").lower()
    is_real = "real" in variant or "iso" in variant
    if "A0" in paper:
        key = "A0 Real" if is_real else "A0 Custom"
    elif "A1" in paper:
        key = "A1 Real" if is_real else "A1 Custom"
    else:
        pw, ph = PAPER_SIZES_MM.get(paper, PAPER_SIZES_MM["A1"])
        return pw, ph, False, False, True

    pw, ph, is_a0, is_real = PAPER_LAYOUT_OPTIONS[key]
    return pw, ph, is_a0, is_real, False


def _resolve_geometry(
    page_w: float, page_h: float, is_a0: bool, generic: bool
) -> dict:
    if is_a0:
        geometry = {
            "content_w": 1080.0,
            "content_h": 810.0,
            "neat_luar": (15.0, 15.0, 1050.0, 780.0, 0.70),
            "neat_dalam": (25.0, 25.0, 760.0, 760.0, 0.50),
            "map": (30.0, 30.0, 750.0, 750.0),
            "panel": (795.0, 25.0, 260.0, 760.0),
            "font_scale": 1.0,
        }
    else:
        base = {
            "content_w": 660.0,
            "content_h": 520.0,
            "neat_luar": (15.0, 15.0, 630.0, 490.0, 0.70),
            "neat_dalam": (25.0, 25.0, 470.0, 470.0, 0.50),
            "map": (30.0, 30.0, 460.0, 460.0),
            "panel": (505.0, 25.0, 130.0, 470.0),
            "font_scale": 1.0,
        }
        if generic:
            s = min(page_w / 660.0, page_h / 520.0)
            scaled = {
                "content_w": page_w,
                "content_h": page_h,
                "neat_luar": tuple(v * s for v in base["neat_luar"]),
                "neat_dalam": tuple(v * s for v in base["neat_dalam"]),
                "map": tuple(v * s for v in base["map"]),
                "panel": tuple(v * s for v in base["panel"]),
                "font_scale": s,
            }
            geometry = scaled
        else:
            geometry = base

    geometry["dx"] = (page_w - geometry["content_w"]) / 2.0
    geometry["dy"] = (page_h - geometry["content_h"]) / 2.0
    return geometry


def _normalise(
    data: dict, page_w: float, page_h: float, is_a0: bool, geo: dict
) -> dict:
    cfg = dict(data)
    cfg["layout_name"] = str(cfg.get("layout_name") or "").strip()
    cfg["nama_desa"] = str(
        cfg.get("nama_desa") or cfg.get("desa") or "NAMA DESA"
    ).strip()
    cfg["nama_kecamatan"] = str(
        cfg.get("nama_kecamatan") or cfg.get("kecamatan") or "NAMA KECAMATAN"
    ).strip()
    cfg["nama_kabupaten"] = str(
        cfg.get("nama_kabupaten") or cfg.get("kabupaten") or "NAMA KABUPATEN"
    ).strip()
    cfg["nama_provinsi"] = str(
        cfg.get("nama_provinsi") or cfg.get("provinsi") or "NAMA PROVINSI"
    ).strip()
    cfg["tahun_peta"] = str(
        cfg.get("tahun_peta") or cfg.get("tahun") or "2026"
    ).strip()
    cfg["jenis_peta"] = str(
        cfg.get("jenis_peta") or cfg.get("theme") or "PETA ADMINISTRASI"
    ).strip().upper()
    cfg["nomor_lembar"] = str(
        cfg.get("nomor_lembar") or ".................."
    ).strip()
    cfg["kode_pos"] = str(cfg.get("kode_pos") or "").strip()
    cfg["sumber_data"] = (
        str(cfg.get("sumber_data") or "").strip() or DEFAULT_SUMBER_DATA
    )
    cfg["catatan"] = str(cfg.get("catatan") or "").strip() or DEFAULT_CATATAN
    cfg["jabatan_pengesah"] = str(
        cfg.get("jabatan_pengesah") or "Kepala Desa"
    ).strip()
    cfg["nama_pengesah"] = str(
        cfg.get("nama_pengesah") or "[NAMA KEPALA DESA]"
    ).strip()
    cfg["instansi_penyusun"] = str(
        cfg.get("instansi_penyusun") or cfg.get("instansi") or ""
    ).strip()
    cfg["logo_path"] = str(cfg.get("logo_path") or "").strip()
    cfg["grid_simetris"] = bool(cfg.get("grid_simetris", True))
    cfg["add_grid"] = bool(cfg.get("add_grid", True))
    cfg["output_qpt"] = str(cfg.get("output_qpt") or "").strip()
    cfg["open_designer"] = bool(cfg.get("open_designer", True))
    skala = int(cfg.get("skala_utama") or cfg.get("scale") or 0)
    cfg["skala_utama"] = skala if skala > 0 else 0
    cfg["page_w"] = page_w
    cfg["page_h"] = page_h
    cfg["is_a0"] = is_a0
    cfg["geo"] = geo
    cfg["font_scale"] = geo["font_scale"]
    if not cfg["layout_name"]:
        cfg["layout_name"] = "PETA_DESA_{}".format(cfg["nama_desa"].upper())
    return cfg


def recommend_scale(iface=None, project=None, is_a0: bool = False) -> int:
    from qgis.core import QgsProject

    project = project or QgsProject.instance()
    canvas = iface.mapCanvas() if iface is not None else None
    ext = None
    crs = project.crs()
    if canvas is not None:
        try:
            ext = QgsRectangle(canvas.extent())
            crs = canvas.mapSettings().destinationCrs()
        except Exception as exc:
            LOGGER.debug("Gagal membaca extent canvas: %s", exc)

    if ext is None or ext.isEmpty():
        combined = None
        for lyr in project.mapLayers().values():
            try:
                if not lyr.isValid():
                    continue
                e = lyr.extent()
                if e.isEmpty():
                    continue
                if combined is None:
                    combined = QgsRectangle(e)
                else:
                    combined.combineExtentWith(e)
            except Exception as exc:
                LOGGER.debug("Gagal membaca extent layer: %s", exc)
        ext = combined

    if ext is None or ext.isEmpty():
        return 5000

    try:
        da = QgsDistanceArea()
        da.setSourceCrs(crs, project.transformContext())
        try:
            da.setEllipsoid(project.ellipsoid())
        except Exception as exc:
            LOGGER.debug("setEllipsoid: %s", exc)
        width_m = da.measureLine(
            QgsPointXY(ext.xMinimum(), ext.yMinimum()),
            QgsPointXY(ext.xMaximum(), ext.yMinimum()),
        )
        height_m = da.measureLine(
            QgsPointXY(ext.xMinimum(), ext.yMinimum()),
            QgsPointXY(ext.xMinimum(), ext.yMaximum()),
        )
        max_km = max(width_m, height_m) / 1000.0
    except Exception as exc:
        LOGGER.debug("Gagal mengukur extent: %s", exc)
        return 5000

    limits = (
        ((2.5, 2500), (3.5, 5000), (7.0, 10000))
        if is_a0
        else ((1.125, 2500), (2.25, 5000), (4.5, 10000))
    )
    for limit, scale in limits:
        if max_km <= limit:
            return scale
    return 10000


class PetaDesaLayoutGenerator:
    """Engine PyQGIS untuk Layout Peta Desa PerKa BIG No. 3/2016."""

    def __init__(self, project=None, iface=None):
        self.project = project or QgsProject.instance()
        self.iface = iface
        self.dx = 0.0
        self.dy = 0.0
        self.font_scale = 1.0

    def mm_point(self, x: float, y: float):
        return QgsLayoutPoint(x, y, _LAYOUT_MM)

    def mm_size(self, w: float, h: float):
        return QgsLayoutSize(w, h, _LAYOUT_MM)

    def add_box(
        self,
        layout,
        x,
        y,
        w,
        h,
        outline_width=0.35,
        fill="255,255,255,0",
        stroke_color="0,0,0,255",
        item_id=None,
    ):
        item = QgsLayoutItemShape(layout)
        item.setShapeType(_SHAPE_RECT)
        rgba = [int(c) for c in stroke_color.split(",")]
        alpha = rgba[3] if len(rgba) > 3 else 255
        symbol = QgsFillSymbol.createSimple(
            {
                "color": fill,
                "outline_color": "{},{},{},{}".format(
                    rgba[0], rgba[1], rgba[2], alpha
                ),
                "outline_width": str(outline_width * self.font_scale),
                "outline_width_unit": "MM",
            }
        )
        item.setSymbol(symbol)
        layout.addLayoutItem(item)
        item.attemptMove(self.mm_point(x + self.dx, y + self.dy))
        item.attemptResize(self.mm_size(w, h))
        if item_id:
            item.setId(item_id)
        return item

    def add_line(
        self,
        layout,
        x1,
        y1,
        x2,
        y2,
        stroke_width=0.5,
        stroke_color="0,169,230,255",
        item_id=None,
    ):
        x1 += self.dx
        y1 += self.dy
        x2 += self.dx
        y2 += self.dy
        w = max(abs(x2 - x1), 0.1)
        h = max(abs(y2 - y1), 0.1)
        item = QgsLayoutItemShape(layout)
        item.setShapeType(_SHAPE_RECT)
        cols = [int(c) for c in stroke_color.split(",")]
        alpha = cols[3] if len(cols) > 3 else 255
        symbol = QgsFillSymbol.createSimple(
            {
                "color": "{},{},{},{}".format(
                    cols[0], cols[1], cols[2], alpha
                ),
                "outline_style": "no",
                "outline_width": "0",
            }
        )
        item.setSymbol(symbol)
        layout.addLayoutItem(item)
        item.attemptMove(self.mm_point(min(x1, x2), min(y1, y2)))
        line_h = h if h > 0.1 else stroke_width * self.font_scale
        item.attemptResize(self.mm_size(w, line_h))
        if item_id:
            item.setId(item_id)
        return item

    def add_picture(self, layout, picture_path, x, y, w, h, item_id=None):
        item = QgsLayoutItemPicture(layout)
        item.setPicturePath(picture_path)
        item.setResizeMode(_PIC_ZOOM)
        item.setPictureAnchor(_REF_MIDDLE)
        layout.addLayoutItem(item)
        item.attemptMove(self.mm_point(x + self.dx, y + self.dy))
        item.attemptResize(self.mm_size(w, h))
        if item_id:
            item.setId(item_id)
        return item

    def add_label(
        self,
        layout,
        text,
        x,
        y,
        w,
        h,
        size=9,
        bold=False,
        font_family="Arial",
        color="0,0,0",
        h_align=Qt.AlignmentFlag.AlignLeft,
        v_align=Qt.AlignmentFlag.AlignVCenter,
        frame=False,
        bg_color=None,
        item_id=None,
    ):
        item = QgsLayoutItemLabel(layout)
        item.setText(text)
        item.setMarginX(1.0)
        item.setMarginY(0.5)
        font = QFont(font_family, max(4, int(round(size * self.font_scale))))
        font.setBold(bold)
        item.setFont(font)
        rgb = [int(c) for c in color.split(",")]
        item.setFontColor(QColor(rgb[0], rgb[1], rgb[2]))
        item.setHAlign(h_align)
        try:
            item.setVAlign(v_align)
        except Exception as exc:
            LOGGER.debug("setVAlign: %s", exc)
        item.setFrameEnabled(frame)
        if bg_color:
            cols = [int(c) for c in bg_color.split(",")]
            alpha = cols[3] if len(cols) > 3 else 255
            item.setBackgroundEnabled(True)
            item.setBackgroundColor(
                QColor(cols[0], cols[1], cols[2], alpha)
            )
        else:
            item.setBackgroundEnabled(False)
        layout.addLayoutItem(item)
        item.attemptMove(self.mm_point(x + self.dx, y + self.dy))
        item.attemptResize(self.mm_size(w, h))
        if item_id:
            item.setId(item_id)
        return item

    def get_project_extent(self):
        if self.iface:
            try:
                ext = self.iface.mapCanvas().extent()
                if ext and not ext.isEmpty():
                    return QgsRectangle(ext)
            except Exception as exc:
                LOGGER.debug("Extent canvas: %s", exc)

        combined = None
        for lyr in self.project.mapLayers().values():
            try:
                if not lyr.isValid():
                    continue
                e = lyr.extent()
                if e.isEmpty():
                    continue
                if combined is None:
                    combined = QgsRectangle(e)
                else:
                    combined.combineExtentWith(e)
            except Exception as exc:
                LOGGER.debug("Extent layer: %s", exc)
        if combined is not None and not combined.isEmpty():
            return combined
        return QgsRectangle(0, 0, 10000, 10000)

    def find_north_arrow_svg(self):
        plugin_dir = os.path.dirname(os.path.dirname(__file__))
        for rel in (
            os.path.join("resources", "NorthArrow_12.svg"),
            os.path.join("resources", "north_arrow.svg"),
        ):
            path = os.path.join(plugin_dir, rel)
            if os.path.exists(path):
                return path

        candidates = [
            "north_arrows/NorthArrow_01.svg",
            "north_arrows/NorthArrow_02.svg",
            "north_arrows/NorthArrow_04.svg",
            "arrows/NorthArrow_01.svg",
        ]
        for root in QgsApplication.svgPaths():
            for rel in candidates:
                path = os.path.join(root, rel)
                if os.path.exists(path):
                    return path
            for sub in ("north_arrows", "arrows"):
                folder = os.path.join(root, sub)
                if not os.path.exists(folder):
                    continue
                try:
                    for name in os.listdir(folder):
                        lower = name.lower()
                        is_svg = (
                            lower.endswith(".svg") and lower != "default.svg"
                        )
                        if is_svg and ("north" in lower or "arrow" in lower):
                            return os.path.join(folder, name)
                except Exception as exc:
                    LOGGER.debug("Pencarian SVG: %s", exc)
        return None

    def find_logo_path(self, configured_path=""):
        if configured_path and os.path.isfile(configured_path):
            return configured_path
        plugin_dir = os.path.dirname(os.path.dirname(__file__))
        candidates = (
            "logo-ahza.png",
            os.path.join("resources", "logo-ahza.png"),
        )
        for rel in candidates:
            path = os.path.join(plugin_dir, rel)
            if os.path.isfile(path):
                return path
        return ""

    def setup_main_map_grids(self, map_item, skala, is_a0=False):
        try:
            grid1 = QgsLayoutItemMapGrid("Graticul", map_item)
            map_item.grids().addGrid(grid1)
            grid1.setEnabled(True)
            grid1.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
            grid1.setIntervalX(0.002777777778)
            grid1.setIntervalY(0.002777777778)
            grid1.setAnnotationEnabled(True)
            grid1.setAnnotationFormat(_GRID_ANN_FMT_CUSTOM)
            grid1.setAnnotationExpression(
                "replace(replace(replace(replace("
                "to_dms(@grid_number, @grid_axis, 0, 'aligned'), "
                "'E', ' BT'), 'W', ' BB'), 'N', ' LU'), 'S', ' LS')"
            )
            grid1.setAnnotationPosition(_GRID_ANN_POS_OUTSIDE, _GRID_SIDE_TOP)
            grid1.setAnnotationPosition(
                _GRID_ANN_POS_OUTSIDE, _GRID_SIDE_BOTTOM
            )
            grid1.setAnnotationPosition(_GRID_ANN_POS_OUTSIDE, _GRID_SIDE_LEFT)
            grid1.setAnnotationPosition(
                _GRID_ANN_POS_OUTSIDE, _GRID_SIDE_RIGHT
            )
            grid1.setAnnotationDirection(_GRID_DIR_H, _GRID_SIDE_TOP)
            grid1.setAnnotationDirection(_GRID_DIR_H, _GRID_SIDE_BOTTOM)
            grid1.setAnnotationDirection(_GRID_DIR_V, _GRID_SIDE_LEFT)
            grid1.setAnnotationDirection(_GRID_DIR_V, _GRID_SIDE_RIGHT)
            grid1.setAnnotationFrameDistance(1.0 if is_a0 else 0.5)
            grid1.setFrameStyle(
                _GRID_FRAME_INTERIOR if is_a0 else _GRID_FRAME_EXTERIOR
            )
            grid1.setFrameWidth(2.0 if is_a0 else 1.2)
            azure = QColor(0, 112, 255)
            grid1.setAnnotationFontColor(azure)
            try:
                grid1.setFramePenColor(azure)
            except Exception as exc:
                LOGGER.debug("FramePenColor grid geografis: %s", exc)
            grid1.setLineSymbol(
                QgsLineSymbol.createSimple(
                    {
                        "color": "115,223,255,255",
                        "width": "0.5" if is_a0 else "0.3",
                    }
                )
            )
            try:
                text_format = grid1.annotationTextFormat()
                text_format.setFont(QFont("Arial"))
                text_format.setSize(12.0 if is_a0 else 8.0)
                grid1.setAnnotationTextFormat(text_format)
            except Exception as exc:
                LOGGER.debug("Font grid geografis: %s", exc)

            grid2 = QgsLayoutItemMapGrid("Measure", map_item)
            map_item.grids().addGrid(grid2)
            grid2.setEnabled(True)
            utm_crs = map_item.crs()
            if not utm_crs.isValid() or utm_crs.authid() == "EPSG:4326":
                center = map_item.extent().center()
                lon = center.x()
                zone = max(1, min(60, int((lon + 180) / 6) + 1))
                epsg = 32600 + zone if center.y() >= 0 else 32700 + zone
                utm_crs = QgsCoordinateReferenceSystem("EPSG:{}".format(epsg))
            grid2.setCrs(utm_crs)
            grid2.setIntervalX(500.0)
            grid2.setIntervalY(500.0)
            grid2.setAnnotationEnabled(True)
            grid2.setAnnotationFormat(_GRID_ANN_FMT_CUSTOM)
            grid2.setAnnotationExpression(
                "CASE\n"
                "  WHEN @grid_axis = 'x' "
                "THEN format_number(@grid_number, 0) || ' mT'\n"
                "  WHEN @grid_axis = 'y' "
                "THEN format_number(@grid_number, 0) || ' mU'\n"
                "END"
            )
            grid2.setAnnotationPosition(_GRID_ANN_POS_OUTSIDE, _GRID_SIDE_TOP)
            grid2.setAnnotationPosition(
                _GRID_ANN_POS_OUTSIDE, _GRID_SIDE_BOTTOM
            )
            grid2.setAnnotationPosition(_GRID_ANN_POS_OUTSIDE, _GRID_SIDE_LEFT)
            grid2.setAnnotationPosition(
                _GRID_ANN_POS_OUTSIDE, _GRID_SIDE_RIGHT
            )
            grid2.setAnnotationDirection(_GRID_DIR_H, _GRID_SIDE_TOP)
            grid2.setAnnotationDirection(_GRID_DIR_H, _GRID_SIDE_BOTTOM)
            grid2.setAnnotationDirection(_GRID_DIR_V, _GRID_SIDE_LEFT)
            grid2.setAnnotationDirection(_GRID_DIR_V, _GRID_SIDE_RIGHT)
            grid2.setAnnotationFrameDistance(6.0 if is_a0 else 5.0)
            grid2.setStyle(_GRID_STYLE_CROSS)
            grid2.setCrossLength(4.0 if is_a0 else 2.0)
            grid2.setFrameStyle(
                _GRID_FRAME_INTERIOR if is_a0 else _GRID_FRAME_EXTERIOR
            )
            grid2.setFrameWidth(2.0 if is_a0 else 1.2)
            grid2.setAnnotationFontColor(QColor(0, 0, 0))
            grid2.setLineSymbol(
                QgsLineSymbol.createSimple(
                    {"color": "0,0,0,255", "width": "0.2" if is_a0 else "0.1"}
                )
            )
            try:
                text_format = grid2.annotationTextFormat()
                text_format.setFont(QFont("Arial"))
                text_format.setSize(14.0 if is_a0 else 9.0)
                grid2.setAnnotationTextFormat(text_format)
            except Exception as exc:
                LOGGER.debug("Font grid UTM: %s", exc)
        except Exception as exc:
            LOGGER.warning("Gagal membuat grid peta utama: %s", exc)

    def setup_inset1_grid(self, inset_item, is_a0=False):
        try:
            grid = QgsLayoutItemMapGrid("Grid 1", inset_item)
            inset_item.grids().addGrid(grid)
            grid.setEnabled(True)
            grid.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
            grid.setIntervalX(0.166666666667)
            grid.setIntervalY(0.166666666667)
            azure = QColor(0, 112, 255)
            grid.setAnnotationFontColor(azure)
            try:
                grid.setFramePenColor(azure)
            except Exception as exc:
                LOGGER.debug("FramePenColor inset1: %s", exc)
            grid.setLineSymbol(
                QgsLineSymbol.createSimple(
                    {"color": "115,223,255,255", "width": "0.1"}
                )
            )
            grid.setAnnotationEnabled(True)
            grid.setAnnotationFormat(_GRID_ANN_FMT_CUSTOM)
            grid.setAnnotationExpression(
                "to_dms(abs(coalesce(@grid_number, 0)), 'x', 0, '')"
            )
            grid.setAnnotationDisplay(_GRID_DISPLAY_HIDE, _GRID_SIDE_TOP)
            grid.setAnnotationDisplay(_GRID_DISPLAY_HIDE, _GRID_SIDE_LEFT)
            grid.setAnnotationDisplay(_GRID_DISPLAY_SHOW, _GRID_SIDE_BOTTOM)
            grid.setAnnotationDisplay(_GRID_DISPLAY_SHOW, _GRID_SIDE_RIGHT)
            try:
                text_format = grid.annotationTextFormat()
                text_format.setFont(QFont("Arial"))
                text_format.setSize(10.0 if is_a0 else 6.0)
                grid.setAnnotationTextFormat(text_format)
            except Exception as exc:
                LOGGER.debug("Font grid inset1: %s", exc)
        except Exception as exc:
            LOGGER.warning("Gagal membuat grid inset 1: %s", exc)

    def setup_inset2_grid(self, inset_item, main_map, config, is_a0=False):
        try:
            from qgis.core import QgsLayoutItemMapOverview

            grid = QgsLayoutItemMapGrid("Grid 1", inset_item)
            inset_item.grids().addGrid(grid)
            grid.setEnabled(True)
            wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
            grid.setCrs(wgs84)
            if config.get("grid_simetris", True):
                src_crs = main_map.layout().project().crs()
                transform = QgsCoordinateTransform(
                    src_crs, wgs84, main_map.layout().project()
                )
                main_ext_wgs = transform.transformBoundingBox(
                    main_map.extent()
                )
                grid.setIntervalX(main_ext_wgs.width())
                grid.setIntervalY(main_ext_wgs.height())
                grid.setOffsetX(main_ext_wgs.xMinimum())
                grid.setOffsetY(main_ext_wgs.yMinimum())
            else:
                grid.setIntervalX(0.016666666667)
                grid.setIntervalY(0.016666666667)

            azure = QColor(0, 112, 255)
            grid.setAnnotationFontColor(azure)
            try:
                grid.setFramePenColor(azure)
            except Exception as exc:
                LOGGER.debug("FramePenColor inset2: %s", exc)
            grid.setLineSymbol(
                QgsLineSymbol.createSimple(
                    {"color": "115,223,255,255", "width": "0.4"}
                )
            )
            grid.setAnnotationEnabled(True)
            grid.setAnnotationFormat(_GRID_ANN_FMT_CUSTOM)
            grid.setAnnotationExpression(
                "to_dms(abs(coalesce(@grid_number, 0)), 'x', 0, '')"
            )
            grid.setAnnotationDisplay(_GRID_DISPLAY_HIDE, _GRID_SIDE_TOP)
            grid.setAnnotationDisplay(_GRID_DISPLAY_HIDE, _GRID_SIDE_LEFT)
            grid.setAnnotationDisplay(_GRID_DISPLAY_SHOW, _GRID_SIDE_BOTTOM)
            grid.setAnnotationDisplay(_GRID_DISPLAY_SHOW, _GRID_SIDE_RIGHT)
            try:
                text_format = grid.annotationTextFormat()
                text_format.setFont(QFont("Arial"))
                text_format.setSize(10.0 if is_a0 else 6.0)
                grid.setAnnotationTextFormat(text_format)
            except Exception as exc:
                LOGGER.debug("Font grid inset2: %s", exc)

            try:
                if inset_item.overviews().overview("Overview 1"):
                    inset_item.overviews().removeOverview("Overview 1")
            except Exception as exc:
                LOGGER.debug("Hapus overview lama: %s", exc)
            overview = QgsLayoutItemMapOverview("Overview 1", inset_item)
            inset_item.overviews().addOverview(overview)
            overview.setLinkedMap(main_map)
            overview.setEnabled(True)
            overview.setFrameSymbol(
                QgsFillSymbol.createSimple(
                    {
                        "color": "255,0,0,50",
                        "outline_color": "255,0,0,255",
                        "outline_width": "0.5",
                    }
                )
            )
        except Exception as exc:
            LOGGER.warning("Gagal membuat grid inset 2: %s", exc)

    def _setup_scale_bar(self, layout, scale_bar, skala, is_a0, x, y, w, h):
        scale_bar.setStyle("Double Box")
        scale_bar.setUnits(_DISTANCE_M)
        scale_bar.setUnitLabel("m")
        scale_bar.setNumberOfSegments(8)
        scale_bar.setNumberOfSegmentsLeft(0)
        try:
            scale_bar.setUnitsPerSegment(skala / 100.0)
            scale_bar.setHeight(4.0 if is_a0 else 3.0)
            try:
                scale_bar.setSegmentSizeMode(_SCALE_SEG_FIXED)
            except Exception as exc:
                LOGGER.debug("SegmentSizeFixed: %s", exc)
        except Exception as exc:
            LOGGER.warning("Skala grafis: %s", exc)
        try:
            text_format = scale_bar.textFormat()
            text_format.setFont(QFont("Arial"))
            text_format.setSize(12.0 if is_a0 else 8.0)
            scale_bar.setTextFormat(text_format)
        except Exception as exc:
            LOGGER.debug("Font skala grafis: %s", exc)
        scale_bar.setFrameEnabled(False)
        scale_bar.setBackgroundEnabled(False)
        layout.addLayoutItem(scale_bar)
        scale_bar.attemptMove(self.mm_point(x, y))
        scale_bar.attemptResize(self.mm_size(w, h))
        try:
            scale_bar.update()
        except Exception as exc:
            LOGGER.debug("Update skala grafis: %s", exc)

    def _setup_legend(self, layout, main_map, is_a0):
        legend = QgsLayoutItemLegend(layout)
        legend.setId("LEGENDA")
        legend.setTitle("KETERANGAN")
        legend.setLinkedMap(main_map)
        legend.setFrameEnabled(False)
        legend.setBackgroundEnabled(False)
        legend.setAutoUpdateModel(False)
        try:
            root_group = legend.model().rootGroup()
            keywords = [
                "google",
                "satellite",
                "osm",
                "bing",
                "tile",
                "basemap",
                "hybrid",
                "terrain",
            ]
            to_remove = []
            for node in root_group.findLayers():
                name = node.layerName().lower()
                if any(kw in name for kw in keywords):
                    to_remove.append(node)
                else:
                    node.setCustomProperty("legend/title-label", " ")
            for node in to_remove:
                root_group.removeChildNode(node)
        except Exception as exc:
            LOGGER.debug("Model legenda: %s", exc)
        try:
            legend.setColumnCount(2)
            legend.setSplitLayer(True)
            legend.setEqualColumnWidth(False)
        except Exception as exc:
            LOGGER.debug("Kolom legenda: %s", exc)

        layout.addLayoutItem(legend)
        try:
            bold_w = QFont.Weight.Bold
            if is_a0:
                legend.attemptMove(self.mm_point(800.0, 395.0))
                legend.attemptResize(self.mm_size(250.0, 250.0))
                legend.setStyleFont(
                    _LEGEND_STYLE.Title, QFont("Arial Narrow", 16, bold_w)
                )
                legend.setStyleFont(
                    _LEGEND_STYLE.Group, QFont("Arial Narrow", 12, bold_w)
                )
                legend.setStyleFont(
                    _LEGEND_STYLE.Subgroup, QFont("Arial Narrow", 12, bold_w)
                )
                legend.setStyleFont(
                    _LEGEND_STYLE.SymbolLabel, QFont("Arial Narrow", 10)
                )
            else:
                legend.attemptMove(self.mm_point(509.0, 201.0))
                legend.attemptResize(self.mm_size(120.0, 215.0))
                legend.setStyleFont(
                    _LEGEND_STYLE.Title, QFont("Arial Narrow", 10, bold_w)
                )
                legend.setStyleFont(
                    _LEGEND_STYLE.Group, QFont("Arial Narrow", 8, bold_w)
                )
                legend.setStyleFont(
                    _LEGEND_STYLE.Subgroup, QFont("Arial Narrow", 8, bold_w)
                )
                legend.setStyleFont(
                    _LEGEND_STYLE.SymbolLabel, QFont("Arial Narrow", 6.5)
                )
                legend.setStyleMargin(_LEGEND_STYLE.Title, 3.0)
                legend.setStyleMargin(_LEGEND_STYLE.Group, 2.0)
                legend.setStyleMargin(_LEGEND_STYLE.Subgroup, 2.0)
                legend.setStyleMargin(_LEGEND_STYLE.SymbolLabel, 1.0)
        except Exception as exc:
            LOGGER.warning("Font legenda: %s", exc)
        return legend

    def generate_layout(self, config):
        cfg = _normalise(config, *self._paper_and_geometry(config))
        page_w = cfg["page_w"]
        page_h = cfg["page_h"]
        is_a0 = cfg["is_a0"]
        geo = cfg["geo"]
        self.dx = geo["dx"]
        self.dy = geo["dy"]
        self.font_scale = cfg["font_scale"]

        manager = self.project.layoutManager()
        for old in list(manager.printLayouts()):
            if old.name() == cfg["layout_name"]:
                manager.removeLayout(old)

        layout = QgsPrintLayout(self.project)
        layout.initializeDefaults()
        layout.setName(cfg["layout_name"])

        pages = layout.pageCollection()
        while pages.pageCount() > 0:
            pages.deletePage(0)
        page = QgsLayoutItemPage(layout)
        page.setPageSize(self.mm_size(page_w, page_h))
        pages.addPage(page)

        neat_luar = geo["neat_luar"]
        neat_dalam = geo["neat_dalam"]
        map_geom = geo["map"]
        panel = geo["panel"]
        panel_x, panel_y, panel_w, panel_h = panel

        self.add_box(
            layout,
            *neat_luar[:4],
            outline_width=neat_luar[4],
            item_id="NEATLINE_LUAR",
        )
        self.add_box(
            layout,
            *neat_dalam[:4],
            outline_width=neat_dalam[4],
            item_id="NEATLINE_DALAM",
        )

        ext = self.get_project_extent()
        main_map = QgsLayoutItemMap(layout)
        main_map.setId("PETA_UTAMA")
        main_map.setFrameEnabled(True)
        layout.addLayoutItem(main_map)
        main_map.attemptMove(self.mm_point(map_geom[0], map_geom[1]))
        main_map.attemptResize(self.mm_size(map_geom[2], map_geom[3]))
        main_map.setExtent(ext)
        main_map.attemptResize(self.mm_size(map_geom[2], map_geom[3]))

        skala = cfg["skala_utama"] or recommend_scale(
            self.iface, self.project, is_a0
        )
        cfg["skala_utama"] = skala
        try:
            main_map.setScale(skala)
        except Exception as exc:
            LOGGER.warning("setScale peta utama: %s", exc)

        if cfg["add_grid"]:
            self.setup_main_map_grids(main_map, skala, is_a0=is_a0)

        self.add_box(
            layout,
            panel_x,
            panel_y,
            panel_w,
            panel_h,
            outline_width=0.50,
            item_id="PANEL_INFORMASI",
        )

        jenis_peta = cfg["jenis_peta"]
        lembar_txt = "LEMBAR : {}".format(cfg["nomor_lembar"])
        desa = cfg["nama_desa"]
        kecamatan = cfg["nama_kecamatan"]
        kabupaten = cfg["nama_kabupaten"]
        desa_txt = (
            "DESA {}".format(desa.upper())
            if desa
            else "DESA ................................."
        )
        kec_txt = (
            "KECAMATAN {}".format(kecamatan.upper())
            if kecamatan
            else "KECAMATAN ....................."
        )
        kab_txt = (
            "KABUPATEN {}".format(kabupaten.upper())
            if kabupaten
            else "KABUPATEN ....................."
        )

        align_l = Qt.AlignmentFlag.AlignLeft
        align_c = Qt.AlignmentFlag.AlignCenter
        align_t = Qt.AlignmentFlag.AlignTop
        align_vc = Qt.AlignmentFlag.AlignVCenter
        if is_a0:
            self.add_label(
                layout, jenis_peta, panel_x + 12, 35.0, 230.0, 10.0,
                size=24, bold=True, h_align=align_l, item_id="JUDUL_JENIS",
            )
            self.add_label(
                layout, lembar_txt, panel_x + 12, 48.0, 230.0, 8.0,
                size=20, bold=True, color="0,112,192",
                h_align=align_l, item_id="JUDUL_LEMBAR",
            )
            self.add_label(
                layout, desa_txt, panel_x + 12, 60.0, 236.0, 15.0,
                size=40, bold=True, h_align=align_l, item_id="JUDUL_DESA",
            )
            self.add_label(
                layout, kec_txt, panel_x + 12, 80.0, 236.0, 12.0,
                size=24, bold=True, h_align=align_l, item_id="JUDUL_KEC",
            )
            self.add_label(
                layout, kab_txt, panel_x + 12, 95.0, 236.0, 12.0,
                size=24, bold=True, h_align=align_l, item_id="JUDUL_KAB",
            )
        else:
            self.add_label(
                layout, jenis_peta, panel_x + 6, 29.0, 90.0, 6.0,
                size=14, bold=True, h_align=align_l, item_id="JUDUL_JENIS",
            )
            self.add_label(
                layout, lembar_txt, panel_x + 6, 36.0, 90.0, 5.0,
                size=13, bold=True, color="0,112,192",
                h_align=align_l, item_id="JUDUL_LEMBAR",
            )
            self.add_label(
                layout, desa_txt, panel_x + 6, 42.0, 118.0, 10.0,
                size=25, bold=True, h_align=align_l, item_id="JUDUL_DESA",
            )
            self.add_label(
                layout, kec_txt, panel_x + 6, 52.0, 118.0, 7.0,
                size=14, bold=True, h_align=align_l, item_id="JUDUL_KEC",
            )
            self.add_label(
                layout, kab_txt, panel_x + 6, 59.0, 118.0, 7.0,
                size=14, bold=True, h_align=align_l, item_id="JUDUL_KAB",
            )

        north_svg = self.find_north_arrow_svg()
        skala_str = "SKALA 1 : {:,}".format(skala).replace(",", ".")
        if is_a0:
            north_w, north_h = 40.0, 40.0
            north_x, north_y = panel_x + 15.0, 115.0
            if north_svg:
                self.add_picture(
                    layout, north_svg, north_x, north_y, north_w, north_h,
                    item_id="ARAH_UTARA",
                )
            else:
                self.add_label(
                    layout, "U\n▲", north_x, north_y, north_w, north_h,
                    size=20, bold=True, h_align=align_c, item_id="ARAH_UTARA",
                )
            self.add_label(
                layout, skala_str, panel_x + 65.0, 120.0, 150.0, 10.0,
                size=22, bold=True, h_align=align_l, item_id="SKALA_ANGKA",
            )
            scale_bar = QgsLayoutItemScaleBar(layout)
            scale_bar.setId("SKALA_GRAFIS")
            scale_bar.setLinkedMap(main_map)
            self._setup_scale_bar(
                layout, scale_bar, skala, True,
                panel_x + 65.0, 135.0, 160.0, 20.0,
            )
            self.add_line(
                layout, panel_x, 170.0, panel_x + panel_w, 170.0,
                stroke_width=1.5, item_id="LINE_DIV_1",
            )
        else:
            north_w, north_h = 20.0, 20.0
            north_x, north_y = 504.75, 67.67
            if north_svg:
                self.add_picture(
                    layout, north_svg, north_x, north_y, north_w, north_h,
                    item_id="ARAH_UTARA",
                )
            else:
                self.add_label(
                    layout, "U\n▲", north_x, north_y, north_w, north_h,
                    size=11, bold=True, h_align=align_c, item_id="ARAH_UTARA",
                )
            self.add_label(
                layout, skala_str, 521.32, 69.02, 85.0, 5.0,
                size=13, bold=True, h_align=align_l, item_id="SKALA_ANGKA",
            )
            scale_bar = QgsLayoutItemScaleBar(layout)
            scale_bar.setId("SKALA_GRAFIS")
            scale_bar.setLinkedMap(main_map)
            self._setup_scale_bar(
                layout, scale_bar, skala, False, 521.32, 74.02, 92.4, 13.2
            )
            self.add_line(
                layout, 509.0, 90.0, 631.0, 90.0,
                stroke_width=0.8, item_id="LINE_DIV_1",
            )

        if is_a0:
            self.add_label(
                layout, "PETUNJUK LETAK PETA",
                panel_x + 10, 180.0, 110.0, 10.0,
                size=14, bold=True, h_align=align_c, item_id="TXT_INSET_1",
            )
            inset1 = QgsLayoutItemMap(layout)
            inset1.setId("PETA_INSET_1")
            inset1.setFrameEnabled(True)
            layout.addLayoutItem(inset1)
            inset1.attemptMove(self.mm_point(panel_x + 15, 195.0))
            inset1.attemptResize(self.mm_size(100.0, 100.0))
            self.add_label(
                layout, "DIAGRAM LOKASI",
                panel_x + 140, 180.0, 110.0, 10.0,
                size=14, bold=True, color="0,112,255",
                h_align=align_c, item_id="TXT_DIAGRAM_LOKASI",
            )
            inset2 = QgsLayoutItemMap(layout)
            inset2.setId("DIAGRAM_LOKASI")
            inset2.setFrameEnabled(True)
            layout.addLayoutItem(inset2)
            inset2.attemptMove(self.mm_point(panel_x + 145, 195.0))
            inset2.attemptResize(self.mm_size(100.0, 100.0))
        else:
            self.add_label(
                layout, "PETUNJUK LETAK PETA", 509.0, 95.0, 57.0, 6.0,
                size=7.0, bold=True, font_family="Arial Narrow",
                h_align=align_c, item_id="TXT_INSET_1",
            )
            inset1 = QgsLayoutItemMap(layout)
            inset1.setId("PETA_INSET_1")
            inset1.setFrameEnabled(True)
            layout.addLayoutItem(inset1)
            inset1.attemptMove(self.mm_point(517.5, 104.0))
            inset1.attemptResize(self.mm_size(40.0, 40.0))
            self.add_label(
                layout, "DIAGRAM LOKASI", 574.0, 95.0, 57.0, 6.0,
                size=7.0, bold=True, font_family="Arial Narrow",
                color="0,112,255", h_align=align_c,
                item_id="TXT_DIAGRAM_LOKASI",
            )
            inset2 = QgsLayoutItemMap(layout)
            inset2.setId("DIAGRAM_LOKASI")
            inset2.setFrameEnabled(True)
            layout.addLayoutItem(inset2)
            inset2.attemptMove(self.mm_point(582.5, 104.0))
            inset2.attemptResize(self.mm_size(40.0, 40.0))

        try:
            inset_extent = QgsRectangle(ext)
            inset_extent.scale(4.0)
            cx = inset_extent.center().x()
            cy = inset_extent.center().y()
            side = max(inset_extent.width(), inset_extent.height())
            square_extent = QgsRectangle(
                cx - side / 2.0,
                cy - side / 2.0,
                cx + side / 2.0,
                cy + side / 2.0,
            )
            inset_size = 100.0 if is_a0 else 40.0
            inset1.setExtent(square_extent)
            inset1.attemptResize(self.mm_size(inset_size, inset_size))
            inset1.setScale(1500000)

            wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
            transform = QgsCoordinateTransform(
                self.project.crs(), wgs84, self.project
            )
            inset2.setCrs(wgs84)
            inset2.attemptResize(self.mm_size(inset_size, inset_size))
            if cfg["grid_simetris"]:
                main_ext_wgs = transform.transformBoundingBox(
                    main_map.extent()
                )
                w = main_ext_wgs.width()
                h = main_ext_wgs.height()
                extent_3x3 = QgsRectangle(
                    main_ext_wgs.xMinimum() - w,
                    main_ext_wgs.yMinimum() - h,
                    main_ext_wgs.xMaximum() + w,
                    main_ext_wgs.yMaximum() + h,
                )
                inset2.zoomToExtent(extent_3x3)
            else:
                center_wgs = transform.transform(main_map.extent().center())
                grid_interval = 1.0 / 60.0
                min_x = (
                    math.floor(center_wgs.x() / grid_interval) * grid_interval
                )
                min_y = (
                    math.floor(center_wgs.y() / grid_interval) * grid_interval
                )
                box_cx = min_x + grid_interval / 2.0
                box_cy = min_y + grid_interval / 2.0
                half_span = 1.5 * grid_interval
                extent_wgs = QgsRectangle(
                    box_cx - half_span,
                    box_cy - half_span,
                    box_cx + half_span,
                    box_cy + half_span,
                )
                inset2.zoomToExtent(extent_wgs)

            if cfg["add_grid"]:
                self.setup_inset1_grid(inset1, is_a0=is_a0)
                self.setup_inset2_grid(inset2, main_map, cfg, is_a0=is_a0)
        except Exception as exc:
            LOGGER.warning("Grid/setup inset: %s", exc)

        meta_srs_left = "Proyeksi\nSistem Grid\nDatum Horizontal"
        meta_srs_right = (
            ":  Universal Transverse Mercator (UTM)\n"
            ":  Grid Geografi dan Grid UTM\n"
            ":  SRGI 2013 / WGS 1984"
        )
        if is_a0:
            self.add_label(
                layout, meta_srs_left, panel_x + 10, 305.0, 70.0, 20.0,
                size=12, font_family="Arial Narrow", h_align=align_l,
                item_id="TXT_SRS_LEFT",
            )
            self.add_label(
                layout, meta_srs_right, panel_x + 85, 305.0, 160.0, 20.0,
                size=12, font_family="Arial Narrow", h_align=align_l,
                item_id="TXT_SRS_RIGHT",
            )
            self.add_line(
                layout, panel_x, 335.0, panel_x + panel_w, 335.0,
                stroke_width=1.5, item_id="LINE_DIV_2",
            )
        else:
            self.add_label(
                layout, meta_srs_left, 511.0, 148.0, 25.0, 14.0,
                size=7, font_family="Arial Narrow", h_align=align_l,
                item_id="TXT_SRS_LEFT",
            )
            self.add_label(
                layout, meta_srs_right, 536.0, 148.0, 93.0, 14.0,
                size=7, font_family="Arial Narrow", h_align=align_l,
                item_id="TXT_SRS_RIGHT",
            )
            self.add_line(
                layout, 509.0, 165.0, 631.0, 165.0,
                stroke_width=0.8, item_id="LINE_DIV_2",
            )

        logo_path = self.find_logo_path(cfg["logo_path"])
        provinsi = cfg["nama_provinsi"]
        kodepos_str = " {}".format(cfg["kode_pos"]) if cfg["kode_pos"] else ""
        tahun = cfg["tahun_peta"]
        penerbit_txt = (
            "DICETAK DAN DITERBITKAN OLEH:\n"
            "PEMERINTAH DESA {} TAHUN {}\n"
            "KECAMATAN {}\n"
            "KABUPATEN{}{} - PROVINSI {}"
        ).format(
            desa.upper(),
            tahun,
            kecamatan.upper(),
            kabupaten.upper(),
            kodepos_str,
            provinsi.upper(),
        )
        if cfg["instansi_penyusun"]:
            penerbit_txt += "\nDisusun oleh: {}".format(
                cfg["instansi_penyusun"]
            )

        if is_a0:
            if logo_path:
                self.add_picture(
                    layout, logo_path, panel_x + 15, 347.5, 25.0, 25.0,
                    item_id="PIC_LOGO_PEMDA",
                )
            else:
                self.add_box(
                    layout, panel_x + 15, 347.5, 25.0, 25.0,
                    item_id="BOX_LOGO_PEMDA",
                )
                self.add_label(
                    layout, "LOGO\nPEMDA", panel_x + 15, 347.5, 25.0, 25.0,
                    size=8, bold=True, font_family="Arial Narrow",
                    h_align=align_c, item_id="TXT_LOGO_PEMDA",
                )
            self.add_label(
                layout, penerbit_txt, panel_x + 45, 345.0, 200.0, 30.0,
                size=12, font_family="Arial Narrow", h_align=align_l,
                item_id="TXT_PENERBIT",
            )
            self.add_line(
                layout, panel_x, 385.0, panel_x + panel_w, 385.0,
                stroke_width=1.5, item_id="LINE_DIV_3",
            )
        else:
            if logo_path:
                self.add_picture(
                    layout, logo_path, 511.0, 171.5, 15.0, 15.0,
                    item_id="PIC_LOGO_PEMDA",
                )
            else:
                self.add_box(
                    layout, 511.0, 171.5, 15.0, 15.0,
                    item_id="BOX_LOGO_PEMDA",
                )
                self.add_label(
                    layout, "LOGO\nPEMDA", 511.0, 171.5, 15.0, 15.0,
                    size=5, bold=True, font_family="Arial Narrow",
                    h_align=align_c, item_id="TXT_LOGO_PEMDA",
                )
            self.add_label(
                layout, penerbit_txt, 529.0, 170.0, 102.0, 18.0,
                size=7, font_family="Arial Narrow", h_align=align_l,
                item_id="TXT_PENERBIT",
            )
            self.add_line(
                layout, 509.0, 198.0, 631.0, 198.0,
                stroke_width=0.8, item_id="LINE_DIV_3",
            )

        self._setup_legend(layout, main_map, is_a0)

        pengesahan_txt = (
            "Disahkan oleh:\n"
            "{} {}\n\n\n\n\n\n"
            "({})"
        ).format(
            cfg["jabatan_pengesah"],
            desa.upper(),
            cfg["nama_pengesah"],
        )
        if is_a0:
            self.add_line(
                layout, panel_x, 650.0, panel_x + panel_w, 650.0,
                stroke_width=1.5, item_id="LINE_DIV_4",
            )
            self.add_label(
                layout, "Sumber Data dan Riwayat Peta",
                panel_x + 5, 655.0, 70.0, 30.0, size=12,
                font_family="Arial Narrow", h_align=align_l, v_align=align_t,
                item_id="TXT_SUMBER_HEADER",
            )
            self.add_label(
                layout, cfg["sumber_data"],
                panel_x + 75, 655.0, 175.0, 30.0, size=12,
                font_family="Arial Narrow", h_align=align_l, v_align=align_t,
                item_id="TXT_SUMBER_ISI",
            )
            self.add_label(
                layout, "Catatan",
                panel_x + 5, 690.0, 70.0, 15.0, size=12,
                font_family="Arial Narrow", h_align=align_l, v_align=align_t,
                item_id="TXT_CATATAN_HEADER",
            )
            self.add_label(
                layout, cfg["catatan"],
                panel_x + 75, 690.0, 180.0, 15.0, size=12,
                font_family="Arial Narrow", h_align=align_l, v_align=align_t,
                item_id="TXT_CATATAN_ISI",
            )
            self.add_label(
                layout, pengesahan_txt,
                panel_x + 10, 725.0, 240.0, 45.0, size=12, bold=True,
                font_family="Arial Narrow", h_align=align_c, v_align=align_vc,
                item_id="TXT_PENGESAHAN_FOOTER",
            )
        else:
            self.add_line(
                layout, 509.0, 419.0, 631.0, 419.0,
                stroke_width=0.8, item_id="LINE_DIV_4",
            )
            self.add_label(
                layout, "Sumber Data dan Riwayat Peta",
                508.88, 422.0, 39.52, 22.0, size=9,
                font_family="Arial Narrow", h_align=align_l, v_align=align_t,
                item_id="TXT_SUMBER_HEADER",
            )
            self.add_label(
                layout, cfg["sumber_data"],
                546.91, 422.0, 86.56, 22.0, size=9,
                font_family="Arial Narrow", h_align=align_l, v_align=align_t,
                item_id="TXT_SUMBER_ISI",
            )
            self.add_label(
                layout, "Catatan",
                511.0, 446.515, 37.39, 4.65, size=9,
                font_family="Arial Narrow", h_align=align_l, v_align=align_t,
                item_id="TXT_CATATAN_HEADER",
            )
            self.add_label(
                layout, cfg["catatan"],
                546.91, 446.515, 86.56, 7.66, size=9,
                font_family="Arial Narrow", h_align=align_l, v_align=align_t,
                item_id="TXT_CATATAN_ISI",
            )
            self.add_label(
                layout, pengesahan_txt,
                511.0, 457.75, 118.0, 32.4, size=8, bold=True,
                font_family="Arial Narrow", h_align=align_c, v_align=align_vc,
                item_id="TXT_PENGESAHAN_FOOTER",
            )

        manager.addLayout(layout)

        if cfg["output_qpt"]:
            try:
                from pathlib import Path

                Path(cfg["output_qpt"]).parent.mkdir(
                    parents=True, exist_ok=True
                )
                layout.saveAsTemplate(cfg["output_qpt"], QgsReadWriteContext())
            except Exception as exc:
                LOGGER.warning("Simpan QPT: %s", exc)

        if cfg["open_designer"] and self.iface is not None:
            try:
                self.iface.openLayoutDesigner(layout)
            except Exception as exc:
                LOGGER.warning("Buka layout designer: %s", exc)

        return layout

    def _paper_and_geometry(self, config):
        page_w, page_h, is_a0, _, generic = _resolve_paper(_as_dict(config))
        geo = _resolve_geometry(page_w, page_h, is_a0, generic)
        return page_w, page_h, is_a0, geo


def generate_peta_desa_layout(iface, cfg=None):
    config = _as_dict(cfg)
    data = _normalise(config, *_paper_and_geometry(config))
    engine = PetaDesaLayoutGenerator(
        project=QgsProject.instance(), iface=iface
    )
    return engine.generate_layout(data)


def _paper_and_geometry(config):
    data = _as_dict(config)
    page_w, page_h, is_a0, _, generic = _resolve_paper(data)
    geo = _resolve_geometry(page_w, page_h, is_a0, generic)
    return page_w, page_h, is_a0, geo
