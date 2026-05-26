from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time


class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18634 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.STMFD_18634_MGMT_EP
    def test_switchtec_test_mgmt(self):
        allure.dynamic.title("STMFD-18634")
        '''
        PRECONDITIONS:
        1. Bring up the device with all valid images

        TESTSTEPS:
        1. Connect to the device using Management End Point interface
        2. Verify the test option using switchtec CLI command: switchtec test <device>
        3. test command should return "test: success"
        '''
        log_step(1, f"Verify the management endpoint device is enumerated and accessible")
        mgmt_interface = ensure_mgmt_ep_ready()

        for interface, label in [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]:

            log_step(2, f"Execute test CLI command using {label}")
            output = velocity_cli_run("test", interface, f"Execute switchtec test via {label}")

            log_step(3, f"Verify test command returned success via {label}")
            verify_switchtec_test_success(output)

            log_step(4, f"Switchtec test command passed successfully via {label}")





