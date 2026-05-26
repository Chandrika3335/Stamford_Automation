from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # ----------------------------------------------------
    # Test Case : TWI / UART GUI
    # ----------------------------------------------------
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18531", id="STMFD-18531",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18588", id="STMFD-18588",  marks=pytest.mark.uart),
        ]
    )
    def test_gui_twi_uart(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        """
        TESTSTEPS:
        1. Launch velocitypci GUI using interface
        2. Verify GUI renders with link information
        3. Exit GUI using 'q'
        """
        capture_ncurses_gui(
            interface=interface,
            label=label
        )



 
