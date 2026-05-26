from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:    

    #--------------------------------------------------
    #Test Case : STMFD-18529 (TWI)
    #             STMFD-18595 (UART)
    # --------------------------------------------------
    @pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18529", id="STMFD-18529",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18595", id="STMFD-18595",  marks=pytest.mark.uart),
        ]
    )
    def test_latency_twi_uart(self, interface, label, tc_id):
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
        2. Connect the device using TWI/UART interface
        3. Verify the device is enumerated successfully
        4. Verify the latency of all the ports using velocity CLI command: velocitypci latency <device> --egress=<NUM> [OPTIONS]
        '''
        log_step(1, "Verify the device is loaded with valid firmware images")
        ensure_main_fw_with_valid_images(
            i2cslaveaddress,
            fw_version,
            "Ensure DUT is in Main FW with valid images"
        )

        log_step(2, "Verify the device is enumerated successfully")
        lspci_output = get_lspci_output(f"Verify device enumeration using lspci before latency check via {label}")
        verify_enumeration_output(lspci_output)

        log_step(3, f"Verify all active USP and DSP ports are in L0 state via {label}")

        start_uart_background_capture()
        try:
            status_output = velocity_cli_run(
                "status -f normal -v",
                interface,
                f"Check port status before latency test via {label}"
            )
        except Exception:
            console_output = stop_uart_background_capture(
                f"Status precheck via {label}"
            )
            verify_no_fw_assert_in_console(
                console_output,
                f"Status precheck via {label}"
            )
            raise
        else:
            console_output = stop_uart_background_capture(
                f"Status precheck via {label}"
            )
            verify_no_fw_assert_in_console(
                console_output,
                f"Status precheck via {label}"
            )

        verify_velocitypci_status_output(status_output, f"Verify status output before latency test via {label}")
        verify_ports_in_l0(status_output, f"Verify ports are in L0 state before latency test via {label}")

        latency_cases = [
            {"egress": 7, "time": 10, "ingress": None},
            {"egress": 7, "time": 10, "ingress": 4},
            {"egress": 5, "time": 10, "ingress": 6},
        ]

        for idx, case in enumerate(latency_cases, start=4):
            if case["ingress"] is None:
                log_step(idx, f"Execute latency command via {label} for egress={case['egress']}, time={case['time']}")
                cmd = f"latency --egress={case['egress']} --time={case['time']}"
            else:
                log_step(idx, f"Execute latency command via {label} for egress={case['egress']}, ingress={case['ingress']}, time={case['time']}")
                cmd = f"latency --egress={case['egress']} --time={case['time']} --ingress={case['ingress']}"

            start_uart_background_capture()
            try:
                output = velocity_cli_run(
                    cmd,
                    interface,
                    f"Execute latency command via {label}, egress={case['egress']}, ingress={case['ingress']}"
                )
            except Exception:
                console_output = stop_uart_background_capture(
                    f"Latency command via {label}, egress={case['egress']}, ingress={case['ingress']}"
                )
                verify_no_fw_assert_in_console(
                    console_output,
                    f"Latency command via {label}, egress={case['egress']}, ingress={case['ingress']}"
                )
                raise
            else:
                console_output = stop_uart_background_capture(
                    f"Latency command via {label}, egress={case['egress']}, ingress={case['ingress']}"
                )
                verify_no_fw_assert_in_console(
                    console_output,
                    f"Latency command via {label}, egress={case['egress']}, ingress={case['ingress']}"
                )

            verify_latency_command_output(
                output,
                f"Latency command via {label}, egress={case['egress']}, ingress={case['ingress']}"
            )
                                                                                                                                                                                                                                                 
