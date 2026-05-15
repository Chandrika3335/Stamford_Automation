#import os
#import sys
#import time
#import pytest
#from pathlib import Path
#
#from common.logger import *
#from common.serial_connection import *
#from common.report import *
##from Stamford.common_utils.precondition_utils import ensure_rpyc_server_ready, is_device_accessible, find_accessible_mgmt_device
#from Stamford.common_utils.precondition_utils import ensure_setup_alive
#
#
#@pytest.fixture(autouse=True)
#def check_setup_health_before_each_test():
#    ensure_setup_alive()
#    yield
#
#
#@pytest.fixture(autouse=True)
#def gap_between_tests():
#    yield
#    time.sleep(5)
#
#
## Using this file for creating required fixtures in future
#def pytest_addoption(parser):
#    parser.addoption("--mailto", action="store", default="None", help="Mention mail address")
#
#
#
##@pytest.fixture(autouse=True)
##def check_setup_health_before_each_test(request):
##    ensure_rpyc_server_ready()
#
##    test_name = request.node.name.lower()
#
##    if "_mgmt" in test_name:
##        if not find_accessible_mgmt_device():
##            pytest.skip("No accessible MGMT endpoint found. Skipping MGMT testcase.")
##        yield
##        return
##
##    if not is_device_accessible(i2cslaveaddress):
##        pytest.fail("TWI interface is not accessible. Setup recovery/reboot required.")
#
##    yield
#
#
##@pytest.fixture(autouse=True)
##def gap_between_tests():
##    yield
##    time.sleep(5)
#
#
##def pytest_addoption(parser):
##    parser.addoption("--mailto", action="store", default="None", help="Mention mail address")
#
#mailids: str = None
#setup_path: str = os.path.abspath(os.getcwd()) + "/../setup.yaml"
#
#
#def pytest_configure(config):
#    global mailids
#    mailids = config.getoption('--mailto')
#
#
#def pytest_sessionfinish(session, exitstatus):
#    '''calling report'''
#    teardown_package(setup_path, mailids)
#
#
#@pytest.fixture(scope="module", autouse=True)
#def failure_tracking_fixture(request):
#    # if more number of failures, stop execution
#    tests_failed_before_module = request.session.testsfailed
#    if tests_failed_before_module >= 1000:
#        pytest.skip("More failures seen... Hence exiting")
#    yield
#    tests_failed_during_module = request.session.testsfailed - tests_failed_before_module
#
#
## @pytest.fixture(scope="session")
## def DUT():
##     '''
##     This is for testing purpose only
##     '''
##     conn = SerialConnection("/dev/ttyACM0")
##     conn.connect()
##     yield conn
##     conn.close()
#
#
#@pytest.fixture(scope="function", autouse=True)
#def console_log(request):
#    # This is for test case name print in logs
#    log_dir = Path("logs")
#    print(log_dir)
#    log_dir.mkdir(exist_ok=True)
#
#    test_name = request.node.nodeid.replace("/", "_").replace("::", "_")
#    print(request.node.originalname or request.node.name)
#
#    test_name = f"{request.node.cls.__name__}-{request.node.name}" if request.node.cls else request.node.name
#    log_file = log_dir / f"{test_name}.log"
#
#    logger = msg(log_file)
#    logger.info("############################")
#    logger.info(request.node.name)
#
#    yield logger
#
#    logger.info("############################")
#    logger.close()
#    logger.info(sys._getframe(2).f_code.co_name)
#
#
##@pytest.fixture(scope="function", autouse=True)
##def console_log(request):
##    log_dir = Path("logs")
##    log_dir.mkdir(exist_ok=True)
#
##    test_name = f"{request.node.cls.__name__}-{request.node.name}" if request.node.cls else request.node.name
##    log_file = log_dir / f"{test_name}.log"
#
##    logger = msg(log_file)
##    logger.info("############################")
##    logger.info(request.node.name)
#
##    yield logger
#
##    logger.info("############################")
##    logger.close()



























