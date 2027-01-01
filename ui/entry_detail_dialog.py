# ui/entry_detail_dialog.py
import httpx
import csv
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QPlainTextEdit, QSplitter, QMessageBox, QFileDialog, QWidget,
)
from PySide6.QtCore import QThread, Signal, QTimer, Qt


class EntryDetailDialog(QDialog):
    def __init__(self, api_url: str, entry_id: str, parent=None):
        super().__init__(parent)
        self.api_url = api_url
        self.entry_id = entry_id
        self.setWindowTitle(f"LUSE — {entry_id}")
        self.resize(800, 420)
        self._log_worker: LogStreamWorker | None = None
        self._worker: PipelineWorker | None = None
        self._build_ui()
        self._connect_signals()
        QTimer.singleShot(0, self._load_detail)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(9)

        # ── Top: info fields (2-column) ──
        info_layout = QHBoxLayout()
        info_layout.setSpacing(9)

        left_col = QVBoxLayout()
        left_col.setSpacing(4)

        id_row = QHBoxLayout()
        id_row.addWidget(QLabel("Entry ID"))
        self.txt_id = QLineEdit(self.entry_id)
        self.txt_id.setReadOnly(True)
        id_row.addWidget(self.txt_id)
        left_col.addLayout(id_row)

        path_row = QHBoxLayout()
        path_row.addWidget(QLabel("Project"))
        self.txt_path = QLineEdit()
        self.txt_path.setReadOnly(True)
        path_row.addWidget(self.txt_path)
        left_col.addLayout(path_row)

        right_col = QVBoxLayout()
        right_col.setSpacing(4)

        date_row = QHBoxLayout()
        date_row.addWidget(QLabel("Date"))
        self.txt_date = QLineEdit()
        self.txt_date.setReadOnly(True)
        date_row.addWidget(self.txt_date)
        right_col.addLayout(date_row)

        model_row = QHBoxLayout()
        model_row.addWidget(QLabel("Model"))
        self.txt_model = QLineEdit()
        self.txt_model.setReadOnly(True)
        model_row.addWidget(self.txt_model)
        right_col.addLayout(model_row)

        info_layout.addLayout(left_col, 1)
        info_layout.addLayout(right_col, 1)
        root.addLayout(info_layout)

        # ── Operations row ──
        ops = QHBoxLayout()
        self.btn_filter = QPushButton("Filter")
        self.btn_analyze_mw = QPushButton("Analyze MW")
        self.btn_analyze_routes = QPushButton("Analyze Routes")
        self.btn_analyze_functions = QPushButton("Analyze Fn")
        self.btn_generate = QPushButton("Generate US")
        for b in [self.btn_filter, self.btn_analyze_mw, self.btn_analyze_routes,
                  self.btn_analyze_functions, self.btn_generate]:
            ops.addWidget(b, 1)
        ops.addStretch()
        root.addLayout(ops)

        # ── Splitter: stories | log ──
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(9)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.addWidget(QLabel("Generated User Stories"))
        self.gus_table = QTableWidget()
        self.gus_table.setColumnCount(1)
        self.gus_table.setHorizontalHeaderLabels(["Story"])
        self.gus_table.horizontalHeader().setStretchLastSection(True)
        self.gus_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.gus_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.gus_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        left_layout.addWidget(self.gus_table)
        self.btn_export = QPushButton("Export to CSV")
        left_layout.addWidget(self.btn_export)
        splitter.addWidget(left)

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.addWidget(QLabel("Logs"))
        self.txt_log = QPlainTextEdit()
        self.txt_log.setReadOnly(True)
        right_layout.addWidget(self.txt_log)
        splitter.addWidget(right)

        splitter.setSizes([400, 200])
        root.addWidget(splitter, 1)

        self.txt_status = QLabel("Ready")
        root.addWidget(self.txt_status)

    def _connect_signals(self):
        self.btn_filter.clicked.connect(lambda: self._run("filter-project"))
        self.btn_analyze_mw.clicked.connect(lambda: self._run("analyze-middleware"))
        self.btn_analyze_routes.clicked.connect(lambda: self._run("analyze-routes"))
        self.btn_analyze_functions.clicked.connect(lambda: self._run("analyze-functions"))
        self.btn_generate.clicked.connect(lambda: self._run("generate-us"))
        self.btn_export.clicked.connect(self._export_csv)

    # ─── Load ─────────────────────────────────────────────────────────────────

    def _load_detail(self):
        try:
            with httpx.Client(base_url=self.api_url, timeout=30) as client:
                resp = client.get(f"/entries/{self.entry_id}")
            d = resp.json()
        except Exception:
            return
        self.txt_path.setText(d.get("project_path", ""))
        self.txt_date.setText(d.get("created_at", "")[:10])
        self.txt_model.setText(d.get("model", ""))
        self._fill_stories(d.get("user_stories") or [])

    def _fill_stories(self, stories: list):
        self.gus_table.setRowCount(len(stories))
        for i, s in enumerate(stories):
            if isinstance(s, str):
                self.gus_table.setItem(i, 0, QTableWidgetItem(s))
            elif isinstance(s, dict):
                self.gus_table.setItem(i, 0, QTableWidgetItem(s.get("story", "")))

    # ─── Pipeline ─────────────────────────────────────────────────────────────

    def _run(self, endpoint: str):
      self._set_enabled(False)
      self.txt_status.setText(f"Running: {endpoint}…")

      self._stop_log_stream()

      self._log_worker = LogStreamWorker(
          self.api_url,
          self.entry_id
      )

      self._log_worker.log.connect(
          self.txt_log.appendPlainText
      )

      self._log_worker.connected.connect(
          lambda: self._start_pipeline(endpoint)
      )

      self._log_worker.start()

    def _start_pipeline(self, endpoint: str):
      self._worker = PipelineWorker(
          self.api_url,
          endpoint,
          self.entry_id
      )

      self._worker.completed.connect(self._on_done)
      self._worker.error.connect(self._on_error)
      self._worker.start()

    def _on_done(self, data: dict):
      self._set_enabled(True)
      self.txt_status.setText(
          f"Done: {data.get('entry_id', '')}"
      )

      self._load_detail()

      QTimer.singleShot(500, self._stop_log_stream)

    def _on_error(self, msg: str):
        self._set_enabled(True)
        QMessageBox.critical(self, "Error", msg)
        self._stop_log_stream()

    def _set_enabled(self, enabled: bool):
        for b in [self.btn_filter, self.btn_analyze_mw, self.btn_analyze_routes,
                  self.btn_analyze_functions, self.btn_generate]:
            b.setEnabled(enabled)

    # ─── Log stream ───────────────────────────────────────────────────────────

    def _start_log_stream(self):
        self._stop_log_stream()
        self._log_worker = LogStreamWorker(self.api_url, self.entry_id)
        self._log_worker.log.connect(self.txt_log.appendPlainText)
        self._log_worker.start()

    def _stop_log_stream(self):
      worker = self._log_worker

      if worker is None:
          return

      worker.stop()

      if worker.isRunning():
          worker.wait(3000)

      if not worker.isRunning():
          self._log_worker = None
    # ─── Export ───────────────────────────────────────────────────────────────

    def _export_csv(self):
        if self.gus_table.rowCount() == 0:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "generated_us.csv", "CSV (*.csv)")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["ID", "Story"])
            for row in range(self.gus_table.rowCount()):
                s_id = f"GUS-{row + 1:03d}"
                s = self.gus_table.item(row, 0).text() if self.gus_table.item(row, 0) else ""
                w.writerow([s_id, s])

    # ─── Cleanup ──────────────────────────────────────────────────────────────

    def closeEvent(self, event):
        self._stop_log_stream()
        if self._worker and self._worker.isRunning():
            self._worker.wait(3000)
        super().closeEvent(event)


