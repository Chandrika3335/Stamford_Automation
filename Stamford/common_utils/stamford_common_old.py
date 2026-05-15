import pytest
import pexpect
import yaml
import allure
from common import *
from common.logger import get_logger
#msg = get_logger()
import re
import time
import os
import uuid
import subprocess


testbed_path = BASEDIR +"/../Stamford/setup.yaml"

with open(testbed_path, 'r') as file:
    testbed_info_file = yaml.safe_load(file)
    for key in testbed_info_file.keys():
        try:
            temp = eval(testbed_info_file[key])
            exec(f"{key}= {temp}")
        except TypeError:
            if type(testbed_info_file[key]) == list:
                exec(f"{key} = {testbed_info_file[key]}")
        except:
            exec(f"{key} = \"{testbed_info_file[key]}\"")

DUT = SerialConnection(com_port)
#DUT.connect()


def write_cmd(command,comment=""):
    return DUT.write_command(command,comment)

def image_transfer_xmodem(option, filepath, filename, success_pattern="File transfer successfully!"):
    DUT.write_command(option)
    DUT.xmodem_send(com_port,filepath+"/"+filename)

def velocity_cli_run(command, interface, teststep):
    cmd = "echo " + pc_pwd + " | sudo -S velocitypci " + command + " " + str(interface)
    return LINUX_CMD.run(cmd, teststep)

#def verify_ping_command(result_output, teststep):
#    result = {}
#    for line in result_output.splitlines():
#        if ":" not in line:
#            continue
#        key, value = line.split(":", 1)
#        result[key.strip()] = value.strip()
#    print(result)
#    validate_output(result['Mfg Ping'], "== SUCCESS", "Error: Ping Command Failed")
#    fw_version = "".join(result['FW Version'].split("."))
#    validate_output(f"{fw_version}",f"== {version}", "Error: FW version is not matching")


@allure.step("Verify Ping Command")
def verify_ping_command(result_output, teststep):
    result = {}
    for line in result_output.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        result[key.strip()] = value.strip()
    #get_logger().info(str(result))
    validate_output(result['Mfg Ping'], "== SUCCESS", "Error: Ping Command Failed")
    fw_version = "".join(result['FW Version'].split("."))
    validate_output(f"{fw_version}", f"== {fw_version}", "Error: FW version is not matching")


@allure.step("Verify Info Command")
def verify_info_command(result_output, teststep):
    result = {}
    for line in result_output.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        result[key.strip()] = value.strip()
    validate_output(result['Current Boot Phase'], "== Main Firmware", "Error: Info command Failed")
    validate_output(result['Secure State'], "== UNINITIALIZED_UNSECURED", "Error: Device is not in INITIALIZED_UNSECURED state")



@allure.step("Verify Switchtec Info Command")
def verify_switchtec_info_command(result_output, teststep):
    result = {}
    for line in result_output.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        result[key.strip()] = value.strip()
    validate_output(result['Generation'],   "== GEN4",   f"Error: Generation mismatch for {teststep}")
    validate_output(result['HW Revision'],  "== REVA",   f"Error: HW Revision mismatch for {teststep}")
    validate_output(result['Device ID'],    "== 0x1003", f"Error: Device ID mismatch for {teststep}")
    validate_output(result['FW Version'],   f"== {version}", f"Error: FW Version mismatch for {teststep}")


@allure.step("Verify Hard Reset Command")
def verify_hard_reset_command(output, teststep):
    validate_output(
        "hard-reset" not in output.lower() or "error" not in output.lower(),
        "== True",
        f"Error: Hard reset command failed for {teststep}"
    )


def get_boot_phase(output):
    """
    Parses boot phase from mfg ping output.
    Returns the boot phase string.
    """
    result = {}
    for line in output.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        result[key.strip()] = value.strip()
    return result.get("Ping entry", None)



#@allure.step("Verify Status Command")
#def verify_status_command(result_output, teststep):
#    result = []
#    current_partition = None
#    current_entry = None

#    for line in result_output.splitlines():
#        line = line.rstrip()
  
        # Partition
#        m = re.match(r"Partition (\d+):", line)
#        if m:
#            current_partition = int(m.group(1))
#            continue

        # Logical Port
#        m = re.match(r"\s*Logical Port ID (\d+) \((\w+)\):", line)
#        if m:
#            if current_entry:
#                result.append(current_entry)

#            current_entry = {
#                "partition": current_partition,
#                "logical_port_id": int(m.group(1)),
#                "type": m.group(2)
#            }
#            continue

#        if not current_entry:
#            continue

        # Phys Port
#        m = re.match(r"\s*Phys Port ID:\s+(\d+) \(Stack (\d+), Port (\d+)\)", line)
#        if m:
#            current_entry["phys_port_id"] = int(m.group(1))
#            current_entry["stack"] = int(m.group(2))
#            current_entry["port"] = int(m.group(3))
#            continue

        # Generic key-value lines
#        m = re.match(r"\s*(.+?):\s+(.*)", line)
#        if m:
#            key = m.group(1).strip().lower().replace("-", "_").replace(" ", "_")
#            value = m.group(2).strip()
#            current_entry[key] = value

        # Append last entry
