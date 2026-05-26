from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
  
class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18620 (MGMT)
    # --------------------------------------------------
    @pytest.mark.demo
    @pytest.mark.STMFD_18620_MGMT_EP
    def test_log_dump_and_parse_mailbox_mgmt(self):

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
        log_data = f"/home/stmfd/mialbox_log.data"
        log_def  = f"/home/stmfd/v05_00_20_35/external/etc/mailbox_log.data"
        outtxt   = "log.txt"
        log_dump(devpath, log_data, log_dir)
        output = log_parse(log_data, log_def, options="-t MAILBOX -g GEN4", outtxt=outtxt)
        verify_log_parse(output, "Verify log-parse completed without errors via MGMT")


