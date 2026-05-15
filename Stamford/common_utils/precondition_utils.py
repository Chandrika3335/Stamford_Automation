#
#import os
#import re
#import time
#import pytest
#import allure
#import subprocess
#
#from common import *
#from common.logger import get_logger
#from Stamford.common_utils.testbed_config import *
#from Stamford.common_utils.cli_utils import velocity_cli_run
#from Stamford.common_utils.verify_utils import verify_info_command, verify_fw_info_active_versions
#from common import validate_output
#
#
#
#def is_device_accessible(interface):
#    cmd = f"echo {pc_pwd} | sudo -S velocitypci mfg info {interface}"
#    res = subprocess.run(
#        cmd,
#        shell=True,
#        stdout=subprocess.PIPE,
#        stderr=subprocess.PIPE,
#        text=True
#    )
#    output = (res.stdout.strip() + "\n" + res.stderr.strip()).strip()
#    return res.returncode == 0 and "Current Boot Phase:" in output
#@allure.step("Ensure setup is alive")
#def ensure_setup_alive():
#    msg = get_logger#()
#    def log_info(text):
#        if msg:
#            msg.info(text)
#        else:
#            print(text)
#    if is_device_accessible(i2cslaveaddress):
#        log_info(f"Setup alive via TWI interface: {i2cslaveaddress}")
#        return True
#    try:
#        if devpath and is_device_accessible(devpath):
#            log_info(f"Setup alive via MGMT interface: {devpath}")
#            return True
#    except Exception:
#        pass
#    pytest.fail(
#        "Setup health check failed. Device is not accessible via TWI or MGMT interface. "
#        "Environment recovery/reboot may be required."
#    )
#
#def safe_log_info(msg, text):
#    if msg:
#        msg.info(text)
#    else:
#        print(text)
#
#
#@allure.step("Ensure device is in expected boot phase")
#def ensure_boot_phase(interface, expected_phase, teststep):
#    output = velocity_cli_run("mfg info", interface, teststep)
#    match = re.search(r"Current Boot Phase:\s+(.+)", output)
#    validate_output(bool(match), "== True", f"Error: Could not parse boot phase for {teststep}")
#    validate_output(match.group(1).strip(), f"== {expected_phase}", f"Error: Device is not in {expected_phase} for {teststep}")
#    return output
#
#
#@allure.step("Ensure device is in Main Firmware")
#def ensure_main_firmware(interface, teststep="Ensure device is in Main Firmware"):
#    return ensure_boot_phase(interface, "Main Firmware", teststep)
#
#
#@allure.step("Ensure DUT has valid images")
#def ensure_valid_images(interface, expected_version, teststep="Ensure DUT has valid images"):
#    output = velocity_cli_run("fw-info", interface, teststep)
#    verify_fw_info_active_versions(output, expected_version)
#    return output
#
#
#@allure.step("Ensure DUT is in Main FW with valid images")
#def ensure_main_fw_with_valid_images(interface, expected_version, teststep="Ensure DUT is in Main FW with valid images"):
#    info_output = velocity_cli_run("info", interface, teststep)
#    verify_info_command(info_output, teststep)
#
#    fw_output = velocity_cli_run("fw-info", interface, teststep)
#    verify_fw_info_active_versions(fw_output, expected_version)
#    return fw_output
#
#
#def is_mgmt_ep_present():
#    return bool(devpath and os.path.exists(devpath))
#
#
#def run_shell_command_safe(cmd):
#    """
#    Safe shell execution that does not pytest.fail on non-zero rc.
#    Returns (rc, combined_output)
#    """
#    res = subprocess.run(
#        cmd,
#        shell=True,
#        stdout=subprocess.PIPE,
#        stderr=subprocess.PIPE,
#        text=True
#    )
#    combined_output = (res.stdout.strip() + "\n" + res.stderr.strip()).strip()
#    return res.returncode, combined_output
#
#
#def load_mgmt_ep_driver_safe(driver_path):
#    cmd = f"echo {pc_pwd} | sudo -S insmod {driver_path}"
#    return run_shell_command_safe(cmd)
#
#
#def unload_mgmt_ep_driver_safe(module_name="switchtec"):
#    cmd = f"echo {pc_pwd} | sudo -S rmmod {module_name}"
#    return run_shell_command_safe(cmd)
#
#
#
#def probe_mgmt_ep():
#    """
#    Safe probe for MGMT EP.
#    Does NOT fail test automatically.
#    Returns: (rc, combined_output)
#    """
#    cmd = f"echo {pc_pwd} | sudo -S velocitypci mfg info {devpath}"
#    return run_shell_command_safe(cmd)
#
#
#
#@allure.step("Ensure MGMT EP is ready")
#def ensure_mgmt_ep_ready():
#    msg = get_logger()
#
#    def log_info(text):
#        if msg:
#            msg.info(text)
#        else:
#            print(text)
#
#    mgmt_dev = find_accessible_mgmt_device()
#    if mgmt_dev:
#        log_info(f"MGMT EP is accessible at {mgmt_dev}")
#        return mgmt_dev
#
#    pytest.skip("No accessible MGMT endpoint found. Skipping MGMT testcase.")





