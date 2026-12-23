# -*- coding: utf-8 -*-
"""BIG Geospatial Data Downloader inspired by ahzastudio/bigtools-web."""

import gzip
import http.client
import json
import logging
import os
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Callable, Dict, Optional, Tuple

from .geodata_catalog import BIG_KSP_ITEMS, BNPB_ITEMS

LOGGER = logging.getLogger("OCAsisten.BigDownloader")


BIG_RBI_REST = "https://geoservices.big.go.id/rbi/rest/services"
BIG_RASTER_REST = "https://geoservices.big.go.id/raster/rest/services"
BIG_KSP_REST = "https://kspservices.big.go.id/satupeta/rest/services/PUBLIK"
BNPB_REST = "https://gis.bnpb.go.id/server/rest/services/inarisk"
INAGEOPORTAL_URL = "https://tanahair.indonesia.go.id/portal-web"

# Catalog of verified public BIG ArcGIS REST / Raster / Basemap services
BIG_DATASETS: Dict[str, Dict[str, str]] = {
    "demnas_index": {
        "name": "Indeks Tile DEMNAS (Digital Elevation Model)",
        "kind": "arcgis_vector",
        "url": f"{BIG_RBI_REST}/INDEKS/DEM_Nasional/MapServer/0",
        "description": (
            "Grid indeks lembar DEMNAS untuk mengetahui nomor NLP/tile "
            "yang perlu diunduh."
        ),
        "folder": "BIG/SUMBER_DAYA_ALAM_DAN_LINGKUNGAN",
    },
    "demnas_image": {
        "name": "DEMNAS Elevation (ArcGIS ImageServer / Export)",
        "kind": "raster_export",
        "url": f"{BIG_RASTER_REST}/DEMNAS/DEM_Indonesia/ImageServer",
        "description": (
            "Unduh potongan raster DEMNAS (GeoTIFF) sesuai bounding box "
            "canvas/layer."
        ),
        "folder": "BIG/SUMBER_DAYA_ALAM_DAN_LINGKUNGAN",
    },
    "batnas_image": {
        "name": "BATNAS Bathymetry (ArcGIS ImageServer / Export)",
        "kind": "raster_export",
        "url": (
            f"{BIG_RASTER_REST}/BATNAS/Grid_Batimetri_Indonesia/ImageServer"
        ),
        "description": (
            "Unduh potongan raster BATNAS (GeoTIFF) sesuai bounding box "
            "canvas/layer."
        ),
        "folder": "BIG/SUMBER_DAYA_ALAM_DAN_LINGKUNGAN",
    },
    "batnas_index": {
        "name": "Indeks BATNAS (Hipsografi Laut 1:500.000)",
        "kind": "arcgis_vector",
        "url": f"{BIG_RBI_REST}/INDEKS/Hipsografi_Laut_500K/MapServer/0",
        "description": (
            "Indeks lembar batimetri/hipsografi laut BIG 1:500.000."
        ),
        "folder": "BIG/SUMBER_DAYA_ALAM_DAN_LINGKUNGAN",
    },
    "rbi_basemap": {
        "name": "Basemap RBI (Rupa Bumi Indonesia) - WMTS",
        "kind": "wmts",
        "url": (
            f"{BIG_RBI_REST}/BASEMAP/Rupabumi_Indonesia/MapServer"
            "/WMTS/1.0.0/WMTSCapabilities.xml"
        ),
        "description": "Layer basemap Rupabumi Indonesia resmi BIG (WMTS).",
    },
}

for _item in BNPB_ITEMS:
    BIG_DATASETS[_item["key"]] = {
        "name": _item["name"],
        "kind": _item["kind"],
        "url": _item["url"],
        "folder": _item["folder"],
    }

for _item in BIG_KSP_ITEMS:
    if not _item["is_group"]:
        _k = f"BIG_KSP_{_item['folder']}_{_item['id']}"
        BIG_DATASETS[_k] = {
            "name": _item["name"],
            "kind": "arcgis_vector",
            "url": _item["url"],
            "folder": f"BIG/{_item['folder']}",
        }

for _item in BNPB_ITEMS:
    BIG_DATASETS[_item["key"]] = {
        "name": _item["name"],
        "kind": _item["kind"],
        "url": _item["url"],
        "folder": _item["folder"],
    }


@dataclass
class DownloadResult:
    ok: bool
    message: str
    output_path: str = ""
    feature_count: int = 0


