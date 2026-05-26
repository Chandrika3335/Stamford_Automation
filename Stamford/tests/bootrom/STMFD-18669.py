from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18669 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.STMFD_18669_MGMT_EP
    def test_info_mgmt(self):
        allure.dynamic.title("STMFD-18669")
        '''
        PRECONDITIONS:
        1. Load all the valid images into the DUT

        TESTSTEPS:
        1.Connect the device using Management End point
        2.Verify the DUT info using velocity CLI info command. Ex: switchtec mfg info <device> [OPTIONS]
        3.DUT should give details of boot phase,chip serial number, kmsk version,bl2 secure version,main secure version, secure unlock version , customer ID, secure state, SPI clock rate,  I2c recovery timeout , I2c address , kmsk entry number
        4.Verify the step#1 at various phases , Ex:  BL1, BL2 ,main FW phase
        '''

        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        mgmt_interface = ensure_mgmt_ep_ready()

        #for interface, label in [
        #    (devpath,    "MGMT-devpath"),
        #    (devindex,   "MGMT-devindex"),
        #    (devaddress, "MGMT-devaddress"),
        #]:

        log_step(2, "Verify the device is loaded with valid firmware images using info cli commands")
        ensure_main_fw_with_valid_images(mgmt_interface, fw_version, "Ensure DUT is in Main FW with valid images")


        for interface, label in [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]:



            log_step(3, "Execute mfg info cli command using interface")
            output = velocity_cli_run("mfg info", interface, f"Execute mfg info command via {label}")


            log_step(4, "Verify the mfg info command returns all the details successfully")
            verify_info_command(output, f"Check if info command is successful via {label}")

            log_step(5, f"Mfg info command validation completed successfully via {label}")