import os
import re
import glob
import pytest
import allure
import subprocess

from common import *
from common.logger import get_logger
from Stamford.common_utils.testbed_config import *
from Stamford.common_utils.cli_utils import velocity_cli_run
from Stamford.common_utils.verify_utils import verify_info_command, verify_fw_info_active_versions
from common import validate_output


def is_device_accessible(interface):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci mfg info {interface}"
    res = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    output = (res.stdout.strip() + "\n" + res.stderr.strip()).strip()
    return res.returncode == 0 and "Current Boot Phase:" in output


@allure.step("Ensure setup is alive")
def ensure_setup_alive():
    msg = get_logger()

    def log_info(text):
        if msg:
            msg.info(text)
        else:
            print(text)

    if is_device_accessible(i2cslaveaddress):
        log_info(f"Setup alive via TWI interface: {i2cslaveaddress}")
        return True

    try:
        if devpath and is_device_accessible(devpath):
            log_info(f"Setup alive via MGMT interface: {devpath}")
            return True
    except Exception:
        pass

    pytest.fail("Setup health check failed. Device is not accessible via TWI or MGMT interface. Environment recovery/reboot may be required.")


@allure.step("Ensure device is in expected boot phase")
def ensure_boot_phase(interface, expected_phase, teststep):
    output = velocity_cli_run("mfg info", interface, teststep)
    match = re.search(r"Current Boot Phase:\s+(.+)", output)
    validate_output(bool(match), "== True", f"Error: Could not parse boot phase for {teststep}")
    validate_output(match.group(1).strip(), f"== {expected_phase}", f"Error: Device is not in {expected_phase} for {teststep}")
    return output


@allure.step("Ensure device is in Main Firmware")
def ensure_main_firmware(interface, teststep="Ensure device is in Main Firmware"):
    return ensure_boot_phase(interface, "Main Firmware", teststep)


@allure.step("Ensure DUT has valid images")
def ensure_valid_images(interface, expected_version, teststep="Ensure DUT has valid images"):
    output = velocity_cli_run("fw-info", interface, teststep)
    verify_fw_info_active_versions(output, expected_version)
    return output


@allure.step("Ensure DUT is in Main FW with valid images")
def ensure_main_fw_with_valid_images(interface, expected_version, teststep="Ensure DUT is in Main FW with valid images"):
    info_output = velocity_cli_run("mfg info", interface, teststep)
    verify_info_command(info_output, teststep)
    fw_output = velocity_cli_run("fw-info", interface, teststep)
    verify_fw_info_active_versions(fw_output, expected_version)
    return fw_output

