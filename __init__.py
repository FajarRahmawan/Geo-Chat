# -*- coding: utf-8 -*-
"""Entry point for the OC Asisten QGIS plugin."""


def classFactory(iface):
    """Instantiate the OCAsistenPlugin for QGIS."""
    from .plugin import OCAsistenPlugin
    return OCAsistenPlugin(iface)
