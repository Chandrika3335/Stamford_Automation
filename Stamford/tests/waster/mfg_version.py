from Stamford.common_utils.stamford_common import velocity_cli_run
import re

class TestVelocityCLI:
    @pytest.mark.sanity
    def test_cli_version(self):
        output = velocity_cli_run("mfg -version", "Check Velocity CLI version")
        expected_version = "6.1"

        for line in output.splitlines():
            if "switchtec cli version" in line.lower():
                cli_version = line.strip().split()[-]
                print(f"Detected Velocity-CLI version: {cli_version}")
                if cli_version == expected_version:
                    print("Velocity-CLI version matched. Test PASSED")
                else:
                    print(f"Velocity-CLI version mismatch! Expected {expected_version}, found {cli_version}")