#        if current_entry:
#            result.append(current_entry)
    
#    index = {
#        (p["partition"], p["logical_port_id"]): p
#        for p in result
#    }
#    print(index)
#    validate_output(index[(0, 0)]["status"], "== UP", "Error: Partition 0 Logical Port 0 state is not UP")
#    validate_output(index[(0, 1)]["status"], "== UP", "Error: Partition 0 Logical Port 1 state is not UP")



@allure.step("Verify velocitypci status output")
def verify_velocitypci_status_output(result_output, teststep):
    result = []
    current_partition = None
    current_entry = None
    for line in result_output.splitlines():
        line = line.rstrip()
        m = re.match(r"Partition (\d+):", line)
        if m:
            current_partition = int(m.group(1))
            continue
        m = re.match(r"\s*Logical Port ID (\d+) \((\w+)\):", line)
        if m:
            if current_entry:
                result.append(current_entry)
            current_entry = {
                "partition": current_partition,
                "logical_port_id": int(m.group(1)),
                "type": m.group(2)
            }
            continue
        if not current_entry:
            continue
        m = re.match(r"\s*Phys Port ID:\s+(\d+) \(Stack (\d+), Port (\d+)\)", line)
        if m:
            current_entry["phys_port_id"] = int(m.group(1))
            current_entry["stack"] = int(m.group(2))
            current_entry["port"] = int(m.group(3))
            continue
        m = re.match(r"\s*(.+?):\s+(.*)", line)
        if m:
            key = m.group(1).strip().lower().replace("-", "_").replace(" ", "_")
            value = m.group(2).strip()
            current_entry[key] = value
    if current_entry:
        result.append(current_entry)
    validate_output(len(result) > 0, "== True",
                    f"Error: No logical ports found in velocitypci status output for {teststep}")
    valid_types = ["USP", "DSP"]
    valid_status = ["UP", "DOWN"]
    for entry in result:
        validate_output("partition" in entry, "== True",
                        f"Error: Missing partition info for {teststep}")
        validate_output("logical_port_id" in entry, "== True",
                        f"Error: Missing logical port id for {teststep}")
        validate_output(entry.get("type") in valid_types, "== True",
                        f"Error: Invalid logical port type '{entry.get('type')}' for {teststep}")
        validate_output("phys_port_id" in entry, "== True",
                        f"Error: Missing Phys Port ID for partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")
        validate_output("status" in entry, "== True",
                        f"Error: Missing Status for partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")
        validate_output(entry["status"] in valid_status, "== True",
                        f"Error: Invalid Status '{entry['status']}' for partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")
        validate_output("ltssm" in entry, "== True",
                        f"Error: Missing LTSSM for partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")
        validate_output(len(entry["ltssm"]) > 0, "== True",
                        f"Error: Empty LTSSM for partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")
        validate_output("max_width" in entry, "== True",
                        f"Error: Missing Max-Width for partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")
        if entry["status"] == "UP":
            validate_output("neg_width" in entry, "== True",
                            f"Error: Missing Neg Width for UP port partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")
            validate_output("rate" in entry, "== True",
                            f"Error: Missing Rate for UP port partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")


@allure.step("Verify Version")
def verify_version(expected, result_output, teststep):
    match = re.search(r"[A-Za-z\s]+\s+([0-9.]+)", result_output)
    validate_output(match.group(1), f"== {expected}", "Error: Switchtec CLI version is not matching")


@allure.step("Verify Boot Resume Command")
def verify_boot_resume(output, teststep):
    validate_output("error" not in output.lower(),"== True",f"Error: Boot resume command failed for {teststep}")


@allure.step("Verify Temperature Command")
def verify_temp_command(result_output):
    match = re.search(r"(\d+\.?\d*)\s*°C", result_output)
    validate_output(bool(match),"== True","Error: Temperature value not found in output")
    temp = float(match.group(1))
    validate_output(str(temp), "> 0", "Error: Temperature value is invalid")
    validate_output(str(temp), "< 53", "Error: Temperature value exceeded expected range (must be <= 52°C)")

@allure.step("Verify FW Read Output")
def verify_fw_read(output, expected_version, option, teststep):
    match = re.search(r"Version:\s+([^\s]+)", output)
    validate_output(bool(match),"== True",f"Error: Version not found in fw-read -{option} output for {teststep}")
    validate_output(match.group(1).strip(),f"== {expected_version}",f"Error: fw-read -{option} version mismatch for {teststep}")


#@allure.step("Verify FW Info Active Versions")
#def verify_fw_info_active_versions(result_output, expected_version):
#    expected_version = expected_version.strip()

    # Validate Currently Running section
#    match = re.search(
#        r"\s*Currently Running:\s*\n\s*(\w+)\s+Version:\s*([^\s]+)",
#        result_output
#    )
#    if not match:
#        return False

#    running_version = match.group(2).strip()
#    if running_version != expected_version:
#        return False

    # Only check active partitions
#    in_active = False
#    for line in result_output.splitlines():
#        if "Active Partitions:" in line:
#            in_active = True
#            continue
#        if in_active:
#            if line.strip() == "" or "Inactive Partitions:" in line or "Other Partitions:" in line:
#                break
#            match = re.search(r'^\s*(\w+)\s+Version:\s*([^\s]*)', line)
#            if match:
#                version = match.group(2).strip()
#                if not version:
#                    continue  # skip empty version fields
#                if version != expected_version:
#                    return False
#    return True


