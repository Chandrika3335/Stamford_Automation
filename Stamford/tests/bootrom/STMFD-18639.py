from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18639 (TWI)
    #             STMFD-18640 (UART)
    # --------------------------------------------------
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18639", id="STMFD-18639",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18640", id="STMFD-18640",  marks=pytest.mark.uart),
        ]
    )
    def test_switchtec_hard_reset(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        PRECONDITIONS:
        1. Load all the valid images into the device
        2. No BL1/BL2 recovery straps are asserted

        TESTSTEPS:
        1. Connect to the device using TWI/UART interface
        2. Verify the phase of the device using velocity CLI mfg ping command
        3. Reset the device using velocity CLI hard-reset command
        4. Verify device stays in Main Firmware phase if no straps are asserted
        '''
        msg = get_logger()

        log_step(1, f"Verify device phase before hard reset via {label}")
        ping_before = velocity_mfg_ping(interface,f"Ping before hard reset via {label}")

        verify_ping_command(
            ping_before,
            f"Verify ping before hard reset via {label}"
        )

        phase_before = get_boot_phase(ping_before)
        if msg:
            msg.info(f"Boot Phase before hard reset via {label}: {phase_before}")
        else:
            print(f"Boot Phase before hard reset via {label}: {phase_before}")

        log_step(2, f"Verify device is in Main FW/Main Firmware before hard reset via {label}")
        verify_main_fw_phase(
            phase_before,
            f"Verify device is in Main FW before hard reset via {label}"
        )

        log_step(3, f"Execute hard reset command via {label}")
        reset_output = velocity_hard_reset(
            interface,
            f"Execute hard reset via {label}"
        )
        verify_hard_reset_command(
            reset_output,
            f"Verify hard reset command via {label}"
        )

        log_step(4, "Wait for device to reboot after hard reset")
        time.sleep(20)

        log_step(5, f"Verify device phase after hard reset via {label}")
        ping_after = velocity_mfg_ping(
            interface,
            f"Ping after hard reset via {label}"
        )
        verify_ping_command(
            ping_after,
            f"Verify ping after hard reset via {label}"
        )

        phase_after = get_boot_phase(ping_after)
        if msg:
            msg.info(f"Boot Phase after hard reset via {label}: {phase_after}")
        else:
            print(f"Boot Phase after hard reset via {label}: {phase_after}")

        log_step(6, f"Verify device remains in Main FW/Main Firmware after hard reset via {label}")
        verify_main_fw_phase(
            phase_after,
            f"Verify device remains in Main FW after hard reset via {label}"
        )

        log_step(7, f"Hard reset validation completed successfully via {label}")

