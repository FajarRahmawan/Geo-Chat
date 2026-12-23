# -*- coding: utf-8 -*-
"""BMKG Radar Cuaca (CMAX dBZ) & Petir downloader/loader for QGIS."""

import json
import logging
import math
import os
import re
import ssl
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple

LOGGER = logging.getLogger("OCAsisten.BmkgRadar")


BMKG_RADAR_PAGE = "https://www.bmkg.go.id/cuaca/radar"
BMKG_WMS_URL = "https://www.bmkg.go.id/cuaca/radar/wms"
BMKG_PETIR_URL = "https://www.bmkg.go.id/cuaca/radar/petir"

BMKG_RAIN_LEGEND = [
    ("Sangat Ringan", "#07FEF6", 5),
    ("Sangat Ringan", "#0095FF", 10),
    ("Sangat Ringan", "#0002FE", 15),
    ("Ringan", "#01FE03", 20),
    ("Ringan", "#00C703", 25),
    ("Ringan", "#009902", 30),
    ("Sedang", "#FFFE00", 35),
    ("Sedang", "#FFC801", 40),
    ("Lebat", "#FF7707", 45),
    ("Lebat", "#FB0103", 50),
    ("Sangat Lebat", "#C90002", 55),
    ("Sangat Lebat", "#980001", 60),
    ("Sangat Lebat", "#FF00FF", 65),
    ("Sangat Lebat", "#9800FE", 70),
]

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Referer": BMKG_RADAR_PAGE,
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
    ),
    "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
}


def _ssl_ctx():
    return ssl.create_default_context()


def _wgs84_to_webmercator(x: float, y: float) -> Tuple[float, float]:
    """Convert EPSG:4326 degrees to EPSG:3857 meters (BMKG WMS requirement)."""
    r = 6378137.0
    mx = r * math.radians(max(-180.0, min(180.0, x)))
    lat = max(-85.05112878, min(85.05112878, y))
    my = r * math.log(math.tan(math.pi / 4.0 + math.radians(lat) / 2.0))
    return mx, my


def _http_get(
    url: str,
    extra_headers: Optional[Dict[str, str]] = None,
    timeout: int = 25,
) -> bytes:
    if urllib.parse.urlparse(url).scheme not in ("http", "https"):
        raise RuntimeError(f"Skema URL tidak diizinkan: {url}")
    hdrs = dict(_HEADERS)
    if extra_headers:
        hdrs.update(extra_headers)
    try:
        import requests

        resp = requests.get(url, headers=hdrs, timeout=timeout, verify=True)
        resp.raise_for_status()
        return resp.content
    except ImportError:
        req = urllib.request.Request(url, headers=hdrs)
        ctx = _ssl_ctx()
        with urllib.request.urlopen(  # nosec B310
            req, timeout=timeout, context=ctx
        ) as resp:
            return resp.read()


def _format_wib_label(timestamp_str: str) -> str:
    m = re.match(
        r"^(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})$", str(timestamp_str or "")
    )
    if not m:
        return timestamp_str
    y, mo, d, hh, mm = map(int, m.groups())
    dt_utc = datetime(y, mo, d, hh, mm, tzinfo=timezone.utc)
    dt_wib = dt_utc + timedelta(hours=7)
    months = [
        "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
        "Jul", "Agu", "Sep", "Okt", "Nov", "Des",
    ]
    mon = months[dt_wib.month - 1]
    return (
        f"{dt_wib.hour:02d}.{dt_wib.minute:02d} WIB "
        f"({dt_wib.day:02d} {mon} {dt_wib.year})"
    )


