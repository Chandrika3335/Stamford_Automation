from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re

class Test_Uninitialized_State:
    """
    Test Case: STMFD-9215 - Default Mode
    Verify that by default the device is in uninitialized unsecure mode after programming valid images.
    """

    @pytest.mark.sanity
    def test_uninitialized_unsecure_state(self):
        """
        Steps:
        1. Take a fresh Stamford device.
        2. Program valid images (partition map, config, main FW, unsecure BL2) into SPI flash.
        3. Reboot the device.
        4. Execute 'switchtec mfg info <device-name>'.
        5. Verify 'Current Boot Phase' is 'Main Firmware' and 'Secure State' is 'UNINITIALIZED_UNSECURED'.
        """

        # Step 4: Execute info command (device name/interface from setup)
        interface = i2cslaveaddress  # Or use the correct device path as per your setup
        output = velocity_cli_run("mfg info", interface, "Execute info command")

        # Step 5: Verify output using helper function
        verify_info_command(output, "Check if device is in uninitialized unsecure state")

        # If helper function raises no error, test passes
