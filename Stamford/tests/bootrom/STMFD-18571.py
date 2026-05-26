from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18571 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.STMFD_18571_MGMT_EP
    def test_diag_eye_mgmt(self):  # ← 4 spaces indent
        '''
        TESTSTEPS:
        1. Run diag eye on unused lanes (0-7)
        2. Run diag eye on active lanes (8-15)
        3. Run diag eye on invalid lanes (>15)
        '''
        for interface, label in [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]:
            for lane in [0, 4, 7]:
                run_diag_eye_with_pexpect(interface, label, lane)
            for lane in [8, 10, 13, 15]:
                run_diag_eye_with_pexpect(interface, label, lane)
            for lane in [16, 20]:
                run_diag_eye_with_pexpect(interface, label, lane)




