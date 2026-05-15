from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re


class Test_TEMP_UART:
    '''Verify the temperature of the DUT using Velocity-CLI commands using UART interface'''

    @pytest.mark.sanity
    def test_switchtec_Temperature(self):
        '''
        1.Connect to the DUT using UART interface
        2.Verify the temperature of the DUT using velocity CLI command. Ex:  switchtec temp <device>
        '''

        interface = com_port

        output = velocity_cli_run("temp", interface, "Check switchtec temperature")
        verify_temp_command(output)

