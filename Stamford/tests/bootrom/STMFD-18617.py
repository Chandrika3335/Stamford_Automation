from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18617 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.STMFD_18617_MGMT_EP
    def test_ping_mgmt(self):
        allure.dynamic.title("STMFD-18617")
        '''
        PRECONDITIONS:
        1. Update the velocity-cli with latest version
        2. Bring up the device with all valid images

        TESTSTEPS:
        1.Connect to the device using management end point interface
        2.Ping the DUT using "switchtec mfg ping " command in BL2 and after loading main FW image. Ex : switchtec mfg ping /dev/switchtec0
        3.Ping should give the details of DUT boot phase ,FW version, SPI frequency and strap status of  SPI QUAD MODE , INLINE ECC MODE ,WATCHDOG, TWI RECOVERY ADDRESS BIT0, TWI RECOVERY ADDRESS BIT1, SECURE BOOT DRY RUN, PE MODE, MEMBIST,MEMBIST CPU RESET
        '''

        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        mgmt_interface = ensure_mgmt_ep_ready()


        log_step(2, "Verify the device is loaded with valid firmware images using info cli commands")
        ensure_main_fw_with_valid_images(mgmt_interface,fw_version,"Ensure DUT is in Main FW with valid images")

        for interface, label in [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]:


            log_step(3, f"Execute mfg ping cli command using via {label}")
            output = velocity_cli_run("mfg ping", interface, f"Execute Ping Switchtec CLI command via {label}")


            log_step(4, f"Verify the mfg ping command successfully returns all the details via {label}")
            verify_ping_command(output, f"Check if ping is successful via {label}")

            log_step(5, f"Mfg ping command validation completed successfully via {label}")



