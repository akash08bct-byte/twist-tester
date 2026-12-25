import sys
from pathlib import Path

from PyQt5.QtCore import QUrl
from PyQt5.QtWebChannel import QWebChannel
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtWidgets import QApplication, QMainWindow

from classes.bridge import Bridge

INDEX_PAGE = Path(__file__).resolve().parent / "templates" / "index.html"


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
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