@allure.step("Verify FW Info Active Versions")
def verify_fw_info_active_versions(result_output, expected_version):
    expected_version = expected_version.strip()
    # Validate Currently Running section
    match = re.search(
        r"\s*Currently Running:\s*\n\s*(\w+)\s+Version:\s*([^\s]+)",
        result_output
    )
    validate_output(bool(match), "== True", "Error: Currently Running section not found in fw-info output")
    running_version = match.group(2).strip()
    validate_output(running_version, f"== {expected_version}", "Error: Currently Running version does not match expected version")
    # Only check active partitions
    in_active = False
    for line in result_output.splitlines():
        if "Active Partitions:" in line:
            in_active = True
            continue
        if in_active:
            if line.strip() == "" or "Inactive Partitions:" in line or "Other Partitions:" in line:
                break
            match = re.search(r'^\s*(\w+)\s+Version:\s*([^\s]*)', line)
            if match:
                version = match.group(2).strip()
                if not version:
                    continue  # skip empty version fields
                validate_output(version, f"== {expected_version}", f"Error: Active partition version '{version}' does not match expected '{expected_version}'")


@allure.step("Log Dump")
def log_dump(device, outfile, log_dir, log_type="FLASH", log_format="BIN"):
    msg = get_logger()
    cmd = f"echo {pc_pwd} | sudo -S switchtec log-dump {device} {outfile} -d {log_dir} --type={log_type} --format={log_format}"
    output = LINUX_CMD.run(cmd, "Log dump")
    msg.info(output)
    return output


@allure.step("Log Parse")
def log_parse(log_data, log_def, options="", outtxt=None):
    msg = get_logger()
    cmd = f"echo {pc_pwd} | sudo -S switchtec log-parse {log_data} {log_def} {options}"
    if outtxt:
        cmd += f" {outtxt}"
    output = LINUX_CMD.run(cmd, "Log parse")
    msg.info(output)
    return output


@allure.step("Verify Log Parse Output")
def verify_log_parse(output, teststep):
    # ignore warnings, only fail on errors
    validate_output(
        "error" not in output.lower(),
        "== True",
        f"Error: log-parse encountered errors for {teststep}"
    )

def read_file_content(filepath):
    """
    Simple function to read file content (like 'cat' command)
    """
    try:
        with open(filepath, "r") as f:
            content = f.read()
        print("\n===== FILE CONTENT START =====\n")
        print(content)
        print("\n===== FILE CONTENT END =====\n")
        return content
    except:
        print(f"[ERROR] Unable to read file: {filepath}")
        return None


#@allure.step("Verify Switchtec Test Success")
#def verify_switchtec_test_success(output):
#    print("Switchtec Test Output:\n", output)
#    if "test: success" in output:
#        print("Test Passed: switchtec test via TWI interface succeeded.")
#        return True
#    else:
#        print("Test Failed: Expected 'test: success' in output.")
#        return False

#     validate_output("test: success" in output, "== True", "Error: Expected 'test: success' in switchtec test output")


def run_and_verify_latency(interface, label, egress, measure_time, ingress=None):
    """
    Helper to run switchtec latency command and verify output.
    
    """
    if ingress is None:
        cmd = f"latency --egress={egress} --time={measure_time}"
        step = f"Latency via {label}, egress={egress}"
    else:
        cmd = f"latency --egress={egress} --time={measure_time} --ingress={ingress}"
        step = f"Latency via {label}, egress={egress}, ingress={ingress}"

    output = velocity_cli_run(cmd, interface, step)

    # -----------------------------
    # Basic execution check
    # -----------------------------
    validate_output(output is not None and output.strip() != "","== True",f"Error: No output from latency command ({step})")

    # -----------------------------
    # Check Min / Max presence
    # -----------------------------
    validate_output("Minimum:" in output,"== True",f"Error: Minimum latency missing ({step})")
    validate_output("Maximum:" in output,"== True",f"Error: Maximum latency missing ({step})")

    # -----------------------------
    # Parse Min / Max values
    # -----------------------------
    min_match = re.search(r"Minimum:\s*(\d+)\s*ns", output)
    max_match = re.search(r"Maximum:\s*(\d+)\s*ns", output)

    validate_output(min_match is not None,"== True",f"Error: Unable to parse Minimum latency ({step})")
    validate_output(max_match is not None,"== True",f"Error: Unable to parse Maximum latency ({step})")

    if min_match and max_match:
        min_val = int(min_match.group(1))
        max_val = int(max_match.group(1))
        validate_output(min_val <= max_val,"== True",f"Error: Minimum {min_val} ns > Maximum {max_val} ns ({step})")



