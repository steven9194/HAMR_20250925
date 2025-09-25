import serial
import modbus_tk
import modbus_tk.modbus_rtu as modbus_rtu
import threading

class driver_connection_2():
    def __init__(self, PORT = '/dev/ttyUSB0'):
        self.active = False
        self.lock = threading.RLock()   # 全域鎖
        self.master = modbus_rtu.RtuMaster(
            serial.Serial(port=PORT, baudrate=9600, bytesize=8,
                          parity='N', stopbits=1, xonxoff=0)
        )
        self.master.set_timeout(1.0)
        self.master.set_verbose(True)
        self.active = True
        print("Driver connection establish successfully!")

    def read_holding(self, slave_id, addr, count=1):
        with self.lock:
            return self.master.execute(slave_id, 3, addr, count)

    def write_single(self, slave_id, addr, value):
        with self.lock:
            return self.master.execute(slave_id, 6, addr, output_value=int(value))

    def driver_close(self):
        if (self.master._do_close()):
            self.active = False
            print("Driver connection closed")
