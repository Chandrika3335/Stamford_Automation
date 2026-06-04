##This File is created for report and mail purpose

import os
import subprocess
import time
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
import getpass
from pathlib import Path


#def teardown_package(setup_path="", mail_to=None):
#    report_server = "idc-sv-ung01" #Update this
#    with open(setup_path, 'r') as file:
#        testbed_info_file = yaml.safe_load(file)
#    with open('{}/{}'.format('allure-report', 'environment.properties'), 'w') as allure_env:
#        for val in testbed_info_file.keys():
#            allure_env.write(f"{val} = {str(testbed_info_file[val])}\n")
#    os.system("rm -rf /tmp/allure_log.txt")
#    timenow = time.strftime('%Y_%m_%d_%H_%M_%S_%Z')
#    allure_sw_path = os.path.abspath(os.getcwd()).split("sqa-sw-test")[0]+"sqa-sw-test/common/allure/"
#    os.system(f"cd {allure_sw_path}; tar -xf allure-2.24.0.tgz")
#    os.system(f"{allure_sw_path}/allure-2.24.0/bin/allure serve allure-report/ >/tmp/allure_log.txt &")
#    os.system("sleep 20")
#    report_path = ""
#    with open("/tmp/allure_log.txt") as f:
#        for line in f.readlines():
#            if (re.search("Report successfully generated to /tmp/\\S+/allure-report", line)):
#                print("\n",line)
#                report_path = re.search("Report successfully generated to /tmp/(\\S+)/allure-report", line).group(1)
#                break
#    if report_path != "":
#        if report_server == "idc-sv-ung01":
#            password = "#Sw0311"
#            os.system(f"sshpass -p '{password}' scp -o StrictHostKeyChecking=no -r /tmp/{report_path} sw_regressions@10.41.207.195:/import/nightsim/web/softlogs/Reports/")
#            os.system(f"sshpass -p '{password}' ssh -o StrictHostKeyChecking=no sw_regressions@10.41.207.195 'chmod 777 /import/nightsim/web/softlogs/Reports/{report_path}'")
#            print(f"Allure Report link : http://blr-vit-simlog.microchip.com/nightsim/softlogs/Reports/{report_path}/allure-report")
#            allure_link = f"http://blr-vit-simlog.microchip.com/nightsim/softlogs/Reports/{report_path}/allure-report"
#        else:
#            usr = os.popen("whoami").read().split("\n")[0]
#            user_path = f"/var/www/html/reports/{usr}"
#            os.system(f"mkdir -p {user_path}/{timenow}")
#            os.system(f"cp -r /tmp/{report_path}/* {user_path}/{timenow}/")
#            os.system(f"chmod 777 {user_path}/{timenow}")
#            allure_link = f"PC-IP/reports/{usr}/{timenow}/"
#            print(f"Allure Report link : PC-IP/reports/{usr}/{timenow}/")
#        if mail_to != None:
#            send_email(mail_to,allure_link)
#    #history_report = 0
#    #history_report_path = user_path
#    #if history_report == 1:
#    #    if os.listdir(history_report_path) == []:
#    #        print("This may be the first report; Not having previous reports")
#    #    for folder in os.listdir(history_report_path):
#    #        if os.path.isdir(f"{history_report_path}/{folder}"):
#                #if "allure-report" in os.listdir(f"{history_report_path}/{folder}"):
#    #            combine_allure(f"{history_report_path}/{folder}/",dest_folder="/tmp/combined_report")
#    #    os.system(f"cp -r /tmp/combined_report/complete.html {user_path}/complete{timenow}.html")
#    #    print(f"complete allure report link is: 10.61.56.56/reports/{usr}/complete{timenow}.html")
#    else:
#        print(f"Allure Report Not generated Properly")
#    subprocess.getoutput("ps -ef | grep allure-report | awk '{print $2}' | xargs -r kill -9 2>&1 /tmp/allure-kill-process.txt")
#
#    return allure_link





