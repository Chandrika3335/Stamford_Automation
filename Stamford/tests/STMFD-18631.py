from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import pytest

class Test_FW_INFO_MGMT:

    @pytest.mark.sanity
    @pytest.mark.parametrize(
        "interface,label",
        [
            pytest.param(devpath, "devpath", id="devpath"),
            pytest.param(devindex, "devindex", id="devindex"),
            pytest.param(devaddress, "devaddress", id="devaddress"),
        ]
    )
    def test_fw_info_mgmt(self, interface, label):

        expected_version = "05.00.20.34"

        output = velocity_cli_run("fw-info",interface,f"Execute fw-info via MGMT ({label})")

        result = verify_fw_info_active_versions(output, expected_version)

        if not result:
            pytest.fail(f"fw-info validation failed for {label}")
