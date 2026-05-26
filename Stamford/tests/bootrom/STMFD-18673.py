from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:


    # --------------------------------------------------
    # Test Case : STMFD-18673 (TWI)
    #             STMFD-18674 (UART)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18673", id="STMFD-18673",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18674", id="STMFD-18674", marks=pytest.mark.uart),
        ]
    )
    def test_switchtec_Temperature(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        PRECONDITIONS:
        1. Bring up the device with all valid images

        TESTSTEPS:
        1. Connect to the DUT using TWI/UART interface
        2. Verify the temperature of the DUT using velocity CLI command: velocitypci temp <device>
        '''
        log_step(1, "Verify the device is loaded with valid firmware images")
        ensure_main_fw_with_valid_images(i2cslaveaddress,fw_version,"Ensure Main FW with valid images before temperature test")

        log_step(2, f"Execute temperature CLI command using {label} interface")
        output = velocity_temp(interface,f"Check switchtec temperature via {label}")

        log_step(3, f"Verify temperature output via {label}")
        verify_temp_command(output)

        log_step(4, f"Temperature command validation completed successfully via {label}")