def teardown_package(setup_path="", mail_to=None):
    report_server = "idc-sv-ung01"  # Update this if needed

    usr = os.popen("whoami").read().split("\n")[0]
    allure_log_file = f"/tmp/allure_log_{usr}.txt"
    allure_kill_log_file = f"/tmp/allure_kill_process_{usr}.txt"
    allure_link = None

    with open(setup_path, 'r') as file:
        testbed_info_file = yaml.safe_load(file)

    os.makedirs("allure-report", exist_ok=True)

    with open('{}/{}'.format('allure-report', 'environment.properties'), 'w') as allure_env:
        for val in testbed_info_file.keys():
            allure_env.write(f"{val} = {str(testbed_info_file[val])}\n")

    os.system(f"rm -rf {allure_log_file}")

    timenow = time.strftime('%Y_%m_%d_%H_%M_%S_%Z')
    allure_sw_path = os.path.abspath(os.getcwd()).split("sqa-sw-test")[0] + "sqa-sw-test/common/allure/"

    os.system(f"cd {allure_sw_path}; tar -xf allure-2.24.0.tgz")
    os.system(f"{allure_sw_path}/allure-2.24.0/bin/allure serve allure-report/ > {allure_log_file} &")
    os.system("sleep 20")

    report_path = ""

    try:
        with open(allure_log_file) as f:
            for line in f.readlines():
                if re.search("Report successfully generated to /tmp/\\S+/allure-report", line):
                    print("\n", line)
                    report_path = re.search("Report successfully generated to /tmp/(\\S+)/allure-report", line).group(1)
                    break
    except FileNotFoundError:
        print(f"Allure log file not found: {allure_log_file}")

    if report_path != "":
        if report_server == "idc-sv-ung01":
            password = "#Sw0311"
            os.system(
                f"sshpass -p '{password}' scp -o StrictHostKeyChecking=no -r "
                f"/tmp/{report_path} sw_regressions@10.41.207.195:/import/nightsim/web/softlogs/Reports/"
            )
            os.system(
                f"sshpass -p '{password}' ssh -o StrictHostKeyChecking=no "
                f"sw_regressions@10.41.207.195 'chmod 777 /import/nightsim/web/softlogs/Reports/{report_path}'"
            )

            allure_link = f"http://blr-vit-simlog.microchip.com/nightsim/softlogs/Reports/{report_path}/allure-report"
            print(f"Allure Report link : {allure_link}")

        else:
            user_path = f"/var/www/html/reports/{usr}"
            os.system(f"mkdir -p {user_path}/{timenow}")
            os.system(f"cp -r /tmp/{report_path}/* {user_path}/{timenow}/")
            os.system(f"chmod 777 {user_path}/{timenow}")

            allure_link = f"PC-IP/reports/{usr}/{timenow}/"
            print(f"Allure Report link : {allure_link}")

        if mail_to is not None and str(mail_to).lower() not in ["none", ""]:
            send_email(mail_to, allure_link)

    else:
        print("Allure Report Not generated Properly")

    subprocess.getoutput(
        f"ps -ef | grep allure-report | awk '{{print $2}}' | "
        f"xargs -r kill -9 2>&1 {allure_kill_log_file}"
    )

    return allure_link




def send_email(email_recipient,
               allure_link = ''):

    msg = MIMEMultipart('alternative')
    user_mail = "chandrika.tammineni@microchip.com"
    msg['From'] = user_mail
    msg['To'] = email_recipient
    msg['Subject'] = "Test Report"
    msg['CC'] = ''

    msg.attach(MIMEText(u'<a href=%s>Report Link</a>'%(allure_link), 'html'))
    try:
        server = smtplib.SMTP('mx.microchip.com', 25)
        server.ehlo()
        server.starttls()
        text = msg.as_string()
        server.sendmail(msg['From'], msg['To'].split(","), text)
        print('email sent')
        server.quit()
    except:
        print("SMTP server connection error, e-mail not sent")
    return True


