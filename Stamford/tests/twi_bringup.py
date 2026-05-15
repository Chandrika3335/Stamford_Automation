from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re


class Test_IMAGE_UPGRADE_TWI:
    '''Full image upgrade and bring-up using TWI interface'''

    @pytest.mark.sanity
    def test_image_upgrade_twi(self):
        # Dynamically find setup.yaml in the Stamford folder
        base_dir = os.path.dirname(os.path.abspath(__file__))
        yaml_path = os.path.abspath(os.path.join(base_dir, "..", "setup.yaml"))

        # Load device and version from YAML/config
        with open(yaml_path, 'r') as f:
            config = yaml.safe_load(f)
        interface = config['i2cslaveaddress']
        expected_version = config.get('version', '05.00.20.34')

        # Image paths (update as per your environment)
        bl2_rcvry_img = "/home/stmfd/v05_00_20_34/external/images/unsigned/pci100x_a0_bl2_rcvry_fw_v05_00_20_34.fwimg"
        partmap_img   = "/home/stmfd/v05_00_20_34/external/images/unsigned/pci100x_partmap.fwimg"
        bl2_fw_img    = "/home/stmfd/v05_00_20_34/external/images/unsigned/pci100x_a0_bl2_fw_v05_00_20_34.fwimg"
        cfg_img       = "/home/stmfd/v05_00_20_34/external/images/unsigned/cfg_pci1003_evb_revC.fwimg"
        main_fw_img   = "/home/stmfd/v05_00_20_34/external/images/unsigned/pci100x_a0_func_fw_v05_00_20_34.fwimg"

        # 1. Load BL2 recovery
        output = velocity_cli_run("mfg fw-transfer", f"{interface} {bl2_rcvry_img} --yes", "sw-transfer BL2_rcvry")
        print_clean_output(output)
        if not verify_fw_transfer(output, "sw-transfer BL2_rcvry"):
            pytest.fail("fw-transfer failed")

        # 2. Execute BL2 recovery
        output = velocity_cli_run("mfg fw-execute --yes", interface, "sw-execute BL2_rcvry")
        print_clean_output(output)
        if not verify_fw_execute(output, "sw-execute BL2_rcvry"):
            pytest.fail("fw-execute failed")

        # 3. Update PARTMAP
        output = velocity_cli_run("fw-update", f"{interface} {partmap_img} --yes", "fw-update PARTMAP")
        print_clean_output(output)
        if not verify_fw_update(output, "fw-update PARTMAP"):
            pytest.fail("fw-update PARTMAP failed")

        # 4. Update BL2_FW
        output = velocity_cli_run("fw-update", f"{interface} {bl2_fw_img} --yes", "fw-update BL2_FW")
        print_clean_output(output)
        if not verify_fw_update(output, "fw-update BL2_FW"):
            pytest.fail("fw-update BL2_FW failed")

        # 5. Toggle BL2
        output = velocity_cli_run("fw-toggle", f"{interface} -b", "fw-toggle BL2")
        print_clean_output(output)
        if not verify_fw_toggle(output, "fw-toggle BL2"):
            pytest.fail("fw-toggle BL2 failed")

        # 6. Update BL2_FW again
        #output = velocity_cli_run("fw-update", f"{interface} {bl2_fw_img} --yes", "fw-update BL2_FW again")
        print_clean_output(output)
        if not verify_fw_update(output, "fw-update BL2_FW again"):
            pytest.fail("fw-update BL2_FW again failed")

        # 7. Update CFG
        output = velocity_cli_run("fw-update", f"{interface} {cfg_img} --yes", "fw-update CFG")
        print_clean_output(output)
        if not verify_fw_update(output, "fw-update CFG"):
            pytest.fail("fw-update CFG failed")

        # 8. Update MAINFW
        output = velocity_cli_run("fw-update", f"{interface} {main_fw_img} --yes", "fw-update MAINFW")
        print_clean_output(output)
        if not verify_fw_update(output, "fw-update MAINFW"):
            pytest.fail("fw-update MAINFW failed")

        # 9. Toggle CFG and MAINFW
        output = velocity_cli_run("fw-toggle", f"{interface} -c -f", "fw-toggle CFG and MAINFW")
        print_clean_output(output)
        if not verify_fw_toggle(output, "fw-toggle CFG and MAINFW"):
            pytest.fail("fw-toggle CFG and MAINFW failed")

        # 10. Update CFG and MAINFW again
        output = velocity_cli_run("fw-update", f"{interface} {cfg_img} --yes", "fw-update CFG again")
        print_clean_output(output)
        if not verify_fw_update(output, "fw-update CFG again"):
            pytest.fail("fw-update CFG again failed")

        output = velocity_cli_run("fw-update", f"{interface} {main_fw_img} --yes", "fw-update MAINFW again")
        
        if not verify_fw_update(output, "fw-update MAINFW again"):
            pytest.fail("fw-update MAINFW again failed")

        # 11. Manual reset
        stamford_manual_reset()

        # 12. Scan for new slave address after reset
        new_device_main = find_new_slave_address()
        if not new_device_main:
            pytest.fail("No new I2C device found after reset!")

        # 13. Update YAML with new address
        update_yaml_slave_address(yaml_path, new_device_main)

        # 14. Bring up the device and check new slave address and version
        output = velocity_cli_run("fw-info", new_device_main, "fw-info after bring-up")
        print_clean_output(output)
        if not verify_fw_info_main_fw(output, expected_version, "fw-info after bring-up"):
            pytest.fail("Main FW not running or version mismatch after bring-up")
        if new_device_main not in output:
            pytest.fail(f"Device did not come up at new slave address {new_device_main}")

        print("\n✅ Test Passed: DUT is loaded with all valid images and device is up using TWI interface.\n")

