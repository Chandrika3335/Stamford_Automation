
from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re

class Test_FW_INFO_TWI:
    '''Verify fw-info of the device from switchtec CLI using TWI interface'''


    @pytest.mark.sanity
    def test_fw_info_twi(self):
        
        '''
        1.Connect to the device using TWI interface
        2.Verify the fw-read option using switchtec CLI commands. Ex: switchtec fw-info <device>
        3.fw-info command should return the currently flashed firmware details
        '''
        
        interface = i2cslaveaddress
        expected_version = "05.00.20.34"
        output = velocity_cli_run("fw-info", interface, "Execute fw-info Switchtec CLI command")
        verify_fw_info_active_versions(output, expected_version)

