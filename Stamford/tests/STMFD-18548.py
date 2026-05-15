import pytest
from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re

class Test_MFG_SECURE_VERSION_TWI:
    '''Verify secure version of the device from switchtec CLI using TWI interface'''

    @pytest.mark.sanity
    def test_secure_version_twi(self):
        '''
        1. Connect the device using TWI
        2. Run: switchtec mfg info <device> and parse secure version fields
        3. Run: switchtec mfg secure-version-get <device> and parse fields
        4. Compare both outputs; pass only if all fields match
        '''
        interface = i2cslaveaddress  # from your config/global

        # Step 1: Get info fields
        info_output = velocity_cli_run("mfg info", interface, "MFG_INFO")
        info_fields = parse_secure_version_fields(info_output)

        # Step 2: Get secure-version-get fields
        secver_output = velocity_cli_run("mfg secure-version-get", interface, "MFG_SECURE_VERSION")
        secver_fields = parse_secure_version_fields(secver_output)

        # Step 3: Compare
        result = compare_secure_version_dicts(info_fields, secver_fields, "Check secure version via TWI")
        if not result:
            pytest.fail("One or more secure version fields do not match between mfg info and secure-version-get output.")

