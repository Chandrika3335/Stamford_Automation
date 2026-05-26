from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # ----------------------------------------------------
    # Test Case : STMFD-18521 (TWI)
    #             STMFD-18600 (UART)
    # ----------------------------------------------------
    @pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
           pytest.param(i2cslaveaddress, "TWI",  "STMFD-18521", id="STMFD-18521",  marks=pytest.mark.twi),
           pytest.param(com_port,        "UART", "STMFD-18600", id="STMFD-18600",  marks=pytest.mark.uart),
        ]
    )
    def test_gas_read_write_twi_uart(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        PRECONDITIONS:
        1. Connect the DUT to host using TWI/UART interface
        2. Bring up the DUT with valid images
        3. Configure switch with one USP connected to Host and one DSP connected to endpoint
        4. Verify the enumeration status
        5. All the USP and DSP must be in L0 state

        TESTSTEPS:
        1. Perform GAS write operation on specific registers using velocity CLI gas write command
        2. Perform GAS read operation on the same registers using velocity CLI gas read command
        3. Verify GAS read output matches the GAS write input
        '''
        log_step(1, f"Verify the device is loaded with valid firmware images before GAS read/write via {label}")
        ensure_main_fw_with_valid_images(
            i2cslaveaddress,
            fw_version,
            f"Ensure DUT is in Main FW with valid images before GAS read/write via {label}"
        )

        log_step(2, f"Verify the device is enumerated successfully before GAS read/write via {label}")
        lspci_output = get_lspci_output(f"Verify device enumeration using lspci before GAS read/write via {label}")
        verify_enumeration_output(lspci_output)

        log_step(3, f"Verify all active USP and DSP ports are in L0 state before GAS read/write via {label}")
        status_output = velocity_status(
            interface,
            f"Check port status before GAS read/write via {label}"
        )
        verify_velocitypci_status_output(status_output, f"Verify status output before GAS read/write via {label}")
        verify_ports_in_l0(status_output, f"Verify ports are in L0 state before GAS read/write via {label}")

        gas_testcases = [
            (0x00135004, 0x00100006, 4),
            (0x00135004, 0x00100002, 4),
            (0x00134004, 0x00100006, 4),
        ]

        for idx, (address, value, size) in enumerate(gas_testcases, start=4):
            log_step(idx, f"Perform GAS write/read/verify via {label}: addr=0x{address:X}, value=0x{value:X}, size={size}")
            gas_write_read_verify(
                interface=interface,
                label=label,
                address=address,
                value=value,
                size=size
            )

        log_step(idx + 1, f"GAS read/write validation completed successfully via {label}")


