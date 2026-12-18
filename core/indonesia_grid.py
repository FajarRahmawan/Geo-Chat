# -*- coding: utf-8 -*-
"""Indonesian Dual-Coordinate Map Grid (Top/Right: DMS BT/LS, Bottom/Left: UTM mT/mU, Inside: Cross +)."""

import math
from typing import Tuple


DMS_EXPRESSION = (
    "with_variable('val', abs(@grid_number), "
    "with_variable('d', floor(@val), "
    "with_variable('m_rem', (@val - @d) * 60, "
    "with_variable('m', floor(@m_rem), "
    "with_variable('s', round((@m_rem - @m) * 60), "
    "to_string(if(@s = 60, @d + if(@m = 59, 1, 0), @d)) || '° ' || "
    "lpad(to_string(if(@s = 60, if(@m = 59, 0, @m + 1), @m)), 2, '0') || ''' ' || "
    "lpad(to_string(if(@s = 60, 0, @s)), 2, '0') || '\" ' || "
    "if(@grid_axis = 'x', "
    "if(@grid_number >= 0, 'BT', 'BB'), "
    "if(@grid_number >= 0, 'LU', 'LS'))"
    ")))))"
)

UTM_EXPRESSION = "to_string(round(@grid_number, 0)) || if(@grid_axis = 'x', ' mT', ' mU')"


def _nice_metric_interval(span_m: float, target_divs: int = 3) -> float:
    if span_m <= 0:
        return 250.0
    raw = span_m / max(1, target_divs)
    mag = 10 ** math.floor(math.log10(raw))
    for mult in (1.0, 2.0, 2.5, 5.0, 10.0):
        cand = mult * mag
        if cand >= raw:
            return cand
    return 10.0 * mag


def _nice_degree_interval(span_deg: float, target_divs: int = 3) -> float:
    if span_deg <= 0:
        return 1.0 / 3600.0
    raw_sec = (span_deg / max(1, target_divs)) * 3600.0
    nice_secs = (
        1, 2, 5, 10, 15, 20, 30,
        60, 120, 300, 600, 900, 1800,
        3600, 7200, 18000, 36000,
    )
    for s in nice_secs:
        if s >= raw_sec:
            return s / 3600.0
    return max(1.0, round(raw_sec / 3600.0))


def _extent_in_crs(map_item, target_crs) -> Tuple[float, float, float, float]:
    from qgis.core import QgsCoordinateTransform, QgsProject

    project = QgsProject.instance()
    src_crs = map_item.crs()
    if not src_crs.isValid():
        src_crs = project.crs()
    ext = map_item.extent()
    if ext.isEmpty() or ext.isNull():
        return 0.0, 0.0, 0.0, 0.0
    if src_crs.isValid() and target_crs.isValid() and src_crs != target_crs:
        xform = QgsCoordinateTransform(src_crs, target_crs, project)
        ext = xform.transformBoundingBox(ext)
    w = ext.width()
    h = ext.height()
    cx = ext.center().x()
    cy = ext.center().y()
    if any(math.isnan(v) or math.isinf(v) for v in (w, h, cx, cy)):
        return 0.0, 0.0, 0.0, 0.0
    return w, h, cx, cy


def detect_utm_crs(map_item):
    """Detect the appropriate UTM CRS (WGS84 / SRGI2013) from the map extent center."""
    from qgis.core import QgsCoordinateReferenceSystem

    wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
    _, _, lon, lat = _extent_in_crs(map_item, wgs84)
    # Fallback to Indonesia center if extent is empty/zero/NaN
    if (lon == 0.0 and lat == 0.0) or math.isnan(lon) or math.isnan(lat):
        lon, lat = 115.68, -3.22
    zone = max(1, min(60, int((lon + 180.0) / 6.0) + 1))
    epsg = (32600 + zone) if lat >= 0 else (32700 + zone)
    return QgsCoordinateReferenceSystem(f"EPSG:{epsg}")


