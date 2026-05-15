from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re


class Test_TEMP_TWI:
    '''Verify the temperature of the DUT using Velocity-CLI commands using TWI Interface'''

    @pytest.mark.sanity
    def test_switchtec_Temperature(self):
        '''
        1.Connect to the DUT using TWI interface
        2.Verify the temperature of the DUT using velocity CLI command. Ex:  switchtec temp <device>
        '''
        
        interface = i2cslaveaddress

        output = velocity_cli_run("temp", interface, "Check switchtec temperature")
        verify_temp_command(output)

