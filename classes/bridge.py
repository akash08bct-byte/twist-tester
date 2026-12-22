from PyQt5.QtCore import QObject, pyqtSlot


class Bridge(QObject):
    @pyqtSlot(str, str, result=bool)
    def validateLogin(self, username, password):
        """Demo credentials only; replace before production deployment."""
        return username.strip() == "admin" and password == "admin123"

    @pyqtSlot(result=bool)
    def isMachineConnected(self):
        """This UI-only prototype has no physical machine connection."""
        return False
