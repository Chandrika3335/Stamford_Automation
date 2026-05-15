from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re

class TestSwitchtecEventsMGMT:

    @pytest.mark.sanity
    @pytest.mark.parametrize(
    "interface,label",
    [
        pytest.param(devpath, "devpath", id="devpath"),
        pytest.param(devindex, "devindex", id="devindex"),
        pytest.param(devaddress, "devaddress", id="devaddress"),
    ]
)
    def test_switchtec_events_twi(self, interface, label):

        output = velocity_cli_run(
            "events -a",
            interface,
            f"Check switchtec events via MGMT ({label})"
        )

        result = verify_events_output_full(
            output,
            f"Check switchtec events via MGMT ({label})"
        )

        if not result:
            pytest.fail(f"Events output validation failed for {label}.")
