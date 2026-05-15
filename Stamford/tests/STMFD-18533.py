from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re


class Test_SWITCHTEC_BANDWIDTH_TWI:
    '''Verify bandwidth of all ports using switchtec CLI over UART'''

    @pytest.mark.sanity
    def test_switchtec_bandwidth_uart(self):
        '''
        1. Connect to the device using UART interface
        2. Run the switchtec bw command: switchtec bw <device>
        3. Validate the output for all partitions and ports
        '''
        interface = i2cslaveaddress

        output = velocity_cli_run("bw", interface, "Check switchtec bandwidth via UART")
        result = verify_bandwidth_output(output, "Check switchtec bandwidth via UART")
        if not result:
            pytest.fail("Bandwidth output did not match expected structure or content.")

