import pytest
from common.report import *
from common.logger import *
from pathlib import Path

# Using this file for creating required fixtures in future

def pytest_addoption(parser):
    parser.addoption("--mailto", action="store", default="None", help="Mention mail address")

mailids: str = None
setup_path: str = os.path.abspath(os.getcwd())+"/../hw_cfg.yaml"


def pytest_configure(config):
   global mailids
   mailids = config.getoption('--mailto')

def pytest_sessionfinish(session,exitstatus):
    '''calling report'''
    teardown_package(setup_path,mailids)

@pytest.fixture(scope="module", autouse=True)
def failure_tracking_fixture(request):
    '''
    if more number of failures, stop execution
    '''
    tests_failed_before_module = request.session.testsfailed
    if tests_failed_before_module >= 10:
        pytest.skip("More failures seen... Hence exiting")
    yield
    tests_failed_during_module = request.session.testsfailed - tests_failed_before_module


@pytest.fixture(scope="function", autouse=True)
def console_log(request):
    '''
    This is for test case name print in logs
    '''
    log_dir = Path("logs")
    print(log_dir)
    log_dir.mkdir(exist_ok=True)
    #test_name = request.node.nodeid.replace("/", "_").replace("::", "_")
    #print(request.node.originalname or request.node.name)
    import pdb; pdb.set_trace()
    test_name = f"{request.node.cls.__name__}-{request.node.name}" if request.node.cls else request.node.name
    log_file = log_dir / f"{test_name}.log"
    logger = msg(log_file)
    logger.info("############################")
    logger.info(request.node.name)
    yield logger
    logger.info("############################")
    logger.close()
