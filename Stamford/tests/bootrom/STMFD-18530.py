from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time
 
 
class TestBootROM:



    # --------------------------------------------------
    # Event Counter Setup creation/deletion
    # --------------------------------------------------
    #pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18530", id="STMFD-18530",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18593", id="STMFD-18593",  marks=pytest.mark.uart),
        ]
    )
    def test_event_counter_setup_creation_deletion_twi_uart(self, interface, label, tc_id):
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
        3. Create one or more event counters using velocity CLI command
        4. Verify the created event counters using event counter list/show commands
        5. Delete one created event counter using velocity CLI command
        6. Verify the deleted counter is no longer configured
        '''
        stack = 0

        log_step(1, f"Verify the device is loaded with valid firmware images before event counter test via {label}")
        ensure_main_fw_with_valid_images(
            i2cslaveaddress,
            fw_version,
            f"Ensure DUT is in Main FW with valid images before event counter test via {label}"
        )


        log_step(2, f"Verify the device is enumerated successfully before event counter test via {label}")
        lspci_output = get_lspci_output(f"Verify device enumeration using lspci before event counter test via {label}")
        verify_enumeration_output(lspci_output)

        log_step(3, f"Verify all active USP and DSP ports are in L0 state before event counter test via {label}")
        status_output = velocity_status(
            interface,
            f"Check port status before event counter test via {label}"
        )
        verify_velocitypci_status_output(status_output, f"Verify status output before event counter test via {label}")
        verify_ports_in_l0(status_output, f"Verify USP and DSP are in L0 state before event counter test via {label}")

        log_step(4, f"Create event counter for SURPRISE_DOWN_ERR via {label}")
        setup_output_1 = velocity_evcntr_setup(
           interface=interface,
           stack=stack,
           event="SURPRISE_DOWN_ERR",
           ports=6,
           teststep=f"Create event counter for SURPRISE_DOWN_ERR via {label}"
        )

        verify_evcntr_setup_output(setup_output_1, "SURPRISE_DOWN_ERR", f"Create event counter for SURPRISE_DOWN_ERR via {label}")
        counter_1 = extract_counter_id(setup_output_1, f"Extract counter ID for SURPRISE_DOWN_ERR via {label}")

        log_step(5, f"Create event counter for CMPLTR_ABORT_ERR via {label}")
        setup_output_2 = velocity_evcntr_setup(
            interface=interface,
            stack=stack,
            event="CMPLTR_ABORT_ERR",
            ports=5,
            threshold=10,
            teststep=f"Create event counter for CMPLTR_ABORT_ERR via {label}"
        )
        verify_evcntr_setup_output(setup_output_2, "CMPLTR_ABORT_ERR", f"Create event counter for CMPLTR_ABORT_ERR via {label}")
        counter_2 = extract_counter_id(setup_output_2, f"Extract counter ID for CMPLTR_ABORT_ERR via {label}")

        log_step(6, f"Verify created event counters are present in list via {label}")
        list_output = velocity_evcntr_list(interface, stack, f"List event counters on stack 0 via {label}")
        verify_evcntr_list_contains(list_output, "SURPRISE_DOWN_ERR", f"Verify SURPRISE_DOWN_ERR in event counter list via {label}")
        verify_evcntr_list_contains(list_output, "CMPLTR_ABORT_ERR", f"Verify CMPLTR_ABORT_ERR in event counter list via {label}")

        log_step(7, f"Verify event counter {counter_1} details via {label}")
        show_output_1 = velocity_evcntr_show(interface, stack, counter_1, f"Show event counter {counter_1} via {label}")
        verify_evcntr_show_output(show_output_1, "SURPRISE_DOWN_ERR", f"Verify event counter {counter_1} via {label}")

        log_step(8, f"Verify event counter {counter_2} details via {label}")
        show_output_2 = velocity_evcntr_show(interface, stack, counter_2, f"Show event counter {counter_2} via {label}")
        verify_evcntr_show_output(show_output_2, "CMPLTR_ABORT_ERR", f"Verify event counter {counter_2} via {label}")

        log_step(9, f"Delete event counter {counter_2} via {label}")
        del_rc, del_output = velocity_evcntr_del(
            interface,
            stack,
            counter_2,
            f"Delete event counter {counter_2} via {label}"
        )
        verify_evcntr_delete_output(
            del_rc,
            del_output,
            f"Delete event counter {counter_2} via {label}"
        )

        log_step(10, f"Verify deleted event counter {counter_2} is not configured via {label}")
        show_output_after_delete = velocity_evcntr_show(
            interface,
            stack,
            counter_2,
            f"Show deleted event counter {counter_2} via {label}"
        )
        verify_evcntr_not_configured(
            show_output_after_delete,
            f"Verify deleted event counter {counter_2} via {label}"
        )

        log_step(11, f"Event counter setup/create/delete validation completed successfully via {label}")




