# -*- coding: utf-8 -*-
"""Main DockWidget UI for OC Asisten (OpenCode + 9Router)."""

import html
import os
import subprocess
import tempfile
import time

from qgis.PyQt.QtCore import QSettings, Qt, QThread, QTimer, QUrl, pyqtSignal
from qgis.PyQt.QtGui import QColor, QDesktopServices, QFont, QPixmap, QTextCharFormat, QTextCursor
from qgis.PyQt.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDockWidget,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QStyleFactory,
    QTabWidget,
    QTextBrowser,
    QTextEdit,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ..core.big_downloader import (
    BIG_DATASETS,
    INAGEOPORTAL_URL,
    add_rbi_basemap_to_qgis,
    download_arcgis_raster_geotiff,
    download_arcgis_vector_geojson,
    get_bbox_wgs84,
    load_file_into_qgis,
)
from ..core.bmkg_radar import (
    BMKG_RAIN_LEGEND,
    add_bmkg_radar_wms_layer,
    download_bmkg_petir_geojson,
    download_bmkg_radar_geotiff,
    fetch_bmkg_radar_layers,
    load_bmkg_petir_to_qgis,
    load_bmkg_radar_file_to_qgis,
)
from ..core.client import (
    ATTACH_FILE_FILTER,
    IMAGE_EXTS,
    MODE_GEMINI_DIRECT,
    MODE_OPENCODE_CLI,
    MODE_OPENCODE_SERVER,
    MODE_ROUTER9_DIRECT,
    AssistantClient,
    ChatResult,
    ClientConfig,
    resolve_opencode_executable,
)
from ..core.executor import execute_pyqgis, extract_python_blocks
from ..core.history import (
    clear_all as clear_chat_history,
    delete_conversation,
    get_conversation,
    list_conversations,
    new_conversation_id,
    save_conversation,
)
from ..core.indonesia_grid import apply_indonesia_dual_grid
from ..core.peta_desa_layout import (
    PAPER_LAYOUT_OPTIONS,
    PAPER_OPTION_LABELS,
    PETA_DESA_THEMES,
    PetaDesaConfig,
    generate_peta_desa_layout,
    recommend_scale,
)
from ..core.prompts import SYSTEM_PROMPT
from ..core.qgis_context import collect_qgis_context


SETTINGS_PREFIX = "OCAsisten/"

MODERN_STYLE = """
QWidget#mainRoot {
    background: #F1F5F9;
}
QFrame#headerCard {
    background: #c9e2ce;
    border: 1px solid #a7ccb0;
    border-radius: 12px;
    padding: 8px;
}
QLabel#headerTitle {
    color: #000000;
    font-size: 22px;
    font-weight: 800;
}
QLabel#headerSubTitle {
    color: #1E3A8A;
    font-size: 13px;
    font-weight: 700;
}
QLabel#statusChip {
    color: #FFFFFF;
    background: #0D9488;
    border-radius: 8px;
    padding: 5px 9px;
    font-size: 10px;
}
QTabWidget::pane {
    background: #FFFFFF;
    border: 1px solid #D6DEE8;
    border-radius: 10px;
    top: -1px;
}
QTabBar::tab {
    background: #E2E8F0;
    color: #475569;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 6px 9px;
    margin-right: 3px;
}
QTabBar::tab:selected {
    background: #FFFFFF;
    color: #0F766E;
    border-bottom: 2px solid #0D9488;
}
QTabBar::tab:hover:!selected {
    background: #F1F5F9;
}
QGroupBox {
    background: #FFFFFF;
    border: 1px solid #D6DEE8;
    border-radius: 10px;
    margin-top: 9px;
    padding: 8px;
    font-weight: 600;
    color: #0F172A;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    color: #0F766E;
    font-weight: 700;
}
QPushButton {
    background: #E2E8F0;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 6px 11px;
    font-weight: 600;
}
QPushButton:hover {
    background: #D7E3EF;
    border-color: #94A3B8;
}
QPushButton:disabled {
    background: #F1F5F9;
    color: #94A3B8;
    border-color: #E2E8F0;
}
QPushButton#primaryButton {
    background: #0D9488;
    color: #FFFFFF;
    border: 1px solid #0D9488;
}
QPushButton#primaryButton:hover {
    background: #0F766E;
    border-color: #0F766E;
}
QPushButton#primaryBlue {
    background: #2563EB;
    color: #FFFFFF;
    border: 1px solid #2563EB;
}
QPushButton#primaryBlue:hover {
    background: #1D4ED8;
    border-color: #1D4ED8;
}
QPushButton#iconButton {
    background: #F8FAFC;
    color: #0F766E;
    border: 1px solid #CBD5E1;
    font-size: 15px;
    font-weight: 700;
    padding: 3px;
}
QLineEdit, QComboBox, QPlainTextEdit, QTextEdit, QTreeWidget, QTextBrowser {
    background: #FFFFFF;
    border: 1px solid #D6DEE8;
    border-radius: 8px;
    padding: 5px;
    color: #1E293B;
    selection-background-color: #99F6E4;
    selection-color: #0F172A;
}
QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus, QTextEdit:focus, QTreeWidget:focus, QTextBrowser:focus {
    border: 1px solid #0D9488;
}
QTreeWidget::item {
    padding: 4px;
    border-radius: 6px;
}
QTreeWidget::item:hover {
    background: #F1F5F9;
}
QTreeWidget::item:selected {
    background: #CCFBF1;
    color: #0F172A;
}
QHeaderView::section {
    background: #E2E8F0;
    color: #334155;
    border: 0;
    padding: 5px;
    font-weight: 600;
}
QCheckBox {
    color: #334155;
    spacing: 6px;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border: 1px solid #94A3B8;
    border-radius: 4px;
    background: #FFFFFF;
}
QCheckBox::indicator:checked {
    background: #0D9488;
    border: 1px solid #0D9488;
}
QScrollBar:vertical {
    background: #F1F5F9;
    width: 10px;
    margin: 0;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #94A3B8;
    border-radius: 5px;
    min-height: 24px;
}
QScrollBar::handle:vertical:hover {
    background: #64748B;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar:horizontal {
    background: #F1F5F9;
    height: 10px;
    border-radius: 5px;
}
QScrollBar::handle:horizontal {
    background: #94A3B8;
    border-radius: 5px;
    min-width: 24px;
}
QMenu {
    background: #FFFFFF;
    border: 1px solid #D6DEE8;
    border-radius: 8px;
    padding: 4px;
}
QMenu::item {
    padding: 6px 22px 6px 10px;
    border-radius: 6px;
}
QMenu::item:selected {
    background: #CCFBF1;
    color: #0F172A;
}
"""


class _ChatWorker(QThread):
    finished_signal = pyqtSignal(object)

    def __init__(self, client: AssistantClient, prompt: str, system_prompt: str, attachments=None):
        super().__init__()
        self.client = client
        self.prompt = prompt
        self.system_prompt = system_prompt
        self.attachments = list(attachments or [])

    def run(self):
        res = self.client.send_message(self.prompt, self.system_prompt, self.attachments)
        self.finished_signal.emit(res)


class _ModelsWorker(QThread):
    finished_signal = pyqtSignal(list, list)

    def __init__(self, client: AssistantClient):
        super().__init__()
        self.client = client

    def run(self):
        models, warnings = self.client.fetch_models()
        self.finished_signal.emit(models, warnings)


class _TestWorker(QThread):
    finished_signal = pyqtSignal(bool, str)

    def __init__(self, client: AssistantClient):
        super().__init__()
        self.client = client

    def run(self):
        ok, msg = self.client.test_connection()
        self.finished_signal.emit(ok, msg)


class _BigDownloadWorker(QThread):
    finished_signal = pyqtSignal(object, str, bool)

    def __init__(self, dataset_key: str, bbox: tuple, out_dir: str, where_clause: str):
        super().__init__()
        self.dataset_key = dataset_key
        self.bbox = bbox
        self.out_dir = out_dir
        self.where_clause = where_clause

    def run(self):
        meta = BIG_DATASETS.get(self.dataset_key, {})
        kind = meta.get("kind", "")
        if kind == "raster_export":
            res = download_arcgis_raster_geotiff(self.dataset_key, self.bbox, self.out_dir)
            self.finished_signal.emit(res, meta.get("name", self.dataset_key), True)
        else:
            res = download_arcgis_vector_geojson(
                self.dataset_key, self.bbox, self.out_dir, where_clause=self.where_clause
            )
            self.finished_signal.emit(res, meta.get("name", self.dataset_key), False)


class _BmkgLayersWorker(QThread):
    finished_signal = pyqtSignal(list, str, str)

    def run(self):
        try:
            layers, token = fetch_bmkg_radar_layers()
            self.finished_signal.emit(layers, token, "")
        except Exception as exc:
            self.finished_signal.emit([], "", str(exc))


class _BmkgDownloadWorker(QThread):
    finished_signal = pyqtSignal(bool, str, str, str, str)

    def __init__(self, layer_name: str, timestamp: str, label: str, bbox: tuple, out_dir: str, include_petir: bool, token: str):
        super().__init__()
        self.layer_name = layer_name
        self.timestamp = timestamp
        self.label = label
        self.bbox = bbox
        self.out_dir = out_dir
        self.include_petir = include_petir
        self.token = token

    def run(self):
        try:
            try:
                latest, _ = fetch_bmkg_radar_layers()
                if latest:
                    valid = {l["timestamp"]: l for l in latest}
                    if self.timestamp not in valid:
                        chosen = latest[0]
                        self.layer_name = chosen["name"]
                        self.timestamp = chosen["timestamp"]
                        self.label = chosen["label"]
                    else:
                        self.label = valid[self.timestamp]["label"]
            except Exception:
                pass
            ok, msg, png_path = download_bmkg_radar_geotiff(
                self.layer_name, self.timestamp, self.bbox, self.out_dir
            )
            petir_path = ""
            if ok and self.include_petir:
                try:
                    p_ok, p_msg, p_path, _ = download_bmkg_petir_geojson(self.token, self.out_dir)
                    if p_ok:
                        petir_path = p_path
                        msg = f"{msg}\n{p_msg}"
                except Exception as p_exc:
                    msg = f"{msg}\n(Petir gagal: {p_exc})"
            self.finished_signal.emit(ok, msg, png_path, self.label, petir_path)
        except Exception as exc:
            self.finished_signal.emit(False, str(exc), "", self.label, "")


