import telnetlib
import socket
import argparse
import os, sys, time
import re
import subprocess
import logging
import getpass
import time
import datetime

class TelnetConnection:
    '''
    This is for Serial connection
    '''
    def __init__(self, host, port=23):
        self.port = port
        self.host = host

    def loginDUT(self):
        try:
            tn = telnetlib.Telnet(self.host, self.port)
        except:
            return "FAIL"
        time.sleep(2)
        try:
                tn.write('\r')
                ret = (tn.expect([".*Username:.*", b".*Login.*"], 5))
        except:
                print("Connection not opened for {0} {1}".format(host,port))
                return "FAIL"
        if re.search('Username:', ret[2]):
                telnetsend(tn,"admin",5,0,"Password: ")
                telnetsend(tn,"\r",5,0,"(.*#) >")

        tn.write("end\r")
        tn.expect([".*#"], 5)
        telnetsend(tn,"terminal length 0",5)
        telnetsend(tn,"show version",5)
        return tn

    def telnetsend(tn,cmd,timeout=5,wait=0,prompt="#"):
        if cmd == "\r":
            tn.write("\r")
        else:
            tn.write("%s\r"%cmd)
            #tn.write(b"%s\r"%cmd.encode('ascii')) #python3
        if wait > 0:
            time.sleep(wait)
        #ret = tn.read_until(b"%s"%prompt, timeout).decode('ascii')
        ret = tn.read_until(prompt, timeout)
        ret = ret.replace('\x08', '')
        return ret

    def close(self):
        tn.close()
