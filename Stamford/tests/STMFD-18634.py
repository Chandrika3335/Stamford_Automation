from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import pytest


class Test_SWITCHTEC_TEST_MGMT:
    '''Verify switchtec test command using Management Endpoint interfaces'''

    @pytest.mark.sanity
    @pytest.mark.parametrize(
        "interface,label",
        [
            pytest.param(devpath, "devpath", id="devpath"),
            pytest.param(devindex, "devindex", id="devindex"),
            pytest.param(devaddress, "devaddress", id="devaddress"),
        ]
    )
    def test_switchtec_test_mgmt(self, interface, label):
        '''
        1. Connect using Management interface (path/index/address)
        2. Run: switchtec test <interface>
        3. Validate output contains "test: success"
        '''

        output = velocity_cli_run("test",interface,f"Verify switchtec test via MGMT ({label})")

        result = verify_switchtec_test_success(output)

        if not result:
            pytest.fail(f"switchtec test failed for {label}")