def _http_get_bytes(url: str, timeout: int = 120, retries: int = 3) -> bytes:
    if urllib.parse.urlparse(url).scheme not in ("http", "https"):
        raise RuntimeError(f"Skema URL tidak diizinkan: {url}")
    last_exc = None
    for attempt in range(retries):
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (QGIS OC-Asisten BIG-Downloader)",
                "Accept": "*/*",
                "Accept-Encoding": "gzip",
            },
        )
        try:
            ctx = ssl.create_default_context()
            with urllib.request.urlopen(  # nosec B310
                req, timeout=timeout, context=ctx
            ) as resp:
                raw = resp.read()
                enc = (resp.headers.get("Content-Encoding") or "").lower()
                if enc == "gzip":
                    raw = gzip.decompress(raw)
                return raw
        except urllib.error.HTTPError as err:
            body = err.read().decode("utf-8", errors="replace")[:300]
            detail = body or err.reason
            raise RuntimeError(
                f"HTTP {err.code} dari server BIG: {detail}"
            ) from err
        except (
            http.client.IncompleteRead,
            urllib.error.URLError,
            TimeoutError,
            OSError,
        ) as err:
            last_exc = err
            if attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise RuntimeError(
                f"Gagal terhubung ke server BIG: {err}"
            ) from err
    raise RuntimeError(f"Gagal terhubung ke server BIG: {last_exc}")


def get_bbox_wgs84(
    iface, use_active_layer: bool = False
) -> Tuple[float, float, float, float]:
    """Return (xmin, ymin, xmax, ymax) in EPSG:4326 from layer or canvas."""
    from qgis.core import (
        QgsCoordinateReferenceSystem,
        QgsCoordinateTransform,
        QgsProject,
    )

    project = QgsProject.instance()
    wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")

    if (
        use_active_layer
        and iface is not None
        and iface.activeLayer() is not None
    ):
        layer = iface.activeLayer()
        extent = layer.extent()
        src_crs = layer.crs()
    elif iface is not None:
        canvas = iface.mapCanvas()
        extent = canvas.extent()
        src_crs = canvas.mapSettings().destinationCrs()
        if not src_crs.isValid():
            src_crs = project.crs()
    else:
        raise RuntimeError("Tidak ada canvas atau layer aktif di QGIS.")

    if src_crs.isValid() and src_crs != wgs84:
        xform = QgsCoordinateTransform(src_crs, wgs84, project)
        extent = xform.transformBoundingBox(extent)

    xmin = max(-180.0, min(180.0, extent.xMinimum()))
    ymin = max(-89.9, min(89.9, extent.yMinimum()))
    xmax = max(-180.0, min(180.0, extent.xMaximum()))
    ymax = max(-89.9, min(89.9, extent.yMaximum()))
    return (xmin, ymin, xmax, ymax)