def apply_indonesia_dual_grid(
    map_item,
    scale_factor: float = 1.0,
    show_geo_lines: bool = True,
    replace_existing: bool = True,
) -> Tuple[str, str]:
    """Apply Indonesian dual grid (Top/Right DMS BT/LS, Bottom/Left UTM mT/mU, Cross +).

    Returns (geo_crs_authid, utm_crs_authid).
    """
    from qgis.core import (
        QgsCoordinateReferenceSystem,
        QgsLineSymbol,
        QgsLayoutItemMapGrid,
        QgsMarkerSymbol,
    )
    from qgis.PyQt.QtGui import QColor, QFont

    k = max(0.5, float(scale_factor))
    if replace_existing:
        grids = map_item.grids()
        for idx in range(grids.size() - 1, -1, -1):
            grids.removeGrid(grids.grid(idx).id())

    font_size = max(6, int(round(7.5 * k)))
    geo_crs = QgsCoordinateReferenceSystem("EPSG:4326")
    utm_crs = detect_utm_crs(map_item)

    # --- 1. Grid Geografis (Top & Right: DMS BT / LS / LU) ---
    geo_grid = QgsLayoutItemMapGrid("Grid_Geografis_ID", map_item)
    geo_grid.setEnabled(True)
    geo_grid.setCrs(geo_crs)
    geo_grid.setStyle(
        QgsLayoutItemMapGrid.Solid if show_geo_lines else QgsLayoutItemMapGrid.FrameAnnotationsOnly
    )
    if show_geo_lines:
        line_sym = QgsLineSymbol.createSimple(
            {"color": "96,165,250,150", "width": f"{0.18 * k:.2f}"}
        )
        geo_grid.setLineSymbol(line_sym)

    geo_grid.setFrameStyle(QgsLayoutItemMapGrid.ExteriorTicks)
    geo_grid.setFramePenSize(0.35 * k)
    geo_grid.setFramePenColor(QColor("#1E40AF"))

    gw, gh, _, _ = _extent_in_crs(map_item, geo_crs)
    deg_interval = _nice_degree_interval(max(gw, gh), target_divs=3)
    geo_grid.setIntervalX(deg_interval)
    geo_grid.setIntervalY(deg_interval)

    geo_grid.setAnnotationEnabled(True)
    geo_grid.setAnnotationFormat(QgsLayoutItemMapGrid.CustomFormat)
    geo_grid.setAnnotationExpression(DMS_EXPRESSION)
    geo_grid.setAnnotationFont(QFont("Arial", font_size))
    geo_grid.setAnnotationFontColor(QColor("#1E3A8A"))
    geo_grid.setAnnotationFrameDistance(1.5 * k)

    geo_grid.setAnnotationDisplay(QgsLayoutItemMapGrid.ShowAll, QgsLayoutItemMapGrid.Top)
    geo_grid.setAnnotationDisplay(QgsLayoutItemMapGrid.ShowAll, QgsLayoutItemMapGrid.Right)
    geo_grid.setAnnotationDisplay(QgsLayoutItemMapGrid.HideAll, QgsLayoutItemMapGrid.Left)
    geo_grid.setAnnotationDisplay(QgsLayoutItemMapGrid.HideAll, QgsLayoutItemMapGrid.Bottom)
    geo_grid.setAnnotationDirection(QgsLayoutItemMapGrid.Horizontal, QgsLayoutItemMapGrid.Top)
    geo_grid.setAnnotationDirection(QgsLayoutItemMapGrid.Vertical, QgsLayoutItemMapGrid.Right)

    map_item.grids().addGrid(geo_grid)

    # --- 2. Grid UTM (Bottom & Left: mT / mU + Cross (+) inside) ---
    utm_grid = QgsLayoutItemMapGrid("Grid_UTM_ID", map_item)
    utm_grid.setEnabled(True)
    utm_grid.setCrs(utm_crs)
    utm_grid.setStyle(QgsLayoutItemMapGrid.Cross)
    utm_grid.setCrossLength(3.2 * k)

    cross_sym = QgsLineSymbol.createSimple(
        {"color": "15,23,42,220", "width": f"{0.25 * k:.2f}"}
    )
    utm_grid.setLineSymbol(cross_sym)

    utm_grid.setFrameStyle(QgsLayoutItemMapGrid.ExteriorTicks)
    utm_grid.setFramePenSize(0.35 * k)
    utm_grid.setFramePenColor(QColor("#0F172A"))

    uw, uh, _, _ = _extent_in_crs(map_item, utm_crs)
    utm_interval = _nice_metric_interval(max(uw, uh), target_divs=3)
    utm_grid.setIntervalX(utm_interval)
    utm_grid.setIntervalY(utm_interval)

    utm_grid.setAnnotationEnabled(True)
    utm_grid.setAnnotationFormat(QgsLayoutItemMapGrid.CustomFormat)
    utm_grid.setAnnotationExpression(UTM_EXPRESSION)
    utm_grid.setAnnotationFont(QFont("Arial", font_size))
    utm_grid.setAnnotationFontColor(QColor("#0F172A"))
    utm_grid.setAnnotationFrameDistance(1.5 * k)

    utm_grid.setAnnotationDisplay(QgsLayoutItemMapGrid.ShowAll, QgsLayoutItemMapGrid.Bottom)
    utm_grid.setAnnotationDisplay(QgsLayoutItemMapGrid.ShowAll, QgsLayoutItemMapGrid.Left)
    utm_grid.setAnnotationDisplay(QgsLayoutItemMapGrid.HideAll, QgsLayoutItemMapGrid.Top)
    utm_grid.setAnnotationDisplay(QgsLayoutItemMapGrid.HideAll, QgsLayoutItemMapGrid.Right)
    utm_grid.setAnnotationDirection(QgsLayoutItemMapGrid.Horizontal, QgsLayoutItemMapGrid.Bottom)
    utm_grid.setAnnotationDirection(QgsLayoutItemMapGrid.Vertical, QgsLayoutItemMapGrid.Left)

    map_item.grids().addGrid(utm_grid)
    map_item.updateBoundingRect()
    return geo_crs.authid(), utm_crs.authid()