class _NotebookChatEdit(QTextEdit):
    """Single unified sheet for both conversation history and typing after 'Saya : '."""

    send_requested = pyqtSignal()
    image_pasted = pyqtSignal(object)
    files_dropped = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._prompt_start_pos = 0
        self._locked = False
        self.setAcceptRichText(False)
        self.reset_sheet()

    def canInsertFromMimeData(self, source) -> bool:
        if source.hasImage() or source.hasUrls():
            return True
        return super().canInsertFromMimeData(source)

    def insertFromMimeData(self, source) -> None:
        if self._locked:
            return
        if source.hasText() and not source.hasImage() and not source.hasUrls():
            cursor = self.textCursor()
            if cursor.position() < self._prompt_start_pos or (
                cursor.hasSelection()
                and min(cursor.selectionStart(), cursor.selectionEnd()) < self._prompt_start_pos
            ):
                cursor.movePosition(QTextCursor.End)
                self.setTextCursor(cursor)
            self.insertPlainText(source.text())
            return
        if source.hasUrls():
            local = [u.toLocalFile() for u in source.urls() if u.isLocalFile()]
            if local:
                self.files_dropped.emit(local)
                return
        if source.hasImage():
            img = source.imageData()
            if img is not None and not img.isNull():
                self.image_pasted.emit(img)
                return
        cursor = self.textCursor()
        if cursor.position() < self._prompt_start_pos or (
            cursor.hasSelection()
            and min(cursor.selectionStart(), cursor.selectionEnd()) < self._prompt_start_pos
        ):
            cursor.movePosition(QTextCursor.End)
            self.setTextCursor(cursor)
        if source.hasText():
            self.insertPlainText(source.text())
        else:
            super().insertFromMimeData(source)

    def reset_sheet(self, with_prompt: bool = True) -> None:
        self.clear()
        self._locked = False
        self._prompt_start_pos = 0
        if with_prompt:
            self.append_prompt()

    def set_locked(self, locked: bool) -> None:
        self._locked = locked
        self.setReadOnly(locked)

    def current_input_text(self) -> str:
        doc_text = self.toPlainText()
        if self._prompt_start_pos >= len(doc_text):
            return ""
        return doc_text[self._prompt_start_pos:].strip()

    def clear_current_input(self) -> None:
        cursor = self.textCursor()
        doc_len = len(self.toPlainText())
        if self._prompt_start_pos < doc_len:
            cursor.setPosition(self._prompt_start_pos)
            cursor.movePosition(QTextCursor.End, QTextCursor.KeepAnchor)
            cursor.removeSelectedText()
            self.setTextCursor(cursor)

    def append_prompt(self) -> None:
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.End)
        if self.toPlainText() and not self.toPlainText().endswith("\n"):
            cursor.insertText("\n")
        if self.toPlainText() and not self.toPlainText().endswith("\n\n"):
            cursor.insertText("\n")

        fmt_label = QTextCharFormat()
        fmt_label.setForeground(QColor("#0F766E"))
        fmt_label.setFontWeight(QFont.Bold)
        cursor.setCharFormat(fmt_label)
        cursor.insertText("Saya : ")

        fmt_body = QTextCharFormat()
        fmt_body.setForeground(QColor("#1E293B"))
        fmt_body.setFontWeight(QFont.Normal)
        cursor.setCharFormat(fmt_body)

        self._prompt_start_pos = cursor.position()
        self.setTextCursor(cursor)
        self.ensureCursorVisible()

    def append_entry(self, speaker: str, text: str, color_hex: str = "#1E3A5F") -> None:
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.End)
        if self.toPlainText() and not self.toPlainText().endswith("\n"):
            cursor.insertText("\n")
        if self.toPlainText() and not self.toPlainText().endswith("\n\n"):
            cursor.insertText("\n")

        fmt_label = QTextCharFormat()
        fmt_label.setForeground(QColor(color_hex))
        fmt_label.setFontWeight(QFont.Bold)
        cursor.setCharFormat(fmt_label)
        sep = " : " if speaker == "Saya" else " :\n"
        cursor.insertText(f"{speaker}{sep}")

        fmt_body = QTextCharFormat()
        fmt_body.setForeground(QColor("#1E293B"))
        fmt_body.setFontWeight(QFont.Normal)
        cursor.setCharFormat(fmt_body)
        cursor.insertText(text.rstrip() + "\n")

        self._prompt_start_pos = cursor.position()
        self.setTextCursor(cursor)
        self.ensureCursorVisible()

    def keyPressEvent(self, event):
        if self._locked:
            return

        key = event.key()
        mods = event.modifiers()
        cursor = self.textCursor()

        # Enter sends message; Shift+Enter inserts newline
        if key in (Qt.Key_Return, Qt.Key_Enter) and not (mods & Qt.ShiftModifier):
            self.send_requested.emit()
            return

        # Allow copy/select-all anywhere
        if mods & Qt.ControlModifier and key in (Qt.Key_C, Qt.Key_A):
            super().keyPressEvent(event)
            return

        # Paste (Ctrl+V or Shift+Insert) supports clipboard images and files
        if (mods & Qt.ControlModifier and key == Qt.Key_V) or (
            mods & Qt.ShiftModifier and key == Qt.Key_Insert
        ):
            self.insertFromMimeData(QApplication.clipboard().mimeData())
            return

        # Block cut / delete across history boundary
        if (mods & Qt.ControlModifier and key == Qt.Key_X) or key == Qt.Key_Delete:
            if cursor.hasSelection():
                if min(cursor.selectionStart(), cursor.selectionEnd()) < self._prompt_start_pos:
                    return
            elif cursor.position() < self._prompt_start_pos:
                return

        # Protect 'Saya : ' prefix and earlier history
        if key == Qt.Key_Backspace:
            if cursor.hasSelection():
                if min(cursor.selectionStart(), cursor.selectionEnd()) < self._prompt_start_pos:
                    return
            elif cursor.position() <= self._prompt_start_pos:
                return
        elif key == Qt.Key_Left:
            if cursor.position() <= self._prompt_start_pos and not (mods & Qt.ShiftModifier):
                return
        elif key == Qt.Key_Home:
            if not (mods & Qt.ShiftModifier):
                cursor.setPosition(self._prompt_start_pos)
                self.setTextCursor(cursor)
                return
        elif event.text() and not (mods & Qt.ControlModifier):
            if cursor.position() < self._prompt_start_pos or (
                cursor.hasSelection()
                and min(cursor.selectionStart(), cursor.selectionEnd()) < self._prompt_start_pos
            ):
                cursor.movePosition(QTextCursor.End)
                self.setTextCursor(cursor)

        super().keyPressEvent(event)


