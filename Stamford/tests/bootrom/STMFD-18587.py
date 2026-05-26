from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time


class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18587 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.demo
    @pytest.mark.STMFD_18587_MGMT_EP
    def test_velocitypci_status_mgmt(self):
        allure.dynamic.title("STMFD-18587")
        '''
        PRECONDITIONS:
        1. Configure the switch to the uninitialized state
        2. Program all the valid images and boot the switch into the main firmware
        3. Configure switch with one USP connected to Host and one DSP connected to endpoint
        4. Verify the enumeration status
        5. All the USP and DSP must be in L0 state

        TESTSTEPS:
        1. Bring up the DUT with valid images
        2. Connect the device using Management End Point interface
        3. Verify the device is enumerated successfully
        4. Verify the status of all ports using velocityPCI CLI command: velocitypci status -f normal -v <device>
        5. Verify the status output contains the required fields for all UP state ports:
           - Phys Port ID
           - Status
           - LTSSM
           - Max-Width
           - Neg Width
           - Lane Reversal
           - First Act Lane
           - Lanes
           - Rate
           - Out Bytes
           - In Bytes
        6. Verify all active ports are in L0 state
        '''
        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        mgmt_interface = ensure_mgmt_ep_ready()

        log_step(2, "Verify the device is loaded with valid firmware images using Management Endpoint")
        ensure_main_fw_with_valid_images(
            mgmt_interface,
            fw_version,
            "Ensure DUT is in Main FW with valid images via MGMT"
        )

        log_step(3, "Verify the device is enumerated successfully")
        lspci_output = get_lspci_output("Verify device enumeration using lspci before status check via MGMT")
        verify_enumeration_output(lspci_output)

        log_step(4, "Execute velocitypci status command using Management Endpoint")
        output = velocity_status(
            mgmt_interface,
            "Execute velocitypci status via MGMT"
        )

        log_step(5, "Verify status output contains all required fields via MGMT")
        verify_velocitypci_status_output(output, "Verify velocitypci status output via MGMT")

        log_step(6, "Verify active ports are in L0 state via MGMT")
        verify_ports_in_l0(output, "Verify ports are in L0 state via MGMT")

        log_step(7, "VelocityPCI status validation completed successfully via MGMT")



