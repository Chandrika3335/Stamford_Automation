from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time


class TestBootROM:
    # --------------------------------------------------
    # Test Case : STMFD-18469
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.STMFD_18469
    def test_cli_version(self):
        allure.dynamic.title("STMFD-18469")
        '''
        PRECONDITIONS:
        1. Velocity CLI is updated to the latest version

        TESTSTEPS:
        1.Connect to the device using TWI interface
        2.Verify the velocity-cli tool version using "switchtec mfg -version" command.
        3.Version should match with the updated velocity-cli version details
        '''
        log_step(1, f"Execute velocity CLI version command using TWI interface")
        output = velocity_cli_run("mfg version", i2cslaveaddress, "Check Velocity CLI version")

        log_step(2, f"Verify version output matches expected CLI version")
        verify_version(cliversion, output, "Verify that the version output is matching")

        log_pass(f"Velocity CLI version matched expected version: {cliversion}")

