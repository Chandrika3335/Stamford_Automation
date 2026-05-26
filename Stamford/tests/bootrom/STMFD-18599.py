from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # ----------------------------------------------------
    # Test Case : STMFD-18599 (MGMT-EP)
    # ----------------------------------------------------
    @pytest.mark.STMFD_18599_MGMT_EP
    def test_gas_read_write_mgmt(self):
        allure.dynamic.title("STMFD-18599")
        '''
        PRECONDITIONS:
        1. Connect the DUT to host using Management End Point interface
        2. Bring up the DUT with valid images
        3. Configure switch with one USP connected to Host and one DSP connected to endpoint
        4. Verify the enumeration status
        5. All the USP and DSP must be in L0 state

        TESTSTEPS:
        1. Connect the device using Management End Point interface
        2. Perform GAS write operation on specific registers using velocity CLI gas write command
        3. Perform GAS read operation on the same registers using velocity CLI gas read command
        4. Verify GAS read output matches the GAS write input
        '''
        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        mgmt_interface = ensure_mgmt_ep_ready()

        log_step(2, "Verify the device is loaded with valid firmware images before GAS read/write via MGMT")
        ensure_main_fw_with_valid_images(
            mgmt_interface,
            fw_version,
            "Ensure DUT is in Main FW with valid images before GAS read/write via MGMT"
        )

        log_step(3, "Verify the device is enumerated successfully before GAS read/write via MGMT")
        lspci_output = get_lspci_output("Verify device enumeration using lspci before GAS read/write via MGMT")
        verify_enumeration_output(lspci_output)

        log_step(4, "Verify all active USP and DSP ports are in L0 state before GAS read/write via MGMT")
        status_output = velocity_status(
            mgmt_interface,
            "Check port status before GAS read/write via MGMT"
        )
        verify_velocitypci_status_output(status_output, "Verify status output before GAS read/write via MGMT")
        verify_ports_in_l0(status_output, "Verify ports are in L0 state before GAS read/write via MGMT")

        gas_testcases = [
            (0x00135004, 0x00100006, 4),
            (0x00135004, 0x00100002, 4),
            (0x00134004, 0x00100006, 4),
        ]

        for idx, (address, value, size) in enumerate(gas_testcases, start=5):
            log_step(
                idx,
                f"Perform GAS write/read/verify via MGMT: addr=0x{address:X}, value=0x{value:X}, size={size}"
            )
            gas_write_read_verify(
                interface=mgmt_interface,
                label="MGMT",
                address=address,
                value=value,
                size=size
            )

        log_step(idx + 1, "GAS read/write validation completed successfully via MGMT")





