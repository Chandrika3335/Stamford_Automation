from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:



    # ----------------------------------------------------
    # Test Case : STMFD - 18543 (TWI)
    #             STMFD - 18597 (UART)
    # ----------------------------------------------------
    @pytest.mark.parametrize(
        "interface, label",
        [
            pytest.param(i2cslaveaddress, "TWI",  id="STMFD-18543-TWI",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", id="STMFD-18597-UART", marks=pytest.mark.uart),
        ]
    )
    def test_gas_dump_twi_uart(self, interface, label):

        TESTSTEPS:
        #1. Run GAS dump using TWI/UART interface
        #2. Wait for dump output
        #3. Terminate command using Ctrl+C
        #4. Verify dump output

        gas_dump_verify(
            interface=interface,
            label=label
        )

