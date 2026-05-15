from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re

class Test_SWITCHTEC_EVENTS_TWI:
    '''Verify switchtec events command of the device from switchtec CLI using TWI interface'''

    @pytest.mark.sanity
    def test_switchtec_events_twi(self):
        '''
        1. Connect to the device using TWI interface
        2. Run the switchtec events command: switchtec events <device> -a
        3. Fully validate the output for all event sections and at least one event per section
        '''
        interface = i2cslaveaddress
        output = velocity_cli_run("events -a",interface, "Check switchtec events via TWI")
        result = verify_events_output_full(output, "Check switchtec events via TWI")
        if not result:
            pytest.fail("Events output did not match expected structure or content.")


