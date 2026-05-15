from Stamford.common_utils.stamford_common import *
import pytest
import time


class Test_Hard_Reset_TWI:
    '''Verify hard-reset using Velocity CLI via TWI Interface'''

    @pytest.mark.sanity
    def test_switchtec_hard_reset(self):

        interface = i2cslaveaddress  # already used inside velocity_cli_run

        # -------- Ping Before Reset --------
        print("Ping before hard reset")
        ping_before = velocity_cli_run("mfg ping", "Ping Before Reset")
        verify_ping_command(ping_before, "Verify ping before reset")

        # Extract boot phase before reset
        result_before = {}
        for line in ping_before.splitlines():
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            result_before[key.strip()] = value.strip()
        phase_before = result_before.get("Current Boot Phase")
        print("Boot Phase before reset:", phase_before)

        # -------- Execute Hard Reset --------
        print("Execute hard reset")
        # <<< FIX: only two arguments now >>>
        reset_output = velocity_cli_run("hard-reset --yes", "Execute hard reset")
        verify_hard_reset_command(reset_output)

        time.sleep(5)

        # -------- Ping After Reset --------
        print("Ping after hard reset")
        ping_after = velocity_cli_run("mfg ping", "Ping after Reset")
        verify_ping_command(ping_after, "Verify ping after reset")

        # Extract boot phase after reset
        result_after = {}
        for line in ping_after.splitlines():
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            result_after[key.strip()] = value.strip()
        phase_after = result_after.get("Current Boot Phase")
        print("Boot Phase after reset:", phase_after)

        # -------- Compare Boot Phase --------
        validate_output(
            phase_after,
            f"== {phase_before}",
            "Error: Boot phase mismatch after hard reset"
        )

