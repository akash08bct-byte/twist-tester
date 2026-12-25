import sys
from pathlib import Path
import json

from PyQt5.QtCore import QUrl
from PyQt5.QtWebChannel import QWebChannel
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtWidgets import QApplication, QMainWindow

from classes.bridge import Bridge
from path import SETTINGS_FILE

INDEX_PAGE = Path(__file__).resolve().parent / "templates" / "index.html"


# DEFAULT JSON CREATION
def create_default_json():

    if SETTINGS_FILE.exists():
        print("Settings JSON already exists.")
        return

    default_data = {
        "test_parameters": {
            "operator": "Admin",
            "department": "Ring Frame",
            "machine": "RF1",
            "lot": "LOT001",
            "tests": 5,
            "countType": "Ne",
            "nominalCount": 20,
            "nominalTwist": 30,
            "twistUnit": "TPI",
            "twistConstant": 0,
            "twistWheel": 0,
            "elongation": 0,
            "length": 2,
            "lengthUnit": "Inches",
            "direction": "Z",
            "yarnType": "Single",
            "shift": "A"
        }
    }

    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(default_data, file, indent=4)

    print("✅ Settings JSON created.")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Twist Tester")
        self.resize(1200, 800)

        self.view = QWebEngineView(self)
        self.setCentralWidget(self.view)

        self.bridge = Bridge(self)
        self.channel = QWebChannel(self)
        self.channel.registerObject("bridge", self.bridge)
        self.view.page().setWebChannel(self.channel)
        self.view.load(QUrl.fromLocalFile(str(INDEX_PAGE)))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    from classes.database import create_tables
    create_tables()
    create_default_json()
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
