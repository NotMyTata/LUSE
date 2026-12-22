import sys
import threading
import time
from pathlib import Path
from PySide6.QtWidgets import QApplication
from uvicorn import Server
from uvicorn.config import Config

from server.main import app as fastapi_app
from ui.main_window import MainWindow

HOST = "127.0.0.1"
PORT = 8765


def start_server():
    config = Config(
        app=fastapi_app,
        host=HOST,
        port=PORT,
        log_level="warning",
    )
    server = Server(config)
    server.run()


def main():
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()

    # Wait for server to be ready
    import httpx
    for _ in range(30):  # max ~3s
        try:
            httpx.get(f"http://{HOST}:{PORT}/health", timeout=1)
            break
        except Exception:
            time.sleep(0.1)

    qapp = QApplication(sys.argv)
    qapp.setStyle("Fusion")

    qss_path = Path(__file__).parent / "ui" / "styles.qss"
    if qss_path.exists():
        qapp.setStyleSheet(qss_path.read_text(encoding="utf-8"))

    window = MainWindow(api_url=f"http://{HOST}:{PORT}")
    window.show()
    sys.exit(qapp.exec())   


if __name__ == "__main__":
    main()   