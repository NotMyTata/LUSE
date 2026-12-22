# ui/main_window.py
import httpx
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QTreeWidget, QTreeWidgetItem,
    QHeaderView, QAbstractItemView, QMessageBox, QFileDialog,
)
from PySide6.QtCore import Qt, QTimer
from ui.entry_detail_dialog import EntryDetailDialog


class MainWindow(QWidget):
    def __init__(self, api_url: str):
        super().__init__()
        self.api_url = api_url
        self.setWindowTitle("LUSE")
        self.resize(1000, 600)
        self._build_ui()
        self._connect_signals()
        QTimer.singleShot(0, self._load_models)
        QTimer.singleShot(100, self.refresh_entries)

    def _build_ui(self):
        root = QVBoxLayout(self)

        # Init row
        top = QHBoxLayout()
        self.txt_project_path = QLineEdit()
        self.txt_project_path.setPlaceholderText("Project path…")
        self.btn_browse = QPushButton("Browse…")
        self.btn_browse.setFixedWidth(80)
        self.cmb_model = QComboBox()
        self.cmb_model.setFixedWidth(200)
        self.btn_init = QPushButton("Init")
        self.btn_init.setFixedWidth(60)
        top.addWidget(self.txt_project_path, 1)
        top.addWidget(self.btn_browse)
        top.addWidget(self.cmb_model)
        top.addWidget(self.btn_init)
        root.addLayout(top)

        # Entries
        root.addWidget(QLabel("Entries"))
        self.lst_entries = QTreeWidget()
        self.lst_entries.setHeaderLabels(["ID", "Project", "Model", "Version", "Date", "Status"])
        self.lst_entries.setRootIsDecorated(False)
        self.lst_entries.setAlternatingRowColors(True)
        self.lst_entries.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.lst_entries.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        for i in range(self.lst_entries.columnCount()):
            self.lst_entries.header().setSectionResizeMode(i, QHeaderView.ResizeMode.Interactive)
        self.lst_entries.setColumnWidth(1, 350)
        root.addWidget(self.lst_entries)

        # Bottom bar
        bottom = QHBoxLayout()
        self.btn_refresh = QPushButton("Refresh")
        self.txt_status = QLabel("")
        bottom.addWidget(self.btn_refresh)
        bottom.addWidget(self.txt_status, 1)
        root.addLayout(bottom)

    def _connect_signals(self):
        self.btn_init.clicked.connect(self.on_init)
        self.btn_browse.clicked.connect(self._on_browse)
        self.btn_refresh.clicked.connect(self.refresh_entries)
        self.lst_entries.itemDoubleClicked.connect(self._on_entry_double_click)

    def _load_models(self):
        try:
            with httpx.Client(base_url=self.api_url, timeout=10) as client:
                resp = client.get("/ollama/models")
            models = resp.json()
            self.cmb_model.clear()
            for m in models:
                self.cmb_model.addItem(m["name"])
            if not models:
                self.cmb_model.addItem("⚠ No models")
        except Exception as e:
            self.cmb_model.addItem(f"⚠ {e}")

    def on_init(self):
        path = self.txt_project_path.text().strip()
        model = self.cmb_model.currentText()
        if not path or not model or model.startswith("⚠"):
            QMessageBox.warning(self, "Error", "Fill in path and select a model.")
            return
        with httpx.Client(base_url=self.api_url, timeout=30) as client:
            resp = client.post("/init-project", json={"project_path": path, "model": model})
        if resp.status_code >= 400:
            QMessageBox.critical(self, "Error", resp.text)
            return
        self.refresh_entries()
        self.txt_status.setText(f"Created: {resp.json().get('entry_id', '')}")

    def _on_browse(self):
        path = QFileDialog.getExistingDirectory(self, "Select Laravel Project")
        if path:
            self.txt_project_path.setText(path)

    def refresh_entries(self):
        try:
            with httpx.Client(base_url=self.api_url, timeout=10) as client:
                resp = client.get("/entries")
            entries = resp.json()
        except Exception:
            return
        self.lst_entries.clear()
        for e in entries:
            item = QTreeWidgetItem([
                e["entry_id"],
                e.get("project_path", "—"),
                e.get("model", "—"),
                e.get("version", "—"),
                e.get("created_at", "")[:10],
                e.get("status", "—"),
            ])
            item.setData(0, Qt.ItemDataRole.UserRole, e["entry_id"])
            self.lst_entries.addTopLevelItem(item)

    def _on_entry_double_click(self, item: QTreeWidgetItem, col: int):
        eid = item.data(0, Qt.ItemDataRole.UserRole)
        dlg = EntryDetailDialog(self.api_url, eid, parent=self)
        dlg.exec()
        self.refresh_entries()  # refresh status after dialog closes   