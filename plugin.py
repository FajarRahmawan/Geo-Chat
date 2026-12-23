# -*- coding: utf-8 -*-
"""Main QGIS plugin class for OC Asisten."""

import os

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon
try:
    from qgis.PyQt.QtGui import QAction
except ImportError:
    from qgis.PyQt.QtWidgets import QAction

from .ui.dock_widget import OCAsistenDockWidget


class OCAsistenPlugin:
    """QGIS Plugin registering toolbar action and dockable AI assistant."""

    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        self.action = None
        self.dock_widget = None
        self.menu_name = "&Geo Chat"

    def initGui(self):
        icon_path = os.path.join(self.plugin_dir, "icon.png")
        icon = QIcon(icon_path) if os.path.exists(icon_path) else QIcon()

        self.action = QAction(icon, "Geo Chat", self.iface.mainWindow())
        self.action.setCheckable(True)
        self.action.triggered.connect(self.toggle_dock)

        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu(self.menu_name, self.action)

    def unload(self):
        if self.action is not None:
            self.iface.removePluginMenu(self.menu_name, self.action)
            self.iface.removeToolBarIcon(self.action)
            self.action = None

        if self.dock_widget is not None:
            self.iface.removeDockWidget(self.dock_widget)
            self.dock_widget.deleteLater()
            self.dock_widget = None

    def toggle_dock(self, checked: bool):
        if self.dock_widget is None:
            self.dock_widget = OCAsistenDockWidget(
                self.iface, self.iface.mainWindow()
            )
            self.dock_widget.visibilityChanged.connect(
                self._on_dock_visibility_changed
            )
            self.iface.addDockWidget(
                Qt.DockWidgetArea.RightDockWidgetArea, self.dock_widget
            )

        self.dock_widget.setVisible(checked)
        if checked:
            self.dock_widget.raise_()

    def _on_dock_visibility_changed(self, visible: bool):
        if self.action is not None:
            self.action.blockSignals(True)
            self.action.setChecked(visible)
            self.action.blockSignals(False)