#import os
#import sys
#import time
#import pytest
#from pathlib import Path
#
#from common.logger import *
#from common.serial_connection import *
#from common.report import *
#from Stamford.common_utils.precondition_utils import ensure_setup_alive
#
#
#@pytest.fixture(autouse=True)
#def check_setup_health_before_each_test():
#    ensure_setup_alive()
#    yield
#
#
#@pytest.fixture(autouse=True)
#def gap_between_tests():
#    yield
#    time.sleep(5)
#
#
## Using this file for creating required fixtures in future
#def pytest_addoption(parser):
#    parser.addoption("--mailto", action="store", default="None", help="Mention mail address")
#
#
#mailids: str = None
#setup_path: str = os.path.abspath(os.getcwd()) + "/../setup.yaml"
#
#
#def pytest_configure(config):
#    global mailids
#    mailids = config.getoption('--mailto')
#
#
#def pytest_sessionfinish(session, exitstatus):
#    '''calling report'''
#    teardown_package(setup_path, mailids)
#
#
#@pytest.fixture(scope="module", autouse=True)
#def failure_tracking_fixture(request):
#    # if more number of failures, stop execution
#    tests_failed_before_module = request.session.testsfailed
#    if tests_failed_before_module >= 1000:
#        pytest.skip("More failures seen... Hence exiting")
#    yield
#    tests_failed_during_module = request.session.testsfailed - tests_failed_before_module
#
#
## @pytest.fixture(scope="session")
## def DUT():
##     '''
##     This is for testing purpose only
##     '''
##     conn = SerialConnection("/dev/ttyACM0")
##     conn.connect()
##     yield conn
##     conn.close()
#
#
#@pytest.fixture(scope="function", autouse=True)
#def console_log(request):
#    # This is for test case name print in logs
#    log_dir = Path("logs")
#    print(log_dir)
#    log_dir.mkdir(exist_ok=True)
#
#    test_name = request.node.nodeid.replace("/", "_").replace("::", "_")
#    print(request.node.originalname or request.node.name)
#
#    test_name = f"{request.node.cls.__name__}-{request.node.name}" if request.node.cls else request.node.name
#    log_file = log_dir / f"{test_name}.log"
#
#    logger = msg(log_file)
#    logger.info("############################")
#    logger.info(request.node.name)
#
#    yield logger
#
#    logger.info("############################")
#    logger.close()
#    logger.info(sys._getframe(2).f_code.co_name)








#import os
#import sys
#import time
#import pytest
#from pathlib import Path
#
#from common.logger import *
#from common.serial_connection import *
#from common.report import *
#
#
#@pytest.fixture(autouse=True)
#def gap_between_tests():
#    yield
#    time.sleep(5)
#
#
## Using this file for creating required fixtures in future
#def pytest_addoption(parser):
#    parser.addoption("--mailto", action="store", default="None", help="Mention mail address")
#
#
#mailids: str = None
#setup_path: str = os.path.abspath(os.getcwd()) + "/../setup.yaml"
#
#
#def pytest_configure(config):
#    global mailids
#    mailids = config.getoption('--mailto')
#
#
#def pytest_sessionfinish(session, exitstatus):
#    '''calling report'''
#    teardown_package(setup_path, mailids)
#
#
#@pytest.fixture(scope="module", autouse=True)
#def failure_tracking_fixture(request):
#    # if more number of failures, stop execution
#    tests_failed_before_module = request.session.testsfailed
#    if tests_failed_before_module >= 1000:
#        pytest.skip("More failures seen... Hence exiting")
#    yield
#    tests_failed_during_module = request.session.testsfailed - tests_failed_before_module
#
#
#@pytest.fixture(scope="function", autouse=True)
#def console_log(request):
#    # This is for test case name print in logs
#    log_dir = Path("logs")
#    print(log_dir)
#    log_dir.mkdir(exist_ok=True)
#
#    test_name = request.node.nodeid.replace("/", "_").replace("::", "_")
#    print(request.node.originalname or request.node.name)
#
#    test_name = f"{request.node.cls.__name__}-{request.node.name}" if request.node.cls else request.node.name
#    log_file = log_dir / f"{test_name}.log"
#
#    logger = msg(log_file)
#    logger.info("############################")
#    logger.info(request.node.name)
#
#    yield logger
#
#    logger.info("############################")
#    logger.close()
#    logger.info(sys._getframe(2).f_code.co_name)



