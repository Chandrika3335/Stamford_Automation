from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18641 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.STMFD_18641_MGMT_EP
    def test_switchtec_hard_reset_mgmt(self):
        allure.dynamic.title("STMFD-18641")
        '''
        PRECONDITIONS:
        1. Load all the valid images into the device
        2. Management Endpoint is enabled and accessible
        3. No BL1/BL2 recovery straps are asserted

        TESTSTEPS:
        1. Connect to the device using Management End Point interface
        2. Verify the phase of the device using velocity CLI mfg ping command
        3. Reset the device using velocity CLI hard-reset command
        4. Verify device is back in Main FW/Main Firmware using TWI interface after reset

        NOTE:
        Management Endpoint may not be accessible immediately after hard reset,
        so post-reset verification is done using TWI.
        '''
        msg = get_logger()

        log_step(1, "Verify Management Endpoint is enumerated and accessible")
        mgmt_interface = ensure_mgmt_ep_ready()

        log_step(2, "Verify device phase before hard reset via MGMT")
        ping_before = velocity_mfg_ping(
            mgmt_interface,
            "Ping before hard reset via MGMT"
        )
        verify_ping_command(
            ping_before,
            "Verify ping before hard reset via MGMT"
        )

        phase_before = get_boot_phase(ping_before)

        if msg:
            msg.info(f"Boot Phase before hard reset via MGMT: {phase_before}")
        else:
            print(f"Boot Phase before hard reset via MGMT: {phase_before}")

        log_step(3, "Verify device is in Main FW/Main Firmware before hard reset via MGMT")
        verify_main_fw_phase(
            phase_before,
            "Verify device is in Main FW before hard reset via MGMT"
        )

        log_step(4, "Execute hard reset command via MGMT")
        reset_output = velocity_hard_reset(
            mgmt_interface,
            "Execute hard reset via MGMT"
        )
        verify_hard_reset_command(
            reset_output,
            "Verify hard reset command via MGMT"
        )

        log_step(5, "Wait for device to reboot after hard reset")
        time.sleep(20)

        log_step(6, "Verify device phase after hard reset using TWI")
        ping_after = velocity_mfg_ping(
            i2cslaveaddress,
            "Ping after hard reset via TWI"
        )
        verify_ping_command(
            ping_after,
            "Verify ping after hard reset via TWI"
        )

        phase_after = get_boot_phase(ping_after)

        if msg:
            msg.info(f"Boot Phase after hard reset via TWI: {phase_after}")
        else:
            print(f"Boot Phase after hard reset via TWI: {phase_after}")

        log_step(7, "Verify device is back in Main FW/Main Firmware after hard reset")
        verify_main_fw_phase(
            phase_after,
            "Verify device is back in Main FW after hard reset via MGMT"
        )

        log_step(8, "Hard reset validation completed successfully via MGMT")
                                                                                                                      
