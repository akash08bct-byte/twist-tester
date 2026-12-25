from PyQt5.QtCore import QObject, pyqtSignal, QTimer, pyqtSlot
from classes.plc import plc_check, machine_status, count_status
from classes.database import save_test_parameters
from classes.settings import Settings
import json

class Bridge(QObject):
    settingsChanged = pyqtSignal(str)
    readingReceived = pyqtSignal(int)
    plcStatus = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)

        self.logged_in = False

        self.settings = Settings(self)
        self.settings.changed.connect(self.settingsChanged)

        self.plc_timer = QTimer()
        self.plc_timer.timeout.connect(self.read_plc)
        
    @pyqtSlot()    
    def start_automatic(self):
        print("Starting automatic reading...")
        
        if plc_check():
            self.plcStatus.emit("PLC Connected")
            self.plc_timer.start(1000)
            self.read_plc()
        else:
            self.plcStatus.emit("PLC Connection Failed")

    def read_plc(self):

        machine = machine_status()

        if machine is False:
            self.plcStatus.emit("PLC Communication Error")
            return

        if machine == 0:
            self.plcStatus.emit("Machine OFF")
            return

        if machine == 1:
            self.plcStatus.emit("Machine ON")

            value = count_status()
            # values = [12, 15, 18, 20, 14, 16, 22, 19, 25, 17]
            # for value in values:
            #     print("Sending TPI:", value)
            #     self.readingReceived.emit(value)

            if value is not False:
                self.readingReceived.emit(value)
    @pyqtSlot()
    def stop_automatic(self):
        self.plc_timer.stop()
        self.plcStatus.emit("Automatic Reading Stopped")
        
    @pyqtSlot(result=str)
    def load_settings(self):
        return self.settings.snapshot()

    @pyqtSlot(str, result=str)
    def save_parameters(self, json_data):
        try:
            request = json.loads(json_data)
            data = self.settings.save(request["values"], request["baseline"])

            parameter_id = save_test_parameters(data)

            if not parameter_id or parameter_id < 0:
                raise ValueError("Settings saved, but the database record could not be saved.")

            return json.dumps({
                "id": parameter_id,
                "values": self.settings.values
            })

        except Exception as error:
            print("Bridge parameter error:", error)
            return json.dumps({"error": str(error)})
    
    @pyqtSlot(str, str, result=bool)
    def validateLogin(self, username, password):
        """Demo credentials only; replace before production deployment."""
        if username.strip() == "admin" and password == "admin123":
            self.logged_in = True
            return True

        return False

    @pyqtSlot(result=bool)
    def isLoggedIn(self):
        return self.logged_in

    @pyqtSlot(result=bool)
    def isMachineConnected(self):
        """This UI-only prototype has no physical machine connection."""
        return False
