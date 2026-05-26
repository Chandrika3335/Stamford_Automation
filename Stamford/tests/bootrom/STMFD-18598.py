from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # ------------------------------------------------------
    # Testcase - STMFD-18598
    # ------------------------------------------------------
    @pytest.mark.STMFD_18598_MGMT_EP
    def test_gas_dump_mgmt(self):

        #TESTSTEPS:
        #1. Run GAS dump using Management Endpoint
        #2. Wait for dump output
        #3. Terminate command using Ctrl+C
        #4. Verify dump output

        ensure_mgmt_ep_ready()
        mgmt_interfaces = [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]

        for interface, label in mgmt_interfaces:
            gas_dump_verify(
                interface=interface,
                label=label
            )

