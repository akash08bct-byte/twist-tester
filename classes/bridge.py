from PyQt5.QtCore import QObject, pyqtSignal, QTimer, pyqtSlot
from classes.plc import plc_check, machine_status, count_status
from classes.database import save_test_parameters
import json

class Bridge(QObject):
    readingReceived = pyqtSignal(int)
    plcStatus = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        super().__init__()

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
        
    @pyqtSlot(str, result=int)
    def save_parameters(self, json_data):
        try:
            data = json.loads(json_data)

            parameter_id = save_test_parameters(data)

            return parameter_id

        except Exception as error:
            print("Bridge parameter error:", error)
            return -1
    
    @pyqtSlot(str, str, result=bool)
    def validateLogin(self, username, password):
        """Demo credentials only; replace before production deployment."""
        return username.strip() == "admin" and password == "admin123"

    @pyqtSlot(result=bool)
    def isMachineConnected(self):
        """This UI-only prototype has no physical machine connection."""
        return False
