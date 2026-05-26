from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time


class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18637 (MGMT)
    # --------------------------------------------------
    @pytest.mark.STMFD_18637_MGMT_EP
    def test_log_dump_and_parse_switchtec_mgmt(self):
        '''
        TESTSTEPS:
        1. Connect to the device using Management End Point interface
        2. Download switchtec logs
        3. Parse the logs
        4. Verify log-parse completed without errors
        '''
        ensure_mgmt_ep_ready()
        ensure_main_fw_with_valid_images(devpath, fw_version, "Ensure DUT is in Main FW with valid images")
        log_dir  = f"/home/stmfd/v05_00_20_35/external/etc/"
        log_data = f"/home/stmfd/switchtec_log.data"
        log_def  = f"/home/stmfd/v05_00_20_35/external/etc/osf_log_def.data"
        outtxt   = "final.txt"
        log_dump(devpath, log_data, log_dir)
        output = log_parse(log_data, log_def, options="-t APP -g GEN4", outtxt=outtxt)
        verify_log_parse(output, "Verify log-parse completed without errors via MGMT")





