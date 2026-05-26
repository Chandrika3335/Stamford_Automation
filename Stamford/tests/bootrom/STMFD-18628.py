from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time

class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18628 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.STMFD_18628_MGMT_EP
    def test_fw_read_mgmt(self):
        '''
        TESTSTEPS:
        1. Connect to device using Management End Point interface
        2. Verify fw-read using switchtec command with options -c, -d, -b, -y
        '''
        ensure_mgmt_ep_ready()
        ensure_main_fw_with_valid_images(devpath, fw_version, "Ensure DUT is in Main FW with valid images")
        for option in ["-c", "-d", "-b", "-y"]:
            output = velocity_cli_run(f"fw-read {option}", devpath, f"Execute fw-read {option} via MGMT")
            verify_fw_read(output, fw_version, option, f"Verify fw-read {option} via MGMT")


