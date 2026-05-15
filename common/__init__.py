import yaml
import os
import sys
import pytest
BASEDIR = os.path.abspath(os.getcwd()).split("sqa-sw-test")[0]+"sqa-sw-test/common"
sys.path.insert(1,BASEDIR)
from .serial_connection import SerialConnection
from .linux_commands import *
from ssh import SSHConnection
from .validation import validate_output
from logger import *
import allure
import tkinter
