from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time


class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18470 (TWI)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.STMFD_18470
    def test_ping(self):
        allure.dynamic.title("STMFD-18470")
        '''
        PRECONDITIONS:
        1. Update the velocity-cli with latest version
        2. Bring up the device with all valid images

        TESTSTEPS:
        1.Connect to the device using TWI interface
        2.Ping the DUT using "switchtec mfg ping " command in BL1,BL2 and after loading main FW image. Ex : switchtec mfg ping /dev/i2c-3@0x58
        3.Ping should give the details of DUT boot phase ,FW version, SPI frequency and strap status of  SPI QUAD MODE , INLINE ECC MODE ,WATCHDOG, TWI RECOVERY ADDRESS BIT0, TWI RECOVERY ADDRESS BIT1, SECURE BOOT DRY RUN, PE MODE, MEMBIST,MEMBIST CPU RESET
        '''

        log_step(1, "Verify the device is loaded with valid firmware images using fw-info cli command")
        ensure_main_fw_with_valid_images(i2cslaveaddress, fw_version, "Ensure DUT is in Main FW with valid images")


        log_step(2, "Execute mfg ping cli command using interface via {label}")
        output = velocity_cli_run("mfg ping", i2cslaveaddress, "Execute Ping Switchtec CLI command via TWI")

        log_step(3, "Verify the ping command successfully returns all the details")
        verify_ping_command(output, "Check if ping is successful")

        log_step(4, "Mfg ping command validation completed successfully via TWI")