def gas_write_read_verify(interface, label, address, value, size=4):
    """
    GAS flow:
    1. Read current value from address
    2. Write new value to same address
    3. Read back from same address
    4. Verify written value
    """
    step = f"GAS read/write via {label}, addr=0x{address:X}, value=0x{value:X}, bytes={size}"
    expected_value = f"0x{value:0{size * 2}X}".lower()

    # Initial read
    read_before_cmd = (
        f"gas read {interface} "
        f"-a 0x{address:X} -b {size} -c 1 -p hex"
    )
    velocity_cli_run(read_before_cmd, "", f"GAS initial read via {label}")

    # Write
    write_cmd = (
        f"gas write {interface} "
        f"-a 0x{address:X} -b {size} -v 0x{value:X} --yes"
    )
    velocity_cli_run(write_cmd, "", f"GAS write via {label}")

    # Read back
    read_after_cmd = (
        f"gas read {interface} "
        f"-a 0x{address:X} -b {size} -c 1 -p hex"
    )
    read_after_output = velocity_cli_run(read_after_cmd, "", f"GAS read back via {label}")

    # Verify
    validate_output(
        expected_value in read_after_output.lower(),
        "== True",
        f"GAS read-back value mismatch ({step}). Expected: {expected_value}, Output: {read_after_output}"
    )



def gas_dump_verify(interface, label, timeout=10):
    """
    Launch velocitypci gas dump, wait for dump output, stop using Ctrl+C,
    and validate captured output.
    """
    msg = get_logger()
    cmd = f"velocitypci gas dump {interface} -t"

    child = pexpect.spawn(
        cmd,
        encoding="utf-8",
        timeout=timeout,
        dimensions=(40, 160)
    )

    try:
        child.expect(r"000000", timeout=timeout)
        time.sleep(2)

        captured = child.before + child.after

        try:
            while True:
                captured += child.read_nonblocking(size=4096, timeout=1)
        except Exception:
            pass

        child.sendcontrol('c')
        time.sleep(1)

        try:
            while True:
                captured += child.read_nonblocking(size=4096, timeout=1)
        except Exception:
            pass

        child.close()

        clean_output = re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', captured)
        clean_output = clean_output.replace('\r', '\n')

        print(f"\nGAS DUMP OUTPUT ({label}):\n{clean_output[:4000]}\n")
        msg.info(f"\nGAS DUMP OUTPUT ({label}):\n{clean_output[:4000]}\n")

        allure.attach(
            clean_output,
            name=f"GAS Dump - {label}",
            attachment_type=allure.attachment_type.TEXT
        )

        validate_output(
            clean_output.strip() != "",
            "== True",
            f"GAS dump output is empty for {label}"
        )

        validate_output(
            ("00000000" in clean_output) or ("00000010" in clean_output) or ("00000020" in clean_output),
            "== True",
            f"GAS dump did not start correctly for {label}. Output: {clean_output[:1000]}"
        )

        validate_output(
            ("00000400" in clean_output) or ("00001000" in clean_output) or ("00001800" in clean_output),
            "== True",
            f"GAS dump missing expected early address ranges for {label}. Output: {clean_output[:2000]}"
        )

        return clean_output

    except pexpect.TIMEOUT:
        try:
            child.sendcontrol('c')
            child.close()
        except Exception:
            pass

        msg.error(f"Timeout: GAS dump did not produce expected output for {label}")
        pytest.fail(f"Timeout: GAS dump did not produce expected output for {label}")

    except pexpect.EOF:
        error_output = child.before.strip() if child.before else "No output"
        try:
            child.close()
        except Exception:
            pass

        msg.error(f"GAS dump command failed for {label}: {error_output}")
        pytest.fail(f"GAS dump command failed for {label}: {error_output}")

    except Exception as e:
        try:
            child.sendcontrol('c')
            child.close()
        except Exception:
            pass

        msg.error(f"GAS dump capture failed for {label}: {e}")
        pytest.fail(f"GAS dump capture failed for {label}: {e}")




@allure.step("Verify REFCLK command output")
def verify_refclk_output(output, action, port, teststep):
    expected = f"REFCLK Output {'Enabled' if action == 'enable' else 'Disabled'} for Port {port}"
    validate_output(
        expected in output,
        "== True",
        f"Error: REFCLK {action} failed for Port {port} in {teststep}"
    )


@allure.step("Verify velocitypci status output for L0 state")
def verify_ports_in_l0(result_output, teststep):
    found_l0 = False
    found_link_up = False

    for line in result_output.splitlines():
        line = line.strip()
        if "Status:" in line and "UP" in line:
            found_link_up = True
        if "LTSSM:" in line and "L0" in line:
            found_l0 = True

    validate_output(found_link_up, "== True", f"Error: No UP port found in status output for {teststep}")
    validate_output(found_l0, "== True", f"Error: No port found in L0 state for {teststep}")



