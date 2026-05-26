from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

        # --------------------------------------------------
    # Test Case : STMFD-18596 (MGMT‑EP Latency)
    # --------------------------------------------------
    @pytest.mark.demo
    @pytest.mark.STMFD_18596_MGMT_EP
    def test_latency_mgmt(self):
        allure.dynamic.title("STMFD-18596")
        '''
        TESTSTEPS:
        1. Bring up the DUT with valid images
        2. Connect using Management End Point interface
        3. Execute switchtec latency command
        4. Verify Min/Max latency values
        '''
        ensure_mgmt_ep_ready()
        # Management endpoint interfaces
        mgmt_interfaces = [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]

        # Latency cases (same as UART/TWI)
        latency_cases = [
            {"egress": 6, "time": 50, "ingress": None},
            {"egress": 4, "time": 20, "ingress": None},
            {"egress": 7, "time": 10, "ingress": None},
            {"egress": 7, "time": 10, "ingress": 4},
            {"egress": 5, "time": 10, "ingress": 6},
        ]

        for interface, label in mgmt_interfaces:
            for case in latency_cases:
                run_and_verify_latency(
                    interface=interface,
                    label=label,
                    egress=case["egress"],
                    measure_time=case["time"],
                    ingress=case["ingress"]
                )

