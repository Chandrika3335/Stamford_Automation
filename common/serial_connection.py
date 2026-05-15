#import serial
import re
import logging
import time
import datetime
import subprocess
from xmodem import XMODEM
import allure
from common.logger import get_logger
import rpyc

class SerialConnection:
    '''
    This is for Serial connection
    '''
    def __init__(self, port, baudrate=230400, timeout=0.5):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.conn = None
        self.conn = rpyc.classic.connect("10.61.48.144", 18812)
        self.serial = self.conn.modules.serial

    def connect(self):
        self.Device = self.serial.Serial(port=self.port,baudrate=self.baudrate,timeout=self.timeout)

    def write_command(self, command_input, comment="", expect = None):
        self.Device.write(command_input.encode() if isinstance(command_input, str) else command_input)
        log = get_logger()
        if expect == None:
            out_temp = self.read_command(comment)
            log.info(out_temp)
        else:
            out_temp = self.read_until(expect,comment)
            log.info(out_temp)
        return out_temp

    def receive(self, size=1024, timeout=1):
        end = time.time() + timeout
        data = b""
        while time.time() < end:
            data += self.Device.read(self.Device.in_waiting or 1)
        return data.decode(errors="ignore")

    def write(self, data):
        if isinstance(data, str):
            data = data.encode()
        self.Device.write(data)

    def read(self, size=1024):
        return self.Device.read(size)

    def read_command(self,allure_step="read data"):
        if allure_step == "":
            allure_step = "reading data"
        getOutput = self.Device.readlines()
        print(getOutput)
        with allure.step(allure_step):
            allure.attach(str(getOutput), name="Output",attachment_type=allure.attachment_type.TEXT)
        return getOutput

    def read_until(self, pattern, comment="", timeout=20):
        end_time = time.time() + timeout
        buffer = ""
        while time.time() < end_time:
            buffer += self.receive()
            if pattern in buffer:
                allure.attach(buffer, name="Output",
                              attachment_type=allure.attachment_type.TEXT)
                return buffer
            time.sleep(0.1)

        allure.attach(buffer, name="Output",
                      attachment_type=allure.attachment_type.TEXT)
        raise TimeoutError(f"Timeout waiting for '{pattern}'")

    def xmodem_send(self, device, image):
        cmd = f"sx -X {image} < {device} > {device}"
        subprocess.run(cmd, shell=True, check=True)
        return(self.read_command())

    def close(self):
        self.Device.close()
