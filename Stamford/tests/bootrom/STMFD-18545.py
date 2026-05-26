from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18545 (TWI)
    #             STMFD-18570 (UART)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.parametrize(
        "interface, label",
        [
            pytest.param(i2cslaveaddress, "TWI",  id="STMFD-18545-TWI"),
            pytest.param(com_port,        "UART", id="STMFD-18570-UART"),
        ]
    )
    def test_diag_eye_twi_uart(self, interface, label):  # ← 4 spaces indent
        '''
        TESTSTEPS:
        1. Run diag eye on unused lanes (0-7)
        2. Run diag eye on active lanes (8-15)
        3. Run diag eye on invalid lanes (>15)
        '''
        for lane in [0, 3, 7]:
            run_diag_eye_with_pexpect(interface, label, lane)
        for lane in [8, 11, 13, 15]:
            run_diag_eye_with_pexpect(interface, label, lane)
        for lane in [16, 18]:
            run_diag_eye_with_pexpect(interface, label, lane)


