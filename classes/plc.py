from pymodbus.client.sync import ModbusTcpClient
import time


# ---------PLC FUNCTIONS Modbus address -----------
# D512 ---> Machine On/off (1/0)
MACHINE_ADDRESS = 512
# D525 ---> TPI Count signal 
COUNT_ADDRESS = 525


# ---------- PLC SETTINGS ----------
PLC_IP = "192.168.3.250"     # change this to your PLC IP
PLC_PORT = 502
UNIT_ID = 1                # Delta PLC usually unit 1
# ----------------------------------


client = ModbusTcpClient(PLC_IP, port=PLC_PORT,timeout=2)   # seconds ,timeout=2

def plc_check():
    try:
        return 1
        if not client.connect():
            print("PLC not connected")
            return False
        else:
            print("PLC connected")
            return True
    except Exception as e:
        print("PLC Connection Issue :",e)
        return False

def ensure_connected() -> bool:
    """Ensure Modbus TCP socket is connected."""
    try:
        # If client already connected, this is cheap.
        # If disconnected, it will reconnect.
        return plc_check()
    except Exception:
        return False

def read_register(address):
    try:
        if not ensure_connected():
            return None

        resp = client.read_holding_registers(address, 1, unit=UNIT_ID)
        if resp.isError():
            return False

        return resp.registers[0]

    except:
        return None


def machine_status():
    return 1
    try:
        value = read_register(MACHINE_ADDRESS)

        if value is False:
            print("Machine Not Connected")
            return False

        else:
            if value == 1:
                print("Machine on")
                
            elif value == 0:
                print("Machine off")

        return value
    
    except Exception as e:
        # You can print(e) for debug if needed
        return False


def count_status():
    try:
        value = read_register(COUNT_ADDRESS)

        if value is False:
            return False

        # if value == 1:
        #     print("Count added")
        #     time.sleep(0.2)
            
        return value

    except Exception as e:
        print(f"Error reading register: {e}")
        return False
    