def download_arcgis_vector_geojson(
    dataset_key: str,
    bbox_wgs84: Optional[Tuple[float, float, float, float]],
    output_dir: str,
    where_clause: str = "1=1",
    progress_cb: Optional[Callable[[str], None]] = None,
) -> DownloadResult:
    """Download vector features from BIG ArcGIS REST MapServer as GeoJSON."""
    meta = BIG_DATASETS.get(dataset_key)
    if not meta or meta["kind"] != "arcgis_vector":
        return DownloadResult(
            ok=False,
            message=f"Dataset vektor '{dataset_key}' tidak dikenal.",
        )

    params = {
        "where": where_clause.strip() or "1=1",
        "outFields": "*",
        "returnGeometry": "true",
        "outSR": "4326",
        "f": "geojson",
    }
    if bbox_wgs84 is not None:
        xmin, ymin, xmax, ymax = bbox_wgs84
        params.update(
            {
                "geometry": f"{xmin},{ymin},{xmax},{ymax}",
                "geometryType": "esriGeometryEnvelope",
                "inSR": "4326",
                "spatialRel": "esriSpatialRelIntersects",
            }
        )
    urls_to_try = [meta["url"]]
    if meta.get("fallback_url"):
        urls_to_try.append(meta["fallback_url"])

    last_err = ""
    for base_url in urls_to_try:
        base_clean = base_url.rstrip("/")
        if progress_cb:
            progress_cb(f"Mengunduh dari {base_url}...")
        try:
            id_params = dict(params)
            id_params["f"] = "json"
            id_params["returnIdsOnly"] = "true"
            id_params.pop("returnGeometry", None)
            id_params.pop("outFields", None)
            id_params.pop("outSR", None)

            id_qs = urllib.parse.urlencode(id_params)
            id_bytes = _http_get_bytes(
                f"{base_clean}/query?{id_qs}", timeout=60
            )
            id_json = json.loads(id_bytes.decode("utf-8", errors="replace"))
            if isinstance(id_json, dict) and "error" in id_json:
                err_obj = id_json["error"]
                last_err = err_obj.get("message", str(err_obj))
                continue

            object_ids = (
                id_json.get("objectIds") if isinstance(id_json, dict) else None
            )
            if not object_ids:
                os.makedirs(output_dir, exist_ok=True)
                folder_rel = meta.get("folder", "").replace("/", os.sep)
                final_dir = (
                    os.path.join(output_dir, folder_rel)
                    if folder_rel
                    else output_dir
                )
                os.makedirs(final_dir, exist_ok=True)
                out_file = os.path.join(final_dir, f"{dataset_key}.geojson")
                with open(out_file, "w", encoding="utf-8") as f:
                    json.dump(
                        {"type": "FeatureCollection", "features": []}, f
                    )
                return DownloadResult(
                    ok=True,
                    message=f"Berhasil mengunduh 0 fitur ke {out_file}",
                    output_path=out_file,
                    feature_count=0,
                )

            all_features = []
            batch_size = 10
            for i in range(0, len(object_ids), batch_size):
                batch_ids = object_ids[i:i + batch_size]
                batch_params = {
                    "objectIds": ",".join(str(oid) for oid in batch_ids),
                    "outFields": "*",
                    "returnGeometry": "true",
                    "outSR": "4326",
                    "f": "geojson",
                }
                b_qs = urllib.parse.urlencode(batch_params)
                chunk_bytes = _http_get_bytes(
                    f"{base_clean}/query?{b_qs}",
                    timeout=120,
                )
                chunk_json = json.loads(
                    chunk_bytes.decode("utf-8", errors="replace")
                )
                if isinstance(chunk_json, dict) and "error" in chunk_json:
                    err_obj = chunk_json["error"]
                    raise RuntimeError(err_obj.get("message", str(err_obj)))
                all_features.extend(chunk_json.get("features", []))

            os.makedirs(output_dir, exist_ok=True)
            folder_rel = meta.get("folder", "").replace("/", os.sep)
            final_dir = (
                os.path.join(output_dir, folder_rel)
                if folder_rel
                else output_dir
            )
            os.makedirs(final_dir, exist_ok=True)
            out_file = os.path.join(final_dir, f"{dataset_key}.geojson")
            with open(out_file, "w", encoding="utf-8") as f:
                json.dump(
                    {"type": "FeatureCollection", "features": all_features},
                    f,
                    ensure_ascii=False,
                )

            n_feat = len(all_features)
            return DownloadResult(
                ok=True,
                message=f"Berhasil mengunduh {n_feat} fitur ke {out_file}",
                output_path=out_file,
                feature_count=n_feat,
            )
        except Exception as exc:
            last_err = str(exc)

    return DownloadResult(
        ok=False, message=f"Gagal mengunduh {meta['name']}: {last_err}"
    )


def download_arcgis_raster_geotiff(
    dataset_key: str,
    bbox_wgs84: Tuple[float, float, float, float],
    output_dir: str,
    pixel_size_xy: Optional[Tuple[int, int]] = None,
    progress_cb: Optional[Callable[[str], None]] = None,
) -> DownloadResult:
    """Export GeoTIFF subset from BIG ImageServer for the given bbox."""
    meta = BIG_DATASETS.get(dataset_key)
    if not meta or meta["kind"] != "raster_export":
        return DownloadResult(
            ok=False,
            message=f"Dataset raster '{dataset_key}' tidak dikenal.",
        )

    xmin, ymin, xmax, ymax = bbox_wgs84
    if pixel_size_xy is not None:
        w_px, h_px = pixel_size_xy
    else:
        dx = max(1e-6, abs(xmax - xmin))
        dy = max(1e-6, abs(ymax - ymin))
        max_dim = 1024
        if dx >= dy:
            w_px = max_dim
            h_px = max(256, int(round(max_dim * (dy / dx))))
        else:
            h_px = max_dim
            w_px = max(256, int(round(max_dim * (dx / dy))))

    params = {
        "bbox": f"{xmin},{ymin},{xmax},{ymax}",
        "bboxSR": "4326",
        "imageSR": "4326",
        "size": f"{w_px},{h_px}",
        "format": "tiff",
        "pixelType": "F32",
        "noData": "-9999",
        "noDataInterpretation": "esriNoDataMatchAny",
        "interpolation": "RSP_BilinearInterpolation",
        "f": "image",
    }
    qs = urllib.parse.urlencode(params)
    full_url = f"{meta['url'].rstrip('/')}/exportImage?{qs}"
    if progress_cb:
        progress_cb(f"Mengunduh raster {meta['name']}...")

    try:
        raw_bytes = _http_get_bytes(full_url, timeout=120)
        if raw_bytes.lstrip().startswith(b"{"):
            err_json = json.loads(raw_bytes.decode("utf-8", errors="replace"))
            err_msg = err_json.get("error", err_json)
            return DownloadResult(
                ok=False,
                message=f"Server BIG mengembalikan error: {err_msg}",
            )
        os.makedirs(output_dir, exist_ok=True)
        folder_rel = meta.get("folder", "").replace("/", os.sep)
        final_dir = (
            os.path.join(output_dir, folder_rel) if folder_rel else output_dir
        )
        os.makedirs(final_dir, exist_ok=True)
        out_file = os.path.join(final_dir, f"{dataset_key}.tif")
        with open(out_file, "wb") as f:
            f.write(raw_bytes)
        return DownloadResult(
            ok=True,
            message=f"Berhasil mengunduh raster GeoTIFF ke {out_file}",
            output_path=out_file,
        )
    except Exception as exc:
        return DownloadResult(
            ok=False, message=f"Gagal mengunduh {meta['name']}: {exc}"
        )


