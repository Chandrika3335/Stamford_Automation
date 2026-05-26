from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
         
class TestBootROM:




    # --------------------------------------------------
    # Test Case : STMFD-18626 (TWI)
    #             STMFD-18627 (UART)
    # --------------------------------------------------
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18626",  id="STMFD-18626",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18627",  id="STMFD-18627",  marks=pytest.mark.uart),
        ]
    )
    def test_fw_read(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        TESTSTEPS:
        1. Bring up the device with all valid images
        2. Connect to device using TWI/UART interface
        3. Verify fw-read using switchtec command with options -c, -d, -b, -y
        '''
        ensure_main_fw_with_valid_images(interface, fw_version, "Ensure DUT is in Main FW with valid images")

        for option in ["-c", "-d", "-b", "-y"]:
            output = velocity_cli_run(f"fw-read {option}", interface, f"Execute fw-read {option} via {label}")
            verify_fw_read(output, fw_version, option, f"Verify fw-read {option} version matches via {label}")


