from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re


class Test_MFG_CLI_VERSION_TWI:
    '''This is MFG CLI version command using Velocity PCI-CLI commands using TWI interface'''

    @pytest.mark.sanity
    def test_cli_version(self):
        '''
        1.Connect the device using TWI 
        2.Verify the DUT info using velocity CLI info command. Ex: switchtec mfg info <device> [OPTIONS]
        3.DUT should give details of boot phase,chip serial number, kmsk version, bl2 secure version, main secure version, secure unlock version, customer ID, secure state, SPI clock rate,  I2c recovery timeout, I2c address, kmsk entry number
        4.Verify the step#1 at various phases , Ex: BL1, BL2, main FW phase
        '''

        interface = i2cslaveaddress
        output = ""
        output = velocity_cli_run(f"mfg version", interface, "Check Velocity CLI version")
        expected_version = "6.2"
        verify_version(expected_version, output, "Verify that the version output is matching")
