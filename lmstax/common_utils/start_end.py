import pytest
import os
import re
import subprocess
import yaml
import allure
import sys
import xml.etree.ElementTree as ET
import copy
import importlib
import shlex
import json
import tkinter
from ctypes import CDLL
from tclp import TclGlobalVariables
import time
import logging
import argparse
import random
import difflib
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os.path
import imghdr
import logging
from allure_combine import combine_allure


BASEDIR = os.path.abspath(os.getcwd()).split("sqa-sw-test")[0]+"sqa-sw-test/lmstax/common_utils/"
#os.environ['COMMONLIB_PATH'] = BASEDIR
testbed_path = BASEDIR +"/../hw_cfg.yaml"
testcases_path = BASEDIR+"/../testcase_input.yaml"

with open(testbed_path, 'r') as file:
    testbed_info_file = yaml.safe_load(file)
    for key in testbed_info_file.keys():
        try:
            temp = eval(testbed_info_file[key])
            exec(f"{key}= {temp}")
        except TypeError:
            if type(testbed_info_file[key]) == list:
                exec(f"{key} = {testbed_info_file[key]}")
        except:
            exec(f"{key} = \"{testbed_info_file[key]}\"")

with open(testcases_path, 'r') as file:
    testcase_info_file = yaml.safe_load(file)

os.environ['EXB_DESIGN_NAME'] = exb_design_name
os.environ['EXB_SITE'] = "HYD"

if eval(testbed_info_file['fgtype']) == 2:
    global stc
    stc = TclGlobalVariables(tkinter.Tcl())
    stc.stcipaddress = stcipaddress
    stc.StcPorts = ' '.join(str(x) for x in StcPorts)
    Dut_Stc_ports = DutPorts
    if Num_Duts > 1:
        for tmp in range(2, Num_Duts+1):
            Dut_Stc_ports.extend(eval(f"DutPorts_{tmp}"))
    stc.DutPorts = ' '.join(str(x) for x in Dut_Stc_ports)
    stc.dutaddress = dutaddress

    stc.tclsh.eval(f"lappend auto_path /home/imstax/Spirent/5.45/Spirent_TestCenter_5.45/Spirent_TestCenter_Application_Linux/ /home/spirent/Spirent_TestCenter_4.71/Spirent_TestCenter_Application_Linux/")
    stc.tclsh.eval(f"lappend auto_path /home/spirent/tcl/bin/tclsh")
    stc.tclsh.eval(f"source {BASEDIR}/../../common/framegen/mkhw/gt_library.tcl")
    stc.tclsh.eval(f"source {BASEDIR}/../common/framegen/mkhw/init_stc.tcl")
    stc.tclsh.eval(f"source {BASEDIR}/../common/framegen/mkhw/STC.tcl")
    stc.tclsh.eval(f"source {BASEDIR}/../common/framegen/mkhw/stc_library.tcl")
    stc.tclsh.eval("package require SMB 2.0")

def stc_call(command):
    if re.search(r"DutPorts_[0-9]+\[\d+\]",command)!= None:
        te = re.findall(r"DutPorts_[0-9]+\[\d+\]",command)
        for val in te:
            x = re.search("(DutPorts_[0-9]+)\\[([0-9]+)\\]",val).groups()
            command = command.replace(val,str(eval(x[0])[eval(x[1])]))
    with allure.step(command):
        stc_cmnd_output = stc.tclsh.eval(command)
        if stc_cmnd_output != '1' or stc_cmnd_output != '':
            allure.attach(stc_cmnd_output,name="output")

global cmd
cmd = ""
DATA = {}
DATA_RES = {}
DATA['testbed'] = testbed_info_file
DATA['testcases'] = testcase_info_file['testcases']
PORT_COMMON = DATA['testcases']['PORT_COMMON']
VLAN_COMMON = DATA['testcases']['VLAN_COMMON']
MAC_COMMON = DATA['testcases']['MAC_COMMON']
MIRROR_COMMON = DATA['testcases']['MIRROR_COMMON']
QOS_COMMON = DATA['testcases']['QOS_COMMON']
TAS_COMMON = DATA['testcases']['TAS_COMMON']
CBS_COMMON = DATA['testcases']['CBS_COMMON']


current_dut = 1
current_dut_address = dutaddress
