from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re

class Test_SWITCHTEC_TEST_TWI:
    '''Verify switchtec test of the device from switchtec CLI using TWI interface'''

    @pytest.mark.sanity
    def test_switchtec_test_twi(self):
        '''
        1. Connect to the device using TWI interface
        2. Verify the test option using switchtec CLI commands. Ex: switchtec test <device>
        3. test command should return "test: success" if the interface is working
        '''
        interface = i2cslaveaddress  # Use your dynamic TWI device variable here
        output = velocity_cli_run("test", interface)
        verify_switchtec_test_success(output)

