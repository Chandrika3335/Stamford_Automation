import logging
import os
from datetime import datetime

class Color:
    DEBUG = '\33[32m'
    TRACE = '\33[1m'
    INFO = '\33[33m'
    WARN = '\33[31m'
    ERROR = '\33[41m'
    CRITICAL = '\33[101m\33[5m'
    ENDCOLOR = '\33[0m'

#logging.basicConfig(level=logging.DEBUG)
#LOGGER =  logging.getLogger()
_GLOBAL_LOGGER = None

'''
This is just a sample logging, just for POC. not for real usage
'''

class msg():

    def __init__(self, log_file, logger_name="testlog", level=logging.DEBUG, log_dir=None):
        global _GLOBAL_LOGGER
        LOGGER = self.logger = logging.getLogger(logger_name)
        self.logger.setLevel(level)
        formatter = logging.Formatter('%(asctime)s : %(message)s')
        if self.logger.handlers:
            for h in self.logger.handlers[:]:
                self.logger.removeHandler(h)
                h.close()
        if os.path.exists(log_file):
            print("File exists. Deleting the existing log file")
            os.remove(log_file)
        self.fileHandler = fileHandler = logging.FileHandler(log_file, mode='w')
        self.fileHandler.setFormatter(formatter)
        self.streamHandler = logging.StreamHandler()
        self.streamHandler.setFormatter(formatter)

        self.logger.addHandler(self.fileHandler)
        self.logger.addHandler(self.streamHandler)
        _GLOBAL_LOGGER = self.logger

    def info(self, Msg):
        MsgColor = (Color.TRACE + str(Msg) + Color.ENDCOLOR)
        self.logger.info(Msg)
    def error(self, Msg):
        MsgColor = (Color.ERROR + str(Msg) + Color.ENDCOLOR)
        self.logger.error(Msg)
    def debug(self, Msg):
        MsgColor = (Color.DEBUG + str(Msg) + Color.ENDCOLOR)
        self.logger.debug(Msg)
    def close(self):
        self.fileHandler.close()

def get_logger():
    return _GLOBAL_LOGGER
