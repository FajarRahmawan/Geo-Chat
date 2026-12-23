# -*- coding: utf-8 -*-
"""Main DockWidget UI for OC Asisten (OpenCode + 9Router)."""

import logging
import os
import subprocess  # nosec B404
import tempfile
import time

from qgis.PyQt.QtCore import QSettings, Qt, QThread, QTimer, QUrl, pyqtSignal
from qgis.PyQt.QtGui import (
    QColor,
    QDesktopServices,
    QFont,
    QPixmap,
    QTextCharFormat,
    QTextCursor,
)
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
    delete_conversation,
    get_conversation,
    list_conversations,
    new_conversation_id,
    save_conversation,
)
from ..core.i18n import LANG_EN, LANG_ID, tr
from ..core.indonesia_grid import apply_indonesia_dual_grid
from ..core.peta_desa_layout import (
    PAPER_OPTION_LABELS,
    PETA_DESA_THEMES,
    PetaDesaConfig,
    generate_peta_desa_layout,
    recommend_scale,
)
from ..core.prompts import get_system_prompt
from ..core.qgis_context import collect_qgis_context


LOGGER = logging.getLogger("OCAsisten.DockWidget")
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
QPushButton#langToggle {
    background: #FFFFFF;
    color: #0F766E;
    border: 1px solid #0D9488;
    border-radius: 7px;
    padding: 3px 8px;
    font-size: 10px;
    font-weight: 700;
}
QPushButton#langToggle:hover {
    background: #CCFBF1;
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
QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus,
QTextEdit:focus, QTreeWidget:focus, QTextBrowser:focus {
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

    def __init__(
        self,
        client: AssistantClient,
        prompt: str,
        system_prompt: str,
        attachments=None,
    ):
        super().__init__()
        self.client = client
        self.prompt = prompt
        self.system_prompt = system_prompt
        self.attachments = list(attachments or [])

    def run(self):
        res = self.client.send_message(
            self.prompt, self.system_prompt, self.attachments
        )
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

    def __init__(
        self, dataset_key: str, bbox: tuple, out_dir: str, where_clause: str
    ):
        super().__init__()
        self.dataset_key = dataset_key
        self.bbox = bbox
        self.out_dir = out_dir
        self.where_clause = where_clause

    def run(self):
        meta = BIG_DATASETS.get(self.dataset_key, {})
        kind = meta.get("kind", "")
        name = meta.get("name", self.dataset_key)
        if kind == "raster_export":
            res = download_arcgis_raster_geotiff(
                self.dataset_key, self.bbox, self.out_dir
            )
            self.finished_signal.emit(res, name, True)
        else:
            res = download_arcgis_vector_geojson(
                self.dataset_key,
                self.bbox,
                self.out_dir,
                where_clause=self.where_clause,
            )
            self.finished_signal.emit(res, name, False)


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

    def __init__(
        self,
        layer_name: str,
        timestamp: str,
        label: str,
        bbox: tuple,
        out_dir: str,
        include_petir: bool,
        token: str,
    ):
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
                    valid = {item["timestamp"]: item for item in latest}
                    if self.timestamp not in valid:
                        chosen = latest[0]
                        self.layer_name = chosen["name"]
                        self.timestamp = chosen["timestamp"]
                        self.label = chosen["label"]
                    else:
                        self.label = valid[self.timestamp]["label"]
            except Exception as exc:
                LOGGER.debug("Refresh BMKG time label skipped: %s", exc)
            ok, msg, png_path = download_bmkg_radar_geotiff(
                self.layer_name, self.timestamp, self.bbox, self.out_dir
            )
            petir_path = ""
            if ok and self.include_petir:
                try:
                    p_ok, p_msg, p_path, _ = download_bmkg_petir_geojson(
                        self.token, self.out_dir
                    )
                    if p_ok:
                        petir_path = p_path
                        msg = f"{msg}\n{p_msg}"
                except Exception as p_exc:
                    msg = f"{msg}\n(Petir gagal: {p_exc})"
            self.finished_signal.emit(
                ok, msg, png_path, self.label, petir_path
            )
        except Exception as exc:
            self.finished_signal.emit(False, str(exc), "", self.label, "")


class _NotebookChatEdit(QTextEdit):
    """Unified sheet for conversation history and typing after 'Saya : '."""

    send_requested = pyqtSignal()
    image_pasted = pyqtSignal(object)
    files_dropped = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._prompt_start_pos = 0
        self._locked = False
        self._speaker_me = "Saya"
        self.setAcceptRichText(False)
        self.reset_sheet()

    def set_speaker_me(self, label: str) -> None:
        old = self._speaker_me
        self._speaker_me = label
        if old == label:
            return
        doc_text = self.toPlainText()
        old_prefix = f"{old} : "
        new_prefix = f"{label} : "
        prefix_start = self._prompt_start_pos - len(old_prefix)
        if (
            prefix_start >= 0
            and doc_text[prefix_start:self._prompt_start_pos] == old_prefix
        ):
            cur = self.textCursor()
            cur_offset = max(0, cur.position() - self._prompt_start_pos)
            edit_cur = self.textCursor()
            edit_cur.setPosition(prefix_start)
            edit_cur.setPosition(
                self._prompt_start_pos, QTextCursor.MoveMode.KeepAnchor
            )
            fmt_label = QTextCharFormat()
            fmt_label.setForeground(QColor("#0F766E"))
            fmt_label.setFontWeight(QFont.Weight.Bold)
            edit_cur.setCharFormat(fmt_label)
            edit_cur.insertText(new_prefix)
            self._prompt_start_pos = prefix_start + len(new_prefix)
            new_pos = min(
                len(self.toPlainText()), self._prompt_start_pos + cur_offset
            )
            cur.setPosition(new_pos)
            self.setTextCursor(cur)

    def canInsertFromMimeData(self, source) -> bool:
        if source.hasImage() or source.hasUrls():
            return True
        return super().canInsertFromMimeData(source)

    def _before_prompt(self, cursor) -> bool:
        if cursor.position() < self._prompt_start_pos:
            return True
        if cursor.hasSelection():
            sel_min = min(cursor.selectionStart(), cursor.selectionEnd())
            return sel_min < self._prompt_start_pos
        return False

    def insertFromMimeData(self, source) -> None:
        if self._locked:
            return
        if source.hasText() and not source.hasImage() and not source.hasUrls():
            cursor = self.textCursor()
            if self._before_prompt(cursor):
                cursor.movePosition(QTextCursor.MoveOperation.End)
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
        if self._before_prompt(cursor):
            cursor.movePosition(QTextCursor.MoveOperation.End)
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
            cursor.movePosition(
                QTextCursor.MoveOperation.End, QTextCursor.MoveMode.KeepAnchor
            )
            cursor.removeSelectedText()
            self.setTextCursor(cursor)

    def append_prompt(self) -> None:
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        if self.toPlainText() and not self.toPlainText().endswith("\n"):
            cursor.insertText("\n")
        if self.toPlainText() and not self.toPlainText().endswith("\n\n"):
            cursor.insertText("\n")

        fmt_label = QTextCharFormat()
        fmt_label.setForeground(QColor("#0F766E"))
        fmt_label.setFontWeight(QFont.Weight.Bold)
        cursor.setCharFormat(fmt_label)
        cursor.insertText(f"{self._speaker_me} : ")

        fmt_body = QTextCharFormat()
        fmt_body.setForeground(QColor("#1E293B"))
        fmt_body.setFontWeight(QFont.Weight.Normal)
        cursor.setCharFormat(fmt_body)

        self._prompt_start_pos = cursor.position()
        self.setTextCursor(cursor)
        self.ensureCursorVisible()

    def append_entry(
        self, speaker: str, text: str, color_hex: str = "#1E3A5F"
    ) -> None:
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        if self.toPlainText() and not self.toPlainText().endswith("\n"):
            cursor.insertText("\n")
        if self.toPlainText() and not self.toPlainText().endswith("\n\n"):
            cursor.insertText("\n")

        fmt_label = QTextCharFormat()
        fmt_label.setForeground(QColor(color_hex))
        fmt_label.setFontWeight(QFont.Weight.Bold)
        cursor.setCharFormat(fmt_label)
        sep = " : " if speaker in ("Saya", "Me") else " :\n"
        cursor.insertText(f"{speaker}{sep}")

        fmt_body = QTextCharFormat()
        fmt_body.setForeground(QColor("#1E293B"))
        fmt_body.setFontWeight(QFont.Weight.Normal)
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
        is_enter = key in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
        no_shift = not (mods & Qt.KeyboardModifier.ShiftModifier)
        if is_enter and no_shift:
            self.send_requested.emit()
            return

        # Allow copy/select-all anywhere
        is_ctrl = bool(mods & Qt.KeyboardModifier.ControlModifier)
        if is_ctrl and key in (Qt.Key.Key_C, Qt.Key.Key_A):
            super().keyPressEvent(event)
            return

        # Paste (Ctrl+V or Shift+Insert) supports clipboard images and files
        is_shift = bool(mods & Qt.KeyboardModifier.ShiftModifier)
        if (is_ctrl and key == Qt.Key.Key_V) or (
            is_shift and key == Qt.Key.Key_Insert
        ):
            self.insertFromMimeData(QApplication.clipboard().mimeData())
            return

        # Block cut / delete across history boundary
        if (is_ctrl and key == Qt.Key.Key_X) or key == Qt.Key.Key_Delete:
            if cursor.hasSelection():
                sel_min = min(cursor.selectionStart(), cursor.selectionEnd())
                if sel_min < self._prompt_start_pos:
                    return
            elif cursor.position() < self._prompt_start_pos:
                return

        # Protect 'Saya : ' prefix and earlier history
        if key == Qt.Key.Key_Backspace:
            if cursor.hasSelection():
                sel_min = min(cursor.selectionStart(), cursor.selectionEnd())
                if sel_min < self._prompt_start_pos:
                    return
            elif cursor.position() <= self._prompt_start_pos:
                return
        elif key == Qt.Key.Key_Left:
            if cursor.position() <= self._prompt_start_pos and not is_shift:
                return
        elif key == Qt.Key.Key_Home:
            if not is_shift:
                cursor.setPosition(self._prompt_start_pos)
                self.setTextCursor(cursor)
                return
        elif event.text() and not is_ctrl:
            if self._before_prompt(cursor):
                cursor.movePosition(QTextCursor.MoveOperation.End)
                self.setTextCursor(cursor)

        super().keyPressEvent(event)


class OCAsistenDockWidget(QDockWidget):
    """Dockable assistant panel inside QGIS."""

    def __init__(self, iface, parent=None):
        super().__init__("", parent)
        self.iface = iface
        self.setObjectName("OCAsistenDockWidget")
        self.setAllowedAreas(
            Qt.DockWidgetArea.LeftDockWidgetArea
            | Qt.DockWidgetArea.RightDockWidgetArea
        )
        self.setTitleBarWidget(QWidget())

        self.client = AssistantClient(self._load_config())
        self._chat_worker = None
        self._models_worker = None
        self._test_worker = None
        self._big_worker = None
        self._bmkg_layers_worker = None
        self._bmkg_dl_worker = None
        self._bmkg_auth = ""
        self._attachments = []
        self._temp_attachments = set()
        self._conv_id = new_conversation_id()
        self._conv_messages = []
        self._lang = self._load_lang()

        self._build_ui()
        self._apply_config_to_ui(self.client.config)
        self._refresh_history_combo()
        self._update_ui_texts()
        QTimer.singleShot(300, self._refresh_models)

    def _load_lang(self) -> str:
        s = QSettings()
        val = s.value(f"{SETTINGS_PREFIX}lang", LANG_ID, type=str)
        return LANG_EN if val == LANG_EN else LANG_ID

    def _save_lang(self, lang: str) -> None:
        s = QSettings()
        s.setValue(f"{SETTINGS_PREFIX}lang", lang)

    def _set_language(self, lang: str) -> None:
        target = LANG_EN if lang == LANG_EN else LANG_ID
        if target == self._lang:
            return
        self._lang = target
        self._save_lang(self._lang)
        self._update_ui_texts()
        self._refresh_history_combo()

    def _toggle_language(self) -> None:
        self._set_language(LANG_EN if self._lang == LANG_ID else LANG_ID)

    def _on_lang_combo_changed(self, index: int) -> None:
        code = self.lang_combo.itemData(index)
        if code:
            self._set_language(str(code))

    def _update_ui_texts(self) -> None:
        L = self._lang
        badge = "[ID] | EN" if L == LANG_ID else "ID | [EN]"
        self.lang_btn.setText(badge)
        self.lang_btn.setToolTip(tr(L, "lang_tooltip"))
        if hasattr(self, "lang_combo"):
            self.lang_combo.blockSignals(True)
            idx = self.lang_combo.findData(L)
            if idx >= 0:
                self.lang_combo.setCurrentIndex(idx)
            self.lang_combo.blockSignals(False)
        self.chat_sheet.set_speaker_me(tr(L, "speaker_me"))
        self.status_label.setText(tr(L, "status_ready"))

        self.tabs.setTabText(0, tr(L, "tab_chat"))
        self.tabs.setTabText(1, tr(L, "tab_code"))
        self.tabs.setTabText(2, tr(L, "tab_geodata"))
        self.tabs.setTabText(3, tr(L, "tab_layout"))
        self.tabs.setTabText(4, tr(L, "tab_settings"))
        self.tabs.setTabText(5, tr(L, "tab_about"))

        self.lbl_hist.setText(tr(L, "hist_label"))
        self.del_hist_btn.setText(tr(L, "hist_delete"))
        self.del_hist_btn.setToolTip(tr(L, "hist_delete_tip"))

        self.include_context_cb.setText(tr(L, "cb_context"))
        self.auto_run_cb.setText(tr(L, "cb_autorun"))
        self.auto_run_cb.setToolTip(tr(L, "cb_autorun_tip"))
        self.attach_btn.setToolTip(tr(L, "attach_tip"))
        self.run_last_btn.setText(tr(L, "btn_run_last"))
        self.new_session_btn.setText(tr(L, "btn_new_session"))
        self.new_session_btn.setToolTip(tr(L, "btn_new_session_tip"))
        self.send_btn.setText(tr(L, "btn_send"))

        self.lbl_code_title.setText(tr(L, "code_label"))
        self.code_editor.setPlaceholderText(tr(L, "code_placeholder"))
        self.exec_btn.setText(tr(L, "btn_exec_qgis"))
        self.copy_btn.setText(tr(L, "btn_copy_code"))
        self.lbl_out_title.setText(tr(L, "output_label"))

        # Settings
        self.form_lang_lbl.setText(tr(L, "lbl_language"))
        self.form_mode_lbl.setText(tr(L, "lbl_conn_mode"))
        self.form_oc_url_lbl.setText(tr(L, "lbl_oc_url"))
        self.form_oc_user_lbl.setText(tr(L, "lbl_oc_user"))
        self.form_oc_pass_lbl.setText(tr(L, "lbl_oc_cred"))
        self.oc_pass_edit.setPlaceholderText(tr(L, "ph_oc_cred"))
        self.form_oc_cli_lbl.setText(tr(L, "lbl_oc_cli"))
        self.form_r9_url_lbl.setText(tr(L, "lbl_r9_url"))
        self.form_r9_key_lbl.setText(tr(L, "lbl_r9_key"))
        self.r9_key_edit.setPlaceholderText(tr(L, "ph_r9_key"))
        self.form_gem_key_lbl.setText(tr(L, "lbl_gemini_key"))
        self.gemini_key_edit.setPlaceholderText(tr(L, "ph_gemini_key"))
        self.form_gem_log_lbl.setText(tr(L, "lbl_gemini_login"))
        self.gemini_web_btn.setText(tr(L, "btn_gemini_web"))
        self.opencode_auth_btn.setText(tr(L, "btn_oc_auth"))
        self.form_model_lbl.setText(tr(L, "lbl_model"))
        self.model_combo.setToolTip(tr(L, "model_tip"))
        self.refresh_models_btn.setText(tr(L, "btn_refresh"))
        self.refresh_models_btn.setToolTip(tr(L, "btn_refresh_models_tip"))
        self.save_settings_btn.setText(tr(L, "btn_save_settings"))
        self.test_btn.setText(tr(L, "btn_test_conn"))
        self.start_oc_btn.setText(tr(L, "btn_start_oc"))
        self.settings_hint_lbl.setText(tr(L, "settings_hint"))

        # GeoDATA
        self.lbl_area.setText(tr(L, "area_label"))
        self.big_area_combo.setItemText(0, tr(L, "area_canvas"))
        self.big_area_combo.setItemText(1, tr(L, "area_layer"))
        self.big_area_combo.setItemText(2, tr(L, "area_indonesia"))
        self.big_group.setTitle(tr(L, "big_group"))
        self.lbl_ds.setText(tr(L, "lbl_pick_dataset"))
        self.lbl_where.setText(tr(L, "lbl_where"))
        self.big_where_edit.setPlaceholderText(tr(L, "ph_where"))
        self.lbl_save_dir.setText(tr(L, "lbl_save_dir"))
        self.big_download_btn.setText(tr(L, "btn_dl_load"))
        self.rbi_btn.setText(tr(L, "btn_rbi"))
        self.portal_btn.setText(tr(L, "btn_portal"))
        self.bmkg_group.setTitle(tr(L, "bmkg_group"))
        self.lbl_radar_time.setText(tr(L, "lbl_radar_time"))
        self.bmkg_refresh_btn.setText(tr(L, "btn_bmkg_refresh"))
        self.bmkg_petir_cb.setText(tr(L, "cb_bmkg_petir"))
        self.bmkg_dl_btn.setText(tr(L, "btn_bmkg_dl"))
        self.lbl_legend.setText(tr(L, "legend_title"))
        for lbl_widget, key in self.rain_cat_labels:
            lbl_widget.setText(tr(L, key))
        if (
            self.bmkg_time_combo.count() == 1
            and not self.bmkg_time_combo.itemData(0)
        ):
            self.bmkg_time_combo.setItemText(
                0, tr(L, "bmkg_time_placeholder")
            )

        # Layout
        self.pd_group.setTitle(tr(L, "pd_group"))
        self.lbl_paper.setText(tr(L, "lbl_paper"))
        self.lbl_map_type.setText(tr(L, "lbl_map_type"))
        self.lbl_sheet_no.setText(tr(L, "lbl_sheet_no"))
        self.lbl_village.setText(tr(L, "lbl_village"))
        self.lbl_district.setText(tr(L, "lbl_district"))
        self.lbl_regency.setText(tr(L, "lbl_regency"))
        self.lbl_province.setText(tr(L, "lbl_province"))
        self.lbl_postal.setText(tr(L, "lbl_postal"))
        self.lbl_scale.setText(tr(L, "lbl_scale"))
        self.pd_scale_combo.setItemText(0, tr(L, "scale_auto"))
        self.cek_skala_btn.setText(tr(L, "btn_check_scale"))
        self.cek_skala_btn.setToolTip(tr(L, "btn_check_scale_tip"))
        self.lbl_year.setText(tr(L, "lbl_year"))
        self.lbl_agency.setText(tr(L, "lbl_agency"))
        self.lbl_signer_role.setText(tr(L, "lbl_signer_role"))
        self.lbl_signer_name.setText(tr(L, "lbl_signer_name"))
        self.lbl_logo.setText(tr(L, "lbl_logo"))
        self.pd_logo_edit.setPlaceholderText(tr(L, "ph_logo"))
        self.lbl_source.setText(tr(L, "lbl_source"))
        self.pd_sumber_edit.setPlaceholderText(tr(L, "ph_source"))
        self.lbl_notes.setText(tr(L, "lbl_notes"))
        self.lbl_qpt.setText(tr(L, "lbl_qpt"))
        self.pd_qpt_edit.setPlaceholderText(tr(L, "ph_qpt"))
        self.pd_grid_cb.setText(tr(L, "cb_pd_grid"))
        self.pd_simetris_cb.setText(tr(L, "cb_pd_sym"))
        self.pd_create_btn.setText(tr(L, "btn_pd_create"))
        self.pd_info_lbl.setText(tr(L, "pd_info"))
        self.grid_group.setTitle(tr(L, "grid_group"))
        self.lbl_target_lyt.setText(tr(L, "lbl_target_layout"))
        self.refresh_lyt_btn.setText(tr(L, "btn_refresh"))
        self.id_grid_lines_cb.setText(tr(L, "cb_grid_lines"))
        self.apply_grid_btn.setText(tr(L, "btn_apply_grid"))
        self.grid_info_lbl.setText(tr(L, "grid_info"))

        # About
        self.about_ver_lbl.setText(tr(L, "about_ver"))
        self.about_tabs.setTabText(0, tr(L, "about_tab_info"))
        self.about_tabs.setTabText(1, tr(L, "about_tab_lic"))
        self.about_tabs.setTabText(2, tr(L, "about_tab_comp"))
        self.info_browser.setHtml(tr(L, "about_info_html"))
        self.lic_browser.setPlainText(tr(L, "about_lic_text"))
        self.comp_browser.setHtml(tr(L, "about_comp_html"))
        self._refresh_attach_bar()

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
        logo_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        plugin_root = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )
        icon_path = os.path.join(plugin_root, "icon.png")
        if os.path.exists(icon_path):
            pm = QPixmap(icon_path)
            if not pm.isNull():
                scaled = pm.scaled(
                    62,
                    62,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                logo_icon.setPixmap(scaled)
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

        right_col = QVBoxLayout()
        right_col.setSpacing(4)
        right_col.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )

        self.lang_btn = QPushButton("ID | EN")
        self.lang_btn.setObjectName("langToggle")
        self.lang_btn.setFixedHeight(22)
        self.lang_btn.clicked.connect(self._toggle_language)
        right_col.addWidget(self.lang_btn, 0, Qt.AlignmentFlag.AlignRight)

        self.status_label = QLabel("Siap")
        self.status_label.setObjectName("statusChip")
        self.status_label.setWordWrap(True)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setMinimumWidth(115)
        self.status_label.setMaximumWidth(175)
        self.status_label.setSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum
        )
        right_col.addWidget(self.status_label)
        header_layout.addLayout(right_col)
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
        self.tabs.tabBar().setElideMode(Qt.TextElideMode.ElideNone)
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
        self.lbl_hist = QLabel("Histori:")
        hist_row.addWidget(self.lbl_hist)
        self.history_combo = QComboBox()
        self.history_combo.setMinimumWidth(140)
        self.history_combo.activated.connect(self._on_history_selected)
        hist_row.addWidget(self.history_combo, 1)

        self.del_hist_btn = QPushButton("Hapus")
        self.del_hist_btn.setToolTip(
            "Hapus percakapan yang dipilih dari histori"
        )
        self.del_hist_btn.clicked.connect(self._delete_selected_history)
        hist_row.addWidget(self.del_hist_btn)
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
            "Jika dicentang, blok kode Python dari AI langsung dieksekusi."
        )
        opt_row.addWidget(self.auto_run_cb)
        opt_row.addStretch(1)
        layout.addLayout(opt_row)

        btn_row = QHBoxLayout()
        self.attach_btn = QPushButton("+")
        self.attach_btn.setObjectName("iconButton")
        self.attach_btn.setFixedWidth(34)
        self.attach_btn.setToolTip(
            "Lampirkan gambar, screenshot clipboard, atau dokumen "
            "(PDF, DOCX, CSV, JSON, dll.)"
        )
        self.attach_btn.clicked.connect(self._show_attach_menu)
        btn_row.addWidget(self.attach_btn)

        self.run_last_btn = QPushButton("Jalankan Kode Terakhir")
        self.run_last_btn.setEnabled(False)
        self.run_last_btn.clicked.connect(self._run_code_editor)
        btn_row.addWidget(self.run_last_btn)

        btn_row.addStretch(1)
        self.new_session_btn = QPushButton("Sesi Baru")
        self.new_session_btn.setToolTip(
            "Simpan histori saat ini dan mulai sesi percakapan baru"
        )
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

        splitter = QSplitter(Qt.Orientation.Vertical)

        code_container = QWidget()
        code_v = QVBoxLayout(code_container)
        code_v.setContentsMargins(0, 0, 0, 0)
        self.lbl_code_title = QLabel(
            "Kode PyQGIS (dapat diedit sebelum dijalankan):"
        )
        code_v.addWidget(self.lbl_code_title)

        self.code_editor = QPlainTextEdit()
        mono = QFont("Consolas", 9)
        self.code_editor.setFont(mono)
        self.code_editor.setPlaceholderText(
            "# Kode PyQGIS dari asisten akan muncul di sini..."
        )
        code_v.addWidget(self.code_editor)

        code_btns = QHBoxLayout()
        self.exec_btn = QPushButton("Jalankan di QGIS")
        self.exec_btn.setObjectName("primaryBlue")
        self.exec_btn.clicked.connect(self._run_code_editor)
        code_btns.addWidget(self.exec_btn)

        self.copy_btn = QPushButton("Salin Kode")
        self.copy_btn.clicked.connect(self._copy_code)
        code_btns.addWidget(self.copy_btn)
        code_btns.addStretch(1)
        code_v.addLayout(code_btns)

        out_container = QWidget()
        out_v = QVBoxLayout(out_container)
        out_v.setContentsMargins(0, 0, 0, 0)
        self.lbl_out_title = QLabel("Output Eksekusi:")
        out_v.addWidget(self.lbl_out_title)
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

        self.lang_combo = QComboBox()
        self.lang_combo.addItem("Indonesia (ID)", LANG_ID)
        self.lang_combo.addItem("English (EN)", LANG_EN)
        self.lang_combo.currentIndexChanged.connect(
            self._on_lang_combo_changed
        )
        self.form_lang_lbl = QLabel("Bahasa (ID | EN):")
        form.addRow(self.form_lang_lbl, self.lang_combo)

        self.mode_combo = QComboBox()
        self.mode_combo.addItem("OpenCode HTTP Server", MODE_OPENCODE_SERVER)
        self.mode_combo.addItem("OpenCode CLI", MODE_OPENCODE_CLI)
        self.mode_combo.addItem("9Router Direct API", MODE_ROUTER9_DIRECT)
        self.mode_combo.addItem("Gemini Direct API", MODE_GEMINI_DIRECT)
        self.form_mode_lbl = QLabel("Mode Koneksi:")
        form.addRow(self.form_mode_lbl, self.mode_combo)

        self.oc_url_edit = QLineEdit()
        self.oc_url_edit.setPlaceholderText("http://127.0.0.1:4096")
        self.form_oc_url_lbl = QLabel("OpenCode Server URL:")
        form.addRow(self.form_oc_url_lbl, self.oc_url_edit)

        self.oc_user_edit = QLineEdit()
        self.oc_user_edit.setPlaceholderText("opencode")
        self.form_oc_user_lbl = QLabel("OpenCode Username:")
        form.addRow(self.form_oc_user_lbl, self.oc_user_edit)

        self.oc_pass_edit = QLineEdit()
        self.oc_pass_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.oc_pass_edit.setPlaceholderText(
            "(Opsional jika pakai Basic Auth)"
        )
        self.form_oc_pass_lbl = QLabel("OpenCode Password:")
        form.addRow(self.form_oc_pass_lbl, self.oc_pass_edit)

        self.oc_cli_edit = QLineEdit()
        self.oc_cli_edit.setPlaceholderText("opencode")
        self.form_oc_cli_lbl = QLabel("OpenCode CLI Path:")
        form.addRow(self.form_oc_cli_lbl, self.oc_cli_edit)

        self.r9_url_edit = QLineEdit()
        self.r9_url_edit.setPlaceholderText("http://localhost:20128/v1")
        self.form_r9_url_lbl = QLabel("9Router API URL:")
        form.addRow(self.form_r9_url_lbl, self.r9_url_edit)

        self.r9_key_edit = QLineEdit()
        self.r9_key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.r9_key_edit.setPlaceholderText(
            "sk-r9k-... (dari dashboard 9Router)"
        )
        self.form_r9_key_lbl = QLabel("9Router API Key:")
        form.addRow(self.form_r9_key_lbl, self.r9_key_edit)

        self.gemini_key_edit = QLineEdit()
        self.gemini_key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.gemini_key_edit.setPlaceholderText(
            "AIza... (dari Google AI Studio)"
        )
        self.form_gem_key_lbl = QLabel("Gemini API Key:")
        form.addRow(self.form_gem_key_lbl, self.gemini_key_edit)

        gemini_login_row = QHBoxLayout()
        self.gemini_web_btn = QPushButton("Login Gemini (Buka Web AI Studio)")
        self.gemini_web_btn.setObjectName("primaryBlue")
        self.gemini_web_btn.clicked.connect(self._login_gemini_web)
        gemini_login_row.addWidget(self.gemini_web_btn)

        self.opencode_auth_btn = QPushButton("Login Google via OpenCode")
        self.opencode_auth_btn.clicked.connect(
            self._launch_opencode_auth_login
        )
        gemini_login_row.addWidget(self.opencode_auth_btn)
        self.form_gem_log_lbl = QLabel("Login Gemini:")
        form.addRow(self.form_gem_log_lbl, gemini_login_row)

        model_row = QHBoxLayout()
        self.model_combo = QComboBox()
        self.model_combo.setEditable(True)
        self.model_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.model_combo.setMaxVisibleItems(20)
        self.model_combo.setToolTip(
            "Pilih atau ketik ID model "
            "(misal: 9router/GOOGLE-FAJAR atau klik Refresh)"
        )
        self.model_combo.currentTextChanged.connect(self._on_model_changed)
        model_row.addWidget(self.model_combo, 1)

        self.refresh_models_btn = QPushButton("Refresh")
        self.refresh_models_btn.setToolTip(
            "Ambil daftar model dari 9Router / OpenCode"
        )
        self.refresh_models_btn.clicked.connect(self._refresh_models)
        model_row.addWidget(self.refresh_models_btn)
        self.form_model_lbl = QLabel("Model:")
        form.addRow(self.form_model_lbl, model_row)

        layout.addLayout(form)

        btn_row1 = QHBoxLayout()
        self.save_settings_btn = QPushButton("Simpan Pengaturan")
        self.save_settings_btn.setObjectName("primaryButton")
        self.save_settings_btn.clicked.connect(self._save_settings_clicked)
        btn_row1.addWidget(self.save_settings_btn)

        self.test_btn = QPushButton("Tes Koneksi")
        self.test_btn.clicked.connect(self._test_connection)
        btn_row1.addWidget(self.test_btn)
        layout.addLayout(btn_row1)

        btn_row2 = QHBoxLayout()
        self.start_oc_btn = QPushButton(
            "Jalankan 'opencode serve' (Terminal Baru)"
        )
        self.start_oc_btn.clicked.connect(self._launch_opencode_serve)
        btn_row2.addWidget(self.start_oc_btn)
        layout.addLayout(btn_row2)

        self.settings_hint_lbl = QLabel(
            "Tips: Pastikan 9Router berjalan (default port 20128) dan "
            "OpenCode sudah dikonfigurasi dengan provider/plugin 9Router, "
            "atau gunakan mode '9Router Direct API'."
        )
        self.settings_hint_lbl.setWordWrap(True)
        self.settings_hint_lbl.setStyleSheet(
            "color: #64748B; font-size: 11px;"
        )
        layout.addWidget(self.settings_hint_lbl)
        layout.addStretch(1)
        return tab

    def _build_about_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(8, 10, 8, 8)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(12)
        header.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        logo_label = QLabel()
        logo_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        plugin_root = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )
        logo_path = os.path.join(
            plugin_root, "resources", "geochat_about_logo.png"
        )
        if not os.path.exists(logo_path):
            logo_path = os.path.join(plugin_root, "icon.png")
        if os.path.exists(logo_path):
            pm = QPixmap(logo_path)
            if not pm.isNull():
                logo_label.setPixmap(
                    pm.scaledToWidth(
                        170, Qt.TransformationMode.SmoothTransformation
                    )
                )
        header.addWidget(logo_label)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_lbl = QLabel("Geo-Chat")
        title_lbl.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: #0F172A;"
        )
        self.about_ver_lbl = QLabel("Version 1.1.5")
        self.about_ver_lbl.setStyleSheet("font-size: 11px; color: #475569;")
        title_col.addWidget(title_lbl)
        title_col.addWidget(self.about_ver_lbl)
        title_col.addStretch(1)
        header.addLayout(title_col, 1)

        layout.addLayout(header)

        self.about_tabs = QTabWidget()

        self.info_browser = QTextBrowser()
        self.info_browser.setOpenExternalLinks(True)
        browser_css = (
            "QTextBrowser { background-color: #FFFFFF; "
            "border: 1px solid #CBD5E1; padding: 8px; "
            "font-size: 12px; color: #1E293B; }"
        )
        browser_css_sm = (
            "QTextBrowser { background-color: #FFFFFF; "
            "border: 1px solid #CBD5E1; padding: 8px; "
            "font-size: 11px; color: #1E293B; }"
        )
        self.info_browser.setStyleSheet(browser_css)
        self.info_browser.setHtml(tr(self._lang, "about_info_html"))
        self.about_tabs.addTab(
            self.info_browser, tr(self._lang, "about_tab_info")
        )

        self.lic_browser = QTextBrowser()
        self.lic_browser.setStyleSheet(browser_css_sm)
        self.lic_browser.setPlainText(tr(self._lang, "about_lic_text"))
        self.about_tabs.addTab(
            self.lic_browser, tr(self._lang, "about_tab_lic")
        )

        self.comp_browser = QTextBrowser()
        self.comp_browser.setStyleSheet(browser_css_sm)
        self.comp_browser.setHtml(tr(self._lang, "about_comp_html"))
        self.about_tabs.addTab(
            self.comp_browser, tr(self._lang, "about_tab_comp")
        )

        layout.addWidget(self.about_tabs, 1)
        return tab

    # --- Settings Persistence ---

    def _load_config(self) -> ClientConfig:
        s = QSettings()
        return ClientConfig(
            mode=s.value(
                f"{SETTINGS_PREFIX}mode", MODE_OPENCODE_SERVER, type=str
            ),
            opencode_url=s.value(
                f"{SETTINGS_PREFIX}opencode_url",
                "http://127.0.0.1:4096",
                type=str,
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
                f"{SETTINGS_PREFIX}router9_url",
                "http://localhost:20128/v1",
                type=str,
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
        s.setValue(
            f"{SETTINGS_PREFIX}opencode_username", cfg.opencode_username
        )
        s.setValue(
            f"{SETTINGS_PREFIX}opencode_password", cfg.opencode_password
        )
        s.setValue(
            f"{SETTINGS_PREFIX}opencode_cli_path", cfg.opencode_cli_path
        )
        s.setValue(f"{SETTINGS_PREFIX}router9_url", cfg.router9_url)
        s.setValue(f"{SETTINGS_PREFIX}router9_api_key", cfg.router9_api_key)
        s.setValue(f"{SETTINGS_PREFIX}gemini_api_key", cfg.gemini_api_key)
        s.setValue(f"{SETTINGS_PREFIX}model", cfg.model)

    def _read_config_from_ui(self) -> ClientConfig:
        idx = self.mode_combo.currentIndex()
        mode = self.mode_combo.itemData(idx) or MODE_OPENCODE_SERVER
        oc_url = (
            self.oc_url_edit.text().strip() or "http://127.0.0.1:4096"
        )
        r9_url = (
            self.r9_url_edit.text().strip() or "http://localhost:20128/v1"
        )
        return ClientConfig(
            mode=mode,
            opencode_url=oc_url,
            opencode_username=self.oc_user_edit.text().strip() or "opencode",
            opencode_password=self.oc_pass_edit.text(),
            opencode_cli_path=self.oc_cli_edit.text().strip() or "opencode",
            router9_url=r9_url,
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
        self.status_label.setText(tr(self._lang, "status_settings_saved"))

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
        self.status_label.setText(tr(self._lang, "status_new_session"))

    def _append_chat(
        self,
        speaker: str,
        text: str,
        color: str = "#0F172A",
        record: bool = True,
    ) -> None:
        self.chat_sheet.append_entry(speaker, text, color)
        if record:
            self._conv_messages.append(
                {"speaker": speaker, "text": text, "color": color}
            )
            self._save_current_history()

    def _save_current_history(self) -> None:
        if any(
            m.get("speaker") in ("Saya", "Me") for m in self._conv_messages
        ):
            save_conversation(self._conv_id, self._conv_messages)

    def _refresh_history_combo(self) -> None:
        L = self._lang
        self.history_combo.blockSignals(True)
        self.history_combo.clear()
        self.history_combo.addItem(tr(L, "hist_current"), "")
        for conv in list_conversations():
            ts = time.strftime(
                "%d/%m %H:%M", time.localtime(conv.get("updated", 0))
            )
            title = conv.get("title", tr(L, "hist_untitled"))
            self.history_combo.addItem(f"[{ts}] {title}", conv.get("id", ""))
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
            if spk in ("Saya", "Me"):
                turns.append({"role": "user", "content": txt})
            elif spk == "Erza":
                turns.append({"role": "assistant", "content": txt})
        self.client.load_history(turns)
        self.chat_sheet.append_prompt()
        self.chat_sheet.setFocus()
        self.status_label.setText(
            tr(self._lang, "hist_loaded", title=conv.get("title", ""))
        )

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
        self.status_label.setText(tr(self._lang, "hist_deleted"))

    def _show_attach_menu(self) -> None:
        L = self._lang
        menu = QMenu(self)
        act_files = menu.addAction(tr(L, "menu_attach_files"))
        act_paste = menu.addAction(tr(L, "menu_paste_ss"))
        act_clear = menu.addAction(tr(L, "menu_clear_attach"))
        act_clear.setEnabled(bool(self._attachments))
        chosen = menu.exec(
            self.attach_btn.mapToGlobal(self.attach_btn.rect().topLeft())
        )
        if chosen == act_files:
            paths, _ = QFileDialog.getOpenFileNames(
                self, tr(L, "dlg_pick_attach"), "", ATTACH_FILE_FILTER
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
        self.status_label.setText(tr(self._lang, "status_no_clip_img"))

    def _on_image_pasted(self, img) -> None:
        try:
            from qgis.PyQt.QtGui import QPixmap

            fd, path = tempfile.mkstemp(prefix="erza_ss_", suffix=".png")
            os.close(fd)
            saved = (
                img.save(path, "PNG")
                if hasattr(img, "save")
                else QPixmap(img).save(path, "PNG")
            )
            if saved:
                self._temp_attachments.add(path)
                self._add_attachment_paths([path])
                self.status_label.setText(tr(self._lang, "status_ss_attached"))
        except Exception as exc:
            self.status_label.setText(
                tr(self._lang, "status_ss_fail", exc=exc)
            )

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
                "QPushButton { background-color: #CCFBF1; color: #0F766E; "
                "border: 1px solid #5EEAD4; border-radius: 10px; "
                "padding: 3px 9px; font-size: 11px; font-weight: 600; }"
                "QPushButton:hover { background-color: #99F6E4; }"
            )
            chip.setToolTip(tr(self._lang, "chip_remove_tip", path=p))
            chip.clicked.connect(
                lambda _=False, path=p: self._remove_attachment(path)
            )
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
        self._set_busy(True, tr(self._lang, "status_fetching_models"))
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
                    (
                        m
                        for m in models
                        if "3.5-flash-lite" in m or "flash-latest" in m
                    ),
                    models[0],
                )
                self.model_combo.setCurrentText(preferred)
            elif current:
                self.model_combo.setCurrentText(current)
            else:
                preferred = next(
                    (m for m in models if m.startswith("9router/")),
                    models[0],
                )
                self.model_combo.setCurrentText(preferred)
            self.model_combo.blockSignals(False)
            self._on_model_changed(self.model_combo.currentText())
            self.status_label.setText(
                tr(self._lang, "status_models_found", count=len(models))
            )
        else:
            msg = tr(self._lang, "status_no_models")
            if warnings:
                msg += " " + " | ".join(warnings)
            self.status_label.setText(msg)

    def _test_connection(self) -> None:
        cfg = self._read_config_from_ui()
        self.client.update_config(cfg)
        self._save_config(cfg)
        self._set_busy(True, tr(self._lang, "status_testing_conn"))
        self._test_worker = _TestWorker(self.client)
        self._test_worker.finished_signal.connect(self._on_test_finished)
        self._test_worker.start()

    def _on_test_finished(self, ok: bool, msg: str) -> None:
        L = self._lang
        self._set_busy(False, tr(L, "status_test_done"))
        if ok:
            QMessageBox.information(self, tr(L, "dlg_test_ok"), msg)
        else:
            QMessageBox.warning(self, tr(L, "dlg_test_fail"), msg)

    def _login_gemini_web(self) -> None:
        idx = self.mode_combo.findData(MODE_GEMINI_DIRECT)
        if idx >= 0:
            self.mode_combo.setCurrentIndex(idx)
        QDesktopServices.openUrl(QUrl("https://aistudio.google.com/apikey"))
        self.status_label.setText(tr(self._lang, "status_aistudio_opened"))

    def _launch_opencode_auth_login(self) -> None:
        L = self._lang
        cli = self.oc_cli_edit.text().strip() or "opencode"
        exe = resolve_opencode_executable(cli)
        if not exe:
            QMessageBox.warning(
                self,
                tr(L, "dlg_oc_not_found"),
                tr(L, "msg_oc_exe_missing", cli=cli),
            )
            return
        try:
            if os.name == "nt":
                subprocess.Popen(  # nosec B603, B607
                    [
                        "cmd",
                        "/c",
                        "start",
                        "OpenCode Auth Login",
                        "cmd",
                        "/k",
                        exe,
                        "auth",
                        "login",
                    ],
                    shell=False,
                )
            else:
                subprocess.Popen([exe, "auth", "login"])  # nosec B603
            self.status_label.setText(tr(L, "status_oc_auth"))
        except Exception as exc:
            QMessageBox.warning(self, tr(L, "dlg_oc_auth_fail"), str(exc))

    def _launch_opencode_serve(self) -> None:
        L = self._lang
        cli = self.oc_cli_edit.text().strip() or "opencode"
        exe = resolve_opencode_executable(cli)
        if not exe:
            QMessageBox.warning(
                self,
                tr(L, "dlg_oc_not_found"),
                tr(L, "msg_oc_serve_missing", cli=cli),
            )
            return
        try:
            if os.name == "nt":
                if exe.lower().endswith(".ps1"):
                    subprocess.Popen(  # nosec B603, B607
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
                    subprocess.Popen(  # nosec B603, B607
                        [
                            "cmd",
                            "/c",
                            "start",
                            "OpenCode Server",
                            "cmd",
                            "/k",
                            exe,
                            "serve",
                        ],
                        shell=False,
                    )
            else:
                subprocess.Popen([exe, "serve"])  # nosec B603
            self.status_label.setText(tr(L, "status_oc_serve", exe=exe))
        except Exception as exc:
            QMessageBox.warning(
                self,
                tr(L, "dlg_oc_serve_fail"),
                tr(L, "msg_oc_serve_err", exe=exe, exc=exc),
            )

    def _send_prompt(self) -> None:
        L = self._lang
        user_text = self.chat_sheet.current_input_text()
        if not user_text and not self._attachments:
            return
        if not user_text:
            user_text = tr(L, "prompt_default_attach")

        attachments_to_send = list(self._attachments)
        recorded_user = user_text
        if attachments_to_send:
            names = ", ".join(os.path.basename(p) for p in attachments_to_send)
            tag = tr(L, "attach_tag")
            recorded_user = f"{user_text}\n[{tag}: {names}]"
            self.chat_sheet.clear_current_input()
            cursor = self.chat_sheet.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.End)
            cursor.insertText(recorded_user + "\n")
            self.chat_sheet.setTextCursor(cursor)
        self._conv_messages.append(
            {
                "speaker": tr(L, "speaker_me"),
                "text": recorded_user,
                "color": "#0F766E",
            }
        )
        self._save_current_history()

        cfg = self._read_config_from_ui()
        self.client.update_config(cfg)
        self._save_config(cfg)

        self.chat_sheet.set_locked(True)

        full_prompt = user_text
        if self.include_context_cb.isChecked():
            ctx = collect_qgis_context(self.iface)
            req_hdr = tr(L, "context_req_header")
            full_prompt = f"{ctx}\n\n{req_hdr}\n{user_text}"

        self._set_busy(True, tr(L, "status_processing"))
        self._chat_worker = _ChatWorker(
            self.client,
            full_prompt,
            get_system_prompt(L),
            attachments=attachments_to_send,
        )
        self._chat_worker.finished_signal.connect(self._on_chat_finished)
        self._chat_worker.start()

    def _on_chat_finished(self, res: ChatResult) -> None:
        L = self._lang
        self._set_busy(False, tr(L, "status_ready_dot"))
        if not res.ok:
            self._append_chat(tr(L, "speaker_error"), res.error, "#DC2626")
            self.status_label.setText(tr(L, "status_recv_fail"))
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
                    tr(L, "speaker_info"),
                    tr(L, "info_code_detected"),
                    "#0369A1",
                )

        self.chat_sheet.set_locked(False)
        self.chat_sheet.append_prompt()
        self.chat_sheet.setFocus()

    def _run_code_editor(
        self, _checked: bool = False, from_auto: bool = False
    ) -> None:
        L = self._lang
        code = self.code_editor.toPlainText().strip()
        if not code:
            return
        res = execute_pyqgis(code, self.iface)
        if res.ok:
            out_text = res.stdout or tr(L, "exec_no_stdout")
            if res.stderr:
                out_text += f"\n[stderr]\n{res.stderr}"
            self.exec_output.setPlainText(out_text)
            if not from_auto:
                self._append_chat(
                    tr(L, "speaker_exec_ok"), out_text, "#15803D"
                )
            self.status_label.setText(tr(L, "status_exec_ok"))
        else:
            err_text = res.error or res.stderr or tr(L, "exec_unknown_err")
            self.exec_output.setPlainText(err_text)
            self._append_chat(tr(L, "speaker_exec_fail"), err_text, "#DC2626")
            self.status_label.setText(tr(L, "status_exec_fail"))
        if not from_auto:
            self.chat_sheet.append_prompt()
            self.chat_sheet.setFocus()

    def _copy_code(self) -> None:
        QApplication.clipboard().setText(self.code_editor.toPlainText())
        self.status_label.setText(tr(self._lang, "status_code_copied"))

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
        self.lbl_area = QLabel("Area Unduhan:")
        area_row.addWidget(self.lbl_area)
        area_row.addWidget(self.big_area_combo, 1)
        layout.addLayout(area_row)

        self.big_group = QGroupBox("BIG - DASAR ( DEMNAS / BATNAS / INDEKS )")
        big_form = QFormLayout(self.big_group)

        self.big_tree = QTreeWidget()
        self.big_tree.setHeaderHidden(True)
        self.big_tree.setMinimumHeight(160)
        self.big_tree.itemClicked.connect(self._on_big_tree_clicked)
        self._populate_big_tree()
        self.lbl_ds = QLabel("Pilih Dataset:")
        big_form.addRow(self.lbl_ds, self.big_tree)

        self.big_where_edit = QLineEdit("1=1")
        self.big_where_edit.setPlaceholderText(
            "Contoh: 1=1 atau NAMOBJ = 'Sleman'"
        )
        self.lbl_where = QLabel("Filter WHERE:")
        big_form.addRow(self.lbl_where, self.big_where_edit)

        dir_row = QHBoxLayout()
        default_dir = os.path.join(
            os.path.expanduser("~"), "Desktop", "GeoDATA"
        )
        self.big_outdir_edit = QLineEdit(default_dir)
        dir_row.addWidget(self.big_outdir_edit, 1)
        browse_btn = QPushButton("...")
        browse_btn.setMaximumWidth(32)
        browse_btn.clicked.connect(self._browse_big_outdir)
        dir_row.addWidget(browse_btn)
        self.lbl_save_dir = QLabel("Folder Simpan:")
        big_form.addRow(self.lbl_save_dir, dir_row)

        self.big_download_btn = QPushButton("Download & Muat ke QGIS")
        self.big_download_btn.setObjectName("primaryButton")
        self.big_download_btn.clicked.connect(self._start_big_download)
        big_form.addRow(self.big_download_btn)

        big_btns2 = QHBoxLayout()
        self.rbi_btn = QPushButton("Tambah Basemap RBI (BIG)")
        self.rbi_btn.clicked.connect(self._add_rbi_basemap)
        big_btns2.addWidget(self.rbi_btn)

        self.portal_btn = QPushButton("Buka Ina-Geoportal")
        self.portal_btn.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl(INAGEOPORTAL_URL))
        )
        big_btns2.addWidget(self.portal_btn)
        big_form.addRow(big_btns2)

        layout.addWidget(self.big_group)

        self.bmkg_group = QGroupBox("BMKG Radar Cuaca (Hujan & Petir)")
        bmkg_form = QFormLayout(self.bmkg_group)

        time_row = QHBoxLayout()
        self.bmkg_time_combo = QComboBox()
        self.bmkg_time_combo.addItem(
            "(Klik Refresh untuk muat waktu radar...)", ""
        )
        time_row.addWidget(self.bmkg_time_combo, 1)
        self.bmkg_refresh_btn = QPushButton("Refresh Waktu")
        self.bmkg_refresh_btn.clicked.connect(self._refresh_bmkg_times)
        time_row.addWidget(self.bmkg_refresh_btn)
        self.lbl_radar_time = QLabel("Waktu Radar:")
        bmkg_form.addRow(self.lbl_radar_time, time_row)

        self.bmkg_petir_cb = QCheckBox("Sertakan data Petir 30 menit terakhir")
        self.bmkg_petir_cb.setChecked(True)
        bmkg_form.addRow(self.bmkg_petir_cb)

        self.bmkg_dl_btn = QPushButton("Download & Muat Radar ke QGIS")
        self.bmkg_dl_btn.setObjectName("primaryButton")
        self.bmkg_dl_btn.clicked.connect(self._start_bmkg_download)
        bmkg_form.addRow(self.bmkg_dl_btn)

        legend_box = QVBoxLayout()
        legend_box.setSpacing(2)
        self.lbl_legend = QLabel("Kategori Hujan (BMKG CMAX dBZ):")
        self.lbl_legend.setStyleSheet(
            "font-size: 11px; font-weight: bold; color: #334155;"
        )
        legend_box.addWidget(self.lbl_legend)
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
        self.rain_cat_labels = []
        for key, text, stretch in [
            ("rain_vlight", "Sangat Ringan", 3),
            ("rain_light", "Ringan", 3),
            ("rain_mod", "Sedang", 2),
            ("rain_heavy", "Lebat", 2),
            ("rain_vheavy", "Sangat Lebat", 4),
        ]:
            lbl = QLabel(text)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet("font-size: 9px; color: #475569;")
            labels_row.addWidget(lbl, stretch)
            self.rain_cat_labels.append((lbl, key))
        legend_box.addLayout(labels_row)
        bmkg_form.addRow(legend_box)

        layout.addWidget(self.bmkg_group)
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

        self.pd_group = QGroupBox(
            "Layout Peta Desa Standar BIG (PerKa BIG No. 3/2016)"
        )
        pd_form = QFormLayout(self.pd_group)

        self.pd_paper_combo = QComboBox()
        for key, label in PAPER_OPTION_LABELS.items():
            self.pd_paper_combo.addItem(label, key)
        self.lbl_paper = QLabel("Ukuran Kertas:")
        pd_form.addRow(self.lbl_paper, self.pd_paper_combo)

        self.pd_theme_combo = QComboBox()
        self.pd_theme_combo.setEditable(True)
        self.pd_theme_combo.addItems(PETA_DESA_THEMES)
        self.lbl_map_type = QLabel("Jenis Peta:")
        pd_form.addRow(self.lbl_map_type, self.pd_theme_combo)

        self.pd_lembar_edit = QLineEdit("..................")
        self.lbl_sheet_no = QLabel("Nomor Lembar:")
        pd_form.addRow(self.lbl_sheet_no, self.pd_lembar_edit)

        self.pd_desa_edit = QLineEdit("SUKAMAJU")
        self.lbl_village = QLabel("Nama Desa:")
        pd_form.addRow(self.lbl_village, self.pd_desa_edit)

        self.pd_kec_edit = QLineEdit("SUKARAJA")
        self.lbl_district = QLabel("Kecamatan:")
        pd_form.addRow(self.lbl_district, self.pd_kec_edit)

        self.pd_kab_edit = QLineEdit("KABUPATEN")
        self.lbl_regency = QLabel("Kabupaten/Kota:")
        pd_form.addRow(self.lbl_regency, self.pd_kab_edit)

        self.pd_prov_edit = QLineEdit("PROVINSI")
        self.lbl_province = QLabel("Provinsi:")
        pd_form.addRow(self.lbl_province, self.pd_prov_edit)

        self.pd_kodepos_edit = QLineEdit()
        self.lbl_postal = QLabel("Kode Pos:")
        pd_form.addRow(self.lbl_postal, self.pd_kodepos_edit)

        scale_row = QHBoxLayout()
        self.pd_scale_combo = QComboBox()
        self.pd_scale_combo.addItem("Otomatis (Rekomendasi BIG)", 0)
        for sc in (2500, 5000, 10000, 25000):
            self.pd_scale_combo.addItem(f"1 : {sc:,}".replace(",", "."), sc)
        scale_row.addWidget(self.pd_scale_combo, 1)
        self.cek_skala_btn = QPushButton("Cek Skala")
        self.cek_skala_btn.setToolTip(
            "Hitung rekomendasi skala dari extent canvas "
            "(Zoom to Layer dulu)"
        )
        self.cek_skala_btn.clicked.connect(self._check_pd_scale)
        scale_row.addWidget(self.cek_skala_btn)
        self.lbl_scale = QLabel("Skala Peta:")
        pd_form.addRow(self.lbl_scale, scale_row)

        self.pd_tahun_edit = QLineEdit("2026")
        self.lbl_year = QLabel("Tahun Peta:")
        pd_form.addRow(self.lbl_year, self.pd_tahun_edit)

        self.pd_instansi_edit = QLineEdit("Pemerintah Desa / Tim Pemetaan")
        self.lbl_agency = QLabel("Instansi Penyusun:")
        pd_form.addRow(self.lbl_agency, self.pd_instansi_edit)

        self.pd_jabatan_edit = QLineEdit("Kepala Desa")
        self.lbl_signer_role = QLabel("Jabatan Pengesah:")
        pd_form.addRow(self.lbl_signer_role, self.pd_jabatan_edit)

        self.pd_pengesah_edit = QLineEdit("[NAMA KEPALA DESA]")
        self.lbl_signer_name = QLabel("Nama Pengesah:")
        pd_form.addRow(self.lbl_signer_name, self.pd_pengesah_edit)

        logo_row = QHBoxLayout()
        self.pd_logo_edit = QLineEdit()
        self.pd_logo_edit.setPlaceholderText(
            "Kosongkan untuk memakai logo default plugin"
        )
        logo_row.addWidget(self.pd_logo_edit, 1)
        logo_btn = QPushButton("...")
        logo_btn.setMaximumWidth(32)
        logo_btn.clicked.connect(self._browse_pd_logo)
        logo_row.addWidget(logo_btn)
        self.lbl_logo = QLabel("Logo Pemda:")
        pd_form.addRow(self.lbl_logo, logo_row)

        self.pd_sumber_edit = QPlainTextEdit()
        self.pd_sumber_edit.setMaximumHeight(72)
        self.pd_sumber_edit.setPlaceholderText(
            "Kosongkan untuk sumber data default PerKa BIG"
        )
        self.lbl_source = QLabel("Sumber Data:")
        pd_form.addRow(self.lbl_source, self.pd_sumber_edit)

        self.pd_catatan_edit = QLineEdit()
        self.lbl_notes = QLabel("Catatan:")
        pd_form.addRow(self.lbl_notes, self.pd_catatan_edit)

        qpt_row = QHBoxLayout()
        self.pd_qpt_edit = QLineEdit()
        self.pd_qpt_edit.setPlaceholderText(
            "Opsional: simpan juga sebagai .qpt"
        )
        qpt_row.addWidget(self.pd_qpt_edit, 1)
        qpt_btn = QPushButton("...")
        qpt_btn.setMaximumWidth(32)
        qpt_btn.clicked.connect(self._browse_pd_qpt)
        qpt_row.addWidget(qpt_btn)
        self.lbl_qpt = QLabel("Template QPT:")
        pd_form.addRow(self.lbl_qpt, qpt_row)

        self.pd_grid_cb = QCheckBox(
            "Grid DMS (biru) + UTM mT/mU (hitam) + Inset + Overview"
        )
        self.pd_grid_cb.setChecked(True)
        pd_form.addRow(self.pd_grid_cb)

        self.pd_simetris_cb = QCheckBox(
            "Diagram Lokasi simetris 3x3 (relatif terhadap peta utama)"
        )
        self.pd_simetris_cb.setChecked(True)
        pd_form.addRow(self.pd_simetris_cb)

        self.pd_create_btn = QPushButton(
            "Buat Layout Peta Desa (Standar BIG)"
        )
        self.pd_create_btn.setObjectName("primaryBlue")
        self.pd_create_btn.clicked.connect(self._create_peta_desa_layout)
        pd_form.addRow(self.pd_create_btn)

        self.pd_info_lbl = QLabel(
            "Geometri presisi: A1 660x520 mm (peta 460x460, inset 40x40, "
            "logo 15x15) • A0 1080x810 mm (peta 750x750, inset 100x100, "
            "logo 25x25). Zoom to Layer batas desa sebelum membuat layout "
            "agar skala otomatis akurat."
        )
        self.pd_info_lbl.setWordWrap(True)
        self.pd_info_lbl.setStyleSheet("color: #64748B; font-size: 11px;")
        pd_form.addRow(self.pd_info_lbl)

        layout.addWidget(self.pd_group)

        # Group 2: Grid Peta Versi Indonesia (untuk Layout mana saja)
        self.grid_group = QGroupBox(
            "Grid Peta Versi Indonesia (BT/LS + mT/mU)"
        )
        grid_form = QFormLayout(self.grid_group)

        lyt_row = QHBoxLayout()
        self.id_grid_layout_combo = QComboBox()
        lyt_row.addWidget(self.id_grid_layout_combo, 1)
        self.refresh_lyt_btn = QPushButton("Refresh")
        self.refresh_lyt_btn.clicked.connect(self._refresh_layout_list)
        lyt_row.addWidget(self.refresh_lyt_btn)
        self.lbl_target_lyt = QLabel("Target Layout:")
        grid_form.addRow(self.lbl_target_lyt, lyt_row)

        self.id_grid_lines_cb = QCheckBox(
            "Tampilkan garis grid geografis tipis (biru)"
        )
        self.id_grid_lines_cb.setChecked(True)
        grid_form.addRow(self.id_grid_lines_cb)

        self.apply_grid_btn = QPushButton("Terapkan Grid Indonesia ke Layout")
        self.apply_grid_btn.setObjectName("primaryButton")
        self.apply_grid_btn.clicked.connect(
            self._apply_indonesia_grid_to_layout
        )
        grid_form.addRow(self.apply_grid_btn)

        self.grid_info_lbl = QLabel(
            "Atas & Kanan: Geografis DMS (BT/LS) • "
            "Bawah & Kiri: UTM (mT/mU) • Dalam: Cross (+)"
        )
        self.grid_info_lbl.setWordWrap(True)
        self.grid_info_lbl.setStyleSheet("color: #64748B; font-size: 11px;")
        grid_form.addRow(self.grid_info_lbl)

        layout.addWidget(self.grid_group)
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
            val = key if key is not None else ""
            item.setData(0, Qt.ItemDataRole.UserRole, val)
            return item

        dasar = make_item(self.big_tree, "BIG — DASAR")
        dasar_keys = (
            "demnas_index", "demnas_image", "batnas_index", "batnas_image"
        )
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
            "SUMBER_DAYA_ALAM_DAN_LINGKUNGAN": (
                "SUMBER DAYA ALAM & LINGKUNGAN"
            ),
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
                ksp_nodes[(it["folder"], it["id"])] = make_item(
                    ksp_folders[folder_key], it["name"]
                )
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
        key = item.data(0, Qt.ItemDataRole.UserRole)
        if key:
            self._selected_big_key = key
            self.status_label.setText(
                tr(self._lang, "status_ds_selected", name=item.text(0))
            )
        else:
            self._selected_big_key = ""

    def _browse_big_outdir(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self,
            tr(self._lang, "dlg_pick_big_dir"),
            self.big_outdir_edit.text(),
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
        L = self._lang
        dataset_key = getattr(self, "_selected_big_key", "")
        if not dataset_key:
            QMessageBox.warning(
                self, "GeoDATA", tr(L, "dlg_pick_dataset")
            )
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
                bbox = get_bbox_wgs84(
                    self.iface, use_active_layer=(area_mode == "layer")
                )
            except Exception as exc:
                QMessageBox.warning(self, tr(L, "dlg_invalid_area"), str(exc))
                return

        self.big_download_btn.setEnabled(False)
        ds_name = BIG_DATASETS.get(dataset_key, {}).get("name", dataset_key)
        self.status_label.setText(tr(L, "status_downloading", name=ds_name))
        self._big_worker = _BigDownloadWorker(
            dataset_key, bbox, out_dir, where_clause
        )
        self._big_worker.finished_signal.connect(
            self._on_big_download_finished
        )
        self._big_worker.start()

    def _on_big_download_finished(
        self, res, layer_name: str, is_raster: bool
    ) -> None:
        L = self._lang
        self.big_download_btn.setEnabled(True)
        if not res.ok:
            self.status_label.setText(tr(L, "status_big_fail"))
            QMessageBox.warning(self, tr(L, "dlg_big_fail"), res.message)
            return

        if not is_raster and res.feature_count == 0:
            self.status_label.setText(tr(L, "status_zero_feat"))
            QMessageBox.information(
                self,
                tr(L, "dlg_big_zero"),
                f"{res.message}\n\n{tr(L, 'msg_big_zero_tip')}",
            )
            return

        loaded = False
        if res.output_path:
            loaded = load_file_into_qgis(
                res.output_path, layer_name, is_raster=is_raster
            )
        self.status_label.setText(res.message)
        suffix = tr(L, "msg_layer_loaded") if loaded else ""
        info = res.message + suffix
        QMessageBox.information(self, tr(L, "dlg_big_ok"), info)

    def _refresh_bmkg_times(self) -> None:
        self.bmkg_refresh_btn.setEnabled(False)
        self.bmkg_time_combo.clear()
        self.bmkg_time_combo.addItem(tr(self._lang, "bmkg_loading"), "")
        self._bmkg_layers_worker = _BmkgLayersWorker()
        self._bmkg_layers_worker.finished_signal.connect(
            self._on_bmkg_times_loaded
        )
        self._bmkg_layers_worker.start()

    def _on_bmkg_times_loaded(
        self, layers: list, token: str, error: str
    ) -> None:
        L = self._lang
        self.bmkg_refresh_btn.setEnabled(True)
        self._bmkg_auth = token or ""
        self.bmkg_time_combo.clear()
        if error or not layers:
            err_txt = error or tr(L, "bmkg_empty")
            self.bmkg_time_combo.addItem(
                tr(L, "bmkg_load_fail", err=err_txt), ""
            )
            return
        for item in layers:
            item_data = (item["name"], item["timestamp"], item["label"])
            self.bmkg_time_combo.addItem(item["label"], item_data)
        self.status_label.setText(
            tr(L, "status_bmkg_avail", count=len(layers))
        )

    def _load_bmkg_wms(self) -> None:
        L = self._lang
        data = self.bmkg_time_combo.currentData()
        if not data or not isinstance(data, tuple):
            QMessageBox.warning(
                self, "BMKG Radar", tr(L, "msg_bmkg_pick_time")
            )
            return
        layer_name, _ts, label = data
        ok, msg = add_bmkg_radar_wms_layer(layer_name, label)
        if ok:
            self.status_label.setText(msg)
            if self.bmkg_petir_cb.isChecked():
                try:
                    out_dir = self.big_outdir_edit.text().strip()
                    p_ok, p_msg, p_path, _ = download_bmkg_petir_geojson(
                        self._bmkg_auth, out_dir
                    )
                    if p_ok:
                        load_bmkg_petir_to_qgis(p_path)
                        msg += f"\n{p_msg}"
                except Exception as exc:
                    msg += f"\n(Lightning error: {exc})"
            QMessageBox.information(self, "BMKG Radar WMS", msg)
        else:
            QMessageBox.warning(self, "BMKG Radar WMS", msg)

    def _start_bmkg_download(self) -> None:
        L = self._lang
        data = self.bmkg_time_combo.currentData()
        if not data or not isinstance(data, tuple):
            QMessageBox.warning(
                self, "BMKG Radar", tr(L, "msg_bmkg_pick_time")
            )
            return
        layer_name, ts, label = data
        area_mode = self.big_area_combo.currentData() or "canvas"
        out_dir = self.big_outdir_edit.text().strip()
        if area_mode == "indonesia":
            bbox = (94.0, -12.0, 142.0, 7.0)
        else:
            try:
                bbox = get_bbox_wgs84(
                    self.iface, use_active_layer=(area_mode == "layer")
                )
            except Exception:
                bbox = (94.0, -12.0, 142.0, 7.0)

        self.bmkg_dl_btn.setEnabled(False)
        self.status_label.setText(tr(L, "status_bmkg_dl", label=label))
        self._bmkg_dl_worker = _BmkgDownloadWorker(
            layer_name,
            ts,
            label,
            bbox,
            out_dir,
            self.bmkg_petir_cb.isChecked(),
            self._bmkg_auth,
        )
        self._bmkg_dl_worker.finished_signal.connect(
            self._on_bmkg_download_finished
        )
        self._bmkg_dl_worker.start()

    def _on_bmkg_download_finished(
        self, ok: bool, msg: str, png_path: str, label: str, petir_path: str
    ) -> None:
        L = self._lang
        self.bmkg_dl_btn.setEnabled(True)
        if not ok:
            self.status_label.setText(tr(L, "status_bmkg_fail"))
            QMessageBox.warning(self, tr(L, "dlg_bmkg_fail"), msg)
            return
        if png_path:
            load_bmkg_radar_file_to_qgis(png_path, label)
        if petir_path:
            load_bmkg_petir_to_qgis(petir_path)
        self.status_label.setText(tr(L, "status_bmkg_ok", label=label))
        QMessageBox.information(
            self,
            tr(L, "dlg_bmkg_ok"),
            msg + tr(L, "msg_layer_loaded"),
        )

    def _browse_pd_logo(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            tr(self._lang, "dlg_pick_logo"),
            "",
            "Images (*.png *.jpg *.jpeg *.svg)",
        )
        if path:
            self.pd_logo_edit.setText(path)

    def _browse_pd_qpt(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr(self._lang, "dlg_save_qpt"),
            "",
            "QGIS Print Template (*.qpt)",
        )
        if path:
            self.pd_qpt_edit.setText(path)

    def _pd_is_a0(self) -> bool:
        val = str(self.pd_paper_combo.currentData() or "A1 Custom")
        return val.startswith("A0")

    def _check_pd_scale(self) -> None:
        skala = recommend_scale(self.iface, is_a0=self._pd_is_a0())
        idx = self.pd_scale_combo.findData(skala)
        if idx >= 0:
            self.pd_scale_combo.setCurrentIndex(idx)
        else:
            label = f"1 : {skala:,}".replace(",", ".")
            self.pd_scale_combo.addItem(label, skala)
            self.pd_scale_combo.setCurrentIndex(
                self.pd_scale_combo.count() - 1
            )
        skala_fmt = f"1 : {skala:,}".replace(",", ".")
        self.status_label.setText(
            tr(self._lang, "status_scale_rec", scale=skala_fmt)
        )

    def _create_peta_desa_layout(self) -> None:
        L = self._lang
        paper_key = self.pd_paper_combo.currentData() or "A1 Custom"
        desa_val = self.pd_desa_edit.text().strip()
        theme_val = (
            self.pd_theme_combo.currentText().strip() or "PETA CITRA DESA"
        )
        lembar_val = (
            self.pd_lembar_edit.text().strip() or ".................."
        )
        jabatan_val = (
            self.pd_jabatan_edit.text().strip() or "Kepala Desa"
        )
        pengesah_val = (
            self.pd_pengesah_edit.text().strip() or "[NAMA KEPALA DESA]"
        )
        cfg = PetaDesaConfig(
            layout_name=f"Peta_Desa_{desa_val or 'BIG'}",
            paper_size=paper_key.split()[0],
            paper_variant="Real" if "Real" in paper_key else "Custom",
            ukuran_kertas=paper_key,
            theme=theme_val,
            jenis_peta=theme_val,
            nomor_lembar=lembar_val,
            desa=desa_val,
            kecamatan=self.pd_kec_edit.text().strip(),
            kabupaten=self.pd_kab_edit.text().strip(),
            provinsi=self.pd_prov_edit.text().strip() or "NAMA PROVINSI",
            kode_pos=self.pd_kodepos_edit.text().strip(),
            tahun=self.pd_tahun_edit.text().strip() or "2026",
            instansi=self.pd_instansi_edit.text().strip(),
            instansi_penyusun=self.pd_instansi_edit.text().strip(),
            jabatan_pengesah=jabatan_val,
            nama_pengesah=pengesah_val,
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
            paper_lbl = PAPER_OPTION_LABELS[paper_key]
            self.status_label.setText(
                tr(
                    L,
                    "status_layout_created",
                    name=layout.name(),
                    paper=paper_lbl,
                )
            )
        except Exception as exc:
            QMessageBox.warning(self, tr(L, "dlg_layout_fail"), str(exc))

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
        except Exception as exc:
            LOGGER.debug("Refresh layout list skipped: %s", exc)

    def _apply_indonesia_grid_to_layout(self) -> None:
        from qgis.core import QgsLayoutItemMap, QgsProject

        L = self._lang
        self._refresh_layout_list()
        name = self.id_grid_layout_combo.currentText().strip()
        if not name:
            QMessageBox.warning(
                self, tr(L, "dlg_no_layout"), tr(L, "msg_no_layout")
            )
            return

        layout = QgsProject.instance().layoutManager().layoutByName(name)
        if layout is None:
            QMessageBox.warning(
                self,
                tr(L, "dlg_layout_missing"),
                tr(L, "msg_layout_missing", name=name),
            )
            return

        map_items = [
            it for it in layout.items() if isinstance(it, QgsLayoutItemMap)
        ]
        if not map_items:
            QMessageBox.warning(
                self,
                tr(L, "dlg_no_map_item"),
                tr(L, "msg_no_map_item", name=name),
            )
            return

        # Pick largest map item as main map (avoids inset map)
        main_map = max(
            map_items,
            key=lambda m: (
                m.sizeWithUnits().width() * m.sizeWithUnits().height()
            ),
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
            tr(L, "status_grid_applied", geo=geo_id, utm=utm_id, name=name)
        )
        QMessageBox.information(
            self,
            tr(L, "dlg_grid_applied"),
            tr(L, "msg_grid_applied", name=name, geo=geo_id, utm=utm_id),
        )
