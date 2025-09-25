class send():
    def __init__(self, driver_connection_2):
        self.conn = driver_connection_2

    def stop(self):
        for i in range(1, 5):
            self.conn.write_single(i, 610, 0)

    def motor1(self, speed=0):
        print("motor1:", speed)
        self.conn.write_single(1, 610, speed)

    def motor2(self, speed=0):
        print("motor2:", speed)
        self.conn.write_single(2, 610, speed)

    def motor3(self, speed=0):
        print("motor3:", speed)
        self.conn.write_single(3, 610, speed)

    def motor4(self, speed=0):
        print("motor4:", speed)
        self.conn.write_single(4, 610, speed)