# ─── Workers ────────────────────────────────────────────────────────────────────

class PipelineWorker(QThread):
    completed = Signal(dict)
    error = Signal(str)

    def __init__(self, api_url: str, endpoint: str, entry_id: str):
        super().__init__()
        self.api_url = api_url
        self.endpoint = endpoint
        self.entry_id = entry_id

    def run(self):
        try:
            timeout = httpx.Timeout(connect=10, read=None, write=10, pool=10)
            with httpx.Client(base_url=self.api_url, timeout=timeout) as client:
                resp = client.post(f"/{self.endpoint}", json={"entry_id": self.entry_id})
                if resp.status_code >= 400:
                    try:
                        detail = resp.json().get("detail", resp.text)
                    except Exception:
                        detail = resp.text
                    self.error.emit(str(detail))
                else:
                    self.completed.emit(resp.json())
        except Exception as e:
            self.error.emit(str(e))


class LogStreamWorker(QThread):
    log = Signal(str)
    connected = Signal()

    def __init__(self, api_url: str, entry_id: str):
        super().__init__()
        self.api_url = api_url
        self.entry_id = entry_id
        self._stop = False

    def run(self):
        try:
            timeout=httpx.Timeout(
                connect=10,
                read=None,
                write=10,
                pool=10
            )
            with httpx.Client(
                base_url=self.api_url,
                timeout=timeout
            ) as client:

                with client.stream(
                    "GET",
                    f"/logs/stream?entry_id={self.entry_id}",
                    headers={
                        "Accept": "text/event-stream",
                        "Cache-Control": "no-cache"
                    }
                ) as resp:

                    resp.raise_for_status()
                    self.connected.emit()

                    for line in resp.iter_lines():
                        if self._stop:
                            break

                        if line.startswith("data:"):
                            message = line[5:].strip()
                            self.log.emit(message)

        except Exception as e:
            if not self._stop:
                self.log.emit(f"[ERROR] Log stream: {e}")

    def stop(self):
        self._stop = True