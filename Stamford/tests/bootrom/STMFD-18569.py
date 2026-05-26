from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time


class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18569 - MGMT-EP
    # --------------------------------------------------
    @pytest.mark.STMFD_18569_MGMT_EP
    def test_w2h_diag_mgmt(self):
        '''
        TESTSTEPS:
        1. Run W2H diag on unused lanes (0–7)
        2. Run W2H diag on active endpoint lanes (8–15)
        3. Run W2H diag on invalid lanes (>15)
        4. Verify expected behavior
        '''
        ensure_mgmt_ep_ready()
        mgmt_interfaces = [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]
        ensure_main_fw_with_valid_images(mgmt_interfaces, fw_version, "Ensure DUT is in Main FW with valid images")


        lanes_to_test = [0, 4, 7, 8, 10, 12, 15, 16, 20]

        for interface, label in mgmt_interfaces:
            for lane in lanes_to_test:
                run_diag_w2h_with_pexpect(
                    interface=interface,
                    label=label,
                    lane=lane
                )


