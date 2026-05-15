from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
from Stamford.common_utils.testcase_flow_utils import *
import re
import time


class TestBootROM:
    # --------------------------------------------------
    # Test Case : STMFD-18469
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.STMFD_18469
    def test_cli_version(self):
        allure.dynamic.title("STMFD-18469")
        '''
        PRECONDITIONS:
        1. Velocity CLI is updated to the latest version

        TESTSTEPS:
        1.Connect to the device using TWI interface
        2.Verify the velocity-cli tool version using "switchtec mfg -version" command.
        3.Version should match with the updated velocity-cli version details
        '''
        log_step(1, f"Execute velocity CLI version command using TWI interface")
        output = velocity_cli_run("mfg version", i2cslaveaddress, "Check Velocity CLI version")

        log_step(2, f"Verify version output matches expected CLI version")
        verify_version(cliversion, output, "Verify that the version output is matching")

        log_pass(f"Velocity CLI version matched expected version: {cliversion}")

    # --------------------------------------------------
    # Test Case : STMFD-18632 (TWI)
    #             STMFD-18633 (UART)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18632", id="STMFD-18632",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18633", id="STMFD-18633",  marks=pytest.mark.uart),
        ]
    )
    def test_switchtec_test(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        PRECONDITIONS:
        1. Bring up the device with all valid images

        TESTSTEPS:
        1. Connect to the device using TWI/UART interface
        2. Verify the test option using switchtec CLI command: switchtec test <device>
        3. test command should return "test: success"
        '''

        log_step(1, f"Execute test CLI command using interface via {label} ")
        output = velocity_cli_run("test", interface, f"Execute switchtec test via {label}")

        log_step(2, f"Verify test interface is working successfully")
        verify_switchtec_test_success(output)


        log_step(3, f"Switchtec test command passed successfully via {label}")


    # --------------------------------------------------
    # Test Case : STMFD-18634 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.STMFD_18634_MGMT_EP
    def test_switchtec_test_mgmt(self):
        allure.dynamic.title("STMFD-18634")
        '''
        PRECONDITIONS:
        1. Bring up the device with all valid images

        TESTSTEPS:
        1. Connect to the device using Management End Point interface
        2. Verify the test option using switchtec CLI command: switchtec test <device>
        3. test command should return "test: success"
        '''
        log_step(1, f"Verify the management endpoint device is enumerated and accessible")
        mgmt_interface = ensure_mgmt_ep_ready()

        for interface, label in [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]:

            log_step(2, f"Execute test CLI command using {label}")
            output = velocity_cli_run("test", interface, f"Execute switchtec test via {label}")

            log_step(3, f"Verify test command returned success via {label}")
            verify_switchtec_test_success(output)

            log_step(4, f"Switchtec test command passed successfully via {label}")


    # --------------------------------------------------
    # Test Case : STMFD-18470 (TWI)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.STMFD_18470
    def test_ping(self):
        allure.dynamic.title("STMFD-18470")
        '''
        PRECONDITIONS:
        1. Update the velocity-cli with latest version
        2. Bring up the device with all valid images

        TESTSTEPS:
        1.Connect to the device using TWI interface
        2.Ping the DUT using "switchtec mfg ping " command in BL1,BL2 and after loading main FW image. Ex : switchtec mfg ping /dev/i2c-3@0x58
        3.Ping should give the details of DUT boot phase ,FW version, SPI frequency and strap status of  SPI QUAD MODE , INLINE ECC MODE ,WATCHDOG, TWI RECOVERY ADDRESS BIT0, TWI RECOVERY ADDRESS BIT1, SECURE BOOT DRY RUN, PE MODE, MEMBIST,MEMBIST CPU RESET
        '''

        log_step(1, "Verify the device is loaded with valid firmware images using fw-info cli command")
        ensure_main_fw_with_valid_images(i2cslaveaddress, fw_version, "Ensure DUT is in Main FW with valid images")
        

        log_step(2, "Execute mfg ping cli command using interface via {label}")
        output = velocity_cli_run("mfg ping", i2cslaveaddress, "Execute Ping Switchtec CLI command via TWI")

        log_step(3, "Verify the ping command successfully returns all the details")
        verify_ping_command(output, "Check if ping is successful")

        log_step(4, "Mfg ping command validation completed successfully via TWI")


    # --------------------------------------------------
    # Test Case : STMFD-18617 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.STMFD_18617_MGMT_EP
    def test_ping_mgmt(self):
        allure.dynamic.title("STMFD-18617")
        '''
        PRECONDITIONS:
        1. Update the velocity-cli with latest version
        2. Bring up the device with all valid images

        TESTSTEPS:
        1.Connect to the device using management end point interface
        2.Ping the DUT using "switchtec mfg ping " command in BL2 and after loading main FW image. Ex : switchtec mfg ping /dev/switchtec0
        3.Ping should give the details of DUT boot phase ,FW version, SPI frequency and strap status of  SPI QUAD MODE , INLINE ECC MODE ,WATCHDOG, TWI RECOVERY ADDRESS BIT0, TWI RECOVERY ADDRESS BIT1, SECURE BOOT DRY RUN, PE MODE, MEMBIST,MEMBIST CPU RESET
        '''

        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        mgmt_interface = ensure_mgmt_ep_ready()


        log_step(2, "Verify the device is loaded with valid firmware images using info cli commands")
        ensure_main_fw_with_valid_images(mgmt_interface,fw_version,"Ensure DUT is in Main FW with valid images")

        for interface, label in [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]:


            log_step(3, f"Execute mfg ping cli command using via {label}")
            output = velocity_cli_run("mfg ping", interface, f"Execute Ping Switchtec CLI command via {label}")


            log_step(4, f"Verify the mfg ping command successfully returns all the details via {label}")
            verify_ping_command(output, f"Check if ping is successful via {label}")
    
            log_step(5, f"Mfg ping command validation completed successfully via {label}")


    # --------------------------------------------------
    # Test Case : STMFD-18668 (TWI)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.STMFD_18668_TWI
    def test_info(self):
        allure.dynamic.title("STMFD-18668")
        '''
        PRECONDITIONS:
        1. Load all the valid images into the DUT

        TESTSTEPS:
        1.Connect the device using TWI
        2.Verify the DUT info using velocity CLI info command. Ex: switchtec mfg info <device> [OPTIONS]
        3.DUT should give details of boot phase,chip serial number, kmsk version,bl2 secure version,main secure version, secure unlock version , customer ID, secure state, SPI clock rate,  I2c recovery timeout , I2c address , kmsk entry number
        4.Verify the step#1 at various phases , Ex:  BL1, BL2 ,main FW phase
        '''

        log_step(1, "Verify the device is loaded with valid firmware images using info cli commands")
        ensure_main_fw_with_valid_images(i2cslaveaddress, fw_version, "Ensure DUT is in Main FW with valid images")


        log_step(2, "Execute mfg info cli command using interface")
        output = velocity_cli_run("mfg info", i2cslaveaddress, "Execute mfg info command via TWI")

        log_step(3, "Verify the mfg info command returns all the details successfully")
        verify_info_command(output, "Check if info command is successful")

        log_step(4, "Mfg info command validation completed successfully via TWI")

    # --------------------------------------------------
    # Test Case : STMFD-18669 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.STMFD_18669_MGMT_EP
    def test_info_mgmt(self):
        allure.dynamic.title("STMFD-18669")
        '''
        PRECONDITIONS:
        1. Load all the valid images into the DUT

        TESTSTEPS:
        1.Connect the device using Management End point
        2.Verify the DUT info using velocity CLI info command. Ex: switchtec mfg info <device> [OPTIONS]
        3.DUT should give details of boot phase,chip serial number, kmsk version,bl2 secure version,main secure version, secure unlock version , customer ID, secure state, SPI clock rate,  I2c recovery timeout , I2c address , kmsk entry number
        4.Verify the step#1 at various phases , Ex:  BL1, BL2 ,main FW phase
        '''

        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        mgmt_interface = ensure_mgmt_ep_ready()

        #for interface, label in [
        #    (devpath,    "MGMT-devpath"),
        #    (devindex,   "MGMT-devindex"),
        #    (devaddress, "MGMT-devaddress"),
        #]:

        log_step(2, "Verify the device is loaded with valid firmware images using info cli commands")
        ensure_main_fw_with_valid_images(mgmt_interface, fw_version, "Ensure DUT is in Main FW with valid images")


        for interface, label in [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]:


            
            log_step(3, "Execute mfg info cli command using interface")
            output = velocity_cli_run("mfg info", interface, f"Execute mfg info command via {label}")


            log_step(4, "Verify the mfg info command returns all the details successfully")
            verify_info_command(output, f"Check if info command is successful via {label}")

            log_step(5, f"Mfg info command validation completed successfully via {label}")



    """
    # --------------------------------------------------
    # Test Case : STMFD
    # --------------------------------------------------
    def test_secure_version_twi(self):
        '''
        TESTSTEPS:
        1. Connect the device using TWI
        2. Run: switchtec mfg info <device> and parse secure version fields
        3. Run: switchtec mfg secure-version-get <device> and parse fields
        4. Compare both outputs; pass only if all fields match
        '''
        info_output = velocity_cli_run("mfg info", i2cslaveaddress, "MFG_INFO")
        info_fields = parse_secure_version_fields(info_output)
        secver_output = velocity_cli_run("mfg secure-version-get", i2cslaveaddress, "MFG_SECURE_VERSION")
        secver_fields = parse_secure_version_fields(secver_output)
        compare_secure_version_dicts(info_fields, secver_fields, "Check secure version via TWI")
    """



    # --------------------------------------------------
    # Test Cases : STMFD-18629 (TWI)
    #              STMFD-18630 (UART)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18629",  id="STMFD-18629",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18630",  id="STMFD-18630", marks=pytest.mark.uart),
        ]
    )
    def test_fw_info(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        PRECONDITIONS:
        1. Bring up the device with all valid images

        TESTSTEPS:
        1. Connect to the device using TWI/UART interface
        2. Verify fw-info using velocity CLI command: velocitypci fw-info <device>
        3. Verify fw-info returns currently flashed firmware details
        '''
        log_step(1, f"Execute fw-info CLI command using {label} interface")
        output = velocity_fw_info(interface, f"Execute fw-info via {label}")

        log_step(2, f"Verify fw-info command returns currently flashed firmware details via {label}")
        verify_fw_info_active_versions(output, fw_version)

        log_step(3, f"FW-info command validation completed successfully via {label}")
       




    # --------------------------------------------------
    # Test Case : STMFD-18631 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.STMFD_18631_MGMT_EP
    def test_fw_info_mgmt(self):
        allure.dynamic.title("STMFD-18631")
        '''
        PRECONDITIONS:
        1. Bring up the device with all valid images

        TESTSTEPS:
        1. Connect to the device using Management End Point interface
        2. Verify fw-info using velocity CLI command: velocitypci fw-info <device>
        3. Verify fw-info returns currently flashed firmware details
        '''
        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        mgmt_interface = ensure_mgmt_ep_ready()

        log_step(2, "Verify the device is loaded with valid firmware images using Management Endpoint")
        ensure_main_fw_with_valid_images(mgmt_interface,fw_version,"Ensure DUT is in Main FW with valid images via MGMT")

        log_step(3, "Execute fw-info CLI command using Management Endpoint")
        output = velocity_fw_info(mgmt_interface,"Execute fw-info via MGMT")

        log_step(4, "Verify fw-info output returns currently flashed firmware details via MGMT")
        verify_fw_info_active_versions(output, fw_version)

        log_step(5, "FW-info command validation completed successfully via MGMT")



    """

    # --------------------------------------------------
    # Test Case : STMFD-18626 (TWI)
    #             STMFD-18627 (UART)
    # --------------------------------------------------
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18626",  id="STMFD-18626",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18627",  id="STMFD-18627",  marks=pytest.mark.uart),
        ]
    )
    def test_fw_read(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        TESTSTEPS:
        1. Bring up the device with all valid images
        2. Connect to device using TWI/UART interface
        3. Verify fw-read using switchtec command with options -c, -d, -b, -y
        '''
        ensure_main_fw_with_valid_images(interface, fw_version, "Ensure DUT is in Main FW with valid images")

        for option in ["-c", "-d", "-b", "-y"]:
            output = velocity_cli_run(f"fw-read {option}", interface, f"Execute fw-read {option} via {label}")
            verify_fw_read(output, fw_version, option, f"Verify fw-read {option} version matches via {label}")

    # --------------------------------------------------
    # Test Case : STMFD-18628 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.STMFD_18628_MGMT_EP
    def test_fw_read_mgmt(self):
        '''
        TESTSTEPS:
        1. Connect to device using Management End Point interface
        2. Verify fw-read using switchtec command with options -c, -d, -b, -y
        '''
        ensure_mgmt_ep_ready()
        ensure_main_fw_with_valid_images(devpath, fw_version, "Ensure DUT is in Main FW with valid images")
        for option in ["-c", "-d", "-b", "-y"]:
            output = velocity_cli_run(f"fw-read {option}", devpath, f"Execute fw-read {option} via MGMT")
            verify_fw_read(output, fw_version, option, f"Verify fw-read {option} via MGMT")
    """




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







    # --------------------------------------------------
    # Test Case : STMFD-18596 (MGMT‑EP Latency)
    # --------------------------------------------------
    @pytest.mark.demo
    @pytest.mark.STMFD_18596_MGMT_EP
    def test_latency_mgmt(self):
        allure.dynamic.title("STMFD-18596")
        '''
        TESTSTEPS:
        1. Bring up the DUT with valid images
        2. Connect using Management End Point interface
        3. Execute switchtec latency command
        4. Verify Min/Max latency values
        '''
        ensure_mgmt_ep_ready()
        # Management endpoint interfaces
        mgmt_interfaces = [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]

        # Latency cases (same as UART/TWI)
        latency_cases = [
            {"egress": 6, "time": 50, "ingress": None},
            {"egress": 4, "time": 20, "ingress": None},
            {"egress": 7, "time": 10, "ingress": None},
            {"egress": 7, "time": 10, "ingress": 4},
            {"egress": 5, "time": 10, "ingress": 6},
        ]

        for interface, label in mgmt_interfaces:
            for case in latency_cases:
                run_and_verify_latency(
                    interface=interface,
                    label=label,
                    egress=case["egress"],
                    measure_time=case["time"],
                    ingress=case["ingress"]
                )

    """
    # --------------------------------------------------
    # Test Case : STMFD-18546 (TWI)
    #             STMFD-18568 (UART)
    # --------------------------------------------------
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18546",  id="STMFD-18546", marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18568",  id="STMFD-18568", marks=pytest.mark.uart),
        ]
    )
    def test_w2h_diag_twi_uart(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        TESTSTEPS:
        1. Run W2H diag on unused lanes (0–7)
        2. Run W2H diag on active endpoint lanes (8–15)
        3. Run W2H diag on invalid lanes (>15)
        4. Verify expected behavior for each case
        '''
        ensure_main_fw_with_valid_images(interface, fw_version, "Ensure DUT is in Main FW with valid images")

        lanes_to_test = [0, 3, 7, 8, 11, 12, 15, 16, 18]

        for lane in lanes_to_test:
            run_diag_w2h_with_pexpect(
                interface=interface,
                label=label,
                lane=lane
            )


    # --------------------------------------------------
    # Test Case : STMFD-18569 - MGMT-EP
    # --------------------------------------------------
    @pytest.mark.STMFD_18569_MGMT_EP
    def test_w2h_diag_mgmt(self):
        '''
        TESTSTEPS:
        1. Run W2H diag on unused lanes (0–7)
        2. Run W2H diag on active endpoint lanes (8–15)
        3. Run W2H diag on invalid lanes (>15)
        4. Verify expected behavior
        '''
        ensure_mgmt_ep_ready()
        mgmt_interfaces = [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]
        ensure_main_fw_with_valid_images(mgmt_interfaces, fw_version, "Ensure DUT is in Main FW with valid images")


        lanes_to_test = [0, 4, 7, 8, 10, 12, 15, 16, 20]

        for interface, label in mgmt_interfaces:
            for lane in lanes_to_test:
                run_diag_w2h_with_pexpect(
                    interface=interface,
                    label=label,
                    lane=lane
                )

    
    
    # --------------------------------------------------
    # Test Case : STMFD-18545 (TWI)
    #             STMFD-18570 (UART)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.parametrize(
        "interface, label",
        [
            pytest.param(i2cslaveaddress, "TWI",  id="STMFD-18545-TWI"),
            pytest.param(com_port,        "UART", id="STMFD-18570-UART"),
        ]
    )
    def test_diag_eye_twi_uart(self, interface, label):  # ← 4 spaces indent
        '''
        TESTSTEPS:
        1. Run diag eye on unused lanes (0-7)
        2. Run diag eye on active lanes (8-15)
        3. Run diag eye on invalid lanes (>15)
        '''
        for lane in [0, 3, 7]:
            run_diag_eye_with_pexpect(interface, label, lane)
        for lane in [8, 11, 13, 15]:
            run_diag_eye_with_pexpect(interface, label, lane)
        for lane in [16, 18]:
            run_diag_eye_with_pexpect(interface, label, lane)

    # --------------------------------------------------
    # Test Case : STMFD-18571 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.STMFD_18571_MGMT_EP
    def test_diag_eye_mgmt(self):  # ← 4 spaces indent
        '''
        TESTSTEPS:
        1. Run diag eye on unused lanes (0-7)
        2. Run diag eye on active lanes (8-15)
        3. Run diag eye on invalid lanes (>15)
        '''
        for interface, label in [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]:
            for lane in [0, 4, 7]:
                run_diag_eye_with_pexpect(interface, label, lane)
            for lane in [8, 10, 13, 15]:
                run_diag_eye_with_pexpect(interface, label, lane)
            for lane in [16, 20]:
                run_diag_eye_with_pexpect(interface, label, lane)




    # --------------------------------------------------
    # Test Case : STMFD-18635 (TWI)
    #             STMFD-18636 (UART)
    # --------------------------------------------------
    
    @pytest.mark.parametrize(
        "interface, label",
        [
            pytest.param(i2cslaveaddress, "TWI",  id="STMFD-18635-TWI"),
            pytest.param(com_port,        "UART", id="STMFD-18636-UART"),
        ]
    )
    def test_log_dump_and_parse_switchtec(self, interface, label):
        '''
        TESTSTEPS:
        1. Connect to the device using TWI/UART interface
        2. Download switchtec logs: switchtec log-dump <device> switchtec_log.data
        3. Parse the logs: switchtec log-parse switchtec_log.data <log_def> -t APP -g GEN4 final.txt
        4. Verify log-parse completed without errors (ignore warnings)
        '''
        ensure_main_fw_with_valid_images(interface, fw_version, "Ensure DUT is in Main FW with valid images")
        log_dir  = f"/home/stmfd/v05_00_20_35/external/etc/"
        log_data = f"/home/stmfd/switchtec_log.data"
        log_def  = f"/home/stmfd/v05_00_20_35/external/etc/osf_log_def.data"
        outtxt   = "final.txt"
        log_dump(interface, log_data, log_dir)
        output = log_parse(log_data, log_def, options="-t APP -g GEN4", outtxt=outtxt)
        verify_log_parse(output, f"Verify log-parse completed without errors via {label}")
        #parsed_content = read_file_content(outtxt)
    


    # --------------------------------------------------
    # Test Case : STMFD-18637 (MGMT)
    # --------------------------------------------------
    @pytest.mark.STMFD_18637_MGMT_EP
    def test_log_dump_and_parse_switchtec_mgmt(self):
        '''
        TESTSTEPS:
        1. Connect to the device using Management End Point interface
        2. Download switchtec logs
        3. Parse the logs
        4. Verify log-parse completed without errors
        '''
        ensure_mgmt_ep_ready()
        ensure_main_fw_with_valid_images(devpath, fw_version, "Ensure DUT is in Main FW with valid images")
        log_dir  = f"/home/stmfd/v05_00_20_35/external/etc/"
        log_data = f"/home/stmfd/switchtec_log.data"
        log_def  = f"/home/stmfd/v05_00_20_35/external/etc/osf_log_def.data"
        outtxt   = "final.txt"
        log_dump(devpath, log_data, log_dir)
        output = log_parse(log_data, log_def, options="-t APP -g GEN4", outtxt=outtxt)
        verify_log_parse(output, "Verify log-parse completed without errors via MGMT")

     

    """
    
    """

    # --------------------------------------------------
    # Test Case : STMFD-18618 (TWI)
    #             STMFD-18619 (UART)
    # --------------------------------------------------
    @pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label",
        [
            pytest.param(i2cslaveaddress, "TWI",  id="STMFD-18618-TWI"),
            pytest.param(com_port,        "UART", id="STMFD-18619-UART"),
        ]
    )
    def test_log_dump_and_parse_mailbox(self, interface, label):
        '''
        TESTSTEPS:
        1. Connect to the device using TWI/UART interface
        2. Download switchtec logs: switchtec log-dump <device> switchtec_log.data
        3. Parse the logs: switchtec log-parse switchtec_log.data <log_def> -t APP -g GEN4 final.txt
        4. Verify log-parse completed without errors (ignore warnings)
        '''
        ensure_main_fw_with_valid_images(i2cslaveaddress, fw_version, "Ensure DUT is in Main FW with valid images")
        log_dir  = f"/home/stmfd/v05_00_20_35/external/etc/"
        log_data = f"/home/stmfd/mailbox_log.data"
        log_def  = f"/home/stmfd/v05_00_20_35/external/etc/mailbox_log.data"
        outtxt   = "log.txt"
        log_dump(interface, log_data, log_dir)
        output = log_parse(log_data, log_def, options="-t MAILBOX -g GEN4", outtxt=outtxt)
        verify_log_parse(output, f"Verify log-parse completed without errors via {label}")
    # --------------------------------------------------
    # Test Case : STMFD-18620 (MGMT)
    # --------------------------------------------------
    @pytest.mark.demo
    @pytest.mark.STMFD_18620_MGMT_EP
    def test_log_dump_and_parse_mailbox_mgmt(self):
        
        '''
        TESTSTEPS:
        1. Connect to the device using Management End Point interface
        2. Download switchtec logs
        3. Parse the logs
        4. Verify log-parse completed without errors
        '''
        ensure_mgmt_ep_ready()
        ensure_main_fw_with_valid_images(devpath, fw_version, "Ensure DUT is in Main FW with valid images")
        log_dir  = f"/home/stmfd/v05_00_20_35/external/etc/"
        log_data = f"/home/stmfd/mialbox_log.data"
        log_def  = f"/home/stmfd/v05_00_20_35/external/etc/mailbox_log.data"
        outtxt   = "log.txt"
        log_dump(devpath, log_data, log_dir)
        output = log_parse(log_data, log_def, options="-t MAILBOX -g GEN4", outtxt=outtxt)
        verify_log_parse(output, "Verify log-parse completed without errors via MGMT")
   
    """
    
    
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






    # --------------------------------------------------
    # Test Case : STMFD-18673 (TWI)
    #             STMFD-18674 (UART)
    # --------------------------------------------------
    @pytest.mark.sanity
    @pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18673", id="STMFD-18673",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18674", id="STMFD-18674", marks=pytest.mark.uart),
        ]
    )
    def test_switchtec_Temperature(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        PRECONDITIONS:
        1. Bring up the device with all valid images

        TESTSTEPS:
        1. Connect to the DUT using TWI/UART interface
        2. Verify the temperature of the DUT using velocity CLI command: velocitypci temp <device>
        '''
        log_step(1, "Verify the device is loaded with valid firmware images")
        ensure_main_fw_with_valid_images(i2cslaveaddress,fw_version,"Ensure Main FW with valid images before temperature test")

        log_step(2, f"Execute temperature CLI command using {label} interface")
        output = velocity_temp(interface,f"Check switchtec temperature via {label}")

        log_step(3, f"Verify temperature output via {label}")
        verify_temp_command(output)

        log_step(4, f"Temperature command validation completed successfully via {label}")

    # ----------------------------------------------------
    # Test Case : STMFD-18675-MGMT-EP
    # -----------------------------------------------------
    @pytest.mark.demo
    @pytest.mark.sanity
    @pytest.mark.STMFD_18675_MGMT_EP
    def test_switchtec_Temperature_mgmt(self):
        allure.dynamic.title("STMFD-18675")
        '''
        PRECONDITIONS:
        1. Bring up the device with all valid images

        TESTSTEPS:
        1.Connect to the DUT using Management End Point interface
        2.Verify the temperature of the DUT using velocity CLI command: switchtec temp <device>
        '''

        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        mgmt_interface = ensure_mgmt_ep_ready()
        
        log_step(2, "Verify the device is loaded with valid firmware images using Management Endpoint")
        ensure_main_fw_with_valid_images(
            mgmt_interface,
            fw_version,
            "Ensure Main FW with valid images before temperature check via MGMT"
        )

        log_step(3, "Execute temperature CLI command using Management Endpoint")
        output = velocity_temp(
            mgmt_interface,
            "Check switchtec temperature via MGMT"
        )

        log_step(4, "Verify temperature output via MGMT")
        verify_temp_command(output)

        log_step(5, "Temperature command validation completed successfully via MGMT")
     
     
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







    """
    # ----------------------------------------------------
    # Test Case : STMFD - 18543 (TWI)
    #             STMFD - 18597 (UART)
    # ---------------------------------------------------- 
    @pytest.mark.parametrize(
        "interface, label",
        [
            pytest.param(i2cslaveaddress, "TWI",  id="STMFD-18543-TWI",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", id="STMFD-18597-UART", marks=pytest.mark.uart),
        ]
    )
    def test_gas_dump_twi_uart(self, interface, label):
    
        TESTSTEPS:
        #1. Run GAS dump using TWI/UART interface
        #2. Wait for dump output
        #3. Terminate command using Ctrl+C
        #4. Verify dump output

        gas_dump_verify(
            interface=interface,
            label=label
        )

    

    @pytest.mark.STMFD_18598_MGMT_EP
    def test_gas_dump_mgmt(self):
        
        #TESTSTEPS:
        #1. Run GAS dump using Management Endpoint
        #2. Wait for dump output
        #3. Terminate command using Ctrl+C
        #4. Verify dump output
        
        ensure_mgmt_ep_ready()
        mgmt_interfaces = [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]

        for interface, label in mgmt_interfaces:
            gas_dump_verify(
                interface=interface,
                label=label
            )
    """

    # ----------------------------------------------------
    # Test Case : TWI / UART GUI
    # ----------------------------------------------------
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18531", id="STMFD-18531",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18588", id="STMFD-18588",  marks=pytest.mark.uart),
        ]
    )
    def test_gui_twi_uart(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        """
        TESTSTEPS:
        1. Launch velocitypci GUI using interface
        2. Verify GUI renders with link information
        3. Exit GUI using 'q'
        """
        capture_ncurses_gui(
            interface=interface,
            label=label
        )

    # ----------------------------------------------------
    # Test Case : MGMT EP GUI
    # ----------------------------------------------------
    @pytest.mark.STMFD_18589_MGMT_EP
    def test_gui_mgmt(self):
        """
        TESTSTEPS:
        1. Launch velocitypci GUI using Management Endpoint
        2. Verify GUI renders with link information
        3. Exit GUI using 'q'
        """
        ensure_mgmt_ep_ready()
        mgmt_interfaces = [
            (devpath,    "MGMT-devpath"),
            (devindex,   "MGMT-devindex"),
            (devaddress, "MGMT-devaddress"),
        ]

        for interface, label in mgmt_interfaces:
            capture_ncurses_gui(
                interface=interface,
                label=label
            )


    """
    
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

    """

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



    

    # --------------------------------------------------
    # Event Counter Setup creation/deletion
    # Test Case : STMFD-18594 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.STMFD_18594_MGMT_EP
    def test_event_counter_setup_creation_deletion_mgmt(self):
        allure.dynamic.title("STMFD-18594")
        '''
        PRECONDITIONS:
        1. Configure the switch to the uninitialized state
        2. Program all the valid images and boot the switch into the main firmware
        3. Configure switch with one USP connected to Host and one DSP connected to endpoint
        4. Verify the enumeration status
        5. All the USP and DSP must be in L0 state

        TESTSTEPS:
        1. Bring up the DUT with valid images
        2. Connect to the device using Management End Point interface
        3. Verify the device is enumerated successfully
        4. Create one or more event counters using velocity CLI command
        5. Verify the created event counters using event counter list/show commands
        6. Delete one created event counter using velocity CLI command
        7. Verify the deleted counter is no longer configured
        '''
        stack = 0

        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        interface = ensure_mgmt_ep_ready()

        log_step(2, "Verify the device is loaded with valid firmware images before event counter test via MGMT")
        ensure_main_fw_with_valid_images(
            interface,
            fw_version,
            "Ensure DUT is in Main FW with valid images before event counter test via MGMT"
        )

        log_step(3, "Verify the device is enumerated successfully before event counter test via MGMT")
        lspci_output = get_lspci_output("Verify device enumeration using lspci before event counter test via MGMT")
        verify_enumeration_output(lspci_output)

        log_step(4, "Verify all active USP and DSP ports are in L0 state before event counter test via MGMT")
        status_output = velocity_status(
            interface,
            "Check port status before event counter test via MGMT"
        )
        verify_velocitypci_status_output(status_output, "Verify status output before event counter test via MGMT")
        verify_ports_in_l0(status_output, "Verify USP and DSP are in L0 state before event counter test via MGMT")

        log_step(5, "Create event counter for SURPRISE_DOWN_ERR via MGMT")
        setup_output_1 = velocity_evcntr_setup(
            interface=interface,
            stack=stack,
            event="SURPRISE_DOWN_ERR",
            ports=6,
            teststep="Create event counter for SURPRISE_DOWN_ERR via MGMT"
        )
        verify_evcntr_setup_output(setup_output_1, "SURPRISE_DOWN_ERR", "Create event counter for SURPRISE_DOWN_ERR via MGMT")
        counter_1 = extract_counter_id(setup_output_1, "Extract counter ID for SURPRISE_DOWN_ERR via MGMT")

        log_step(6, "Create event counter for CMPLTR_ABORT_ERR via MGMT")
        setup_output_2 = velocity_evcntr_setup(
            interface=interface,
            stack=stack,
            event="CMPLTR_ABORT_ERR",
            ports=5,
            threshold=10,
            teststep="Create event counter for CMPLTR_ABORT_ERR via MGMT"
        )
        verify_evcntr_setup_output(setup_output_2, "CMPLTR_ABORT_ERR", "Create event counter for CMPLTR_ABORT_ERR via MGMT")
        counter_2 = extract_counter_id(setup_output_2, "Extract counter ID for CMPLTR_ABORT_ERR via MGMT")

        log_step(7, "Verify created event counters are present in list via MGMT")
        list_output = velocity_evcntr_list(interface, stack, "List event counters on stack 0 via MGMT")
        verify_evcntr_list_contains(list_output, "SURPRISE_DOWN_ERR", "Verify SURPRISE_DOWN_ERR in event counter list via MGMT")
        verify_evcntr_list_contains(list_output, "CMPLTR_ABORT_ERR", "Verify CMPLTR_ABORT_ERR in event counter list via MGMT")

        log_step(8, f"Verify event counter {counter_1} details via MGMT")
        show_output_1 = velocity_evcntr_show(interface, stack, counter_1, f"Show event counter {counter_1} via MGMT")
        verify_evcntr_show_output(show_output_1, "SURPRISE_DOWN_ERR", f"Verify event counter {counter_1} via MGMT")

        log_step(9, f"Verify event counter {counter_2} details via MGMT")
        show_output_2 = velocity_evcntr_show(interface, stack, counter_2, f"Show event counter {counter_2} via MGMT")
        verify_evcntr_show_output(show_output_2, "CMPLTR_ABORT_ERR", f"Verify event counter {counter_2} via MGMT")

        log_step(10, f"Delete event counter {counter_2} via MGMT")
        del_rc, del_output = velocity_evcntr_del(
            interface,
            stack,
            counter_2,
            f"Delete event counter {counter_2} via MGMT"
        )
        verify_evcntr_delete_output(
            del_rc,
            del_output,
            f"Delete event counter {counter_2} via MGMT"
        )

        log_step(11, f"Verify deleted event counter {counter_2} is not configured via MGMT")
        show_output_after_delete = velocity_evcntr_show(
            interface,
            stack,
            counter_2,
            f"Show deleted event counter {counter_2} via MGMT"
        )
        verify_evcntr_not_configured(
            show_output_after_delete,
            f"Verify deleted event counter {counter_2} via MGMT"
        )

        log_step(12, "Event counter setup/create/delete validation completed successfully via MGMT")


    


    # --------------------------------------------------
    # LTSSM LOG
    # Test Case : STMFD-18520 (TWI)
    #             STMFD-18564 (UART)
    # --------------------------------------------------
    @pytest.mark.sample
    @pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18520", id="STMFD-18520",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18564", id="STMFD-18564", marks=pytest.mark.uart),
        ]
    )
    def test_ltssm_log_twi_uart(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        PRECONDITIONS:
        1. Connect the DUT to host using TWI/UART interface
        2. Configure the switch to the uninitialized state
        3. Configure switch with one USP connected to Host and one DSP connected to endpoint

        TESTSTEPS:
        1. Bring up the DUT with valid images
        2. Verify the device is enumerated successfully
        3. Verify all active USP/DSP ports are in L0 state
        4. Verify the LTSSM logs for all relevant physical ports using velocity CLI command: velocitypci diag ltssm-log <device> --port=<PORT>
        '''
        log_step(1, f"Verify the device is loaded with valid firmware images before LTSSM log test via {label}")
        ensure_main_fw_with_valid_images(
            i2cslaveaddress,
            fw_version,
            f"Ensure DUT is in Main FW with valid images before LTSSM log test via {label}"
        )

        log_step(2, f"Verify the device is enumerated successfully before LTSSM log test via {label}")
        lspci_output = get_lspci_output(f"Verify device enumeration using lspci before LTSSM log test via {label}")
        verify_enumeration_output(lspci_output)

        log_step(3, f"Verify all active USP and DSP ports are in L0 state before LTSSM log test via {label}")
        status_output = run_command_with_fw_assert_capture(
            "status -f normal -v",
            interface,
            f"Check port status before LTSSM log test via {label}"
        )
        verify_velocitypci_status_output(status_output, f"Verify status output before LTSSM log test via {label}")
        verify_ports_in_l0(status_output, f"Verify USP and DSP are in L0 state before LTSSM log test via {label}")

        parsed_ports = parse_velocitypci_status_output(status_output)
        phys_ports = sorted({entry["phys_port_id"] for entry in parsed_ports if "phys_port_id" in entry})

        for idx, port in enumerate(phys_ports, start=4):
            log_step(idx, f"Get and verify LTSSM log for physical port {port} via {label}")
            output = velocity_ltssm_log(
                interface,
                port,
                f"Get LTSSM log for physical port {port} via {label}"
            )
            verify_ltssm_log_output(
                output,
                port,
                f"Verify LTSSM log for physical port {port} via {label}"
            )

        log_step(len(phys_ports) + 4, f"LTSSM log validation completed successfully via {label}")



    # --------------------------------------------------
    # Test Case : STMFD-18565 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.sample
    @pytest.mark.demo
    @pytest.mark.STMFD_18565_MGMT_EP
    def test_ltssm_log_mgmt(self):
        allure.dynamic.title("STMFD-18565")
        '''
        PRECONDITIONS:
        1. Configure the switch to the uninitialized state
        2. Configure switch with one USP connected to Host and one DSP connected to endpoint
        3. Enable Management End Point interface
        4. Connect the DUT to host using Management Endpoint interface

        TESTSTEPS:
        1. Bring up the DUT with valid images
        2. Verify the device is enumerated successfully
        3. Verify all active USP/DSP ports are in L0 state
        4. Verify the LTSSM logs for all relevant physical ports using velocity CLI command: velocitypci diag ltssm-log <device> --port=<PORT>
        '''
        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        interface = ensure_mgmt_ep_ready()

        log_step(2, "Verify the device is loaded with valid firmware images before LTSSM log test via MGMT")
        ensure_main_fw_with_valid_images(
            interface,
            fw_version,
            "Ensure DUT is in Main FW with valid images before LTSSM log test via MGMT"
        )

        log_step(3, "Verify the device is enumerated successfully before LTSSM log test via MGMT")
        lspci_output = get_lspci_output("Verify device enumeration using lspci before LTSSM log test via MGMT")
        verify_enumeration_output(lspci_output)

        log_step(4, "Verify all active USP and DSP ports are in L0 state before LTSSM log test via MGMT")
        status_output = run_command_with_fw_assert_capture(
            "status -f normal -v",
            interface,
            "Check port status before LTSSM log test via MGMT"
        )
        verify_velocitypci_status_output(status_output, "Verify status output before LTSSM log test via MGMT")
        verify_ports_in_l0(status_output, "Verify USP and DSP are in L0 state before LTSSM log test via MGMT")

        parsed_ports = parse_velocitypci_status_output(status_output)
        phys_ports = sorted({entry["phys_port_id"] for entry in parsed_ports if "phys_port_id" in entry})

        for idx, port in enumerate(phys_ports, start=5):
            log_step(idx, f"Get and verify LTSSM log for physical port {port} via MGMT")
            output = run_command_with_fw_assert_capture(
                f"diag ltssm-log --port={port}",
                interface,
                f"Get LTSSM log for physical port {port} via MGMT"
            )
            verify_ltssm_log_output(
                output,
                port,
                f"Verify LTSSM log for physical port {port} via MGMT"
            )

        log_step(len(phys_ports) + 5, "LTSSM log validation completed successfully via MGMT")
    

   

    


    # --------------------------------------------------
    # Test Case : STMFD-18535 (TWI)
    #             STMFD-18582 (UART)
    # --------------------------------------------------
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18535", id="STMFD-18535", marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18582", id="STMFD-18582", marks=pytest.mark.uart),
        ]
    )
    def test_port_bind_unbind_twi_uart(self, interface, label, tc_id):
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
        4. Verify current port-bind information
        5. Unbind port from partition/logical port
        6. Verify the port is unbound
        7. Bind port back to partition/logical port
        8. Verify the port is bound again
        '''
        partition = 2
        logical_port = 1
        physical_port = 5

        log_step(1, f"Verify the device is loaded with valid firmware images before port bind/unbind test via {label}")
        ensure_main_fw_with_valid_images(
            i2cslaveaddress,
            fw_version,
            f"Ensure DUT is in Main FW with valid images before port bind/unbind test via {label}"
        )

        log_step(2, f"Verify the device is enumerated successfully before port bind/unbind test via {label}")
        lspci_output = get_lspci_output(f"Verify device enumeration using lspci before port bind/unbind test via {label}")
        verify_enumeration_output(lspci_output)

        log_step(3, f"Verify all active USP and DSP ports are in L0 state before port bind/unbind test via {label}")
        status_output = run_command_with_fw_assert_capture(
            "status -f normal -v",
            interface,
            f"Check port status before port bind/unbind test via {label}"
        )
        verify_velocitypci_status_output(status_output, f"Verify status output before port bind/unbind test via {label}")
        verify_ports_in_l0(status_output, f"Verify USP and DSP are in L0 state before port bind/unbind test via {label}")

        log_step(4, f"Verify current port-bind information before unbind via {label}")
        bind_info_before = run_command_with_fw_assert_capture(
            "port-bind-info",
            interface,
            f"Get port bind info before unbind via {label}"
        )
        verify_port_bound(
            bind_info_before,
            physical_port=physical_port,
            partition=partition,
            logical_port=logical_port,
            teststep=f"Verify initial bind state before unbind via {label}"
        )

        log_step(5, f"Unbind physical port {physical_port} from partition {partition}, logical port {logical_port} via {label}")
        run_command_with_fw_assert_capture(
            f"port-unbind -p {partition} -l {logical_port}",
            interface,
            f"Unbind logical port from partition via {label}"
        )

        log_step(6, f"Verify physical port {physical_port} is unbound via {label}")
        bind_info_after_unbind = run_command_with_fw_assert_capture(
            "port-bind-info",
            interface,
            f"Get port bind info after unbind via {label}"
        )
        verify_port_unbound(
            bind_info_after_unbind,
            physical_port=physical_port,
            teststep=f"Verify port is unbound via {label}"
        )

        log_step(7, f"Bind physical port {physical_port} back to partition {partition}, logical port {logical_port} via {label}")
        run_command_with_fw_assert_capture(
            f"port-bind -p {partition} -l {logical_port} -f {physical_port}",
            interface,
            f"Bind physical port back to logical port via {label}"
        )

        log_step(8, f"Verify physical port {physical_port} is bound again via {label}")
        bind_info_after_bind = run_command_with_fw_assert_capture(
            "port-bind-info",
            interface,
            f"Get port bind info after bind via {label}"
        )
        verify_port_bound(
            bind_info_after_bind,
            physical_port=physical_port,
            partition=partition,
            logical_port=logical_port,
            teststep=f"Verify port is bound again via {label}"
        )

        log_step(9, f"Port bind/unbind validation completed successfully via {label}")

    


    # --------------------------------------------------
    # Test Case : STMFD-18583 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.STMFD_18583_MGMT_EP
    def test_STMFD_18583_MGMT_EP(self):
        allure.dynamic.title("STMFD-18583")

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
        4. Verify current port-bind information
        5. Unbind port from partition/logical port
        6. Verify the port is unbound
        7. Bind port back to partition/logical port
        8. Verify the port is bound again
        '''
        partition = 2
        logical_port = 1
        physical_port = 5

        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        interface = ensure_mgmt_ep_ready()

        log_step(2, "Verify the device is loaded with valid firmware images before port bind/unbind test via MGMT")
        ensure_main_fw_with_valid_images(
            interface,
            fw_version,
            "Ensure DUT is in Main FW with valid images before port bind/unbind test via MGMT"
        )

        log_step(3, "Verify the device is enumerated successfully before port bind/unbind test via MGMT")
        lspci_output = get_lspci_output("Verify device enumeration using lspci before port bind/unbind test via MGMT")
        verify_enumeration_output(lspci_output)

        log_step(4, "Verify all active USP and DSP ports are in L0 state before port bind/unbind test via MGMT")
        status_output = run_command_with_fw_assert_capture(
            "status -f normal -v",
            interface,
            "Check port status before port bind/unbind test via MGMT"
        )
        verify_velocitypci_status_output(status_output, "Verify status output before port bind/unbind test via MGMT")
        verify_ports_in_l0(status_output, "Verify USP and DSP are in L0 state before port bind/unbind test via MGMT")

        log_step(5, "Verify current port-bind information before unbind via MGMT")
        bind_info_before = run_command_with_fw_assert_capture(
            "port-bind-info",
            interface,
            "Get port bind info before unbind via MGMT"
        )
        verify_port_bound(
            bind_info_before,
            physical_port=physical_port,
            partition=partition,
            logical_port=logical_port,
            teststep="Verify initial bind state before unbind via MGMT"
        )

        log_step(6, f"Unbind physical port {physical_port} from partition {partition}, logical port {logical_port} via MGMT")
        run_command_with_fw_assert_capture(
            f"port-unbind -p {partition} -l {logical_port}",
            interface,
            "Unbind logical port from partition via MGMT"
        )

        log_step(7, f"Verify physical port {physical_port} is unbound via MGMT")
        bind_info_after_unbind = run_command_with_fw_assert_capture(
            "port-bind-info",
            interface,
            "Get port bind info after unbind via MGMT"
        )
        verify_port_unbound(
            bind_info_after_unbind,
            physical_port=physical_port,
            teststep="Verify port is unbound via MGMT"
        ) 

        log_step(8, f"Bind physical port {physical_port} back to partition {partition}, logical port {logical_port} via MGMT")
        run_command_with_fw_assert_capture(
            f"port-bind -p {partition} -l {logical_port} -f {physical_port}",
            interface,
            "Bind physical port back to logical port via MGMT"
        )

        log_step(9, f"Verify physical port {physical_port} is bound again via MGMT")
        bind_info_after_bind = run_command_with_fw_assert_capture(
            "port-bind-info",
            interface,
            "Get port bind info after bind via MGMT"
        )
        verify_port_bound(
            bind_info_after_bind,
            physical_port=physical_port,
            partition=partition,
            logical_port=logical_port,
            teststep="Verify port is bound again via MGMT"
        )

        log_step(10, "Port bind/unbind validation completed successfully via MGMT")







    

    # --------------------------------------------------
    # Test Case : Verify port equalization stats, FS/LF, TX table (TWI / UART)
    # --------------------------------------------------
    @pytest.mark.sample
    @pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18528", id="STMFD-18528",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18572", id="STMFD-18572",  marks=pytest.mark.uart),
        ]
    )
    def test_port_equalization_twi_uart(self, interface, label,tc_id):
        allure.dynamic.title(tc_id)
        '''
        PRECONDITIONS:
        1. Configure the switch to the uninitialized state
        2. Program all the valid images and boot the switch into the main firmware
        3. Configure switch with one USP connected to Host and one DSP connected to endpoint
        4. Verify the enumeration status
        5. All the USP and DSP must be in L0 state
        INPUT CONDITIONS:
        1. None
        TESTSTEPS:
        1. Bring up the DUT with valid images
        2. Connect the device using TWI/UART interface
        3. Verify the device is enumerated successfully
        4. Verify the port equalization stats using velocity CLI commands:
           - port-eq-txfslf
           - port-eq-txtable
           - port-eq-txcoeff
        '''
        test_ports = [5, 4]

        log_step(1, f"Verify the device is loaded with valid firmware images before port equalization test via {label}")
        ensure_main_fw_with_valid_images(
            i2cslaveaddress,
            fw_version,
            f"Ensure DUT is in Main FW with valid images before port equalization test via {label}"
        )

        log_step(2, f"Verify the device is enumerated successfully before port equalization test via {label}")
        lspci_output = get_lspci_output(f"Verify device enumeration using lspci before port equalization test via {label}")
        verify_enumeration_output(lspci_output)


        log_step(3, f"Verify all active USP and DSP ports are in L0 state before port equalization test via {label}")
        status_output = run_command_with_fw_assert_capture(
            "status -f normal -v",
            interface,
            f"Check port status before port equalization test via {label}"
        )

        verify_velocitypci_status_output(status_output, f"Verify status output before port equalization test via {label}")
        verify_ports_in_l0(status_output, f"Verify USP and DSP are in L0 state before port equalization test via {label}")


        for port in test_ports:
            log_step(4, f"Get and verify FS/LF data for physical port {port} via {label}")
            fslf_output = run_command_with_fw_assert_capture(
                f"diag port-eq-txfslf -f -p {port}",
                interface,
                f"Get FS/LF data for physical port {port} via {label}"
            )
            verify_port_eq_txfslf_output(
                fslf_output,
                port,
                f"Verify FS/LF output for physical port {port} via {label}"
            )

            log_step(5, f"Get and verify TX equalization table for physical port {port} via {label}")
            txtable_output = run_command_with_fw_assert_capture(
                f"diag port-eq-txtable -p {port}",
                interface,
                f"Get TX table for physical port {port} via {label}"
            )
            verify_port_eq_txtable_output(
                txtable_output,
                port,
                f"Verify TX table output for physical port {port} via {label}"
            )

            log_step(6, f"Get and verify TX coefficients for physical port {port} via {label}")
            txcoeff_output = run_command_with_fw_assert_capture(
                f"diag port-eq-txcoeff -f -p {port}",
                interface,
                f"Get TX coeff data for physical port {port} via {label}"
            )
            verify_port_eq_txcoeff_output(
                txcoeff_output,
                port,
                f"Verify TX coeff output for physical port {port} via {label}"
            )

        log_step(7, f"Port equalization stats validation completed successfully via {label}")


    

    # --------------------------------------------------
    # Test Case : STMFD-18573 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.sample
    @pytest.mark.demo
    @pytest.mark.STMFD_18573_MGMT_EP
    def test_port_equalization_mgmt(self):
        '''
        PRECONDITIONS:
        1. Configure the switch to the uninitialized state
        2. Program all the valid images and boot the switch into the main firmware
        3. Configure switch with one USP connected to Host and one DSP connected to endpoint
        4. Enable Management End Point interface
        5. Verify the enumeration status
        6. All the USP and DSP must be in L0 state

        TESTSTEPS:
        1. Bring up the DUT with valid images
        2. Connect the device using Management End Point interface
        3. Verify the device is enumerated successfully
        4. Verify all active USP/DSP ports are in L0 state
        5. Verify port equalization stats using velocity CLI commands:
           - velocitypci diag port-eq-txfslf <device> -f -p <PORT>
           - velocitypci diag port-eq-txtable <device> -p <PORT>
           - velocitypci diag port-eq-txcoeff <device> -f -p <PORT>
        '''
        test_ports = [5, 4]

        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        interface = ensure_mgmt_ep_ready()

        log_step(2, "Verify the device is loaded with valid firmware images before port equalization test via MGMT")
        ensure_main_fw_with_valid_images(
            interface,
            fw_version,
            "Ensure DUT is in Main FW with valid images before port equalization test via MGMT"
        )

        log_step(3, "Verify the device is enumerated successfully before port equalization test via MGMT")
        lspci_output = get_lspci_output("Verify device enumeration using lspci before port equalization test via MGMT")
        verify_enumeration_output(lspci_output)

        log_step(4, "Verify all active USP and DSP ports are in L0 state before port equalization test via MGMT")
        status_output = run_command_with_fw_assert_capture(
            "status -f normal -v",
            interface,
            "Check port status before port equalization test via MGMT"
        )
        verify_velocitypci_status_output(status_output, "Verify status output before port equalization test via MGMT")
        verify_ports_in_l0(status_output, "Verify USP and DSP are in L0 state before port equalization test via MGMT")

        for port in test_ports:
            log_step(5, f"Get and verify FS/LF data for physical port {port} via MGMT")
            fslf_output = run_command_with_fw_assert_capture(
                f"diag port-eq-txfslf -f -p {port}",
                interface,
                f"Get FS/LF data for physical port {port} via MGMT"
            )
            verify_port_eq_txfslf_output(
                fslf_output,
                port,
                f"Verify FS/LF output for physical port {port} via MGMT"
            )

            log_step(6, f"Get and verify TX equalization table for physical port {port} via MGMT")
            txtable_output = run_command_with_fw_assert_capture(
                f"diag port-eq-txtable -p {port}",
                interface,
                f"Get TX table for physical port {port} via MGMT"
            )
            verify_port_eq_txtable_output(
                txtable_output,
                port,
                f"Verify TX table output for physical port {port} via MGMT"
            )

            log_step(7, f"Get and verify TX coefficients for physical port {port} via MGMT")
            txcoeff_output = run_command_with_fw_assert_capture(
                f"diag port-eq-txcoeff -f -p {port}",
                interface,
                f"Get TX coeff data for physical port {port} via MGMT"
            )
            verify_port_eq_txcoeff_output(
                txcoeff_output,
                port,
                f"Verify TX coeff output for physical port {port} via MGMT"
            )

        log_step(8, "Port equalization stats validation completed successfully via MGMT")



    




    # --------------------------------------------------
    # Test Case : REFCLK Enable/Disable (TWI/UART)
    # --------------------------------------------------
    @pytest.mark.sample
    @pytest.mark.demo
    @pytest.mark.parametrize(
        "interface, label, tc_id",
        [
            pytest.param(i2cslaveaddress, "TWI",  "STMFD-18550", id="STMFD-18550",  marks=pytest.mark.twi),
            pytest.param(com_port,        "UART", "STMFD-18566", id="STMFD-18566",  marks=pytest.mark.uart),
        ]
    )
    def test_refclk_enable_disable(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        PRECONDITIONS:
        1. Configure the switch to the uninitialized state
        2. Program all the valid images and boot the switch into the main firmware
        3. Configure switch with one USP connected to Host and one DSP connected to endpoint
        4. Verify the enumeration status
        5. All the USP and DSP must be in L0 state

        TESTSTEPS:
        1. Connect the device using TWI/UART interface
        2. Bring up the DUT with valid images
        3. Verify the device is enumerated successfully
        4. Verify enable/disable REFCLK using velocity CLI command: velocitypci diag refclk <device> [OPTIONS]
        '''
        test_ports = [5, 4]

        log_step(1, f"Verify the device is loaded with valid firmware images before REFCLK test via {label}")
        ensure_main_fw_with_valid_images(
            i2cslaveaddress,
            fw_version,
            f"Ensure DUT is in Main FW with valid images before REFCLK test via {label}"
        )  

        log_step(2, f"Verify the device is enumerated successfully before REFCLK test via {label}")
        lspci_output = get_lspci_output(f"Verify device enumeration using lspci before REFCLK test via {label}")
        verify_enumeration_output(lspci_output)

        log_step(3, f"Verify all active USP and DSP ports are in L0 state before REFCLK test via {label}")
        status_output = run_command_with_fw_assert_capture(
            "status -f normal -v",
            interface,
            f"Check port status before REFCLK operation via {label}"
        )
        verify_velocitypci_status_output(status_output, f"Verify status output before REFCLK operation via {label}")
        verify_ports_in_l0(status_output, f"Verify links are in L0 state before REFCLK operation via {label}")

        for port in test_ports:
            log_step(4, f"Enable REFCLK output for port {port} via {label}")

            start_uart_background_capture()
            try:
                output = run_command_with_fw_assert_capture(
                    f"diag refclk -e -p {port}",
                    interface,
                    f"Enable REFCLK on Port {port} via {label}"
                )
            finally:
                console_output = stop_uart_background_capture(
                    f"Enable REFCLK on Port {port} via {label}"
                )

            verify_no_fw_assert_in_console(
                console_output,
                f"Enable REFCLK on Port {port} via {label}"
            )

            verify_refclk_output(
                output,
                "enable",
                port,
                f"Enable REFCLK on Port {port} via {label}"
            )

        for port in test_ports:
            log_step(5, f"Disable REFCLK output for port {port} via {label}")

            start_uart_background_capture()
            try:
                output = run_command_with_fw_assert_capture(
                    f"diag refclk -d -p {port}",
                    interface,
                    f"Disable REFCLK on Port {port} via {label}"
                )
            finally:
                console_output = stop_uart_background_capture(
                    f"Disable REFCLK on Port {port} via {label}"
                )
 
            verify_no_fw_assert_in_console(
                console_output,
                f"Disable REFCLK on Port {port} via {label}"
            )
 
            verify_refclk_output(
                output,
                "disable",
                port,
                f"Disable REFCLK on Port {port} via {label}"
            )

        for port in test_ports:
            log_step(6, f"Re-enable REFCLK output for port {port} via {label}")

            start_uart_background_capture()
            try:
                output = run_command_with_fw_assert_capture(
                    f"diag refclk -e -p {port}",
                    interface,
                    f"Re-enable REFCLK on Port {port} via {label}"
                )
            finally:
                console_output = stop_uart_background_capture(
                    f"Re-enable REFCLK on Port {port} via {label}"
                )

            verify_no_fw_assert_in_console(
                console_output,
                f"Re-enable REFCLK on Port {port} via {label}"
            )  

            verify_refclk_output(
                output,
                "enable",
                port,
                f"Re-enable REFCLK on Port {port} via {label}"
            )

        log_step(7, f"REFCLK enable/disable validation completed successfully via {label}")






    # --------------------------------------------------
    # Test Case : REFCLK Enable/Disable (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.sample
    @pytest.mark.demo
    @pytest.mark.STMFD_18567_MGMT_EP
    def test_refclk_enable_disable_mgmt(self):
        allure.dynamic.title("STMFD-18567")
        '''
        PRECONDITIONS:
        1. Configure the switch to the uninitialized state
        2. Program all the valid images and boot the switch into the main firmware
        3. Configure switch with one USP connected to Host and one DSP connected to endpoint
        4. Enable Management End Point interface on USP
        5. Verify the enumeration status
        6. All the USP and DSP must be in L0 state

        TESTSTEPS:
        1. Connect the device using Management End Point interface
        2. Bring up the DUT with valid images
        3. Verify the device is enumerated successfully
        4. Verify enable/disable REFCLK using velocity CLI command: velocitypci diag refclk <device> [OPTIONS]
        '''
        test_ports = [5, 4]

        log_step(1, "Verify the management endpoint device is enumerated and accessible")
        interface = ensure_mgmt_ep_ready()

        log_step(2, "Verify the device is loaded with valid firmware images before REFCLK test via MGMT")
        ensure_main_fw_with_valid_images(
            interface,
            fw_version,
            "Ensure DUT is in Main FW with valid images before REFCLK test via MGMT"
        )

        log_step(3, "Verify the device is enumerated successfully before REFCLK test via MGMT")
        lspci_output = get_lspci_output("Verify device enumeration using lspci before REFCLK test via MGMT")
        verify_enumeration_output(lspci_output)

        log_step(4, "Verify all active USP and DSP ports are in L0 state before REFCLK test via MGMT")
        status_output = run_command_with_fw_assert_capture(
            "status -f normal -v",
            interface,
            "Check port status before REFCLK operation via MGMT"
        )
        verify_velocitypci_status_output(status_output, "Verify status output before REFCLK operation via MGMT")
        verify_ports_in_l0(status_output, "Verify links are in L0 state before REFCLK operation via MGMT")

        for port in test_ports:
            log_step(5, f"Enable REFCLK output for port {port} via MGMT")
            start_uart_background_capture()
            try:
                output = run_command_with_fw_assert_capture(
                    f"diag refclk -e -p {port}",
                    interface,
                    f"Enable REFCLK on Port {port} via MGMT"
                )
            finally:
                console_output = stop_uart_background_capture(
                    f"Enable REFCLK on Port {port} via MGMT"
                )

            verify_no_fw_assert_in_console(
                console_output,
                f"Enable REFCLK on Port {port} via MGMT"
            )

            verify_refclk_output(
                output,
                "enable",
                port,
                f"Enable REFCLK on Port {port} via MGMT"
            )

        for port in test_ports:
            log_step(6, f"Disable REFCLK output for port {port} via MGMT")
            start_uart_background_capture()
            try:
                output = run_command_with_fw_assert_capture(
                    f"diag refclk -d -p {port}",
                    interface,
                    f"Disable REFCLK on Port {port} via MGMT"
            )
            finally:
                console_output = stop_uart_background_capture(
                    f"Disable REFCLK on Port {port} via MGMT"
                )

            verify_no_fw_assert_in_console(
                console_output,
                f"Disable REFCLK on Port {port} via MGMT"
            )

            verify_refclk_output(
                output,
                "disable",
                port,
                f"Disable REFCLK on Port {port} via MGMT"
            )

        for port in test_ports:
            log_step(7, f"Re-enable REFCLK output for port {port} via MGMT")
            start_uart_background_capture()
            try:
                output = run_command_with_fw_assert_capture(
                    f"diag refclk -e -p {port}",
                    interface,
                    f"Re-enable REFCLK on Port {port} via MGMT"
                )
            finally:
                console_output = stop_uart_background_capture(
                    f"Re-enable REFCLK on Port {port} via MGMT"
            )

            verify_no_fw_assert_in_console(
                console_output,
                f"Re-enable REFCLK on Port {port} via MGMT"
            )

            verify_refclk_output(
                output,
                "enable",
                port,
                f"Re-enable REFCLK on Port {port} via MGMT"
            )

        log_step(8, "REFCLK enable/disable validation completed successfully via MGMT") 
    



    # --------------------------------------------------
    # Test Case : STMFD-18526 (TWI)
    #             STMFD-18576 (UART)
    # --------------------------------------------------
    @pytest.mark.parametrize(
       "interface, label, tc_id",
       [
           pytest.param(i2cslaveaddress, "TWI",  "STMFD-18526", id="STMFD-18526",  marks=pytest.mark.twi),
           pytest.param(com_port,        "UART", "STMFD-18576", id="STMFD-18576",  marks=pytest.mark.uart),
       ]
    )
    def test_diag_loopback_twi_uart(self, interface, label, tc_id):
        allure.dynamic.title(tc_id)
        '''
        PRECONDITIONS:
        1. Configure the switch to the uninitialized state
        2. Program all the valid images and boot the switch into the main firmware
        3. Configure switch with one USP connected to Host and one DSP connected to endpoint
        4.  Verify the enumeration status
        5. All the USP and DSP must be in L0 state

        TESTSTEPS:
        1. Bring up the DUT with valid images
        2. Verify the device is enumerated successfully
        3. Enable loopback on selected ports using velocity CLI command
        4. Verify loopback is enabled on the selected ports
        5. Disable loopback on selected ports
        6. Verify loopback is disabled on the selected ports
        '''
        test_ports = [7, 4]

        log_step(1, f"Verify the device is loaded with valid firmware images before loopback test via {label}")
        ensure_main_fw_with_valid_images(
            i2cslaveaddress,
            fw_version,
            f"Ensure DUT is in Main FW with valid images before loopback test via {label}"
        )

        log_step(2, f"Verify the device is enumerated successfully before loopback test via {label}")
        lspci_output = get_lspci_output(f"Verify device enumeration using lspci before loopback test via {label}")
        verify_enumeration_output(lspci_output)

        log_step(3, f"Verify all active USP and DSP ports are in L0 state before loopback test via {label}")
        status_output = run_command_with_fw_assert_capture(
            "status -f normal -v",
            interface,
            f"Check port status before loopback test via {label}"
        )
        verify_velocitypci_status_output(status_output, f"Verify status output before loopback test via {label}")
        verify_ports_in_l0(status_output, f"Verify USP and DSP are in L0 state before loopback test via {label}")

        try:
            for port in test_ports:
                log_step(4, f"Enable internal loopback on physical port {port} via {label}")
                enable_output = velocity_diag_loopback_enable(
                    interface,
                    port,
                    f"Enable internal loopback on port {port} via {label}"
                )
                verify_loopback_enabled_output(
                    enable_output,
                    port,
                    f"Verify loopback enabled on port {port} via {label}"
                )

                log_step(5, f"Disable internal loopback on physical port {port} via {label}")
                disable_output = velocity_diag_loopback_disable(
                    interface,
                    port,
                    f"Disable internal loopback on port {port} via {label}"
                )
                verify_loopback_disabled_output(
                    disable_output,
                    port,
                    f"Verify loopback disabled on port {port} via {label}"
                )

        finally:
           for port in test_ports:
               try:
                   velocity_diag_loopback_disable(
                       interface,
                       port,
                       f"Cleanup: disable loopback on port {port} via {label}"
                   )
               except Exception:
                   pass


    # --------------------------------------------------
    # Test Case : STMFD-18577 (MGMT-EP)
    # --------------------------------------------------
    @pytest.mark.STMFD_18577_MGMT_EP
    def test_diag_loopback_mgmt(self):

        '''
        PRECONDITIONS:
        1. Configure the switch to the uninitialized state
        2. Program all the valid images and boot the switch into the main firmware
        3. Configure switch with one USP connected to Host and one DSP connected to endpoint
        4. Enable Management End Point interface
        5. Verify the enumeration status
        6. All the USP and DSP must be in L0 state

        TESTSTEPS:
        1. Bring up the DUT with valid images
        2. Connect using Management End Point interface
        3. Verify the device is enumerated successfully
        4. Enable loopback on selected ports using velocity CLI command
        5. Verify loopback is enabled on the selected ports
        6. Disable loopback on selected ports
        7. Verify loopback is disabled on the selected ports
        '''
        interface = ensure_mgmt_ep_ready()
        test_ports = [7, 4]

        log_step(1, "Verify the device is loaded with valid firmware images before loopback test via MGMT")
        ensure_main_fw_with_valid_images(
            interface,
            fw_version,
            "Ensure DUT is in Main FW with valid images before loopback test via MGMT"
        )

        log_step(2, "Verify the device is enumerated successfully before loopback test via MGMT")
        lspci_output = get_lspci_output("Verify device enumeration using lspci before loopback test via MGMT")
        verify_enumeration_output(lspci_output)

        log_step(3, "Verify all active USP and DSP ports are in L0 state before loopback test via MGMT")
        status_output = run_command_with_fw_assert_capture(
            "status -f normal -v",
            interface,
            "Check port status before loopback test via MGMT"
        )
        verify_velocitypci_status_output(status_output, "Verify status output before loopback test via MGMT")
        verify_ports_in_l0(status_output, "Verify USP and DSP are in L0 state before loopback test via MGMT")

        try:
            for port in test_ports:
                log_step(4, f"Enable internal loopback on physical port {port} via MGMT")
                enable_output = velocity_diag_loopback_enable(
                    interface,
                    port,
                    f"Enable internal loopback on port {port} via MGMT"
                )
                verify_loopback_enabled_output(
                    enable_output,
                    port,
                    f"Verify loopback enabled on port {port} via MGMT"
                )

                log_step(5, f"Disable internal loopback on physical port {port} via MGMT")
                disable_output = velocity_diag_loopback_disable(
                    interface,
                    port,
                    f"Disable internal loopback on port {port} via MGMT"
                )
                verify_loopback_disabled_output(
                    disable_output,
                    port,
                    f"Verify loopback disabled on port {port} via MGMT"
                )

        finally:
            for port in test_ports:
                try:
                    velocity_diag_loopback_disable(
                        interface,
                        port,
                        f"Cleanup: disable loopback on port {port} via MGMT"
                    )
                except Exception:
                    pass




    # --------------------------------------------------
    # Test Case : STMFD-9118
    # --------------------------------------------------
    @pytest.mark.sanity
    def test_image_upload(self):
        '''
        TESTSTEPS:
        1.  Program BL2 recovery image to OCR using "MRPC Image Transfer - Transfer" command
        2.  Check that the image transfer is successful
        3.  Execute "fw-execute" command
        4.  Verify device enters into BL2 UART menu
        5.  Using "XMODEM Transfer" on UART console copy BL2 image into SPI flash
        6.  Repeat step-5 for following images:
            - Key Manifest (if the device is in initialized secure state)
            - Configuration Data
            - Main Firmware
        7. Toggle all the images using UART Toggle menu
        8.  Reset the device
        9.  Check that the device boots up with all the active programmed images
        '''
        boot_option_numbers("\r")
        boot_option_string("Show Partition Status")
        image_transfer_xmodem("1", "/home/stmfd/Rajini/v05_00_20_33/external/images/unsigned/", "pci100x_partmap.fwimg")
        boot_option_numbers("\r")
        image_transfer_xmodem("1", "/home/stmfd/Rajini/v05_00_20_33/external/images/unsigned/", "pci100x_a0_bl2_fw_v05_00_20_33.fwimg")
        boot_option_numbers("\r")
        boot_option_numbers("5", "Toggle the image")
        boot_option_numbers("\r")
        boot_option_numbers("1", "Toggle BL2")
        boot_option_numbers("\r")
        boot_option_numbers("6", "Return to Main Menu")
        boot_option_numbers("\r")
        output = boot_option_numbers("4", "Show partition Info")
        match = re.search(r"BL2_1\s+:\s+v\s+-\s+\([a-z0-9]+.([x0-9]+)\)", str(output))
        if match:
            ver = match.group(1)
            validate_output(version[-4:], f"== {ver[-4:]}", "Error: BL2 is not loaded successfully")
        boot_option_numbers("\r")
        image_transfer_xmodem("1", "/home/stmfd/Rajini/v05_00_20_33/external/images/unsigned/", "pci100x_a0_bl2_fw_v05_00_20_33.fwimg")
        boot_option_numbers("\r")
        output = boot_option_numbers("4", "Show partition Info")
        match = re.search(r"BL2_0\s+:\s+v\s+-\s+\([a-z0-9]+.([x0-9]+)\)", str(output))
        if match:
            ver = match.group(1)
            validate_output(version[-4:], f"== {ver[-4:]}", "Error: BL2 is not toggled and loaded successfully")
        boot_option_numbers("\r")
        image_transfer_xmodem("1", "/home/stmfd/Rajini/v05_00_20_33/external/images/unsigned/", "pci100x_a0_func_fw_v05_00_20_33.fwimg")
        image_transfer_xmodem("1", "/home/stmfd/Rajini/v05_00_20_33/external/images/unsigned/", "cfg_pci1003_evb_revC.fwimg")
        boot_option_numbers("\r")
        boot_option_numbers("5", "Toggle the image")
        boot_option_numbers("\r")
        boot_option_numbers("4", "Toggle CFG and Main FW")
        boot_option_numbers("\r")
        boot_option_numbers("6", "Return to Main Menu")
        boot_option_numbers("\r")
        output = boot_option_numbers("4", "Show partition Info")
        match = re.search(r"DATA1\s+:\s+v\s+-\s+\([a-z0-9]+.([x0-9]+)\)", str(output))
        if match:
            fw = re.search(r"IMG1\s+:\s+v\s+-\s+\([a-z0-9]+.([x0-9]+)\)", str(output))
            if fw:
                ver1 = match.group(1)
                ver2 = fw.group(1)
                validate_output(
                    version[-4:] == ver1[-4:] and version[-4:] == ver2[-4:],
                    "== True",
                    "Error: FW and config files are not loaded successfully"
                )

    