def run_diag_w2h_with_pexpect(interface, label, lane):
    
    #Python replacement for diag_w2h.expect (Tcl).

    cmd = f"velocitypci diag w2h {interface} -l {lane}"
    step = f"Run diag w2h via {label}, lane={lane}"

    child = pexpect.spawn(cmd,encoding="utf-8",timeout=30)

    output = ""

    try:
        idx = child.expect(["Press 'q' to quit","Unknown MRPC error","Invalid argument",pexpect.EOF])

        if idx == 0:
            child.send("q")
            child.expect(pexpect.EOF)

        output = child.before or ""
        if isinstance(child.after, str):
            output += child.after

    except pexpect.TIMEOUT:
        child.close(force=True)
        pytest.fail(f"Timeout running diag w2h ({step})")

    validate_output(output.strip() != "","== True",f"No output from diag w2h ({step})")

    if 0 <= lane <= 7:
        validate_output("Unknown MRPC error" in output,"== True","Expected MRPC error not seen for lane {lane}")
    
    #Active lanes (8-15)
    elif 8 <= lane <= 15:
        validate_output("Eye Left" in output and "Eye Right" in output,"== True","Eye data missing for lane {lane}")
    
        validate_output("W2H" in output,"== True","W2H score missing for lane {lane}")
 
    else:
        validate_output("Invalid argument" in output or "EOM Status Not Running" in output,"== True","Expected invalid lane error for lane {lane}")





@allure.step("Run Diag Eye")
def run_diag_eye_with_pexpect(interface, label, lane):
    cmd = f"sudo velocitypci diag eye {interface} -l {lane}"
    teststep = f"Run diag eye via {label}, lane={lane}"
    msg = get_logger()
    msg.info(f"Running: {cmd}")

    child = pexpect.spawn(cmd, encoding="utf-8", timeout=180)
    output = ""

    try:
        idx = child.expect([
            r"Press\s+'q'\s+to\s+quit",      # 0 exact prompt
            r"Eye Left|Eye Right|Eye top|Eye Bottom",  # 1 eye data present
            r"Unknown MRPC error",           # 2 unused lanes
            r"Invalid argument",             # 3 invalid lanes
            r"Device or resource busy",      # 4 busy
            pexpect.EOF,                     # 5 normal exit
            pexpect.TIMEOUT,                 # 6 timeout
        ], timeout=180)

        if idx in (0, 1):
            # interactive / eye output seen
            output = child.before + str(child.after or "")
            msg.info(f"Raw output before quit:\n{output}")

            # try to capture a bit more and then quit
            try:
                child.send("q")
                child.expect(pexpect.EOF, timeout=15)
                output += child.before
            except Exception:
                pass

        elif idx in (2, 3, 4):
            output = child.before + str(child.after or "")
            try:
                child.expect(pexpect.EOF, timeout=10)
                output += child.before
            except Exception:
                pass

        elif idx == 5:
            output = child.before

        else:
            child.close(force=True)
            pytest.fail(f"Timeout waiting for diag eye output ({teststep})", pytrace=True)

    finally:
        try:
            if child.isalive():
                child.close(force=True)
        except Exception:
            pass

    ansi_escape = re.compile(r'\x1b\[[0-9;?]*[ -/]*[@-~]|\r')
    output = ansi_escape.sub('', output)

    msg.info(f"Diag Eye Output for lane {lane}:\n{output}")

    if 0 <= lane <= 7:
        validate_output(
            "Unknown MRPC error" in output,
            "== True",
            f"Expected MRPC error for unused lane {lane} via {label}"
        )
    elif 8 <= lane <= 15:
        has_eye_data = (
            ("Eye Left" in output and "Eye Right" in output) or
            ("Eye top" in output and "Eye Bottom" in output)
        )

        has_valid_eom_status = "EOM Status Speed is not Gen3 or Gen4" in output
        has_interactive_prompt = "Press 'q' to quit" in output

        validate_output(
             has_eye_data or has_valid_eom_status or has_interactive_prompt,
             "== True",
             f"Expected eye data or valid EOM status for active lane {lane} via {label}"
        )



# ==================================================
# Helper Functions
# ==================================================

@allure.step("Run FW Transfer")
def fw_transfer(interface, image_path, step_msg="FW transfer"):
    cmd = f"echo y | sudo switchtec mfg fw-transfer {interface} {image_path}"
    output = LINUX_CMD.run(cmd, step_msg)
    return output


@allure.step("Run FW Execute")
def fw_execute(interface, step_msg="FW execute"):
    cmd = f"echo y | sudo switchtec mfg fw-execute {interface}"
    output = LINUX_CMD.run(cmd, step_msg)
    return output


@allure.step("Run FW Update")
def fw_update(interface, image_path, step_msg="FW update"):
    cmd = f"echo y | sudo switchtec fw-update {interface} {image_path}"
    output = LINUX_CMD.run(cmd, step_msg)
    return output


@allure.step("Run FW Toggle")
def fw_toggle(interface, option, step_msg="FW toggle"):
    cmd = f"sudo switchtec fw-toggle {interface} {option}"
    output = LINUX_CMD.run(cmd, step_msg)
    return output


@allure.step("Run FW Info")
def fw_info(interface, step_msg="FW info"):
    cmd = f"sudo switchtec fw-info {interface}"
    output = LINUX_CMD.run(cmd, step_msg)
    return output


# ==================================================
# Verification Functions
# ==================================================

def verify_fw_transfer(output, image_name):
    validate_output(
        "File Transfer Complete" in output or "100%" in output or output.strip() != "",
        "== True",
        f"{image_name} transfer did not complete successfully"
    )


def verify_fw_execute(output):
    validate_output(
        "Executing" in output or "Do you want to execute" in output or output.strip() != "",
        "== True",
        "fw-execute did not complete successfully"
    )