'''
@allure.step("Ensure MGMT EP is ready")
def ensure_mgmt_ep_ready():
    if not is_device_accessible(devpath):
        pytest.skip("MGMT endpoint is not accessible. Skipping MGMT testcase.")
    return True

'''



@allure.step("Ensure MGMT EP is ready")
def ensure_mgmt_ep_ready():
    msg = get_logger()

    def log_info(text):
        if msg:
            msg.info(text)
        else:
            print(text)

    candidates = []

    if 'devpath' in globals() and devpath:
        candidates.append(devpath)

    for dev in sorted(glob.glob("/dev/switchtec*")):
        if dev not in candidates:
            candidates.append(dev)

    for dev in candidates:
        if is_device_accessible(dev):
            log_info(f"MGMT EP is accessible at {dev}")
            return dev
        else:
            log_info(f"MGMT EP not accessible at {dev}")



















# Stamford/common_utils/precondition_utils.py

#import os
#import re
#import time
#import glob
#import pytest
#import allure
#import subprocess
#import paramiko
#import socket
#
#from common import *
#from common.logger import get_logger
#from Stamford.common_utils.testbed_config import *
#from Stamford.common_utils.cli_utils import velocity_cli_run
#from Stamford.common_utils.verify_utils import verify_info_command, verify_fw_info_active_versions
#from common import validate_output
#
#
#def safe_log_info(msg, text):
#    if msg:
#        msg.info(text)
#    else:
#        print(text)
#
#
#def is_device_accessible(interface):
#    cmd = f"echo {pc_pwd} | sudo -S velocitypci mfg info {interface}"
#    res = subprocess.run(
#        cmd,
#        shell=True,
#        stdout=subprocess.PIPE,
#        stderr=subprocess.PIPE,
#        text=True
#    )
#    output = (res.stdout.strip() + "\n" + res.stderr.strip()).strip()
#    return res.returncode == 0 and "Current Boot Phase:" in output
#
#
#@allure.step("Ensure setup is alive")
#def ensure_setup_alive():
#    msg = get_logger()
#
#    def log_info(text):
#        if msg:
#            msg.info(text)
#        else:
#            print(text)
#
#    if is_device_accessible(i2cslaveaddress):
#        log_info(f"Setup alive via TWI interface: {i2cslaveaddress}")
#        return True
#
#    try:
#        mgmt_dev = find_accessible_mgmt_device()
#        if mgmt_dev:
#            log_info(f"Setup alive via MGMT interface: {mgmt_dev}")
#            return True
#    except Exception:
#        pass
#
#    pytest.fail(
#        "Setup health check failed. Device is not accessible via TWI or MGMT interface. "
#        "Environment recovery/reboot may be required."
#    )
#
#
#@allure.step("Ensure device is in expected boot phase")
#def ensure_boot_phase(interface, expected_phase, teststep):
#    output = velocity_cli_run("mfg info", interface, teststep)
#    match = re.search(r"Current Boot Phase:\s+(.+)", output)
#    validate_output(bool(match), "== True", f"Error: Could not parse boot phase for {teststep}")
#    validate_output(match.group(1).strip(), f"== {expected_phase}", f"Error: Device is not in {expected_phase} for {teststep}")
#    return output
#
#
#@allure.step("Ensure device is in Main Firmware")
#def ensure_main_firmware(interface, teststep="Ensure device is in Main Firmware"):
#    return ensure_boot_phase(interface, "Main Firmware", teststep)
#
#
#@allure.step("Ensure DUT has valid images")
#def ensure_valid_images(interface, expected_version, teststep="Ensure DUT has valid images"):
#    output = velocity_cli_run("fw-info", interface, teststep)
#    verify_fw_info_active_versions(output, expected_version)
#    return output
#
#
#@allure.step("Ensure DUT is in Main FW with valid images")
#def ensure_main_fw_with_valid_images(interface, expected_version, teststep="Ensure DUT is in Main FW with valid images"):
#    info_output = velocity_cli_run("mfg info", interface, teststep)
#    verify_info_command(info_output, teststep)
#
#    fw_output = velocity_cli_run("fw-info", interface, teststep)
#    verify_fw_info_active_versions(fw_output, expected_version)
#    return fw_output
#
#
#def is_mgmt_ep_present():
#    return bool(devpath and os.path.exists(devpath))
#
#
#def run_shell_command_safe(cmd):
#    res = subprocess.run(
#        cmd,
#        shell=True,
#        stdout=subprocess.PIPE,
#        stderr=subprocess.PIPE,
#        text=True
#    )
#    combined_output = (res.stdout.strip() + "\n" + res.stderr.strip()).strip()
#    return res.returncode, combined_output
#
#
#def _is_host_reachable(host, port=22, timeout=5):
#    try:
#        with socket.create_connection((host, port), timeout=timeout):
#            return True
#    except (socket.timeout, ConnectionRefusedError, OSError):
#        return False
#
#
#def _ssh_execute(host, port, username, password, command):
#    msg = get_logger()
#    try:
#        ssh = paramiko.SSHClient()
#        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
#        ssh.connect(
#            hostname=host,
#            port=port,
#            username=username,
#            password=password,
#            timeout=60
#        )
#
#        if command.startswith("sudo "):
#            command = f"echo {password} | sudo -S {command[5:]}"
#
#        stdin, stdout, stderr = ssh.exec_command(command)
#        output = stdout.read().decode()
#        error = stderr.read().decode()
#        ssh.close()
#
#        safe_log_info(msg, f"SSH command output: {output}")
#        if error:
#            safe_log_info(msg, f"SSH command stderr: {error}")
#
#        return True, output
#
#    except Exception as e:
#        if msg:
#            msg.error(f"SSH execution failed: {e}")
#        else:
#            print(f"SSH execution failed: {e}")
#        return False, str(e)
#
#
#def _reboot_pc_and_wait(host, port, username, password):
#    msg = get_logger()
#
#    safe_log_info(msg, f"Sending reboot command to {host}...")
#    success, _ = _ssh_execute(host, port, username, password, "sudo reboot")
#    if not success:
#        safe_log_info(msg, "Failed to send reboot command!")
#        return False
#
#    safe_log_info(msg, "Waiting for PC to go offline...")
#    for _ in range(30):
#        if not _is_host_reachable(host, port):
#            break
#        time.sleep(5)
#
#    safe_log_info(msg, "Waiting for PC to come back online...")
#    for _ in range(60):
#        if _is_host_reachable(host, port):
#            break
#        time.sleep(5)
#    else:
#        safe_log_info(msg, f"PC {host} did not come back online after reboot!")
#        return False
#
#    time.sleep(30)
#    safe_log_info(msg, "PC is back online!")
#    return True
#
#
#def _load_mgmt_ep_driver():
#    msg = get_logger()
#
#    # driver_path should be in setup.yaml
#    # example:
#    # driver_path: /root/NTB_SETUP/switchtec-kernel/switchtec.ko
#
#    safe_log_info(msg, f"Loading switchtec driver from {driver_path} ...")
#    result = subprocess.run(
#        f"echo {pc_pwd} | sudo -S insmod {driver_path}",
#        shell=True,
#        capture_output=True,
#        text=True
#    )
#
#    output = (result.stdout.strip() + "\n" + result.stderr.strip()).strip()
#    safe_log_info(msg, f"insmod output: {output}")
#
#    if result.returncode != 0 and "File exists" not in output:
#        pytest.fail(f"Failed to load switchtec driver. Output: {output}")
#
#    time.sleep(3)
#
#    result = subprocess.run(
#        "lsmod | grep switchtec",
#        shell=True,
#        capture_output=True,
#        text=True
#    )
#    safe_log_info(msg, f"lsmod output: {result.stdout}")
#
#    return True
#
#
#def find_accessible_mgmt_device():
#    candidates = []
#
#    if 'devpath' in globals() and devpath:
#        candidates.append(devpath)
#
#    for dev in sorted(glob.glob("/dev/switchtec*")):
#        if dev not in candidates:
#            candidates.append(dev)
#
#    for dev in candidates:
#        try:
#            if is_device_accessible(dev):
#                return dev
#        except Exception:
#            pass
#
#    return None
#
#
#@allure.step("Ensure MGMT EP is ready")
#def ensure_mgmt_ep_ready():
#    msg = get_logger()
#
#    def log_info(text):
#        if msg:
#            msg.info(text)
#        else:
#            print(text)
#
#    # Step 1: Check whether endpoint is accessible
#    mgmt_dev = find_accessible_mgmt_device()
#    if mgmt_dev:
#        log_info(f"MGMT EP is accessible at {mgmt_dev}")
#        return mgmt_dev
#
#    log_info("MGMT EP is not accessible. Rebooting PC and reloading driver...")
#
#    # Step 2: Reboot remote PC
#    reboot_ok = _reboot_pc_and_wait(
#        host=pc_ip,
#        port=22,
#        username=pc_uname,
#        password=pc_pwd
#    )
#    if not reboot_ok:
#        pytest.fail("MGMT EP not accessible and remote PC reboot failed.")
#
#    # Step 3: Load driver after reboot
#    _load_mgmt_ep_driver()
#    time.sleep(5)
#
#    # Step 4: Re-check endpoint accessibility
#    mgmt_dev = find_accessible_mgmt_device()
#    if mgmt_dev:
#        log_info(f"MGMT EP recovered and is accessible at {mgmt_dev}")
#        return mgmt_dev
#
#    pytest.fail("MGMT EP is still not accessible even after PC reboot and driver reload.")
#
#
#def ensure_serial_port_free(serial_port):
#    msg = get_logger()
#
#    def log_info(text):
#        if msg:
#            msg.info(text)
#        else:
#            print(text)
#
#    def log_error(text):
#        if msg:
#            msg.error(text)
#        else:
#            print(text)
#
#    cmd = f"lsof -t {serial_port}"
#    res = subprocess.run(
#        cmd,
#        shell=True,
#        stdout=subprocess.PIPE,
#        stderr=subprocess.PIPE,
#        text=True
#    )
#    pids = [pid.strip() for pid in res.stdout.splitlines() if pid.strip()]
#
#    if not pids:
#        log_info(f"Serial port {serial_port} is free")
#        return True
#
#    log_info(f"Serial port {serial_port} is busy. PIDs: {', '.join(pids)}")
#
#    for pid in pids:
#        subprocess.run(
#            f"kill -9 {pid}",
#            shell=True,
#            stdout=subprocess.PIPE,
#            stderr=subprocess.PIPE,
#            text=True
#        )
#        log_info(f"Killed PID {pid} using serial port {serial_port}")
#
#    time.sleep(2)
#
#    res = subprocess.run(
#        cmd,
#        shell=True,
#        stdout=subprocess.PIPE,
#        stderr=subprocess.PIPE,
#        text=True
#    )
#    remaining_pids = [pid.strip() for pid in res.stdout.splitlines() if pid.strip()]
#
#    if remaining_pids:
#        log_error(f"Serial port {serial_port} is still busy after killing processes: {', '.join(remaining_pids)}")
#        pytest.fail(f"Serial port {serial_port} is still busy after kill attempt")
#
#    log_info(f"Serial port {serial_port} is now free")
#    return True
#
#
#def ensure_uart_ready():
#    ensure_serial_port_free(com_port)
#    return com_port
#
#
#def ensure_twi_ready():
#    if not is_device_accessible(i2cslaveaddress):
#        pytest.fail(f"TWI interface is not accessible: {i2cslaveaddress}")
#    return i2cslaveaddress


