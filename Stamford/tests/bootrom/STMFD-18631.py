from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time


class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18631 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.STMFD_18631_MGMT_EP
    def test_fw_info_mgmt(self):
        allure.dynamic.title("STMFD-18631")
        '''
        PRECONDITIONS:
        1. Bring up the device with all valid images

        TESTSTEPS:
        1. Connect to the device using Management End Point interface
        2. Verify fw-info using velocity CLI command: velocitypci fw-info <device>
        3. Verify fw-info returns currently flashed firmware details
        '''
        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        mgmt_interface = ensure_mgmt_ep_ready()

        log_step(2, "Verify the device is loaded with valid firmware images using Management Endpoint")
        ensure_main_fw_with_valid_images(mgmt_interface,fw_version,"Ensure DUT is in Main FW with valid images via MGMT")

        log_step(3, "Execute fw-info CLI command using Management Endpoint")
        output = velocity_fw_info(mgmt_interface,"Execute fw-info via MGMT")

        log_step(4, "Verify fw-info output returns currently flashed firmware details via MGMT")
        verify_fw_info_active_versions(output, fw_version)

        log_step(5, "FW-info command validation completed successfully via MGMT")