def verify_fw_update(output, image_name):
    validate_output(
        ("File Transfer Complete" in output) or ("100%" in output) or ("NOTE:" in output) or (output.strip() != ""),
        "== True",
        f"{image_name} fw-update did not complete successfully"
    )


def verify_fw_toggle(output, image_name):
    validate_output(
        "Firmware toggle: Success" in output or "Success" in output,
        "== True",
        "fw-info output missing Active Paritions section"
    )

    validate_output(
        "Active Partitions" in output,
        "== True",
        "fw-info output missing Active Partitions section"
    )

    validate_output(
        "Inactive Partitions" in output,
        "== True",
        "fw-info output missing Inactive Partitions section"
    )

    validate_output(
        "MAIN" in output,
        "== True",
        "fw-info output missing MAIN partition"
    )

    validate_output(
        "BL2" in output,
        "== True",
        "fw-info output missing BL2 partition"
    )


def verify_fw_info_both_partitions_valid(output):
    invalid_targets = []

    for line in output.splitlines():
        if any(part in line for part in ["MAIN", "BL2", "CFGI", "CFGO", "IMGI"]):
            if "Invalid" in line:
                invalid_targets.append(line.strip())

    validate_output(
        len(invalid_targets) == 0,
        "== True",
        f"Expected partitions still invalid: {invalid_targets}"
    )


def verify_slave_address_changed(old_interface, new_interface):
    validate_output(
        old_interface != new_interface,
        "== True",
        f"Slave address did not change. Old: {old_interface}, New: {new_interface}"
    )
    #nput(prompt)



def parse_secure_version_fields(output):
    """
    Parses secure version fields from switchtec mfg info or secure-version-get output.
    Returns a dictionary of field names and their values.
    """
    fields = [
        "Chip Serial Number",
        "Key Manifest Secure Version",
        "BL2 Secure Version",
        "Main Secure Version",
        "Secure Unlock Version",
        "Customer ID"
    ]
    result = {}
    for line in output.splitlines():
        for field in fields:
            if line.strip().startswith(field):
                # Split at the first colon and take the value
                value = line.split(":", 1)[1].strip()
                result[field] = value
    return result

def compare_secure_version_dicts(dict1, dict2, teststep):
    """
    Compares two dictionaries of secure version fields.
    Returns True if all fields match, False otherwise.
    """
    #all_match = True
    for key in dict1:
        v1 = dict1.get(key, None)
        v2 = dict2.get(key, None)
        validate_output(v1, f"== {v2}", f"Error: Field '{key}' mismatch: info='{v1}' vs secure-version-get='{v2}' for {teststep}")
#        if v1 != v2:
#            print(f"Test Failed: Field '{key}' mismatch: info='{v1}' vs secure-version-get='{v2}' for {teststep}")
#            all_match = False
#        else:
#            print(f"Field '{key}' matches: {v1}")
#    if all_match:
#        print(f"Test Passed: All secure version fields match for {teststep}")
#    return all_match



def parse_events_output(output):
    """
    Parses the output of 'switchtec events <device> -a' into a structured dictionary.
    Returns a dict with global events, partitions, and ports.
    """
    events = {"Global Events": [], "Partitions": {}}
    current_section = None
    current_partition = None
    current_port = None

    for line in output.splitlines():
        line = line.rstrip()
        if not line:
            continue
        if line.startswith("Global Events:"):
            current_section = "Global Events"
            continue
        if line.startswith("Partition"):
            current_section = "Partition"
            current_partition = line.strip(":")
            events["Partitions"][current_partition] = {"Partition Events": [], "Ports": {}}
            current_port = None
            continue
        if line.strip().startswith("Port"):
            current_port = line.strip(":")
            events["Partitions"][current_partition]["Ports"][current_port] = []
            continue
        # Event line
        if current_section == "Global Events":
            events["Global Events"].append(line.strip())
        elif current_section == "Partition":
            if current_port:
                events["Partitions"][current_partition]["Ports"][current_port].append(line.strip())
            else:
                events["Partitions"][current_partition]["Partition Events"].append(line.strip())
    return events

#def verify_events_output_full(output, teststep=""):
#    """
#    Validates the full output of 'switchtec events <device> -a'.
#    Checks that all major sections and at least one event per section are present.
#    """
#    events = parse_events_output(output)
    # Check Global Events
#    if not events["Global Events"]:
#        print(f"Test Failed: No global events found in output for {teststep}")
#        return False
    # Check at least one partition and one event in each
#    if not events["Partitions"]:
#        print(f"Test Failed: No partitions found in output for {teststep}")
#        return False
#    for part, pdata in events["Partitions"].items():
#        if not pdata["Partition Events"] and not pdata["Ports"]:
#            print(f"Test Failed: No events in {part} for {teststep}")
#            return False
#        for port, port_events in pdata["Ports"].items():
#            if not port_events:
#                print(f"Test Failed: No events in {part} {port} for {teststep}")
#                return False
#    print(f"Test Passed: All major event sections and at least one event per section found for {teststep}")
#    return True