import os
import sys
import time
import pytest
import builtins
from pathlib import Path

from common.logger import *
from common.logger import get_logger
from common.serial_connection import *
from common.report import *


@pytest.fixture(autouse=True)
def gap_between_tests():
    yield
    time.sleep(5)


# --------------------------------------------------
# Pytest command line options
# --------------------------------------------------
def pytest_addoption(parser):
    parser.addoption(
        "--mailto",
        action="store",
        default="None",
        help="Mention mail address"
    )


# --------------------------------------------------
# Mail / setup path
# --------------------------------------------------
mailids: str = None
setup_path: str = os.path.abspath(os.getcwd()) + "/../setup.yaml"


#def pytest_configure(config):
#    global mailids
#    mailids = config.getoption("--mailto")

#    if mailids == "None":
#        mailids = "chandrika.tammineni@microchip.com"



def pytest_configure(config):
    global mailids

    default_mailids = [
            "chandrika.tammineni@microchip.com"
            "rajini.koneru@microchip.com",
            "divyaratna.rathore@microchip.com",
            "dinesh.veeramreddy@microchip.com",
            "kirankumar.narisetti@microchip.com",
            "saikiran.chaganti@microchip.com",
            "Hari.Mulpuri@microchip.com"
    ]

    mailids = config.getoption("--mailto")

    if mailids is None or mailids == "None":
        mailids = default_mailids
    elif str(mailids).lower() in ["none", "no", "false", "skip"]:
        mailids = None


# --------------------------------------------------
# Generate report and send email
# --------------------------------------------------
def pytest_sessionfinish(session, exitstatus):
    '''calling report'''
    session.config.allure_report_url = teardown_package(setup_path, mailids)


# --------------------------------------------------
# Print Allure report URL in terminal
# --------------------------------------------------
def pytest_terminal_summary(terminalreporter, exitstatus, config):
    report_url = getattr(config, "allure_report_url", None)

    if report_url:
        terminalreporter.write_sep("=", "ALLURE REPORT", bold=True)
        terminalreporter.write_line(
            f"\nReport URL: \033[4m{report_url}\033[0m\n",
            green=True,
            bold=True
        )
    else:
        terminalreporter.write_sep("=", "ALLURE REPORT")
        terminalreporter.write_line(
            "Report URL: Report not Generated\n",
            red=True,
            bold=True
        )


# --------------------------------------------------
# Failure tracking
# --------------------------------------------------
@pytest.fixture(scope="module", autouse=True)
def failure_tracking_fixture(request):
    # if more number of failures, stop execution
    tests_failed_before_module = request.session.testsfailed

    if tests_failed_before_module >= 1000:
        pytest.skip("More failures seen... Hence exiting")

    yield

    tests_failed_during_module = request.session.testsfailed - tests_failed_before_module


# --------------------------------------------------
# Per-test logging
# --------------------------------------------------
@pytest.fixture(scope="function", autouse=True)
def console_log(request):
    # This is for test case name print in logs
    log_dir = Path("logs")
    print(log_dir)
    log_dir.mkdir(exist_ok=True)

    test_name = request.node.nodeid.replace("/", "_").replace("::", "_")
    print(request.node.originalname or request.node.name)

    test_name = f"{request.node.cls.__name__}-{request.node.name}" if request.node.cls else request.node.name
    log_file = log_dir / f"{test_name}.log"

    logger = msg(log_file)
    builtins.msg = get_logger()

    logger.info("############################")
    logger.info(request.node.name)

    yield logger

    logger.info("############################")
    logger.close()




















