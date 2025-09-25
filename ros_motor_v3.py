#!/usr/bin/env python3
### 20230411 ###
import sys
import numpy as np
sys.path.append("../include/motor_control")
import rospy
import driver_connection_2
import send_command_2
import time
from geometry_msgs.msg import Twist
import math

class command():
    def __init__(self, driver):   # ✅ 接收底層 driver
        self.driver = driver      # ✅ 存起來以便讀取（走有鎖的 read_holding）

        self.param = {}
        self.param["vel_gain"] = float(rospy.get_param('vel_gain', '1'))
        self.param["omg_gain"] = float(rospy.get_param('omg_gain', '1'))
        self.param["car_size_x"] = float(rospy.get_param('car_size_x', '1.7'))
        self.param["car_size_y"] = float(rospy.get_param('car_size_y', '2.1'))
        self.param["wheel_radius"] = float(rospy.get_param('wheel_radius', '0.34'))
        self.param["cmd_vel"] = rospy.get_param('~cmd_vel', 'cmd_vel')

        # ✅ 讀取頻率（先保守一點）
        self.poll_hz = float(rospy.get_param('poll_hz', '20.0'))

        self.veh_cmd = {"Vx":0, "Vy":0, "Omega":0}
        print("param: ", self.param)
        self.create_H()
        self.cmd_received = False
        self.velocity = np.zeros([3,1]) #vehicle velocity( vx, vy, omega)
        self.rotating_speed = np.zeros([4, 1]) #
        rospy.loginfo("Initiating motor control & kinematic node")
        rospy.loginfo('Subscribing to "' + self.param["cmd_vel"] + '"')

        # ✅ 啟動定時器：固定頻率讀一次（例：讀 ID=1 的 Pn700）
        self.timer = rospy.Timer(rospy.Duration(1.0/self.poll_hz), self._poll_once)

    def _poll_once(self, event):
        try:
            rpm = self.driver.read_holding(1, 700, 1)[0]  # Pn700：實際速度
            rospy.loginfo_throttle(1.0, f"read Pn700(ID=1) rpm={rpm}")
            # 你之後如果要 /odom，可以在這裡把四輪都讀回來、轉 rad/s，反解+積分
        except Exception as e:
            rospy.logwarn_throttle(1.0, f"read speed failed: {e}")

    def create_H(self):
        XY = self.param["car_size_x"] + self.param["car_size_y"]
        self.H = np.zeros([4,3])
        self.H[0][0] = XY;  self.H[0][1] = 1; self.H[0][2] = 1
        self.H[1][0] = -XY; self.H[1][1] = 1; self.H[1][2] = 1
        self.H[2][0] = XY;  self.H[2][1] = 1; self.H[2][2] = -1
        self.H[3][0] = -XY; self.H[3][1] = 1; self.H[3][2] = -1

    def command_callback(self, vel_cmd):
        self.veh_cmd["Vx"] = vel_cmd.linear.x * self.param["vel_gain"]
        self.veh_cmd["Vy"] = vel_cmd.linear.y * self.param["vel_gain"]
        self.veh_cmd["Omega"] = vel_cmd.angular.z * self.param["omg_gain"]

        self.velocity[0][0] = self.veh_cmd["Omega"]
        self.velocity[1][0] = self.veh_cmd["Vx"]
        self.velocity[2][0] = self.veh_cmd["Vy"]

        self.cmd_received = True
        self.rotating_speed = np.matmul(self.H , self.velocity) / self.param["wheel_radius"]
        if self.cmd_received:
            self.cmd_received = False
            self.control()

    def control(self):
        print("speed: ", self.rotating_speed)
        # 將 rad/s → RPM 下發
        rpm = (self.rotating_speed.flatten() * 60.0 / (2.0*math.pi))
        vals = np.rint(np.clip(rpm, -3000, 3000)).astype(int)
        try:
            move.motor1(int(vals[0])); move.motor2(int(vals[1]))
            move.motor3(int(vals[2])); move.motor4(int(vals[3]))
        except Exception as e:
            rospy.logwarn_throttle(1.0, f"send speed failed: {e}")

if __name__ == '__main__':
    rospy.init_node('motor_control', anonymous=True)
    port = rospy.get_param('port', '/dev/ttyUSB0')
    print("Connect to port: ", port)

    driver = driver_connection_2.driver_connection_2(PORT = port)
    move = send_command_2.send(driver)

    com = command(driver)   # ✅ 把 driver 傳進去
    rospy.Subscriber('/cmd_vel', Twist, com.command_callback, queue_size=10)

    rospy.spin()