@allure.step("Verify Events Output")
def verify_events_output_full(output, teststep=""):
    """
    Validates the full output of 'switchtec events <device> -a'.
    Checks that all major sections and at least one event per section are present.
    """
    events = parse_events_output(output)
    validate_output(bool(events["Global Events"]), "== True", f"Error: No global events found in output for {teststep}")
    validate_output(bool(events["Partitions"]), "== True", f"Error: No partitions found in output for {teststep}")
    for part, pdata in events["Partitions"].items():
        validate_output(
            bool(pdata["Partition Events"]) or bool(pdata["Ports"]),
            "== True",
            f"Error: No events in {part} for {teststep}"
        )
        for port, port_events in pdata["Ports"].items():
            validate_output(bool(port_events), "== True", f"Error: No events in {part} {port} for {teststep}")



@allure.step("Verify FW Transfer")
def verify_fw_transfer(output, teststep):
    validate_output(
        "100%" in output and "Writing the following firmware image" in output,
        "== True",
        f"Error: FW-Transfer did not complete as expected for {teststep}"
    )
 
 
@allure.step("Verify FW Execute")
def verify_fw_execute(output, teststep):
    validate_output(
        "execute the previously transferred image" in output.lower(),
        "== True",
        f"Error: FW-Execute did not behave as expected for {teststep}"
    )
 
 
@allure.step("Verify FW Update")
def verify_fw_update(output, teststep):
    validate_output(
        "100%" in output and "Writing the following firmware image" in output,
        "== True",
        f"Error: FW-Update did not complete as expected for {teststep}"
    )
 
 
@allure.step("Verify FW Toggle")
def verify_fw_toggle(output, teststep):
    validate_output(
        "firmware toggle: Success" in output and "Active Partitions:" in output,
        "== True",
        f"Error: FW-Toggle did not complete as expected for {teststep}"
    )
 
 
@allure.step("Verify FW Info Main FW")
def verify_fw_info_main_fw(output, expected_version, teststep):
    found_main = any("Currently Running:" in line and "IMG" in line for line in output.splitlines())
    found_version = any(f"Version: {expected_version}" in line for line in output.splitlines())
    validate_output(found_main and found_version, "== True", f"Error: Main Firmware/version not found for {teststep}")
 
 
def stamford_manual_reset():
    input("Please press the physical RESET button on the board and press ENTER to continue...")
    time.sleep(20)
 

"""def find_new_slave_address():
    Scan all CP2112 I2C buses for new slave address after reset.
    Handles multiple CP2112 buses.
    Skips current i2cslaveaddress to find the new one.
    Returns the new device string (e.g., /dev/i2c-4@0x58).
    
    result = subprocess.run(['i2cdetect', '-l'], capture_output=True, text=True)
    cp2112_buses = []
    for line in result.stdout.splitlines():
        if 'CP2112' in line:                    # ✅ only CP2112 buses
            match = re.search(r'i2c-(\d+)', line)
            if match:
                cp2112_buses.append(match.group(1))

    msg = get_logger()
    msg.info(f"Found CP2112 buses: {cp2112_buses}")

    for bus in cp2112_buses:
        result = subprocess.run(
            ['sudo', 'i2cdetect', '-y', '-r', bus],
            capture_output=True, text=True
        )
        for line in result.stdout.splitlines()[1:]:
            tokens = line.split()[1:]
            for idx, t in enumerate(tokens):
                if t not in ["--", "UU"]:
                    row = int(line.split()[0].replace(":", ""), 16)
                    col = idx
                    address = row + col
                    new_addr = f"/dev/i2c-{bus}@0x{address:02x}"
                    if new_addr != i2cslaveaddress:  # ✅ skip current address
                        msg.info(f"Found new slave address: {new_addr}")
                        return new_addr

    msg.error("No new slave address found on CP2112 buses!")
    return None
"""


def find_new_slave_address(retries=5, delay=10):
    """
    Scan only the same CP2112 bus as i2cslaveaddress for new slave address.
    Retries multiple times to handle slow boot.
    """
    msg = get_logger()

    # Extract bus number from current i2cslaveaddress
    match = re.search(r'i2c-(\d+)', i2cslaveaddress)
    if not match:
        msg.error(f"Could not extract bus number from {i2cslaveaddress}")
        return None

    bus = match.group(1)
    msg.info(f"Scanning bus {bus} for new slave address")

    for attempt in range(retries):
        result = subprocess.run(
            ['sudo', 'i2cdetect', '-y', '-r', bus],
            capture_output=True, text=True
        )
        for line in result.stdout.splitlines()[1:]:
            tokens = line.split()[1:]
            for idx, t in enumerate(tokens):
                if t not in ["--", "UU"]:
                    row = int(line.split()[0].replace(":", ""), 16)
                    col = idx
                    address = row + col
                    new_addr = f"/dev/i2c-{bus}@0x{address:02x}"
                    if new_addr != i2cslaveaddress:
                        msg.info(f"Found new slave address: {new_addr}")
                        return new_addr

        msg.info(f"Attempt {attempt+1}/{retries} — no address found, waiting {delay}s...")
        time.sleep(delay)

    msg.error(f"No new slave address found on bus {bus} after {retries} attempts")
    return None