def fetch_bmkg_radar_layers() -> Tuple[List[Dict[str, str]], str]:
    """Fetch available BMKG radar timestamps from the public radar page."""
    raw_html = _http_get(BMKG_RADAR_PAGE, timeout=20)
    html = raw_html.decode("utf-8", errors="replace")

    m = re.search(r'id="__NUXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        raise RuntimeError("Data radar BMKG tidak ditemukan di halaman.")
    arr = json.loads(m.group(1))

    auth_value = ""
    for item in arr:
        if isinstance(item, dict) and "$sauth-token" in item:
            idx = item["$sauth-token"]
            if isinstance(idx, int) and 0 <= idx < len(arr):
                auth_value = str(arr[idx])
                break

    layers: List[Dict[str, str]] = []
    seen = set()
    for item in arr:
        if isinstance(item, dict) and "name" in item and "timestamp" in item:
            name_idx = item["name"]
            ts_idx = item["timestamp"]
            if isinstance(name_idx, int) and isinstance(ts_idx, int):
                name = str(arr[name_idx])
                ts = str(arr[ts_idx])
                is_cmax = name.startswith("sidarma_mosaic_cmax:")
                if is_cmax and name not in seen:
                    seen.add(name)
                    layers.append(
                        {
                            "name": name,
                            "timestamp": ts,
                            "label": _format_wib_label(ts),
                        }
                    )

    layers.sort(key=lambda x: x["timestamp"], reverse=True)
    if len(layers) < 6:
        try:
            last_ts = layers[-1]["timestamp"] if layers else ""
            extra_layers = _probe_recent_layers(arr, last_ts)
            known = {item["timestamp"] for item in layers}
            for el in extra_layers:
                if el["timestamp"] not in known:
                    layers.append(el)
            layers.sort(key=lambda x: x["timestamp"], reverse=True)
        except Exception as exc:
            LOGGER.debug("Probe BMKG layers skipped: %s", exc)
    return layers, auth_value


def _probe_recent_layers(arr, last_ts: str) -> List[Dict[str, str]]:
    """Probe older 5-minute radar slots via BMKG WMS when SSR omits them."""
    m = re.match(r"^(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})$", str(last_ts or ""))
    if not m:
        return []
    y, mo, d, hh, mm = map(int, m.groups())
    dt = datetime(y, mo, d, hh, mm, tzinfo=timezone.utc)
    prefix = ""
    for item in arr:
        if isinstance(item, dict) and "name" in item:
            idx = item["name"]
            if isinstance(idx, int) and 0 <= idx < len(arr):
                nm = str(arr[idx])
                if nm.startswith("sidarma_mosaic_cmax:"):
                    prefix = nm.split(":", 1)[0] + ":"
                    break
    if not prefix:
        return []
    found = []
    for step in range(1, 13):
        dt_i = dt - timedelta(minutes=5 * step)
        ts = dt_i.strftime("%Y%m%d%H%M")
        name = f"{prefix}Indonesia_{ts}"
        try:
            mxmin, mymin = _wgs84_to_webmercator(94.0, -12.0)
            mxmax, mymax = _wgs84_to_webmercator(142.0, 7.0)
            params = {
                "service": "WMS",
                "request": "GetMap",
                "layers": name,
                "styles": "CMAX_dBZ",
                "format": "image/png",
                "transparent": "true",
                "version": "1.1.1",
                "width": "256",
                "height": "256",
                "srs": "EPSG:3857",
                "bbox": f"{mxmin},{mymin},{mxmax},{mymax}",
            }
            raw = _http_get(
                f"{BMKG_WMS_URL}?{urllib.parse.urlencode(params)}",
                extra_headers={"Accept": "image/png,*/*"},
                timeout=10,
            )
            if raw.startswith(b"\x89PNG") and len(raw) > 500:
                found.append(
                    {
                        "name": name,
                        "timestamp": ts,
                        "label": _format_wib_label(ts),
                    }
                )
        except Exception as exc:
            LOGGER.debug("Probe BMKG frame %s gagal: %s", ts, exc)
    return found


def download_bmkg_radar_geotiff(
    layer_name: str,
    timestamp: str,
    bbox_wgs84: Tuple[float, float, float, float],
    output_dir: str,
    width_px: int = 512,
) -> Tuple[bool, str, str]:
    """Download BMKG radar CMAX_dBZ PNG via WMS EPSG:3857 (256x256)."""
    xmin, ymin, xmax, ymax = bbox_wgs84
    mxmin, mymin = _wgs84_to_webmercator(xmin, ymin)
    mxmax, mymax = _wgs84_to_webmercator(xmax, ymax)
    w_px = 256
    h_px = 256

    params = {
        "service": "WMS",
        "request": "GetMap",
        "layers": layer_name,
        "styles": "CMAX_dBZ",
        "format": "image/png",
        "transparent": "true",
        "version": "1.1.1",
        "width": str(w_px),
        "height": str(h_px),
        "srs": "EPSG:3857",
        "bbox": f"{mxmin},{mymin},{mxmax},{mymax}",
    }
    url = f"{BMKG_WMS_URL}?{urllib.parse.urlencode(params)}"
    raw = _http_get(url, extra_headers={"Accept": "image/png,*/*"}, timeout=30)

    if not raw.startswith(b"\x89PNG"):
        raise RuntimeError(
            "Server BMKG tidak mengembalikan citra PNG yang valid."
        )

    final_dir = os.path.join(output_dir, "BMKG", "RADAR_HUJAN")
    os.makedirs(final_dir, exist_ok=True)
    png_path = os.path.join(final_dir, f"bmkg_radar_{timestamp}.png")
    pgw_path = os.path.join(final_dir, f"bmkg_radar_{timestamp}.pgw")
    prj_path = os.path.join(final_dir, f"bmkg_radar_{timestamp}.prj")

    with open(png_path, "wb") as f:
        f.write(raw)

    px_x = (mxmax - mxmin) / w_px
    px_y = -(mymax - mymin) / h_px
    ox = mxmin + px_x / 2.0
    oy = mymax + px_y / 2.0
    with open(pgw_path, "w", encoding="ascii") as f:
        f.write(f"{px_x:.12f}\n0.0\n0.0\n{px_y:.12f}\n{ox:.12f}\n{oy:.12f}\n")
    with open(prj_path, "w", encoding="ascii") as f:
        f.write(
            'PROJCS["WGS_1984_Web_Mercator_Auxiliary_Sphere",'
            'GEOGCS["GCS_WGS_1984",'
            'DATUM["D_WGS_1984",'
            'SPHEROID["WGS_1984",6378137.0,298.257223563]],'
            'PRIMEM["Greenwich",0.0],'
            'UNIT["Degree",0.0174532925199433]],'
            'PROJECTION["Mercator_Auxiliary_Sphere"],'
            'PARAMETER["False_Easting",0.0],'
            'PARAMETER["False_Northing",0.0],'
            'PARAMETER["Central_Meridian",0.0],'
            'PARAMETER["Standard_Parallel_1",0.0],'
            'PARAMETER["Auxiliary_Sphere_Type",0.0],'
            'UNIT["Meter",1.0]]'
        )
    msg = f"Radar BMKG ({_format_wib_label(timestamp)}) disimpan ke {png_path}"
    return True, msg, png_path


def add_bmkg_radar_wms_layer(layer_name: str, label: str) -> Tuple[bool, str]:
    """Load BMKG radar layer directly as a QGIS WMS raster layer."""
    from qgis.core import QgsProject, QgsRasterLayer

    uri = (
        f"contextualWMSLegend=0&crs=EPSG:3857&dpiMode=7&featureCount=10"
        f"&format=image/png&layers={urllib.parse.quote(layer_name)}"
        f"&styles=CMAX_dBZ&url={urllib.parse.quote(BMKG_WMS_URL)}"
    )
    lyr = QgsRasterLayer(uri, f"BMKG Radar Hujan ({label})", "wms")
    if not lyr.isValid():
        return False, f"Layer WMS BMKG tidak valid: {lyr.error().message()}"
    lyr.setOpacity(0.75)
    QgsProject.instance().addMapLayer(lyr)
    return True, f"Layer WMS BMKG Radar ({label}) ditambahkan ke QGIS."


def load_bmkg_radar_file_to_qgis(png_path: str, label: str) -> bool:
    """Load georeferenced BMKG radar PNG into QGIS."""
    from qgis.core import QgsProject, QgsRasterLayer

    lyr = QgsRasterLayer(png_path, f"BMKG Radar Hujan ({label})")
    if not lyr.isValid():
        return False
    lyr.setOpacity(0.75)
    QgsProject.instance().addMapLayer(lyr)
    return True


def download_bmkg_petir_geojson(
    token: str, output_dir: str
) -> Tuple[bool, str, str, int]:
    """Download BMKG 30-minute lightning strikes as GeoJSON."""
    extra = {"Accept": "application/json,*/*"}
    if token:
        extra["Authorization"] = f"Bearer {token}"
    raw_petir = _http_get(BMKG_PETIR_URL, extra_headers=extra, timeout=20)
    data = json.loads(raw_petir.decode("utf-8", errors="replace"))

    rows = data.get("data", []) if isinstance(data, dict) else []
    features = []
    for r in rows:
        try:
            lon = float(r["longitude"])
            lat = float(r["latitude"])
        except (KeyError, TypeError, ValueError):
            continue
        features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [lon, lat]},
                "properties": {
                    "tanggal": r.get("tanggal", ""),
                    "current": r.get("current", 0),
                    "polarity": r.get("polarity", ""),
                    "striketype": r.get("striketype", ""),
                },
            }
        )

    final_dir = os.path.join(output_dir, "BMKG", "PETIR")
    os.makedirs(final_dir, exist_ok=True)
    out_file = os.path.join(final_dir, "bmkg_petir_30m.geojson")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(
            {"type": "FeatureCollection", "features": features},
            f,
            ensure_ascii=False,
        )
    msg = f"{len(features)} titik petir BMKG disimpan ke {out_file}"
    return True, msg, out_file, len(features)


def load_bmkg_petir_to_qgis(geojson_path: str) -> bool:
    """Load BMKG lightning GeoJSON with red marker symbology."""
    from qgis.core import QgsMarkerSymbol, QgsProject, QgsVectorLayer

    lyr = QgsVectorLayer(geojson_path, "BMKG Petir (30 Menit Terakhir)", "ogr")
    if not lyr.isValid():
        return False
    sym = QgsMarkerSymbol.createSimple(
        {
            "name": "triangle",
            "color": "#CF0C00",
            "outline_color": "#FFFFFF",
            "size": "2.6",
        }
    )
    lyr.renderer().setSymbol(sym)
    QgsProject.instance().addMapLayer(lyr)
    return True
