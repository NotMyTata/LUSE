
import sys
import threading
import time
import traceback
from pathlib import Path

import httpx
from PySide6.QtWidgets import QApplication, QMessageBox
from uvicorn import Server
from uvicorn.config import Config

from server.main import app as fastapi_app
from ui.main_window import MainWindow

HOST = "127.0.0.1"
PORT = 8765


def main():
    config = Config(
        app=fastapi_app,
        host=HOST,
        port=PORT,
        log_level="info",
        access_log=False,
        log_config=None,
    )

    server = Server(config)
    startup_error = []

    def run_server():
        try:
            server.run()
        except Exception:
            startup_error.append(traceback.format_exc())

    server_thread = threading.Thread(
        target=run_server,
        daemon=True,
        name="LUSE-Backend"
    )

    server_thread.start()

    # Wait until Uvicorn is actually ready
    deadline = time.monotonic() + 15
    ready = False

    while time.monotonic() < deadline:
        if startup_error:
            break

        if not server_thread.is_alive():
            break

        if server.started:
            try:
                response = httpx.get(
                    f"http://{HOST}:{PORT}/health",
                    timeout=1
                )

                if response.status_code == 200:
                    ready = True
                    break

            except httpx.HTTPError:
                pass

        time.sleep(0.1)

    qapp = QApplication(sys.argv)
    qapp.setStyle("Fusion")

    if not ready:
        server.should_exit = True
        server_thread.join(timeout=3)

        if startup_error:
            error = startup_error[0]
        elif not server_thread.is_alive():
            error = (
                "Backend process stopped unexpectedly.\n"
                "The port may already be occupied."
            )
        else:
            error = (
                "Backend startup timed out.\n"
                f"Could not connect to http://{HOST}:{PORT}/health"
            )

        QMessageBox.critical(
            None,
            "LUSE Startup Error",
            error
        )

        return 1

    qss_path = Path(__file__).parent / "ui" / "styles.qss"

    if qss_path.exists():
        qapp.setStyleSheet(
            qss_path.read_text(encoding="utf-8")
        )

    window = MainWindow(
        api_url=f"http://{HOST}:{PORT}"
    )

    window.show()

    try:
        exit_code = qapp.exec()
    finally:
        server.should_exit = True
        server_thread.join(timeout=10)

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
