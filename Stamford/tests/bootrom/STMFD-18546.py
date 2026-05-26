from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18546 (TWI)
    #             STMFD-18568 (UART)
    # --------------------------------------------------
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18546",  id="STMFD-18546", marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18568",  id="STMFD-18568", marks=pytest.mark.uart),
        ]
    )
    def test_w2h_diag_twi_uart(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        TESTSTEPS:
        1. Run W2H diag on unused lanes (0–7)
        2. Run W2H diag on active endpoint lanes (8–15)
        3. Run W2H diag on invalid lanes (>15)
        4. Verify expected behavior for each case
        '''
        ensure_main_fw_with_valid_images(interface, fw_version, "Ensure DUT is in Main FW with valid images")

        lanes_to_test = [0, 3, 7, 8, 11, 12, 15, 16, 18]

        for lane in lanes_to_test:
            run_diag_w2h_with_pexpect(
                interface=interface,
                label=label,
                lane=lane
            )

