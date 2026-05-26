from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time


class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18632 (TWI)
    #             STMFD-18633 (UART)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18632", id="STMFD-18632",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18633", id="STMFD-18633",  marks=pytest.mark.uart),
        ]
    )
    def test_switchtec_test(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        PRECONDITIONS:
        1. Bring up the device with all valid images

        TESTSTEPS:
        1. Connect to the device using TWI/UART interface
        2. Verify the test option using switchtec CLI command: switchtec test <device>
        3. test command should return "test: success"
        '''

        log_step(1, f"Execute test CLI command using interface via {label} ")
        output = velocity_cli_run("test", interface, f"Execute switchtec test via {label}")

        log_step(2, f"Verify test interface is working successfully")
        verify_switchtec_test_success(output)


        log_step(3, f"Switchtec test command passed successfully via {label}")