class OCAsistenDockWidget(QDockWidget):
    """Dockable assistant panel inside QGIS."""

    def __init__(self, iface, parent=None):
        super().__init__("", parent)
        self.iface = iface
        self.setObjectName("OCAsistenDockWidget")
        self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        self.setTitleBarWidget(QWidget())

        self.client = AssistantClient(self._load_config())
        self._chat_worker = None
        self._models_worker = None
        self._test_worker = None
        self._big_worker = None
        self._bmkg_layers_worker = None
        self._bmkg_dl_worker = None
        self._bmkg_token = ""
        self._attachments = []
        self._temp_attachments = set()
        self._conv_id = new_conversation_id()
        self._conv_messages = []

        self._build_ui()
        self._apply_config_to_ui(self.client.config)
        self._refresh_history_combo()
        QTimer.singleShot(300, self._refresh_models)

    def _build_ui(self):
        root = QWidget(self)
        root.setObjectName("mainRoot")
        root.setStyleSheet(MODERN_STYLE)
        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(8)

        header = QFrame()
        header.setObjectName("headerCard")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 8, 10, 8)
        header_layout.setSpacing(10)

        logo_icon = QLabel()
        logo_icon.setFixedSize(64, 64)
        logo_icon.setAlignment(Qt.AlignCenter)
        plugin_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        icon_path = os.path.join(plugin_root, "icon.png")
        if os.path.exists(icon_path):
            pm = QPixmap(icon_path)
            if not pm.isNull():
                logo_icon.setPixmap(pm.scaled(62, 62, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        header_layout.addWidget(logo_icon)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_lbl = QLabel("Geo-Chat")
        title_lbl.setObjectName("headerTitle")
        sub_lbl = QLabel("Erza-AI")
        sub_lbl.setObjectName("headerSubTitle")
        title_col.addWidget(title_lbl)
        title_col.addWidget(sub_lbl)
        header_layout.addLayout(title_col, 1)

        self.status_label = QLabel("Siap")
        self.status_label.setObjectName("statusChip")
        self.status_label.setWordWrap(True)
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setMinimumWidth(115)
        self.status_label.setMaximumWidth(175)
        self.status_label.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
        header_layout.addWidget(self.status_label, 0, Qt.AlignVCenter)
        main_layout.addWidget(header)

        self.tabs = QTabWidget()
        fusion = QStyleFactory.create("Fusion")
        if fusion is not None:
            self.tabs.setStyle(fusion)
            self.tabs.tabBar().setStyle(fusion)
        tab_font = self.tabs.tabBar().font()
        tab_font.setPointSize(9)
        tab_font.setBold(True)
        self.tabs.tabBar().setFont(tab_font)
        self.tabs.setUsesScrollButtons(True)
        self.tabs.tabBar().setElideMode(Qt.ElideNone)
        self.tabs.tabBar().setExpanding(False)
        self.tabs.addTab(self._build_chat_tab(), "Asisten")
        self.tabs.addTab(self._build_code_tab(), "PyQGIS")
        self.tabs.addTab(self._build_big_download_tab(), "GeoDATA")
        self.tabs.addTab(self._build_layout_tab(), "Layout")
        self.tabs.addTab(self._build_settings_tab(), "Pengaturan")
        self.tabs.addTab(self._build_about_tab(), "About")
        main_layout.addWidget(self.tabs, 1)

        self.setWidget(root)

    def _build_chat_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # History selector bar
        hist_row = QHBoxLayout()
        hist_row.addWidget(QLabel("Histori:"))
        self.history_combo = QComboBox()
        self.history_combo.setMinimumWidth(140)
        self.history_combo.activated.connect(self._on_history_selected)
        hist_row.addWidget(self.history_combo, 1)

        del_hist_btn = QPushButton("Hapus")
        del_hist_btn.setToolTip("Hapus percakapan yang dipilih dari histori")
        del_hist_btn.clicked.connect(self._delete_selected_history)
        hist_row.addWidget(del_hist_btn)
        layout.addLayout(hist_row)

        # Unified single sheet for conversation & typing
        self.chat_sheet = _NotebookChatEdit()
        self.chat_sheet.send_requested.connect(self._send_prompt)
        self.chat_sheet.image_pasted.connect(self._on_image_pasted)
        self.chat_sheet.files_dropped.connect(self._add_attachment_paths)
        layout.addWidget(self.chat_sheet, 1)

        # Attachment chips bar (hidden when empty)
        self.attach_bar = QWidget()
        self.attach_bar_layout = QHBoxLayout(self.attach_bar)
        self.attach_bar_layout.setContentsMargins(0, 0, 0, 0)
        self.attach_bar_layout.setSpacing(4)
        self.attach_bar.setVisible(False)
        layout.addWidget(self.attach_bar)

        # Options row (placed above '+' & Kirim)
        opt_row = QHBoxLayout()
        self.include_context_cb = QCheckBox("Proyek QGIS")
        self.include_context_cb.setChecked(True)
        opt_row.addWidget(self.include_context_cb)

        self.auto_run_cb = QCheckBox("Auto-Jalankan Kode")
        self.auto_run_cb.setChecked(False)
        self.auto_run_cb.setToolTip(
            "Jika dicentang, blok kode Python dari AI langsung dieksekusi di QGIS."
        )
        opt_row.addWidget(self.auto_run_cb)
        opt_row.addStretch(1)
        layout.addLayout(opt_row)

        btn_row = QHBoxLayout()
        self.attach_btn = QPushButton("+")
        self.attach_btn.setObjectName("iconButton")
        self.attach_btn.setFixedWidth(34)
        self.attach_btn.setToolTip(
            "Lampirkan gambar, screenshot dari clipboard, atau dokumen (PDF, DOCX, CSV, JSON, dll.)"
        )
        self.attach_btn.clicked.connect(self._show_attach_menu)
        btn_row.addWidget(self.attach_btn)

        self.run_last_btn = QPushButton("Jalankan Kode Terakhir")
        self.run_last_btn.setEnabled(False)
        self.run_last_btn.clicked.connect(self._run_code_editor)
        btn_row.addWidget(self.run_last_btn)

        btn_row.addStretch(1)
        self.new_session_btn = QPushButton("Sesi Baru")
        self.new_session_btn.setToolTip("Simpan histori saat ini dan mulai sesi percakapan baru")
        self.new_session_btn.clicked.connect(self._reset_session)
        btn_row.addWidget(self.new_session_btn)

        self.send_btn = QPushButton("Kirim")
        self.send_btn.setObjectName("primaryButton")
        self.send_btn.clicked.connect(self._send_prompt)
        btn_row.addWidget(self.send_btn)
        layout.addLayout(btn_row)

        return tab

    def _build_code_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        splitter = QSplitter(Qt.Vertical)

        code_container = QWidget()
        code_v = QVBoxLayout(code_container)
        code_v.setContentsMargins(0, 0, 0, 0)
        code_v.addWidget(QLabel("Kode PyQGIS (dapat diedit sebelum dijalankan):"))

        self.code_editor = QPlainTextEdit()
        mono = QFont("Consolas", 9)
        self.code_editor.setFont(mono)
        self.code_editor.setPlaceholderText("# Kode PyQGIS dari asisten akan muncul di sini...")
        code_v.addWidget(self.code_editor)

        code_btns = QHBoxLayout()
        self.exec_btn = QPushButton("Jalankan di QGIS")
        self.exec_btn.setObjectName("primaryBlue")
        self.exec_btn.clicked.connect(self._run_code_editor)
        code_btns.addWidget(self.exec_btn)

        copy_btn = QPushButton("Salin Kode")
        copy_btn.clicked.connect(self._copy_code)
        code_btns.addWidget(copy_btn)
        code_btns.addStretch(1)
        code_v.addLayout(code_btns)

        out_container = QWidget()
        out_v = QVBoxLayout(out_container)
        out_v.setContentsMargins(0, 0, 0, 0)
        out_v.addWidget(QLabel("Output Eksekusi:"))
        self.exec_output = QPlainTextEdit()
        self.exec_output.setReadOnly(True)
        self.exec_output.setFont(mono)
        out_v.addWidget(self.exec_output)

        splitter.addWidget(code_container)
        splitter.addWidget(out_container)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 1)
        layout.addWidget(splitter)
        return tab

    def _build_settings_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(6, 8, 6, 8)
        layout.setSpacing(8)

        form = QFormLayout()

        self.mode_combo = QComboBox()
        self.mode_combo.addItem("OpenCode HTTP Server", MODE_OPENCODE_SERVER)
        self.mode_combo.addItem("OpenCode CLI", MODE_OPENCODE_CLI)
        self.mode_combo.addItem("9Router Direct API", MODE_ROUTER9_DIRECT)
        self.mode_combo.addItem("Gemini Direct API", MODE_GEMINI_DIRECT)
        form.addRow("Mode Koneksi:", self.mode_combo)

        self.oc_url_edit = QLineEdit()
        self.oc_url_edit.setPlaceholderText("http://127.0.0.1:4096")
        form.addRow("OpenCode Server URL:", self.oc_url_edit)

        self.oc_user_edit = QLineEdit()
        self.oc_user_edit.setPlaceholderText("opencode")
        form.addRow("OpenCode Username:", self.oc_user_edit)

        self.oc_pass_edit = QLineEdit()
        self.oc_pass_edit.setEchoMode(QLineEdit.Password)
        self.oc_pass_edit.setPlaceholderText("(Opsional jika pakai Basic Auth)")
        form.addRow("OpenCode Password:", self.oc_pass_edit)

        self.oc_cli_edit = QLineEdit()
        self.oc_cli_edit.setPlaceholderText("opencode")
        form.addRow("OpenCode CLI Path:", self.oc_cli_edit)

        self.r9_url_edit = QLineEdit()
        self.r9_url_edit.setPlaceholderText("http://localhost:20128/v1")
        form.addRow("9Router API URL:", self.r9_url_edit)

        self.r9_key_edit = QLineEdit()
        self.r9_key_edit.setEchoMode(QLineEdit.Password)
        self.r9_key_edit.setPlaceholderText("sk-r9k-... (dari dashboard 9Router)")
        form.addRow("9Router API Key:", self.r9_key_edit)

        self.gemini_key_edit = QLineEdit()
        self.gemini_key_edit.setEchoMode(QLineEdit.Password)
        self.gemini_key_edit.setPlaceholderText("AIza... (dari Google AI Studio)")
        form.addRow("Gemini API Key:", self.gemini_key_edit)

        gemini_login_row = QHBoxLayout()
        gemini_web_btn = QPushButton("Login Gemini (Buka Web AI Studio)")
        gemini_web_btn.setObjectName("primaryBlue")
        gemini_web_btn.clicked.connect(self._login_gemini_web)
        gemini_login_row.addWidget(gemini_web_btn)

        opencode_auth_btn = QPushButton("Login Google via OpenCode")
        opencode_auth_btn.clicked.connect(self._launch_opencode_auth_login)
        gemini_login_row.addWidget(opencode_auth_btn)
        form.addRow("Login Gemini:", gemini_login_row)

        model_row = QHBoxLayout()
        self.model_combo = QComboBox()
        self.model_combo.setEditable(True)
        self.model_combo.setInsertPolicy(QComboBox.NoInsert)
        self.model_combo.setMaxVisibleItems(20)
        self.model_combo.setToolTip(
            "Pilih atau ketik ID model (misal: 9router/GOOGLE-FAJAR atau klik Refresh)"
        )
        self.model_combo.currentTextChanged.connect(self._on_model_changed)
        model_row.addWidget(self.model_combo, 1)

        self.refresh_models_btn = QPushButton("Refresh")
        self.refresh_models_btn.setToolTip("Ambil daftar model dari 9Router / OpenCode")
        self.refresh_models_btn.clicked.connect(self._refresh_models)
        model_row.addWidget(self.refresh_models_btn)
        form.addRow("Model:", model_row)

        layout.addLayout(form)

        btn_row1 = QHBoxLayout()
        save_btn = QPushButton("Simpan Pengaturan")
        save_btn.setObjectName("primaryButton")
        save_btn.clicked.connect(self._save_settings_clicked)
        btn_row1.addWidget(save_btn)

        self.test_btn = QPushButton("Tes Koneksi")
        self.test_btn.clicked.connect(self._test_connection)
        btn_row1.addWidget(self.test_btn)
        layout.addLayout(btn_row1)

        btn_row2 = QHBoxLayout()
        start_oc_btn = QPushButton("Jalankan 'opencode serve' (Terminal Baru)")
        start_oc_btn.clicked.connect(self._launch_opencode_serve)
        btn_row2.addWidget(start_oc_btn)
        layout.addLayout(btn_row2)

        hint = QLabel(
            "Tips: Pastikan 9Router berjalan (default port 20128) dan OpenCode sudah "
            "dikonfigurasi dengan provider/plugin 9Router, atau gunakan mode '9Router Direct API'."
        )
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #64748B; font-size: 11px;")
        layout.addWidget(hint)
        layout.addStretch(1)
        return tab

    def _build_about_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(8, 10, 8, 8)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(12)
        header.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        plugin_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        logo_path = os.path.join(plugin_root, "resources", "geochat_about_logo.png")
        if not os.path.exists(logo_path):
            logo_path = os.path.join(plugin_root, "icon.png")
        if os.path.exists(logo_path):
            pm = QPixmap(logo_path)
            if not pm.isNull():
                logo_label.setPixmap(
                    pm.scaledToWidth(170, Qt.SmoothTransformation)
                )
        header.addWidget(logo_label)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_lbl = QLabel("Geo Chat")
        title_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #0F172A;")
        ver_lbl = QLabel("Version 1.1.0")
        ver_lbl.setStyleSheet("font-size: 11px; color: #475569;")
        title_col.addWidget(title_lbl)
        title_col.addWidget(ver_lbl)
        title_col.addStretch(1)
        header.addLayout(title_col, 1)

        layout.addLayout(header)

        about_tabs = QTabWidget()

        info_browser = QTextBrowser()
        info_browser.setOpenExternalLinks(True)
        info_browser.setStyleSheet(
            "QTextBrowser { background-color: #FFFFFF; border: 1px solid #CBD5E1; padding: 8px; font-size: 12px; color: #1E293B; }"
        )
        info_browser.setHtml(
            "<p><b>Geo Chat</b> adalah plugin QGIS untuk pengolahan data spasial, analisis raster/vektor, "
            "dan manajemen layout peta standar secara interaktif. Plugin ini menghubungkan QGIS langsung "
            "dengan engine <b>OpenCode</b>, <b>9Router</b>, dan <b>API Google Gemini</b> untuk mengeksekusi "
            "skrip PyQGIS, mengunduh data geospasial DEMNAS/BATNAS/BIG/InaRISK, serta menyusun layout peta "
            "secara otomatis dan memiliki tingkat keakuratan yang tinggi.</p>"
            "<p>Dilengkapi dengan asisten-ai bernama <b>Erza</b>, merupakan asisten AI cerdas yang siap "
            "mendampingi pekerjaan GIS Anda. Erza mendukung multi-model interaktif, pengguna dapat "
            "melampirkan gambar, screenshot, atau dokumen (PDF, DOCX, CSV, GeoJSON) untuk dianalisis "
            "langsung, dengan riwayat percakapan yang tersimpan rapi dan dukungan eksekusi perintah "
            "bertahap secara berkelanjutan.</p>"
            "<hr>"
            "<p><b>Developer:</b> Fajar Rahmawan<br>"
            "<b>Email:</b> <a href='mailto:fajarrahmawan@petaalam.my.id'>fajarrahmawan@petaalam.my.id</a><br>"
            "<b>Phone:</b> (62) 853 4400 6155<br>"
            "<b>Website:</b> <a href='https://www.petaalam.my.id'>www.petaalam.my.id</a></p>"
        )
        about_tabs.addTab(info_browser, "Information")

        lic_browser = QTextBrowser()
        lic_browser.setStyleSheet(
            "QTextBrowser { background-color: #FFFFFF; border: 1px solid #CBD5E1; padding: 8px; font-size: 11px; color: #1E293B; }"
        )
        lic_browser.setPlainText(
            "Geo-Chat : QGIS Plugin\n"
            "Copyright (c) 2026 Fajar Rahmawan (Peta Alam Indonesia)\n\n"
            "Dirilis untuk penggunaan pengolahan data spasial dan kartografi di QGIS 3.\n"
            "Setiap penggunaan produk data BIG, BNPB InaRISK, dan BMKG mengikuti ketentuan "
            "sumber data masing-masing instansi."
        )
        about_tabs.addTab(lic_browser, "License")

        comp_browser = QTextBrowser()
        comp_browser.setStyleSheet(
            "QTextBrowser { background-color: #FFFFFF; border: 1px solid #CBD5E1; padding: 8px; font-size: 11px; color: #1E293B; }"
        )
        comp_browser.setHtml(
            "<ul>"
            "<li><b>Erza AI Assistant</b> — OpenCode, 9Router, Google Gemini API</li>"
            "<li><b>PyQGIS Executor</b> — Eksekusi &amp; audit skrip QGIS 3</li>"
            "<li><b>GeoDATA</b> — BIG (DEMNAS, BATNAS, KSP PUBLIK), BNPB InaRISK, BMKG Radar</li>"
            "<li><b>Layout Peta Desa</b> — Standar PerKa BIG No. 3/2016 &amp; Grid Indonesia</li>"
            "</ul>"
        )
        about_tabs.addTab(comp_browser, "Components")

        layout.addWidget(about_tabs, 1)
        return tab

    # --- Settings Persistence ---

    def _load_config(self) -> ClientConfig:
        s = QSettings()
        return ClientConfig(
            mode=s.value(f"{SETTINGS_PREFIX}mode", MODE_OPENCODE_SERVER, type=str),
            opencode_url=s.value(
                f"{SETTINGS_PREFIX}opencode_url", "http://127.0.0.1:4096", type=str
            ),
            opencode_username=s.value(
                f"{SETTINGS_PREFIX}opencode_username", "opencode", type=str
            ),
            opencode_password=s.value(
                f"{SETTINGS_PREFIX}opencode_password", "", type=str
            ),
            opencode_cli_path=s.value(
                f"{SETTINGS_PREFIX}opencode_cli_path", "opencode", type=str
            ),
            router9_url=s.value(
                f"{SETTINGS_PREFIX}router9_url", "http://localhost:20128/v1", type=str
            ),
            router9_api_key=s.value(
                f"{SETTINGS_PREFIX}router9_api_key", "", type=str
            ),
            gemini_api_key=s.value(
                f"{SETTINGS_PREFIX}gemini_api_key", "", type=str
            ),
            model=s.value(f"{SETTINGS_PREFIX}model", "", type=str),
        )

    def _save_config(self, cfg: ClientConfig) -> None:
        s = QSettings()
        s.setValue(f"{SETTINGS_PREFIX}mode", cfg.mode)
        s.setValue(f"{SETTINGS_PREFIX}opencode_url", cfg.opencode_url)
        s.setValue(f"{SETTINGS_PREFIX}opencode_username", cfg.opencode_username)
        s.setValue(f"{SETTINGS_PREFIX}opencode_password", cfg.opencode_password)
        s.setValue(f"{SETTINGS_PREFIX}opencode_cli_path", cfg.opencode_cli_path)
        s.setValue(f"{SETTINGS_PREFIX}router9_url", cfg.router9_url)
        s.setValue(f"{SETTINGS_PREFIX}router9_api_key", cfg.router9_api_key)
        s.setValue(f"{SETTINGS_PREFIX}gemini_api_key", cfg.gemini_api_key)
        s.setValue(f"{SETTINGS_PREFIX}model", cfg.model)

    def _read_config_from_ui(self) -> ClientConfig:
        idx = self.mode_combo.currentIndex()
        mode = self.mode_combo.itemData(idx) or MODE_OPENCODE_SERVER
        return ClientConfig(
            mode=mode,
            opencode_url=self.oc_url_edit.text().strip() or "http://127.0.0.1:4096",
            opencode_username=self.oc_user_edit.text().strip() or "opencode",
            opencode_password=self.oc_pass_edit.text(),
            opencode_cli_path=self.oc_cli_edit.text().strip() or "opencode",
            router9_url=self.r9_url_edit.text().strip() or "http://localhost:20128/v1",
            router9_api_key=self.r9_key_edit.text().strip(),
            gemini_api_key=self.gemini_key_edit.text().strip(),
            model=self.model_combo.currentText().strip(),
        )

    def _apply_config_to_ui(self, cfg: ClientConfig) -> None:
        idx = self.mode_combo.findData(cfg.mode)
        if idx >= 0:
            self.mode_combo.setCurrentIndex(idx)
        self.oc_url_edit.setText(cfg.opencode_url)
        self.oc_user_edit.setText(cfg.opencode_username)
        self.oc_pass_edit.setText(cfg.opencode_password)
        self.oc_cli_edit.setText(cfg.opencode_cli_path)
        self.r9_url_edit.setText(cfg.router9_url)
        self.r9_key_edit.setText(cfg.router9_api_key)
        self.gemini_key_edit.setText(cfg.gemini_api_key)
        if cfg.model:
            self.model_combo.setCurrentText(cfg.model)

    def _on_model_changed(self, text: str) -> None:
        cfg = self._read_config_from_ui()
        cfg.model = text.strip()
        self.client.update_config(cfg)
        self._save_config(cfg)

    def _save_settings_clicked(self) -> None:
        cfg = self._read_config_from_ui()
        self.client.update_config(cfg)
        self._save_config(cfg)
        self.status_label.setText("Pengaturan disimpan.")

    # --- Actions ---

    def _reset_session(self) -> None:
        self._save_current_history()
        self.client.reset_session()
        self._conv_id = new_conversation_id()
        self._conv_messages = []
        self._clear_attachments()
        self.chat_sheet.reset_sheet()
        self.chat_sheet.setFocus()
        self._refresh_history_combo()
        self.status_label.setText("Sesi baru dimulai. Histori sebelumnya tersimpan.")

    def _append_chat(self, speaker: str, text: str, color: str = "#0F172A", record: bool = True) -> None:
        self.chat_sheet.append_entry(speaker, text, color)
        if record:
            self._conv_messages.append({"speaker": speaker, "text": text, "color": color})
            self._save_current_history()

    def _save_current_history(self) -> None:
        if any(m.get("speaker") == "Saya" for m in self._conv_messages):
            save_conversation(self._conv_id, self._conv_messages)

    def _refresh_history_combo(self) -> None:
        self.history_combo.blockSignals(True)
        self.history_combo.clear()
        self.history_combo.addItem("+ Percakapan Saat Ini", "")
        for conv in list_conversations():
            ts = time.strftime("%d/%m %H:%M", time.localtime(conv.get("updated", 0)))
            self.history_combo.addItem(f"[{ts}] {conv.get('title', 'Percakapan')}", conv.get("id", ""))
        idx = self.history_combo.findData(self._conv_id)
        self.history_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.history_combo.blockSignals(False)

    def _on_history_selected(self, index: int) -> None:
        conv_id = self.history_combo.itemData(index)
        if not conv_id:
            self._reset_session()
            return
        if conv_id == self._conv_id:
            return
        conv = get_conversation(conv_id)
        if not conv:
            return
        self._save_current_history()
        self._conv_id = conv_id
        self._conv_messages = list(conv.get("messages", []))
        self._clear_attachments()
        self.chat_sheet.reset_sheet(with_prompt=False)
        turns = []
        for m in self._conv_messages:
            spk = m.get("speaker", "")
            txt = m.get("text", "")
            clr = m.get("color", "#1E3A5F")
            self.chat_sheet.append_entry(spk, txt, clr)
            if spk == "Saya":
                turns.append({"role": "user", "content": txt})
            elif spk == "Erza":
                turns.append({"role": "assistant", "content": txt})
        self.client.load_history(turns)
        self.chat_sheet.append_prompt()
        self.chat_sheet.setFocus()
        self.status_label.setText(f"Histori dimuat: {conv.get('title', '')}")

    def _delete_selected_history(self) -> None:
        conv_id = self.history_combo.currentData()
        if not conv_id:
            return
        delete_conversation(conv_id)
        if conv_id == self._conv_id:
            self.client.reset_session()
            self._conv_id = new_conversation_id()
            self._conv_messages = []
            self.chat_sheet.reset_sheet()
        self._refresh_history_combo()
        self.status_label.setText("Histori percakapan dihapus.")

    def _show_attach_menu(self) -> None:
        menu = QMenu(self)
        act_files = menu.addAction("Lampirkan Gambar / Dokumen...")
        act_paste = menu.addAction("Paste Screenshot dari Clipboard")
        act_clear = menu.addAction("Hapus Semua Lampiran")
        act_clear.setEnabled(bool(self._attachments))
        chosen = menu.exec_(self.attach_btn.mapToGlobal(self.attach_btn.rect().topLeft()))
        if chosen == act_files:
            paths, _ = QFileDialog.getOpenFileNames(
                self, "Pilih Gambar atau Dokumen", "", ATTACH_FILE_FILTER
            )
            if paths:
                self._add_attachment_paths(paths)
        elif chosen == act_paste:
            self._paste_clipboard_image()
        elif chosen == act_clear:
            self._clear_attachments()

    def _paste_clipboard_image(self) -> None:
        md = QApplication.clipboard().mimeData()
        if md and md.hasImage():
            img = md.imageData()
            if img is not None and not img.isNull():
                self._on_image_pasted(img)
                return
        if md and md.hasUrls():
            local = [u.toLocalFile() for u in md.urls() if u.isLocalFile()]
            if local:
                self._add_attachment_paths(local)
                return
        self.status_label.setText("Tidak ada gambar/screenshot di clipboard.")

    def _on_image_pasted(self, img) -> None:
        try:
            from qgis.PyQt.QtGui import QPixmap

            fd, path = tempfile.mkstemp(prefix="erza_ss_", suffix=".png")
            os.close(fd)
            saved = img.save(path, "PNG") if hasattr(img, "save") else QPixmap(img).save(path, "PNG")
            if saved:
                self._temp_attachments.add(path)
                self._add_attachment_paths([path])
                self.status_label.setText("Screenshot dari clipboard dilampirkan.")
        except Exception as exc:
            self.status_label.setText(f"Gagal tempel screenshot: {exc}")

    def _add_attachment_paths(self, paths: list) -> None:
        for p in paths:
            if p and os.path.isfile(p) and p not in self._attachments:
                self._attachments.append(p)
        self._refresh_attach_bar()

    def _remove_attachment(self, path: str) -> None:
        if path in self._attachments:
            self._attachments.remove(path)
        if path in self._temp_attachments:
            self._temp_attachments.discard(path)
            try:
                os.remove(path)
            except OSError:
                pass
        self._refresh_attach_bar()

    def _clear_attachments(self) -> None:
        for p in list(self._attachments):
            self._remove_attachment(p)

    def _refresh_attach_bar(self) -> None:
        while self.attach_bar_layout.count():
            item = self.attach_bar_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        if not self._attachments:
            self.attach_bar.setVisible(False)
            return
        for p in self._attachments:
            name = os.path.basename(p)
            ext = os.path.splitext(p)[1].lower()
            prefix = "[IMG]" if ext in IMAGE_EXTS else "[DOC]"
            chip = QPushButton(f"{prefix} {name}  x")
            chip.setStyleSheet(
                "QPushButton { background-color: #CCFBF1; color: #0F766E; border: 1px solid #5EEAD4; "
                "border-radius: 10px; padding: 3px 9px; font-size: 11px; font-weight: 600; }"
                "QPushButton:hover { background-color: #99F6E4; }"
            )
            chip.setToolTip(f"Klik untuk hapus lampiran: {p}")
            chip.clicked.connect(lambda _=False, path=p: self._remove_attachment(path))
            self.attach_bar_layout.addWidget(chip)
        self.attach_bar_layout.addStretch(1)
        self.attach_bar.setVisible(True)

    def _set_busy(self, busy: bool, msg: str = "") -> None:
        self.send_btn.setEnabled(not busy)
        self.refresh_models_btn.setEnabled(not busy)
        self.test_btn.setEnabled(not busy)
        if msg:
            self.status_label.setText(msg)

    def _refresh_models(self) -> None:
        cfg = self._read_config_from_ui()
        self.client.update_config(cfg)
        self._set_busy(True, "Mengambil daftar model dari 9Router / OpenCode...")
        self._models_worker = _ModelsWorker(self.client)
        self._models_worker.finished_signal.connect(self._on_models_fetched)
        self._models_worker.start()

    def _on_models_fetched(self, models: list, warnings: list) -> None:
        self._set_busy(False)
        current = self.model_combo.currentText().strip()
        if models:
            self.model_combo.blockSignals(True)
            self.model_combo.clear()
            self.model_combo.addItems(models)
            if current and current in models:
                self.model_combo.setCurrentText(current)
            elif self.client.config.mode == MODE_GEMINI_DIRECT:
                preferred = next(
                    (m for m in models if "3.5-flash-lite" in m or "flash-latest" in m),
                    models[0],
                )
                self.model_combo.setCurrentText(preferred)
            elif current:
                self.model_combo.setCurrentText(current)
            else:
                # Prefer a 9router/ model by default if present
                preferred = next((m for m in models if m.startswith("9router/")), models[0])
                self.model_combo.setCurrentText(preferred)
            self.model_combo.blockSignals(False)
            self._on_model_changed(self.model_combo.currentText())
            self.status_label.setText(f"{len(models)} model ditemukan.")
        else:
            msg = "Tidak ada model ditemukan."
            if warnings:
                msg += " " + " | ".join(warnings)
            self.status_label.setText(msg)

    def _test_connection(self) -> None:
        cfg = self._read_config_from_ui()
        self.client.update_config(cfg)
        self._save_config(cfg)
        self._set_busy(True, "Menguji koneksi...")
        self._test_worker = _TestWorker(self.client)
        self._test_worker.finished_signal.connect(self._on_test_finished)
        self._test_worker.start()

    def _on_test_finished(self, ok: bool, msg: str) -> None:
        self._set_busy(False, "Tes koneksi selesai.")
        if ok:
            QMessageBox.information(self, "Tes Koneksi Berhasil", msg)
        else:
            QMessageBox.warning(self, "Tes Koneksi Bermasalah", msg)

    def _login_gemini_web(self) -> None:
        idx = self.mode_combo.findData(MODE_GEMINI_DIRECT)
        if idx >= 0:
            self.mode_combo.setCurrentIndex(idx)
        QDesktopServices.openUrl(QUrl("https://aistudio.google.com/apikey"))
        self.status_label.setText(
            "Web Google AI Studio dibuka. Salin API Key ke kolom 'Gemini API Key' lalu klik Simpan."
        )

    def _launch_opencode_auth_login(self) -> None:
        cli = self.oc_cli_edit.text().strip() or "opencode"
        exe = resolve_opencode_executable(cli)
        if not exe:
            QMessageBox.warning(
                self,
                "OpenCode Tidak Ditemukan",
                f"Executable '{cli}' tidak ditemukan.",
            )
            return
        try:
            if os.name == "nt":
                subprocess.Popen(
                    ["cmd", "/c", "start", "OpenCode Auth Login", "cmd", "/k", exe, "auth", "login"],
                    shell=False,
                )
            else:
                subprocess.Popen([exe, "auth", "login"])
            self.status_label.setText("Menjalankan 'opencode auth login' (otomatis buka web OAuth)...")
        except Exception as exc:
            QMessageBox.warning(self, "Gagal Login OpenCode", str(exc))

    def _launch_opencode_serve(self) -> None:
        cli = self.oc_cli_edit.text().strip() or "opencode"
        exe = resolve_opencode_executable(cli)
        if not exe:
            QMessageBox.warning(
                self,
                "OpenCode Tidak Ditemukan",
                f"Executable '{cli}' tidak ditemukan di PATH QGIS maupun folder npm/user.\n"
                "Silakan isi path lengkapnya di kolom 'OpenCode CLI Path' "
                "(misal: C:\\Users\\<user>\\AppData\\Roaming\\npm\\opencode.cmd).",
            )
            return
        try:
            if os.name == "nt":
                if exe.lower().endswith(".ps1"):
                    subprocess.Popen(
                        [
                            "cmd",
                            "/c",
                            "start",
                            "OpenCode Server",
                            "powershell",
                            "-NoExit",
                            "-ExecutionPolicy",
                            "Bypass",
                            "-File",
                            exe,
                            "serve",
                        ],
                        shell=False,
                    )
                else:
                    subprocess.Popen(
                        ["cmd", "/c", "start", "OpenCode Server", "cmd", "/k", exe, "serve"],
                        shell=False,
                    )
            else:
                subprocess.Popen([exe, "serve"])
            self.status_label.setText(f"Meluncurkan '{exe} serve' di jendela baru...")
        except Exception as exc:
            QMessageBox.warning(
                self,
                "Gagal Meluncurkan OpenCode",
                f"Tidak dapat menjalankan '{exe} serve': {exc}",
            )

    def _send_prompt(self) -> None:
        user_text = self.chat_sheet.current_input_text()
        if not user_text and not self._attachments:
            return
        if not user_text:
            user_text = "Tolong analisis lampiran ini."

        attachments_to_send = list(self._attachments)
        recorded_user = user_text
        if attachments_to_send:
            names = ", ".join(os.path.basename(p) for p in attachments_to_send)
            recorded_user = f"{user_text}\n[Lampiran: {names}]"
            self.chat_sheet.clear_current_input()
            cursor = self.chat_sheet.textCursor()
            cursor.movePosition(QTextCursor.End)
            cursor.insertText(recorded_user + "\n")
            self.chat_sheet.setTextCursor(cursor)
        self._conv_messages.append({"speaker": "Saya", "text": recorded_user, "color": "#0F766E"})
        self._save_current_history()

        cfg = self._read_config_from_ui()
        self.client.update_config(cfg)
        self._save_config(cfg)

        self.chat_sheet.set_locked(True)

        full_prompt = user_text
        if self.include_context_cb.isChecked():
            ctx = collect_qgis_context(self.iface)
            full_prompt = f"{ctx}\n\nPermintaan Pengguna:\n{user_text}"

        self._set_busy(True, "Erza sedang memproses...")
        self._chat_worker = _ChatWorker(
            self.client, full_prompt, SYSTEM_PROMPT, attachments=attachments_to_send
        )
        self._chat_worker.finished_signal.connect(self._on_chat_finished)
        self._chat_worker.start()

    def _on_chat_finished(self, res: ChatResult) -> None:
        self._set_busy(False, "Siap.")
        if not res.ok:
            self._append_chat("Error", res.error, "#DC2626")
            self.status_label.setText("Gagal menerima respons.")
            self.chat_sheet.set_locked(False)
            self.chat_sheet.append_prompt()
            self.chat_sheet.setFocus()
            return

        self._clear_attachments()
        self._append_chat("Erza", res.text, "#1E3A5F")
        self._refresh_history_combo()

        blocks = extract_python_blocks(res.text)
        if blocks:
            combined = "\n\n".join(blocks)
            self.code_editor.setPlainText(combined)
            self.run_last_btn.setEnabled(True)
            if self.auto_run_cb.isChecked():
                self._run_code_editor(from_auto=True)
            else:
                self._append_chat(
                    "Info",
                    "Kode PyQGIS terdeteksi dan dimuat ke tab 'Kode PyQGIS'. "
                    "Klik 'Jalankan Kode Terakhir' untuk mengeksekusi di QGIS.",
                    "#0369A1",
                )

        self.chat_sheet.set_locked(False)
        self.chat_sheet.append_prompt()
        self.chat_sheet.setFocus()

    def _run_code_editor(self, _checked: bool = False, from_auto: bool = False) -> None:
        code = self.code_editor.toPlainText().strip()
        if not code:
            return
        res = execute_pyqgis(code, self.iface)
        if res.ok:
            out_text = res.stdout or "(Berhasil dijalankan tanpa output stdout)"
            if res.stderr:
                out_text += f"\n[stderr]\n{res.stderr}"
            self.exec_output.setPlainText(out_text)
            if not from_auto:
                self._append_chat("Eksekusi PyQGIS (Berhasil)", out_text, "#15803D")
            self.status_label.setText("Skrip PyQGIS berhasil dijalankan.")
        else:
            err_text = res.error or res.stderr or "Error tidak diketahui."
            self.exec_output.setPlainText(err_text)
            self._append_chat("Eksekusi PyQGIS (Gagal)", err_text, "#DC2626")
            self.status_label.setText("Eksekusi PyQGIS gagal. Lihat tab Kode PyQGIS.")
        if not from_auto:
            self.chat_sheet.append_prompt()
            self.chat_sheet.setFocus()

    def _copy_code(self) -> None:
        QApplication.clipboard().setText(self.code_editor.toPlainText())
        self.status_label.setText("Kode disalin ke clipboard.")

    # --- BIG Download & Layout Tabs ---

    def _build_big_download_tab(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(6, 8, 6, 8)
        layout.setSpacing(8)

        # Area Unduhan paling atas
        self.big_area_combo = QComboBox()
        self.big_area_combo.addItem("Extent Canvas Peta Saat Ini", "canvas")
        self.big_area_combo.addItem("Extent Layer Aktif", "layer")
        self.big_area_combo.addItem("Seluruh Indonesia", "indonesia")
        area_row = QHBoxLayout()
        area_row.addWidget(QLabel("Area Unduhan:"))
        area_row.addWidget(self.big_area_combo, 1)
        layout.addLayout(area_row)

        big_group = QGroupBox("BIG - DASAR ( DEMNAS / BATNAS / INDEKS )")
        big_form = QFormLayout(big_group)

        self.big_tree = QTreeWidget()
        self.big_tree.setHeaderHidden(True)
        self.big_tree.setMinimumHeight(160)
        self.big_tree.itemClicked.connect(self._on_big_tree_clicked)
        self._populate_big_tree()
        big_form.addRow("Pilih Dataset:", self.big_tree)

        self.big_where_edit = QLineEdit("1=1")
        self.big_where_edit.setPlaceholderText("Contoh: 1=1 atau NAMOBJ = 'Sleman'")
        big_form.addRow("Filter WHERE:", self.big_where_edit)

        dir_row = QHBoxLayout()
        default_dir = os.path.join(os.path.expanduser("~"), "Desktop", "GeoDATA")
        self.big_outdir_edit = QLineEdit(default_dir)
        dir_row.addWidget(self.big_outdir_edit, 1)
        browse_btn = QPushButton("...")
        browse_btn.setMaximumWidth(32)
        browse_btn.clicked.connect(self._browse_big_outdir)
        dir_row.addWidget(browse_btn)
        big_form.addRow("Folder Simpan:", dir_row)

        self.big_download_btn = QPushButton("Download & Muat ke QGIS")
        self.big_download_btn.setObjectName("primaryButton")
        self.big_download_btn.clicked.connect(self._start_big_download)
        big_form.addRow(self.big_download_btn)

        big_btns2 = QHBoxLayout()
        rbi_btn = QPushButton("Tambah Basemap RBI (BIG)")
        rbi_btn.clicked.connect(self._add_rbi_basemap)
        big_btns2.addWidget(rbi_btn)

        portal_btn = QPushButton("Buka Ina-Geoportal")
        portal_btn.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl(INAGEOPORTAL_URL))
        )
        big_btns2.addWidget(portal_btn)
        big_form.addRow(big_btns2)

        layout.addWidget(big_group)

        bmkg_group = QGroupBox("BMKG Radar Cuaca (Hujan & Petir)")
        bmkg_form = QFormLayout(bmkg_group)

        time_row = QHBoxLayout()
        self.bmkg_time_combo = QComboBox()
        self.bmkg_time_combo.addItem("(Klik Refresh untuk muat waktu radar...)", "")
        time_row.addWidget(self.bmkg_time_combo, 1)
        self.bmkg_refresh_btn = QPushButton("Refresh Waktu")
        self.bmkg_refresh_btn.clicked.connect(self._refresh_bmkg_times)
        time_row.addWidget(self.bmkg_refresh_btn)
        bmkg_form.addRow("Waktu Radar:", time_row)

        self.bmkg_petir_cb = QCheckBox("Sertakan data Petir 30 menit terakhir")
        self.bmkg_petir_cb.setChecked(True)
        bmkg_form.addRow(self.bmkg_petir_cb)

        self.bmkg_dl_btn = QPushButton("Download & Muat Radar ke QGIS")
        self.bmkg_dl_btn.setObjectName("primaryButton")
        self.bmkg_dl_btn.clicked.connect(self._start_bmkg_download)
        bmkg_form.addRow(self.bmkg_dl_btn)

        legend_box = QVBoxLayout()
        legend_box.setSpacing(2)
        legend_title = QLabel("Kategori Hujan (BMKG CMAX dBZ):")
        legend_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #334155;")
        legend_box.addWidget(legend_title)
        swatches_row = QHBoxLayout()
        swatches_row.setSpacing(1)
        for _cat, hex_col, dbz in BMKG_RAIN_LEGEND:
            sw = QLabel()
            sw.setFixedHeight(12)
            sw.setStyleSheet(f"background-color: {hex_col}; border: 0px;")
            sw.setToolTip(f"{_cat} ({dbz} dBZ)")
            swatches_row.addWidget(sw, 1)
        legend_box.addLayout(swatches_row)
        labels_row = QHBoxLayout()
        for text, stretch in [
            ("Sangat Ringan", 3), ("Ringan", 3), ("Sedang", 2), ("Lebat", 2), ("Sangat Lebat", 4)
        ]:
            lbl = QLabel(text)
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setStyleSheet("font-size: 9px; color: #475569;")
            labels_row.addWidget(lbl, stretch)
        legend_box.addLayout(labels_row)
        bmkg_form.addRow(legend_box)

        layout.addWidget(bmkg_group)
        layout.addStretch(1)
        QTimer.singleShot(600, self._refresh_bmkg_times)
        scroll.setWidget(container)
        return scroll
    def _build_layout_tab(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(6, 8, 6, 8)
        layout.setSpacing(8)

        pd_group = QGroupBox("Layout Peta Desa Standar BIG (PerKa BIG No. 3/2016)")
        pd_form = QFormLayout(pd_group)

        self.pd_paper_combo = QComboBox()
        for key, label in PAPER_OPTION_LABELS.items():
            self.pd_paper_combo.addItem(label, key)
        pd_form.addRow("Ukuran Kertas:", self.pd_paper_combo)

        self.pd_theme_combo = QComboBox()
        self.pd_theme_combo.setEditable(True)
        self.pd_theme_combo.addItems(PETA_DESA_THEMES)
        pd_form.addRow("Jenis Peta:", self.pd_theme_combo)

        self.pd_lembar_edit = QLineEdit("..................")
        pd_form.addRow("Nomor Lembar:", self.pd_lembar_edit)

        self.pd_desa_edit = QLineEdit("SUKAMAJU")
        pd_form.addRow("Nama Desa:", self.pd_desa_edit)

        self.pd_kec_edit = QLineEdit("SUKARAJA")
        pd_form.addRow("Kecamatan:", self.pd_kec_edit)

        self.pd_kab_edit = QLineEdit("KABUPATEN")
        pd_form.addRow("Kabupaten/Kota:", self.pd_kab_edit)

        self.pd_prov_edit = QLineEdit("PROVINSI")
        pd_form.addRow("Provinsi:", self.pd_prov_edit)

        self.pd_kodepos_edit = QLineEdit()
        pd_form.addRow("Kode Pos:", self.pd_kodepos_edit)

        scale_row = QHBoxLayout()
        self.pd_scale_combo = QComboBox()
        self.pd_scale_combo.addItem("Otomatis (Rekomendasi BIG)", 0)
        for sc in (2500, 5000, 10000, 25000):
            self.pd_scale_combo.addItem(f"1 : {sc:,}".replace(",", "."), sc)
        scale_row.addWidget(self.pd_scale_combo, 1)
        cek_skala_btn = QPushButton("Cek Skala")
        cek_skala_btn.setToolTip("Hitung rekomendasi skala dari extent canvas (Zoom to Layer dulu)")
        cek_skala_btn.clicked.connect(self._check_pd_scale)
        scale_row.addWidget(cek_skala_btn)
        pd_form.addRow("Skala Peta:", scale_row)

        self.pd_tahun_edit = QLineEdit("2026")
        pd_form.addRow("Tahun Peta:", self.pd_tahun_edit)

        self.pd_instansi_edit = QLineEdit("Pemerintah Desa / Tim Pemetaan")
        pd_form.addRow("Instansi Penyusun:", self.pd_instansi_edit)

        self.pd_jabatan_edit = QLineEdit("Kepala Desa")
        pd_form.addRow("Jabatan Pengesah:", self.pd_jabatan_edit)

        self.pd_pengesah_edit = QLineEdit("[NAMA KEPALA DESA]")
        pd_form.addRow("Nama Pengesah:", self.pd_pengesah_edit)

        logo_row = QHBoxLayout()
        self.pd_logo_edit = QLineEdit()
        self.pd_logo_edit.setPlaceholderText("Kosongkan untuk memakai logo default plugin")
        logo_row.addWidget(self.pd_logo_edit, 1)
        logo_btn = QPushButton("...")
        logo_btn.setMaximumWidth(32)
        logo_btn.clicked.connect(self._browse_pd_logo)
        logo_row.addWidget(logo_btn)
        pd_form.addRow("Logo Pemda:", logo_row)

        self.pd_sumber_edit = QPlainTextEdit()
        self.pd_sumber_edit.setMaximumHeight(72)
        self.pd_sumber_edit.setPlaceholderText("Kosongkan untuk sumber data default PerKa BIG")
        pd_form.addRow("Sumber Data:", self.pd_sumber_edit)

        self.pd_catatan_edit = QLineEdit()
        pd_form.addRow("Catatan:", self.pd_catatan_edit)

        qpt_row = QHBoxLayout()
        self.pd_qpt_edit = QLineEdit()
        self.pd_qpt_edit.setPlaceholderText("Opsional: simpan juga sebagai .qpt")
        qpt_row.addWidget(self.pd_qpt_edit, 1)
        qpt_btn = QPushButton("...")
        qpt_btn.setMaximumWidth(32)
        qpt_btn.clicked.connect(self._browse_pd_qpt)
        qpt_row.addWidget(qpt_btn)
        pd_form.addRow("Template QPT:", qpt_row)

        self.pd_grid_cb = QCheckBox("Grid DMS (biru) + UTM mT/mU (hitam) + Inset + Overview")
        self.pd_grid_cb.setChecked(True)
        pd_form.addRow(self.pd_grid_cb)

        self.pd_simetris_cb = QCheckBox("Diagram Lokasi simetris 3x3 (relatif terhadap peta utama)")
        self.pd_simetris_cb.setChecked(True)
        pd_form.addRow(self.pd_simetris_cb)

        self.pd_create_btn = QPushButton("Buat Layout Peta Desa (Standar BIG)")
        self.pd_create_btn.setObjectName("primaryBlue")
        self.pd_create_btn.clicked.connect(self._create_peta_desa_layout)
        pd_form.addRow(self.pd_create_btn)

        pd_info = QLabel(
            "Geometri presisi: A1 660x520 mm (peta 460x460, inset 40x40, logo 15x15) • "
            "A0 1080x810 mm (peta 750x750, inset 100x100, logo 25x25). "
            "Zoom to Layer batas desa sebelum membuat layout agar skala otomatis akurat."
        )
        pd_info.setWordWrap(True)
        pd_info.setStyleSheet("color: #64748B; font-size: 11px;")
        pd_form.addRow(pd_info)

        layout.addWidget(pd_group)

        # Group 2: Grid Peta Versi Indonesia (untuk Layout mana saja)
        grid_group = QGroupBox("Grid Peta Versi Indonesia (BT/LS + mT/mU)")
        grid_form = QFormLayout(grid_group)

        lyt_row = QHBoxLayout()
        self.id_grid_layout_combo = QComboBox()
        lyt_row.addWidget(self.id_grid_layout_combo, 1)
        refresh_lyt_btn = QPushButton("Refresh")
        refresh_lyt_btn.clicked.connect(self._refresh_layout_list)
        lyt_row.addWidget(refresh_lyt_btn)
        grid_form.addRow("Target Layout:", lyt_row)

        self.id_grid_lines_cb = QCheckBox("Tampilkan garis grid geografis tipis (biru)")
        self.id_grid_lines_cb.setChecked(True)
        grid_form.addRow(self.id_grid_lines_cb)

        apply_grid_btn = QPushButton("Terapkan Grid Indonesia ke Layout")
        apply_grid_btn.setObjectName("primaryButton")
        apply_grid_btn.clicked.connect(self._apply_indonesia_grid_to_layout)
        grid_form.addRow(apply_grid_btn)

        info_grid = QLabel(
            "Atas & Kanan: Geografis DMS (BT/LS) • Bawah & Kiri: UTM (mT/mU) • Dalam: Cross (+)"
        )
        info_grid.setWordWrap(True)
        info_grid.setStyleSheet("color: #64748B; font-size: 11px;")
        grid_form.addRow(info_grid)

        layout.addWidget(grid_group)
        layout.addStretch(1)
        scroll.setWidget(container)
        self._refresh_layout_list()
        return scroll

    def _populate_big_tree(self) -> None:
        self.big_tree.clear()
        self._big_tree_nodes = {}

        def make_item(parent, label, key=None):
            item = QTreeWidgetItem(parent)
            item.setText(0, label)
            item.setData(0, Qt.UserRole, key if key is not None else "")
            return item

        dasar = make_item(self.big_tree, "BIG — DASAR")
        dasar_keys = ("demnas_index", "demnas_image", "batnas_index", "batnas_image")
        for key in dasar_keys:
            meta = BIG_DATASETS.get(key)
            if not meta:
                continue
            make_item(dasar, meta["name"], key)

        ksp_folder_labels = {
            "BATAS_WILAYAH": "BATAS WILAYAH",
            "KAWASAN_KHUSUS_DAN_TRANSMIGRASI": "KAWASAN KHUSUS & TRANSMIGRASI",
            "KEHUTANAN": "KEHUTANAN",
            "PERENCANAAN_RUANG": "PERENCANAAN RUANG",
            "PERIZINAN_DAN_PERTANAHAN": "PERIZINAN & PERTANAHAN",
            "SARANA_PRASARANA": "SARANA & PRASARANA",
            "SUMBER_DAYA_ALAM_DAN_LINGKUNGAN": "SUMBER DAYA ALAM & LINGKUNGAN",
        }

        publik = make_item(self.big_tree, "BIG — PUBLIK")
        ksp_folders = {}
        for folder, label in ksp_folder_labels.items():
            ksp_folders[folder] = make_item(publik, label)
        ksp_nodes = {}
        from ..core.geodata_catalog import BIG_KSP_ITEMS

        for it in BIG_KSP_ITEMS:
            folder_key = it["folder"]
            if folder_key not in ksp_folders:
                ksp_folders[folder_key] = make_item(publik, folder_key)
            if it["is_group"]:
                ksp_nodes[(it["folder"], it["id"])] = make_item(ksp_folders[folder_key], it["name"])
        for it in BIG_KSP_ITEMS:
            if it["is_group"]:
                if it["parent_id"] != -1:
                    node = ksp_nodes[(it["folder"], it["id"])]
                    parent = ksp_nodes.get((it["folder"], it["parent_id"]))
                    if parent is not None:
                        folder_node = ksp_folders[it["folder"]]
                        idx = folder_node.indexOfChild(node)
                        if idx >= 0:
                            folder_node.takeChild(idx)
                        parent.addChild(node)
                continue
            key = f"BIG_KSP_{it['folder']}_{it['id']}"
            parent_key = (it["folder"], it["parent_id"])
            parent = ksp_nodes.get(parent_key) or ksp_folders.get(it["folder"])
            make_item(parent, it["name"], key)

        bnpb = make_item(self.big_tree, "BNPB — InaRISK")
        for key, meta in BIG_DATASETS.items():
            if not key.startswith("BNPB_"):
                continue
            make_item(bnpb, meta["name"], key)

        self.big_tree.expandToDepth(0)

    def _on_big_tree_clicked(self, item: QTreeWidgetItem, _col: int) -> None:
        key = item.data(0, Qt.UserRole)
        if key:
            self._selected_big_key = key
            self.status_label.setText(f"Dataset dipilih: {item.text(0)}")
        else:
            self._selected_big_key = ""

    def _browse_big_outdir(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self, "Pilih Folder Simpan Data BIG", self.big_outdir_edit.text()
        )
        if folder:
            self.big_outdir_edit.setText(folder)

    def _add_rbi_basemap(self) -> None:
        res = add_rbi_basemap_to_qgis(self.iface)
        if res.ok:
            self.status_label.setText(res.message)
            QMessageBox.information(self, "Basemap RBI BIG", res.message)
        else:
            QMessageBox.warning(self, "Basemap RBI BIG", res.message)

    def _start_big_download(self) -> None:
        dataset_key = getattr(self, "_selected_big_key", "")
        if not dataset_key:
            QMessageBox.warning(self, "GeoDATA", "Pilih dataset di daftar terlebih dahulu.")
            return
        area_mode = self.big_area_combo.currentData() or "canvas"
        out_dir = self.big_outdir_edit.text().strip()
        where_clause = self.big_where_edit.text().strip() or "1=1"

        if area_mode == "indonesia":
            meta = BIG_DATASETS.get(dataset_key, {})
            if meta.get("kind") == "raster_export":
                bbox = (94.0, -12.0, 142.0, 7.0)
            else:
                bbox = None
        else:
            try:
                bbox = get_bbox_wgs84(self.iface, use_active_layer=(area_mode == "layer"))
            except Exception as exc:
                QMessageBox.warning(self, "Area Tidak Valid", str(exc))
                return

        self.big_download_btn.setEnabled(False)
        self.status_label.setText(f"Mengunduh {BIG_DATASETS.get(dataset_key, {}).get('name', dataset_key)}...")
        self._big_worker = _BigDownloadWorker(dataset_key, bbox, out_dir, where_clause)
        self._big_worker.finished_signal.connect(self._on_big_download_finished)
        self._big_worker.start()

    def _on_big_download_finished(self, res, layer_name: str, is_raster: bool) -> None:
        self.big_download_btn.setEnabled(True)
        if not res.ok:
            self.status_label.setText("Unduhan BIG gagal.")
            QMessageBox.warning(self, "Download BIG Gagal", res.message)
            return

        if not is_raster and res.feature_count == 0:
            self.status_label.setText("0 fitur ditemukan.")
            QMessageBox.information(
                self,
                "Download BIG (0 Fitur)",
                f"{res.message}\n\n"
                "Tips: Pastikan peta QGIS sudah di-zoom ke wilayah Indonesia "
                "(tambahkan Basemap RBI dulu) atau pilih 'Seluruh Indonesia' pada Area Unduhan.",
            )
            return

        loaded = False
        if res.output_path:
            loaded = load_file_into_qgis(res.output_path, layer_name, is_raster=is_raster)
        self.status_label.setText(res.message)
        info = res.message + ("\nLayer otomatis dimuat ke QGIS." if loaded else "")
        QMessageBox.information(self, "Download GeoDATA Berhasil", info)

    def _refresh_bmkg_times(self) -> None:
        self.bmkg_refresh_btn.setEnabled(False)
        self.bmkg_time_combo.clear()
        self.bmkg_time_combo.addItem("Memuat waktu radar BMKG...", "")
        self._bmkg_layers_worker = _BmkgLayersWorker()
        self._bmkg_layers_worker.finished_signal.connect(self._on_bmkg_times_loaded)
        self._bmkg_layers_worker.start()

    def _on_bmkg_times_loaded(self, layers: list, token: str, error: str) -> None:
        self.bmkg_refresh_btn.setEnabled(True)
        self._bmkg_token = token or ""
        self.bmkg_time_combo.clear()
        if error or not layers:
            self.bmkg_time_combo.addItem(f"Gagal muat ({error or 'kosong'})", "")
            return
        for item in layers:
            self.bmkg_time_combo.addItem(item["label"], (item["name"], item["timestamp"], item["label"]))
        self.status_label.setText(f"BMKG Radar: {len(layers)} waktu tersedia.")

    def _load_bmkg_wms(self) -> None:
        data = self.bmkg_time_combo.currentData()
        if not data or not isinstance(data, tuple):
            QMessageBox.warning(self, "BMKG Radar", "Pilih waktu radar terlebih dahulu (klik Refresh Waktu).")
            return
        layer_name, _ts, label = data
        ok, msg = add_bmkg_radar_wms_layer(layer_name, label)
        if ok:
            self.status_label.setText(msg)
            if self.bmkg_petir_cb.isChecked():
                try:
                    out_dir = self.big_outdir_edit.text().strip()
                    p_ok, p_msg, p_path, _ = download_bmkg_petir_geojson(self._bmkg_token, out_dir)
                    if p_ok:
                        load_bmkg_petir_to_qgis(p_path)
                        msg += f"\n{p_msg}"
                except Exception as exc:
                    msg += f"\n(Petir gagal: {exc})"
            QMessageBox.information(self, "BMKG Radar WMS", msg)
        else:
            QMessageBox.warning(self, "BMKG Radar WMS", msg)

    def _start_bmkg_download(self) -> None:
        data = self.bmkg_time_combo.currentData()
        if not data or not isinstance(data, tuple):
            QMessageBox.warning(self, "BMKG Radar", "Pilih waktu radar terlebih dahulu (klik Refresh Waktu).")
            return
        layer_name, ts, label = data
        area_mode = self.big_area_combo.currentData() or "canvas"
        out_dir = self.big_outdir_edit.text().strip()
        if area_mode == "indonesia":
            bbox = (94.0, -12.0, 142.0, 7.0)
        else:
            try:
                bbox = get_bbox_wgs84(self.iface, use_active_layer=(area_mode == "layer"))
            except Exception:
                bbox = (94.0, -12.0, 142.0, 7.0)

        self.bmkg_dl_btn.setEnabled(False)
        self.status_label.setText(f"Mengunduh BMKG Radar ({label})...")
        self._bmkg_dl_worker = _BmkgDownloadWorker(
            layer_name, ts, label, bbox, out_dir, self.bmkg_petir_cb.isChecked(), self._bmkg_token
        )
        self._bmkg_dl_worker.finished_signal.connect(self._on_bmkg_download_finished)
        self._bmkg_dl_worker.start()

    def _on_bmkg_download_finished(
        self, ok: bool, msg: str, png_path: str, label: str, petir_path: str
    ) -> None:
        self.bmkg_dl_btn.setEnabled(True)
        if not ok:
            self.status_label.setText("Unduhan BMKG Radar gagal.")
            QMessageBox.warning(self, "BMKG Radar Gagal", msg)
            return
        if png_path:
            load_bmkg_radar_file_to_qgis(png_path, label)
        if petir_path:
            load_bmkg_petir_to_qgis(petir_path)
        self.status_label.setText(f"BMKG Radar ({label}) berhasil dimuat.")
        QMessageBox.information(self, "BMKG Radar Berhasil", msg + "\nLayer otomatis dimuat ke QGIS.")

    def _browse_pd_logo(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Pilih Logo Pemda", "", "Images (*.png *.jpg *.jpeg *.svg)"
        )
        if path:
            self.pd_logo_edit.setText(path)

    def _browse_pd_qpt(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "Simpan Template QPT", "", "QGIS Print Template (*.qpt)"
        )
        if path:
            self.pd_qpt_edit.setText(path)

    def _pd_is_a0(self) -> bool:
        return str(self.pd_paper_combo.currentData() or "A1 Custom").startswith("A0")

    def _check_pd_scale(self) -> None:
        skala = recommend_scale(self.iface, is_a0=self._pd_is_a0())
        idx = self.pd_scale_combo.findData(skala)
        if idx >= 0:
            self.pd_scale_combo.setCurrentIndex(idx)
        else:
            self.pd_scale_combo.addItem(f"1 : {skala:,}".replace(",", "."), skala)
            self.pd_scale_combo.setCurrentIndex(self.pd_scale_combo.count() - 1)
        self.status_label.setText(f"Rekomendasi skala PerKa BIG: 1 : {skala:,}".replace(",", "."))

    def _create_peta_desa_layout(self) -> None:
        paper_key = self.pd_paper_combo.currentData() or "A1 Custom"
        cfg = PetaDesaConfig(
            layout_name=f"Peta_Desa_{self.pd_desa_edit.text().strip() or 'BIG'}",
            paper_size=paper_key.split()[0],
            paper_variant="Real" if "Real" in paper_key else "Custom",
            ukuran_kertas=paper_key,
            theme=self.pd_theme_combo.currentText().strip() or "PETA CITRA DESA",
            jenis_peta=self.pd_theme_combo.currentText().strip() or "PETA CITRA DESA",
            nomor_lembar=self.pd_lembar_edit.text().strip() or "..................",
            desa=self.pd_desa_edit.text().strip(),
            kecamatan=self.pd_kec_edit.text().strip(),
            kabupaten=self.pd_kab_edit.text().strip(),
            provinsi=self.pd_prov_edit.text().strip() or "NAMA PROVINSI",
            kode_pos=self.pd_kodepos_edit.text().strip(),
            tahun=self.pd_tahun_edit.text().strip() or "2026",
            instansi=self.pd_instansi_edit.text().strip(),
            instansi_penyusun=self.pd_instansi_edit.text().strip(),
            jabatan_pengesah=self.pd_jabatan_edit.text().strip() or "Kepala Desa",
            nama_pengesah=self.pd_pengesah_edit.text().strip() or "[NAMA KEPALA DESA]",
            logo_path=self.pd_logo_edit.text().strip(),
            sumber_data=self.pd_sumber_edit.toPlainText().strip(),
            catatan=self.pd_catatan_edit.text().strip(),
            output_qpt=self.pd_qpt_edit.text().strip(),
            scale=int(self.pd_scale_combo.currentData() or 0),
            add_grid=self.pd_grid_cb.isChecked(),
            grid_simetris=self.pd_simetris_cb.isChecked(),
            open_designer=True,
        )
        try:
            layout = generate_peta_desa_layout(self.iface, cfg)
            self._refresh_layout_list()
            self.id_grid_layout_combo.setCurrentText(layout.name())
            self.status_label.setText(
                f"Layout '{layout.name()}' ({PAPER_OPTION_LABELS[paper_key]}) dibuat."
            )
        except Exception as exc:
            QMessageBox.warning(self, "Gagal Membuat Layout", str(exc))

    def _refresh_layout_list(self) -> None:
        try:
            from qgis.core import QgsProject

            current = self.id_grid_layout_combo.currentText()
            self.id_grid_layout_combo.clear()
            layouts = QgsProject.instance().layoutManager().layouts()
            names = [lyt.name() for lyt in layouts]
            self.id_grid_layout_combo.addItems(names)
            if current and current in names:
                self.id_grid_layout_combo.setCurrentText(current)
        except Exception:
            pass

    def _apply_indonesia_grid_to_layout(self) -> None:
        from qgis.core import QgsLayoutItemMap, QgsProject

        self._refresh_layout_list()
        name = self.id_grid_layout_combo.currentText().strip()
        if not name:
            QMessageBox.warning(
                self,
                "Tidak Ada Layout",
                "Belum ada Print Layout di proyek. Buat layout terlebih dahulu.",
            )
            return

        layout = QgsProject.instance().layoutManager().layoutByName(name)
        if layout is None:
            QMessageBox.warning(self, "Layout Tidak Ditemukan", f"Layout '{name}' tidak ditemukan.")
            return

        map_items = [it for it in layout.items() if isinstance(it, QgsLayoutItemMap)]
        if not map_items:
            QMessageBox.warning(
                self,
                "Tidak Ada Item Peta",
                f"Layout '{name}' tidak memiliki QgsLayoutItemMap.",
            )
            return

        # Pick largest map item as main map (avoids inset map)
        main_map = max(
            map_items,
            key=lambda m: m.sizeWithUnits().width() * m.sizeWithUnits().height(),
        )
        page_w = 297.0
        pages = layout.pageCollection().pages()
        if pages:
            page_w = pages[0].pageSize().width()
        k = max(0.7, page_w / 420.0)

        geo_id, utm_id = apply_indonesia_dual_grid(
            main_map,
            scale_factor=k,
            show_geo_lines=self.id_grid_lines_cb.isChecked(),
            replace_existing=True,
        )
        layout.refresh()
        self.status_label.setText(
            f"Grid Indonesia ({geo_id} + {utm_id}) diterapkan ke '{name}'."
        )
        QMessageBox.information(
            self,
            "Grid Indonesia Diterapkan",
            f"Grid Peta Versi Indonesia berhasil diterapkan ke '{name}':\n"
            f"• Atas & Kanan: Geografis DMS ({geo_id})\n"
            f"• Bawah & Kiri: UTM mT/mU ({utm_id})\n"
            f"• Dalam Frame: Cross (+)",
        )
