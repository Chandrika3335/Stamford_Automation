from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # --------------------------------------------------
    # Test Cases : STMFD-18629 (TWI)
    #              STMFD-18630 (UART)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18629",  id="STMFD-18629",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18630",  id="STMFD-18630", marks=pytest.mark.uart),
        ]
    )
    def test_fw_info(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        PRECONDITIONS:
        1. Bring up the device with all valid images

        TESTSTEPS:
        1. Connect to the device using TWI/UART interface
        2. Verify fw-info using velocity CLI command: velocitypci fw-info <device>
        3. Verify fw-info returns currently flashed firmware details
        '''
        log_step(1, f"Execute fw-info CLI command using {label} interface")
        output = velocity_fw_info(interface, f"Execute fw-info via {label}")

        log_step(2, f"Verify fw-info command returns currently flashed firmware details via {label}")
        verify_fw_info_active_versions(output, fw_version)

        log_step(3, f"FW-info command validation completed successfully via {label}")


