from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # ----------------------------------------------------
    # Test Case : STMFD-18675-MGMT-EP
    # -----------------------------------------------------
    @pytest.mark.demo
    @pytest.mark.sanity
    @pytest.mark.STMFD_18675_MGMT_EP
    def test_switchtec_Temperature_mgmt(self):
        allure.dynamic.title("STMFD-18675")
        '''
        PRECONDITIONS:
        1. Bring up the device with all valid images

        TESTSTEPS:
        1.Connect to the DUT using Management End Point interface
        2.Verify the temperature of the DUT using velocity CLI command: switchtec temp <device>
        '''

        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        mgmt_interface = ensure_mgmt_ep_ready()

        log_step(2, "Verify the device is loaded with valid firmware images using Management Endpoint")
        ensure_main_fw_with_valid_images(
            mgmt_interface,
            fw_version,
            "Ensure Main FW with valid images before temperature check via MGMT"
        )

        log_step(3, "Execute temperature CLI command using Management Endpoint")
        output = velocity_temp(
            mgmt_interface,
            "Check switchtec temperature via MGMT"
        )

        log_step(4, "Verify temperature output via MGMT")
        verify_temp_command(output)

        log_step(5, "Temperature command validation completed successfully via MGMT")


