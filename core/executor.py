# -*- coding: utf-8 -*-
"""Extracts and executes PyQGIS code blocks safely inside QGIS."""

import io
import logging
import re
import traceback
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass
from typing import List

LOGGER = logging.getLogger("OCAsisten.Executor")


_CODE_BLOCK_RE = re.compile(
    r"```(?:python|py|pyqgis)?\s*\n(.*?)```",
    re.IGNORECASE | re.DOTALL,
)


@dataclass
class ExecutionResult:
    """Result of running a PyQGIS snippet."""

    ok: bool
    stdout: str = ""
    stderr: str = ""
    error: str = ""


def extract_python_blocks(text: str) -> List[str]:
    """Extract all fenced Python code blocks from an AI response."""
    if not text:
        return []
    blocks = [m.group(1).strip() for m in _CODE_BLOCK_RE.finditer(text)]
    return [b for b in blocks if b]


def build_pyqgis_namespace(iface) -> dict:
    """Build execution namespace with common PyQGIS & Layout classes."""
    ns = {
        "__name__": "__oc_asisten__",
        "iface": iface,
    }
    try:
        from . import (
            big_downloader,
            indonesia_grid,
            perka_big_spec,
            peta_desa_layout,
        )
        ns["big_downloader"] = big_downloader
        ns["indonesia_grid"] = indonesia_grid
        ns["apply_indonesia_dual_grid"] = (
            indonesia_grid.apply_indonesia_dual_grid
        )
        ns["peta_desa_layout"] = peta_desa_layout
        ns["perka_big_spec"] = perka_big_spec
        ns["PerKaBIGSpec"] = perka_big_spec.PerKaBIGSpec
        ns["PetaDesaConfig"] = peta_desa_layout.PetaDesaConfig
        ns["PetaDesaLayoutGenerator"] = (
            peta_desa_layout.PetaDesaLayoutGenerator
        )
        ns["generate_peta_desa_layout"] = (
            peta_desa_layout.generate_peta_desa_layout
        )
        ns["recommend_scale"] = peta_desa_layout.recommend_scale
        ns["PAPER_LAYOUT_OPTIONS"] = peta_desa_layout.PAPER_LAYOUT_OPTIONS
    except Exception as exc:
        LOGGER.debug("Layout helper import skipped: %s", exc)

    try:
        import processing  # type: ignore
        ns["processing"] = processing
    except Exception as exc:
        LOGGER.debug("Processing import skipped: %s", exc)

    try:
        import qgis.core as qgis_core
        import qgis.utils as qgis_utils
        from qgis.PyQt.QtCore import QMetaType
        from qgis.PyQt.QtGui import QColor, QFont

        ns["qgis_core"] = qgis_core
        ns["qgis_utils"] = qgis_utils
        ns["QMetaType"] = QMetaType
        ns["QColor"] = QColor
        ns["QFont"] = QFont
        try:
            from qgis.PyQt.QtCore import QVariant

            ns["QVariant"] = QVariant
        except ImportError:
            pass

        symbols = [
            "QgsProject",
            "QgsVectorLayer",
            "QgsRasterLayer",
            "QgsMapLayer",
            "QgsFeature",
            "QgsField",
            "QgsGeometry",
            "QgsPointXY",
            "QgsRectangle",
            "QgsCoordinateReferenceSystem",
            "QgsCoordinateTransform",
            "QgsWkbTypes",
            "QgsPrintLayout",
            "QgsLayoutItemMap",
            "QgsLayoutItemLabel",
            "QgsLayoutItemLegend",
            "QgsLayoutItemScaleBar",
            "QgsLayoutItemPicture",
            "QgsLayoutItemShape",
            "QgsLayoutPoint",
            "QgsLayoutSize",
            "QgsLayoutExporter",
            "QgsUnitTypes",
            "QgsLayoutItemPage",
            "QgsLayoutItemMapGrid",
            "QgsLayoutItemMapOverview",
            "QgsFillSymbol",
            "QgsLineSymbol",
            "QgsScaleBarSettings",
            "QgsLegendStyle",
            "QgsReadWriteContext",
            "QgsDistanceArea",
            "QgsApplication",
            "QgsSymbol",
            "QgsSingleSymbolRenderer",
            "QgsCategorizedSymbolRenderer",
            "QgsGraduatedSymbolRenderer",
            "QgsRendererCategory",
            "QgsRendererRange",
            "QgsClassificationQuantile",
            "QgsClassificationEqualInterval",
        ]
        for name in symbols:
            if hasattr(qgis_core, name):
                ns[name] = getattr(qgis_core, name)
    except Exception as exc:
        LOGGER.debug("QGIS core symbols skipped: %s", exc)

    return ns


def execute_pyqgis(code: str, iface) -> ExecutionResult:
    """Execute PyQGIS code on the current thread and capture output/errors."""
    if not code or not code.strip():
        return ExecutionResult(
            ok=False, error="Tidak ada kode untuk dijalankan."
        )

    ns = build_pyqgis_namespace(iface)
    out_buf = io.StringIO()
    err_buf = io.StringIO()

    try:
        compiled = compile(code, "<oc_asisten_pyqgis>", "exec")
        with redirect_stdout(out_buf), redirect_stderr(err_buf):
            exec(compiled, ns, ns)  # nosec B102
        if iface is not None:
            try:
                iface.mapCanvas().refresh()
            except Exception as exc:
                LOGGER.debug("Canvas refresh skipped: %s", exc)
        return ExecutionResult(
            ok=True,
            stdout=out_buf.getvalue().strip(),
            stderr=err_buf.getvalue().strip(),
        )
    except Exception:
        return ExecutionResult(
            ok=False,
            stdout=out_buf.getvalue().strip(),
            stderr=err_buf.getvalue().strip(),
            error=traceback.format_exc(),
        )