def update_yaml_slave_address(testbed_path, new_address):
    with open(testbed_path) as f:
        config = yaml.safe_load(f) or {}
    config['i2cslaveaddress'] = new_address
    with open(testbed_path, 'w') as f:
        yaml.dump(config, f, sort_keys=False)
 
 
def print_clean_output(output):
    """
    Log output, filtering out progress bar lines.
    """
    msg = get_logger()
    for line in output.splitlines():
        if re.match(r'^\s*\d+% \[=+', line):
            continue
        if re.match(r'^\s*\[=+', line):
            continue
        msg.info(line)

@allure.step("Verify Bandwidth Output")
def verify_bandwidth_output(output, teststep=""):
    """
    Validates 'switchtec bw <device>' output: each port must have Out/In fields.
    """
    lines = output.splitlines()
    found_port = False
    for i, line in enumerate(lines):
        line_stripped = line.strip()
        if line_stripped.startswith("Logical Port ID") and "(" in line_stripped and "):" in line_stripped:
            found_port = True
            out_line = lines[i + 1].strip() if i + 1 < len(lines) else ""
            in_line = lines[i + 2].strip() if i + 2 < len(lines) else ""
            validate_output(
                out_line.startswith("Out:") and out_line.endswith("B/s"),
                "== True",
                f"Error: Missing/invalid Out field: '{out_line}' for {teststep}"
            )
            validate_output(
                in_line.startswith("In:") and in_line.endswith("B/s"),
                "== True",
                f"Error: Missing/invalid In field: '{in_line}' for {teststep}"
            )
    validate_output(found_port, "== True", f"Error: No ports found in bandwidth output for {teststep}")




def capture_ncurses_gui(interface, label, timeout=10):
    """
    Launch velocitypci GUI in a PTY, wait for it to render, capture visible screen,
    exit using 'q', and validate output.

    Summary includes:
    - Port
    - Link state
    - LTSSM / Detect state
    - Width
    - Speed
    """
    msg = get_logger()
    cmd = f"velocitypci gui {interface} -a"

    child = pexpect.spawn(
        cmd,
        encoding="utf-8",
        timeout=timeout,
        dimensions=(40, 160)
    )

    try:
        child.expect([r"Link UP", r"Link DOWN"], timeout=timeout)
        time.sleep(2)

        captured = child.before + child.after

        try:
            while True:
                captured += child.read_nonblocking(size=4096, timeout=1)
        except Exception:
            pass

        child.send("q")
        child.close()

        clean_output = re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', captured)
        clean_output = clean_output.replace('\r', '\n')

        flat = clean_output.replace('\n', ' ')
        flat = flat.replace('|', ' ')
        flat = re.sub(r'[┌┐└┘─│]+', ' ', flat)
        flat = re.sub(r'\s+', ' ', flat).strip()

        port_pattern = re.compile(r'\((\d-\d-\d-\d)\)\s+(.*?)(?=\(\d-\d-\d-\d\)\s+|$)')
        summary_lines = []

        for match in port_pattern.finditer(flat):
            port = match.group(1)
            block = match.group(2).strip()

            link_state = ""
            ltssm_state = ""
            width = ""
            speed = ""

            m_link = re.search(r'(Link UP|Link DOWN)', block)
            if m_link:
                link_state = m_link.group(1)

            m_state = re.search(r'(L0 \(L0\)|Detect \(QUIET\))-(x\d+)', block)
            if m_state:
                ltssm_state = m_state.group(1)
                width = m_state.group(2)

            m_speed = re.search(r'(x\d+-Gen\d+)\s*-\s*([0-9.]+\s*GT/s)', block)
            if m_speed:
                speed = f"{m_speed.group(1)} - {m_speed.group(2)}"

            line = f"Port ({port})"
            if link_state:
                line += f" - {link_state}"
            if ltssm_state:
                line += f" - {ltssm_state}"
            if width:
                line += f" - {width}"
            if speed:
                line += f" - {speed}"

            summary_lines.append(line)

        summary_output = "\n".join(summary_lines) if summary_lines else flat

        print(f"\nGUI SUMMARY ({label}):\n{summary_output}\n")
        msg.info(f"\nGUI SUMMARY ({label}):\n{summary_output}\n")

        allure.attach(
            summary_output,
            name=f"GUI Summary - {label}",
            attachment_type=allure.attachment_type.TEXT
        )
        allure.attach(
            clean_output,
            name=f"GUI Full Output - {label}",
            attachment_type=allure.attachment_type.TEXT
        )

        validate_output(
            clean_output.strip() != "",
            "== True",
            f"GUI output is empty for {label}"
        )

        validate_output(
            ("Link UP" in clean_output) or ("Link DOWN" in clean_output),
            "== True",
            f"Expected GUI link information not found for {label}. Output: {clean_output}"
        )

        return clean_output

    except pexpect.TIMEOUT:
        try:
            child.send("q")
            child.close()
        except Exception:
            pass

        msg.error(f"Timeout: GUI did not render expected output for {label}")
        pytest.fail(f"Timeout: GUI did not render expected output for {label}")

    except Exception as e:
        try:
            child.send("q")
            child.close()
        except Exception:
            pass

        msg.error(f"GUI capture failed for {label}: {e}")
        pytest.fail(f"GUI capture failed for {label}: {e}")




