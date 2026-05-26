from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18635 (TWI)
    #             STMFD-18636 (UART)
    # --------------------------------------------------

    @pytest.mark.parametrize(
        "interface, label",
        [
            pytest.param(i2cslaveaddress, "TWI",  id="STMFD-18635-TWI"),
            pytest.param(com_port,        "UART", id="STMFD-18636-UART"),
        ]
    )
    def test_log_dump_and_parse_switchtec(self, interface, label):
        '''
        TESTSTEPS:
        1. Connect to the device using TWI/UART interface
        2. Download switchtec logs: switchtec log-dump <device> switchtec_log.data
        3. Parse the logs: switchtec log-parse switchtec_log.data <log_def> -t APP -g GEN4 final.txt
        4. Verify log-parse completed without errors (ignore warnings)
        '''
        ensure_main_fw_with_valid_images(interface, fw_version, "Ensure DUT is in Main FW with valid images")
        log_dir  = f"/home/stmfd/v05_00_20_35/external/etc/"
        log_data = f"/home/stmfd/switchtec_log.data"
        log_def  = f"/home/stmfd/v05_00_20_35/external/etc/osf_log_def.data"
        outtxt   = "final.txt"
        log_dump(interface, log_data, log_dir)
        output = log_parse(log_data, log_def, options="-t APP -g GEN4", outtxt=outtxt)
        verify_log_parse(output, f"Verify log-parse completed without errors via {label}")
        #parsed_content = read_file_content(outtxt)

