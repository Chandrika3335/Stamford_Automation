from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # ----------------------------------------------------
    # Test Case : MGMT EP GUI
    # ----------------------------------------------------
    @pytest.mark.STMFD_18589_MGMT_EP
    def test_gui_mgmt(self):
        """
        TESTSTEPS:
        1. Launch velocitypci GUI using Management Endpoint
        2. Verify GUI renders with link information
        3. Exit GUI using 'q'
        """
        ensure_mgmt_ep_ready()
        mgmt_interfaces = [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]

        for interface, label in mgmt_interfaces:
            capture_ncurses_gui(
                interface=interface,
                label=label
            )


