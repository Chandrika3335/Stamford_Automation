from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:

    # --------------------------------------------------
    # Test Case : Bandwidth output format using TWI / UART
    # --------------------------------------------------
    @pytest.mark.parametrize(
        "interface, label",
        [
            pytest.param(i2cslaveaddress, "TWI",  id="STMFD-18533-TWI",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", id="STMFD-18584-UART", marks=pytest.mark.uart),
        ]
    )
    def test_bandwidth_twi_uart(self, interface, label):
        '''
        PRECONDITIONS:
        1. DUT is programmed with valid images and booted into Main Firmware
        2. Active USP/DSP ports are in L0 state
        3. Endpoint device is enumerated on host
        INPUT CONDITIONS:
        1. None
        TESTSTEPS:
        1. Find the endpoint device using lspci
        2. Execute bandwidth command before traffic
        3. Verify bandwidth output format
        4. Generate endpoint traffic using repeated lspci access
        5. Execute bandwidth command after traffic
        6. Verify bandwidth output format again
        '''
        msg = get_logger()
        def log_info(text):
            if msg:
                msg.info(text)
            else:
                print(text)
        endpoint_keyword = "Sandisk"
        ensure_main_fw_with_valid_images(
            interface,
            fw_version,
            f"Ensure DUT is in Main FW with valid images before bandwidth test via {label}"
        )
        status_output = velocity_cli_run("status -f normal -v", interface, f"Check port status before bandwidth test via {label}")
        verify_ports_in_l0(status_output, f"Verify ports are in L0 state before bandwidth test via {label}")
        endpoint_bdf = find_endpoint_bdf(endpoint_keyword)
        verify_endpoint_found(endpoint_bdf, endpoint_keyword, f"Find endpoint BDF for bandwidth test via {label}")
        log_info(f"Endpoint BDF found: {endpoint_bdf}")
        bw_before = velocity_cli_run("bw", interface, f"Capture bandwidth before traffic via {label}")
        verify_bandwidth_output(bw_before, f"Verify bandwidth output before traffic via {label}")
        generate_lspci_endpoint_traffic(endpoint_bdf, duration=10, interval=0.1)
        bw_after = velocity_cli_run("bw", interface, f"Capture bandwidth after traffic via {label}")
        verify_bandwidth_output(bw_after, f"Verify bandwidth output after traffic via {label}")
        if bandwidth_increment_detected(bw_before, bw_after):
            log_info(f"Bandwidth increment observed via {label}")
        else:
            log_info(f"No bandwidth increment observed via {label}")


