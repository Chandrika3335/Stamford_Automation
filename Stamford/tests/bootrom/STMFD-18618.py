from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18618 (TWI)
    #             STMFD-18619 (UART)
    # --------------------------------------------------
    @pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label",
        [
            pytest.param(i2cslaveaddress, "TWI",  id="STMFD-18618-TWI"),
            pytest.param(com_port,        "UART", id="STMFD-18619-UART"),
        ]
    )
    def test_log_dump_and_parse_mailbox(self, interface, label):
        '''
        TESTSTEPS:
        1. Connect to the device using TWI/UART interface
        2. Download switchtec logs: switchtec log-dump <device> switchtec_log.data
        3. Parse the logs: switchtec log-parse switchtec_log.data <log_def> -t APP -g GEN4 final.txt
        4. Verify log-parse completed without errors (ignore warnings)
        '''
        ensure_main_fw_with_valid_images(i2cslaveaddress, fw_version, "Ensure DUT is in Main FW with valid images")
        log_dir  = f"/home/stmfd/v05_00_20_35/external/etc/"
        log_data = f"/home/stmfd/mailbox_log.data"
        log_def  = f"/home/stmfd/v05_00_20_35/external/etc/mailbox_log.data"
        outtxt   = "log.txt"
        log_dump(interface, log_data, log_dir)
        output = log_parse(log_data, log_def, options="-t MAILBOX -g GEN4", outtxt=outtxt)
        verify_log_parse(output, f"Verify log-parse completed without errors via {label}")

