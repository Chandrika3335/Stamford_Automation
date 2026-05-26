from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # --------------------------------------------------
    # Test Case : STMFD-18532 (TWI)
    #             STMFD-18586 (UART)
    # --------------------------------------------------
    @pytest.mark.demo
    @pytest.mark.parametrize(
       "interface, label, tc_id",
       [
          pytest.param(i2cslaveaddress, "TWI",  "STMFD-18532",  id="STMFD-18532",  marks=pytest.mark.twi),
          pytest.param(com_port,        "UART", "STMFD-18586",  id="STMFD-18586",  marks=pytest.mark.uart),
       ]
    )
    def test_velocitypci_status(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        PRECONDITIONS:
        1. Configure the switch to the uninitialized state
        2. Program all the valid images and boot the switch into the main firmware
        3. Configure switch with one USP connected to Host and one DSP connected to endpoint
        4. Verify the enumeration status
        5. All the USP and DSP must be in L0 state

        TESTSTEPS:
        1. Bring up the DUT with valid images
        2. Verify the device is enumerated successfully
        3. Verify the status of all ports using velocityPCI CLI command: velocitypci status -f normal -v <device>
        4. Verify the status output contains the required fields for all UP state ports:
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
        5. Verify all active ports are in L0 state
        '''
        log_step(1, "Verify the device is loaded with valid firmware images")
        ensure_main_fw_with_valid_images(
            i2cslaveaddress,
            fw_version,
            "Ensure DUT is in Main FW with valid images"
        )

        log_step(2, "Verify the device is enumerated successfully")
        lspci_output = get_lspci_output(f"Verify device enumeration using lspci before status check via {label}")
        verify_enumeration_output(lspci_output)

        log_step(3, f"Execute velocitypci status command using {label} interface")
        output = velocity_status(
           interface,
           f"Execute velocitypci status via {label}"
        )

        log_step(4, f"Verify status output contains all required fields via {label}")
        verify_velocitypci_status_output(output, f"Verify velocitypci status output via {label}")

        log_step(5, f"Verify active ports are in L0 state via {label}")
        verify_ports_in_l0(output, f"Verify ports are in L0 state via {label}")

        log_step(6, f"VelocityPCI status validation completed successfully via {label}")


