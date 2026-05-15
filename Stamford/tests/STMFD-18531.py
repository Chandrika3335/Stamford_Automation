from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re

class Test_SWITCHTEC_GUI_TWI:
    '''Verify ncurses GUI display using switchtec CLI over TWI interface'''

    @pytest.mark.sanity
    def test_switchtec_gui_twi(self):
        '''
        1. Run the switchtec gui command using pexpect
        2. Validate the output contains all required labels and structure
        '''


        interface = i2cslaveaddress
        cmd = f"switchtec gui {interface}"
        output = capture_ncurses_gui(cmd, timeout=5)
        if output is None:
            pytest.fail("Failed to capture GUI output.")

        result = verify_gui_output_flexible(output)
        if not result:
            pytest.fail("GUI output did not match expected structure or content.")
