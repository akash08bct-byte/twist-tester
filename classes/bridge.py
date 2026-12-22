
from PyQt5.QtCore import QObject, pyqtSignal, pyqtSlot, QTimer
import numpy as np
import sqlite3

class Bridge(QObject):

    frame_signal = pyqtSignal(str)
    defect_signal = pyqtSignal(str)

    def __init__(self, app_ref):
        super().__init__()
        self.app_ref = app_ref
        self.camera = CameraManager()
        self.cap = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.grab_frame)

        self.last_frame = None  # ✅ store last frame

        self.training_running = False
        self.capture_interval = 0.3   #0.2   # 5 FPS
        self.last_capture_time = 0
        self.training_count = 0
        self.detection_running = False   # 🔥 NEW

        self.prediction_interval = 0.2   # 300 ms
        self.last_prediction_time = 0
        self.load_settings()

        # ================= DATABASE =================
        self.conn = sqlite3.connect("defects.db", check_same_thread=False)
        self.cursor = self.conn.cursor()

        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS defects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id TEXT,
            defect_image_path TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)

        self.conn.commit()

        # Default values
        self.current_job_id = "DEFAULT_JOB"
        self.current_threshold = "0.75"

       
class Bridge(QObject):
    @pyqtSlot(str, str, result=bool)
    def validateLogin(self, username, password):
        """Demo credentials only; replace before production deployment."""
        return username.strip() == "admin" and password == "admin123"

    @pyqtSlot(result=bool)
    def isMachineConnected(self):
        """This UI-only prototype has no physical machine connection."""
        return False