def add_rbi_basemap_to_qgis(iface) -> DownloadResult:
    """Add BIG Rupabumi Indonesia WMTS basemap to QGIS and zoom to extent."""
    from qgis.core import (
        QgsCoordinateReferenceSystem,
        QgsCoordinateTransform,
        QgsProject,
        QgsRasterLayer,
        QgsRectangle,
    )

    meta = BIG_DATASETS["rbi_basemap"]
    uri = (
        "contextualWMSLegend=0&crs=EPSG:3857&dpiMode=7&featureCount=10"
        "&format=image/png&layers=BASEMAP_Rupabumi_Indonesia&styles=default"
        f"&tileMatrixSet=GoogleMapsCompatible&url={meta['url']}"
    )
    layer = QgsRasterLayer(uri, "RBI Basemap (BIG WMTS)", "wms")
    if not layer.isValid():
        err_txt = layer.error().message()
        return DownloadResult(
            ok=False,
            message=f"Layer WMTS RBI BIG tidak valid: {err_txt}",
        )

    project = QgsProject.instance()
    crs_unset = (
        not project.crs().isValid() or project.crs().authid() == "EPSG:4326"
    )
    if not project.mapLayers() and crs_unset:
        project.setCrs(QgsCoordinateReferenceSystem("EPSG:3857"))

    project.addMapLayer(layer)
    if iface is not None:
        try:
            canvas = iface.mapCanvas()
            indonesia_wgs84 = QgsRectangle(94.5, -11.5, 141.5, 6.5)
            wgs84 = QgsCoordinateReferenceSystem("EPSG:4326")
            proj_crs = project.crs()
            if proj_crs.isValid() and proj_crs != wgs84:
                xform = QgsCoordinateTransform(wgs84, proj_crs, project)
                indonesia_ext = xform.transformBoundingBox(indonesia_wgs84)
            else:
                indonesia_ext = indonesia_wgs84
            canvas.setExtent(indonesia_ext)
            canvas.refresh()
        except Exception:
            iface.mapCanvas().refresh()
    return DownloadResult(
        ok=True,
        message=(
            "Basemap RBI (BIG) ditambahkan dan peta diarahkan ke "
            "wilayah Indonesia."
        ),
    )


def load_file_into_qgis(
    file_path: str, layer_name: str, is_raster: bool = False
) -> bool:
    """Load a downloaded GeoJSON or GeoTIFF into the active QGIS project."""
    from qgis.core import (
        QgsContrastEnhancement,
        QgsProject,
        QgsRasterBandStats,
        QgsRasterLayer,
        QgsRasterRange,
        QgsSingleBandGrayRenderer,
        QgsVectorLayer,
    )

    if is_raster:
        lyr = QgsRasterLayer(file_path, layer_name)
        if not lyr.isValid():
            return False
        try:
            dp = lyr.dataProvider()
            dp.setUserNoDataValue(
                1,
                [
                    QgsRasterRange(-3.5e38, -1000.0),
                ],
            )
            cmin, cmax = dp.cumulativeCut(1, 0.02, 0.98)
            if cmin is None or cmax is None or cmin >= cmax:
                stat_flags = (
                    QgsRasterBandStats.Stats.Min | QgsRasterBandStats.Stats.Max
                )
                stats = dp.bandStatistics(1, stat_flags)
                cmin, cmax = stats.minimumValue, stats.maximumValue
            if cmin is not None and cmax is not None and cmax > cmin:
                renderer = QgsSingleBandGrayRenderer(dp, 1)
                ce = QgsContrastEnhancement(dp.dataType(1))
                alg = QgsContrastEnhancement.ContrastEnhancementAlgorithm
                ce.setContrastEnhancementAlgorithm(
                    alg.StretchToMinimumMaximum
                )
                ce.setMinimumValue(cmin)
                ce.setMaximumValue(cmax)
                renderer.setContrastEnhancement(ce)
                lyr.setRenderer(renderer)
                lyr.triggerRepaint()
        except Exception as exc:
            LOGGER.debug("Contrast enhancement skipped: %s", exc)
        QgsProject.instance().addMapLayer(lyr)
        return True

    lyr = QgsVectorLayer(file_path, layer_name, "ogr")
    if lyr.isValid():
        QgsProject.instance().addMapLayer(lyr)
        return True
    return False
