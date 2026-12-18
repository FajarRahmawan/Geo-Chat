# -*- coding: utf-8 -*-
"""Inspects the current QGIS project, layers, and print layouts for AI context."""

from typing import List


def collect_qgis_context(iface) -> str:
    """Return a concise, structured summary of the active QGIS project."""
    try:
        from qgis.core import (
            QgsMapLayer,
            QgsProject,
            QgsWkbTypes,
        )
    except ImportError:
        return "[Konteks QGIS tidak tersedia di luar lingkungan QGIS]"

    lines: List[str] = ["=== KONTEKS PROYEK QGIS SAAT INI ==="]
    project = QgsProject.instance()

    proj_file = project.fileName() or "(Proyek belum disimpan)"
    proj_crs = project.crs().authid() if project.crs().isValid() else "(Belum diatur)"
    lines.append(f"File Proyek: {proj_file}")
    lines.append(f"CRS Proyek: {proj_crs}")

    if iface is not None:
        try:
            canvas = iface.mapCanvas()
            ext = canvas.extent()
            lines.append(
                f"Canvas Extent: [{ext.xMinimum():.4f}, {ext.yMinimum():.4f}, "
                f"{ext.xMaximum():.4f}, {ext.yMaximum():.4f}] | Scale: 1:{canvas.scale():.0f}"
            )
        except Exception:
            pass

    active_layer = iface.activeLayer() if iface is not None else None
    active_id = active_layer.id() if active_layer is not None else None

    layers = list(project.mapLayers().values())
    lines.append(f"\nDaftar Layer ({len(layers)}):")
    if not layers:
        lines.append("  (Tidak ada layer dimuat)")
    else:
        for lyr in layers:
            marker = " [AKTIF]" if lyr.id() == active_id else ""
            crs_id = lyr.crs().authid() if lyr.crs().isValid() else "Invalid"
            if lyr.type() == QgsMapLayer.VectorLayer:
                geom_name = QgsWkbTypes.displayString(lyr.wkbType())
                feat_count = lyr.featureCount()
                all_fields = list(lyr.fields())
                fields = [f"{f.name()}:{f.typeName()}" for f in all_fields[:20]]
                more = f" (+{len(all_fields) - 20} field)" if len(all_fields) > 20 else ""
                lines.append(
                    f"  - Vector '{lyr.name()}'{marker} | id={lyr.id()} | geom={geom_name} "
                    f"| fitur={feat_count} | CRS={crs_id}"
                )
                if fields:
                    lines.append(f"    Fields: {', '.join(fields)}{more}")
            elif lyr.type() == QgsMapLayer.RasterLayer:
                lines.append(
                    f"  - Raster '{lyr.name()}'{marker} | id={lyr.id()} "
                    f"| {lyr.width()}x{lyr.height()} px | bands={lyr.bandCount()} | CRS={crs_id}"
                )
            else:
                lines.append(f"  - Layer '{lyr.name()}'{marker} | id={lyr.id()} | CRS={crs_id}")

    # Print Layouts
    try:
        layout_mgr = project.layoutManager()
        layouts = layout_mgr.layouts()
        lines.append(f"\nDaftar Print Layout ({len(layouts)}):")
        if not layouts:
            lines.append("  (Belum ada Print Layout)")
        else:
            for layout in layouts:
                page_info = ""
                try:
                    pages = layout.pageCollection().pages()
                    if pages:
                        sz = pages[0].pageSize()
                        page_info = f" ({sz.width():.1f}x{sz.height():.1f} mm, {len(pages)} hal)"
                except Exception:
                    pass
                lines.append(f"  - Layout '{layout.name()}'{page_info}")
                try:
                    items = [
                        it for it in layout.items()
                        if hasattr(it, "displayName") and type(it).__name__ != "QgsLayoutItemPage"
                    ]
                    for it in items[:25]:
                        pos = it.positionWithUnits()
                        sz = it.sizeWithUnits()
                        item_id = it.id() or "-"
                        lines.append(
                            f"      * {type(it).__name__} (id='{item_id}', label='{it.displayName()}') "
                            f"pos=({pos.x():.1f},{pos.y():.1f}) size=({sz.width():.1f}x{sz.height():.1f})"
                        )
                except Exception:
                    pass
    except Exception:
        pass

    return "\n".join(lines)
