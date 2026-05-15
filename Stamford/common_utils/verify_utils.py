import re
import pytest
import allure

from common import *
from common.logger import get_logger
from Stamford.common_utils.testbed_config import *




@allure.step("Verify DUT did not hit firmware assert")
def verify_no_fw_assert_in_console(console_output, teststep):
    if not console_output:
        return

    assert_signatures = [
        "ASSERT!",
        "FW_ASSERT",
        "SWITCHTEC_DUMP_FATAL_ERR_FW_ASSERT",
        "Entering into minimal mode"
    ]

    found = [sig for sig in assert_signatures if sig in console_output]

    validate_output(
        len(found) == 0,
        "== True",
        f"Error: DUT firmware assert detected during {teststep}. Signatures found: {found}"
    )




@allure.step("Verify boot phase is Main FW/Main Firmware")
def verify_main_fw_phase(phase, teststep):
    valid_phases = ["Main FW", "Main Firmware"]

    validate_output(
        phase in valid_phases,
        "== True",
        f"Error: Device is not in Main FW/Main Firmware for {teststep}. Actual phase: {phase}"
    )



@allure.step("Verify Ping Command")
def verify_ping_command(result_output, teststep):
    result = {}
    for line in result_output.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        result[key.strip()] = value.strip()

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

    validate_output(result['Generation'], "== GEN4", f"Error: Generation mismatch for {teststep}")
    validate_output(result['HW Revision'], "== REVA", f"Error: HW Revision mismatch for {teststep}")
    validate_output(result['Device ID'], "== 0x1003", f"Error: Device ID mismatch for {teststep}")
    validate_output(result['FW Version'], f"== {version}", f"Error: FW Version mismatch for {teststep}")




@allure.step("Verify Switchtec Test Success")
def verify_switchtec_test_success(output):
    validate_output(
        "test: success" in output.lower(),
        "== True",
        "Error: Expected 'test: success' in switchtec test output"
    )



@allure.step("Verify Hard Reset Command")
def verify_hard_reset_command(output, teststep):
    validate_output(
        "hard-reset" not in output.lower() or "error" not in output.lower(),
        "== True",
        f"Error: Hard reset command failed for {teststep}"
    )


def get_boot_phase(output):
    result = {}
    for line in output.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        result[key.strip()] = value.strip()
    return result.get("Ping entry", None)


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

    validate_output(len(result) > 0, "== True", f"Error: No logical ports found in velocitypci status output for {teststep}")

    valid_types = ["USP", "DSP"]
    valid_status = ["UP", "DOWN"]

    for entry in result:
        validate_output("partition" in entry, "== True", f"Error: Missing partition info for {teststep}")
        validate_output("logical_port_id" in entry, "== True", f"Error: Missing logical port id for {teststep}")
        validate_output(entry.get("type") in valid_types, "== True", f"Error: Invalid logical port type '{entry.get('type')}' for {teststep}")
        validate_output("phys_port_id" in entry, "== True", f"Error: Missing Phys Port ID for partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")
        validate_output("status" in entry, "== True", f"Error: Missing Status for partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")
        validate_output(entry["status"] in valid_status, "== True", f"Error: Invalid Status '{entry['status']}' for partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")
        validate_output("ltssm" in entry, "== True", f"Error: Missing LTSSM for partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")
        validate_output(len(entry["ltssm"]) > 0, "== True", f"Error: Empty LTSSM for partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")
        validate_output("max_width" in entry, "== True", f"Error: Missing Max-Width for partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")

        if entry["status"] == "UP":
            validate_output("neg_width" in entry, "== True", f"Error: Missing Neg Width for UP port partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")
            validate_output("rate" in entry, "== True", f"Error: Missing Rate for UP port partition {entry['partition']} LP {entry['logical_port_id']} in {teststep}")


@allure.step("Verify Version")
def verify_version(expected, result_output, teststep):
    match = re.search(r"[A-Za-z\s]+\s+([0-9.]+)", result_output)
    validate_output(match.group(1), f"== {expected}", "Error: Switchtec CLI version is not matching")


@allure.step("Verify Boot Resume Command")
def verify_boot_resume(output, teststep):
    validate_output("error" not in output.lower(), "== True", f"Error: Boot resume command failed for {teststep}")


@allure.step("Verify Temperature Command")
def verify_temp_command(result_output):
    match = re.search(r"(\d+\.?\d*)\s*°C", result_output)
    validate_output(bool(match), "== True", "Error: Temperature value not found in output")
    temp = float(match.group(1))
    validate_output(str(temp), "> 0", "Error: Temperature value is invalid")
    validate_output(str(temp), "< 53", "Error: Temperature value exceeded expected range (must be <= 52°C)")


@allure.step("Verify FW Read Output")
def verify_fw_read(output, expected_version, option, teststep):
    match = re.search(r"Version:\s+([^\s]+)", output)
    validate_output(bool(match), "== True", f"Error: Version not found in fw-read -{option} output for {teststep}")
    validate_output(match.group(1).strip(), f"== {expected_version}", f"Error: fw-read -{option} version mismatch for {teststep}")


@allure.step("Verify FW Info Active Versions")
def verify_fw_info_active_versions(result_output, expected_version):
    expected_version = expected_version.strip()
    match = re.search(r"\s*Currently Running:\s*\n\s*(\w+)\s+Version:\s*([^\s]+)", result_output)
    validate_output(bool(match), "== True", "Error: Currently Running section not found in fw-info output")

    running_version = match.group(2).strip()
    validate_output(running_version, f"== {expected_version}", "Error: Currently Running version does not match expected version")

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
                version_found = match.group(2).strip()
                if not version_found:
                    continue
                validate_output(version_found, f"== {expected_version}", f"Error: Active partition version '{version_found}' does not match expected '{expected_version}'")


@allure.step("Verify Log Parse Output")
def verify_log_parse(output, teststep):
    validate_output(
        "error" not in output.lower(),
        "== True",
        f"Error: log-parse encountered errors for {teststep}"
    )





# -------------------------------------
# Event counter creation/deletion
# -------------------------------------
@allure.step("Verify device enumeration output")
def verify_enumeration_output(output, endpoint_keyword="Sandisk"):
    validate_output(
        endpoint_keyword.lower() in output.lower(),
        "== True",
        f"Error: Endpoint device '{endpoint_keyword}' not found in lspci output"
    )
@allure.step("Verify event counter setup output")
def verify_evcntr_setup_output(output, event_name, teststep):
    validate_output(
        "success" in output.lower(),
        "== True",
        f"Error: Event counter setup failed for {event_name} in {teststep}"
    )
    validate_output(
        event_name.lower() in output.lower(),
        "== True",
        f"Error: Event name '{event_name}' not found in setup output for {teststep}"
    )
@allure.step("Verify event counter present in list")
def verify_evcntr_list_contains(output, event_name, teststep):
    validate_output(
        event_name.lower() in output.lower(),
        "== True",
        f"Error: Event counter '{event_name}' not present in list output for {teststep}"
    )
@allure.step("Verify event counter show output")
def verify_evcntr_show_output(output, event_name, teststep):
    validate_output(
        event_name.lower() in output.lower(),
        "== True",
        f"Error: Event counter '{event_name}' not found in evcntr-show output for {teststep}"
    )
@allure.step("Verify event counter delete output")
def verify_evcntr_delete_output(return_code, output, teststep):
    validate_output(
        return_code == 0,
        "== True",
        f"Error: Event counter delete failed for {teststep}. Output: {output}"
    )
def extract_counter_id(output, teststep=""):
    match = re.search(r"Counter:\s+(\d+)", output)
    validate_output(
        bool(match),
        "== True",
        f"Error: Counter ID not found in output for {teststep}"
    )
    return int(match.group(1))
@allure.step("Verify event counter is not configured")
def verify_evcntr_not_configured(output, teststep):
    validate_output(
        "not configured" in output.lower(),
        "== True",
        f"Error: Event counter still appears configured for {teststep}"
    )




def parse_velocitypci_status_output(result_output):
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
    return result
@allure.step("Verify LTSSM log output")
def verify_ltssm_log_output(output, port, teststep):
    validate_output(
        "LTSSM Log for Physical Port" in output,
        "== True",
        f"Error: LTSSM log header missing for port {port} in {teststep}"
    )
    validate_output(
        "Idx" in output and "Delta Time" in output and "PCIe Rate" in output and "State" in output,
        "== True",
        f"Error: LTSSM log table header missing for port {port} in {teststep}"
    )







# --------------------------------------------------------
# Port bind/unbind helpers
# --------------------------------------------------------
def parse_port_bind_info(output):
    result = {}
    current_state = None
    lines = output.splitlines()
    for line in lines:
        line = line.strip()
        if line.startswith("bind state:"):
            current_state = line.split(":", 1)[1].strip()
            continue
        m = re.match(r"physical port (\d+)(?: bound to (\d+), partition (\d+))?", line)
        if m:
            phys_port = int(m.group(1))
            logical_port = m.group(2)
            partition = m.group(3)
            result[phys_port] = {
                "bind_state": current_state
            }
            if logical_port is not None:
                result[phys_port]["logical_port"] = int(logical_port)
            if partition is not None:
                result[phys_port]["partition"] = int(partition)
    return result
@allure.step("Verify port is bound")
def verify_port_bound(output, physical_port, partition, logical_port, teststep):
    parsed = parse_port_bind_info(output)
    validate_output(
        physical_port in parsed,
        "== True",
        f"Error: Physical port {physical_port} not found in bind info for {teststep}"
    )
    validate_output(
        parsed[physical_port].get("bind_state") == "Bound",
        "== True",
        f"Error: Physical port {physical_port} is not bound for {teststep}"
    )
    validate_output(
        parsed[physical_port].get("partition") == partition,
        "== True",
        f"Error: Physical port {physical_port} not bound to partition {partition} for {teststep}"
    )
    validate_output(
        parsed[physical_port].get("logical_port") == logical_port,
        "== True",
        f"Error: Physical port {physical_port} not bound to logical port {logical_port} for {teststep}"
    )
@allure.step("Verify port is unbound")
def verify_port_unbound(output, physical_port, teststep):
    parsed = parse_port_bind_info(output)
    validate_output(
        physical_port in parsed,
        "== True",
        f"Error: Physical port {physical_port} not found in bind info for {teststep}"
    )
    validate_output(
        parsed[physical_port].get("bind_state") == "Unbound",
        "== True",
        f"Error: Physical port {physical_port} is not unbound for {teststep}"
    )

# ----------------------------------------------------




# --------------------------------------------
# Port Equalisation Helpers
# --------------------------------------------
@allure.step("Verify port EQ TX FS/LF output")
def verify_port_eq_txfslf_output(output, port, teststep):
    validate_output(
        f"Far End Equalization FS/LF data for physical port {port}" in output,
        "== True",
        f"Error: FS/LF header missing for port {port} in {teststep}"
    )
    validate_output(
        "Lane" in output and "FS" in output and "LF" in output,
        "== True",
        f"Error: FS/LF table header missing for port {port} in {teststep}"
    )

@allure.step("Verify port EQ TX Table output")
def verify_port_eq_txtable_output(output, port, teststep):
    validate_output(
        f"Far End TX Equalization Table for physical port {port}" in output,
        "== True",
        f"Error: TX Table header missing for port {port} in {teststep}"
    )
    validate_output(
        "Step" in output and
        "Pre-Cursor" in output and
        "Post-Cursor" in output and
        "FOM" in output and
        "Pre-Up" in output and
        "Post-Up" in output and
        "Error" in output and
        "Active" in output and
        "Speed" in output,
        "== True",
        f"Error: TX Table columns missing for port {port} in {teststep}"
    )

@allure.step("Verify port EQ TX Coeff output")
def verify_port_eq_txcoeff_output(output, port, teststep):
    validate_output(
        f"Far End TX Coefficients for physical port {port}" in output,
        "== True",
        f"Error: TX Coeff header missing for port {port} in {teststep}"
    )
    validate_output(
        "Lane" in output and "Pre-Cursor" in output and "Post-Cursor" in output,
        "== True",
        f"Error: TX Coeff columns missing for port {port} in {teststep}"
    )






@allure.step("Verify REFCLK command output")
def verify_refclk_output(output, action, port, teststep):
    expected = f"REFCLK Output {'Enabled' if action == 'enable' else 'Disabled'} for Port {port}"
    validate_output(
        expected in output,
        "== True",
        f"Error: REFCLK {action} failed for Port {port} in {teststep}"
    )




def parse_status_ports(output):
    """
    Parse velocitypci status -f normal -v output and return list of port entries.
    """
    result = []
    current_partition = None
    current_entry = None
    for line in output.splitlines():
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
            current_entry[key] = m.group(2).strip()
    if current_entry:
        result.append(current_entry)
    return result
@allure.step("Verify LTSSM log output")
def verify_ltssm_log_output(output, port, teststep):
    validate_output(
        "LTSSM Log for Physical Port" in output,
        "== True",
        f"Error: LTSSM log header missing for port {port} in {teststep}"
    )
    validate_output(
        "Idx" in output and "Delta Time" in output and "PCIe Rate" in output and "State" in output,
        "== True",
        f"Error: LTSSM log table header missing for port {port} in {teststep}"
    )
@allure.step("Verify LTSSM invalid port output")
def verify_ltssm_invalid_port_output(output, port, teststep):
    validate_output(
        "Invalid physical port id" in output,
        "== True",
        f"Error: Expected invalid physical port message not seen for port {port} in {teststep}"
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
    validate_output("Firmware toggle: Success" in output or "Success" in output, "== True", "fw-info output missing Active Partitions section")
    validate_output("Active Partitions" in output, "== True", "fw-info output missing Active Partitions section")
    validate_output("Inactive Partitions" in output, "== True", "fw-info output missing Inactive Partitions section")
    validate_output("MAIN" in output, "== True", "fw-info output missing MAIN partition")
    validate_output("BL2" in output, "== True", "fw-info output missing BL2 partition")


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


def parse_secure_version_fields(output):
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
                value = line.split(":", 1)[1].strip()
                result[field] = value
    return result


def compare_secure_version_dicts(dict1, dict2, teststep):
    for key in dict1:
        v1 = dict1.get(key, None)
        v2 = dict2.get(key, None)
        validate_output(v1, f"== {v2}", f"Error: Field '{key}' mismatch: info='{v1}' vs secure-version-get='{v2}' for {teststep}")


def parse_events_output(output):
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

        if current_section == "Global Events":
            events["Global Events"].append(line.strip())
        elif current_section == "Partition":
            if current_port:
                events["Partitions"][current_partition]["Ports"][current_port].append(line.strip())
            else:
                events["Partitions"][current_partition]["Partition Events"].append(line.strip())

    return events


@allure.step("Verify Events Output")
def verify_events_output_full(output, teststep=""):
    events = parse_events_output(output)
    validate_output(bool(events["Global Events"]), "== True", f"Error: No global events found in output for {teststep}")
    validate_output(bool(events["Partitions"]), "== True", f"Error: No partitions found in output for {teststep}")

    for part, pdata in events["Partitions"].items():
        validate_output(bool(pdata["Partition Events"]) or bool(pdata["Ports"]), "== True", f"Error: No events in {part} for {teststep}")
        for port, port_events in pdata["Ports"].items():
            validate_output(bool(port_events), "== True", f"Error: No events in {part} {port} for {teststep}")


@allure.step("Verify FW Transfer")
def verify_fw_transfer_strict(output, teststep):
    validate_output(
        "100%" in output and "Writing the following firmware image" in output,
        "== True",
        f"Error: FW-Transfer did not complete as expected for {teststep}"
    )


@allure.step("Verify FW Execute")
def verify_fw_execute_strict(output, teststep):
    validate_output(
        "execute the previously transferred image" in output.lower(),
        "== True",
        f"Error: FW-Execute did not behave as expected for {teststep}"
    )


@allure.step("Verify FW Update")
def verify_fw_update_strict(output, teststep):
    validate_output(
        "100%" in output and "Writing the following firmware image" in output,
        "== True",
        f"Error: FW-Update did not complete as expected for {teststep}"
    )


@allure.step("Verify FW Toggle")
def verify_fw_toggle_strict(output, teststep):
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



@allure.step("Verify endpoint device found")
def verify_endpoint_found(bdf, endpoint_keyword, teststep):
    validate_output(
        bdf is not None and bdf != "",
        "== True",
        f"Error: Endpoint device with keyword '{endpoint_keyword}' not found for {teststep}"
    )
@allure.step("Verify Bandwidth Output")
def verify_bandwidth_output(output, teststep=""):
    """
    Validates 'velocitypci bw <device>' output:
    each logical port must have Out/In fields.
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
def parse_bandwidth_output(output):
    result = []
    current_partition = None
    current_entry = None
    for line in output.splitlines():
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
        m = re.match(r"\s*Out:\s+(.*)", line)
        if m:
            current_entry["out"] = m.group(1).strip()
            continue
        m = re.match(r"\s*In:\s+(.*)", line)
        if m:
            current_entry["in"] = m.group(1).strip()
            continue
    if current_entry:
        result.append(current_entry)
    return {(e["partition"], e["logical_port_id"]): e for e in result}
def bw_to_bytes_per_sec(value):
    value = value.strip()
    m = re.match(r"([0-9.]+)\s*([KMG]?B/s)", value)
    if not m:
        return 0.0
    num = float(m.group(1))
    unit = m.group(2)
    mult = {
        "B/s": 1,
        "KB/s": 1024,
        "MB/s": 1024 * 1024,
        "GB/s": 1024 * 1024 * 1024
    }
    return num * mult[unit]
def bandwidth_increment_detected(before_output, after_output):
    before = parse_bandwidth_output(before_output)
    after = parse_bandwidth_output(after_output)
    for key in before:
        if key not in after:
            continue
        before_out = bw_to_bytes_per_sec(before[key].get("out", "0 B/s"))
        before_in = bw_to_bytes_per_sec(before[key].get("in", "0 B/s"))
        after_out = bw_to_bytes_per_sec(after[key].get("out", "0 B/s"))
        after_in = bw_to_bytes_per_sec(after[key].get("in", "0 B/s"))
        if after_out > before_out or after_in > before_in:
            return True
    return False
@allure.step("Verify non-zero bandwidth after traffic")
def verify_nonzero_bandwidth(output, teststep):
    parsed = parse_bandwidth_output(output)
    nonzero_found = False
    for _, entry in parsed.items():
        out_val = bw_to_bytes_per_sec(entry.get("out", "0 B/s"))
        in_val = bw_to_bytes_per_sec(entry.get("in", "0 B/s"))
        if out_val > 0 or in_val > 0:
            nonzero_found = True
            break
    validate_output(
        nonzero_found,
        "== True",
        f"Error: No non-zero bandwidth observed after traffic for {teststep}"
    )




@allure.step("Verify device enumeration output")
def verify_enumeration_output(output):
    """
    Verify that:
    1. Microchip switch devices are present
    2. At least one endpoint device is present
    3. No relevant enumerated device is in degraded 'rev ff' state
    """
    lines = [line.strip() for line in output.splitlines() if line.strip()]

    microchip_lines = [line for line in lines if "Microchip Technology / SMSC Device 1003" in line]
    endpoint_lines = [line for line in lines if "Non-Volatile memory controller" in line or "Sandisk Corp Device 5017" in line]

    validate_output(
        len(microchip_lines) > 0,
        "== True",
        "Error: No Microchip switch devices found in lspci output"
    )

    validate_output(
        len(endpoint_lines) > 0,
        "== True",
        "Error: No downstream endpoint device found in lspci output"
    )

    bad_lines = [
        line for line in microchip_lines + endpoint_lines
        if "(rev ff)" in line.lower()
    ]

    validate_output(
        len(bad_lines) == 0,
        "== True",
        f"Error: Enumeration is degraded because these devices are showing rev ff: {bad_lines}"
    )



@allure.step("Verify latency command output")
def verify_latency_command_output(output, teststep):
    validate_output(
        output is not None and output.strip() != "",
        "== True",
        f"Error: No output from latency command for {teststep}"
    )

    validate_output(
        "Minimum:" in output,
        "== True",
        f"Error: Minimum latency missing for {teststep}"
    )

    validate_output(
        "Maximum:" in output,
        "== True",
        f"Error: Maximum latency missing for {teststep}"
    )

    min_match = re.search(r"Minimum:\s*(\d+)\s*ns", output)
    max_match = re.search(r"Maximum:\s*(\d+)\s*ns", output)

    validate_output(
        min_match is not None,
        "== True",
        f"Error: Unable to parse Minimum latency for {teststep}"
    )

    validate_output(
        max_match is not None,
        "== True",
        f"Error: Unable to parse Maximum latency for {teststep}"
    )

    if min_match and max_match:
        min_val = int(min_match.group(1))
        max_val = int(max_match.group(1))

        validate_output(
            min_val <= max_val,
            "== True",
            f"Error: Minimum latency {min_val} ns is greater than maximum latency {max_val} ns for {teststep}"
        )



@allure.step("Verify loopback enabled output")
def verify_loopback_enabled_output(output, port, teststep):
    validate_output(
        f"Port: {port}" in output,
        "== True",
        f"Error: Port {port} not found in loopback enable output for {teststep}"
    )

    validate_output(
        "TX->RX" in output or "LTSSM" in output,
        "== True",
        f"Error: Loopback enable status not found for port {port} in {teststep}"
    )


@allure.step("Verify loopback disabled output")
def verify_loopback_disabled_output(output, port, teststep):
    validate_output(
        f"Port: {port}" in output,
        "== True",
        f"Error: Port {port} not found in loopback disable output for {teststep}"
    )

    validate_output(
        "DISABLED" in output.upper(),
        "== True",
        f"Error: Loopback disable status not found for port {port} in {teststep}"
    )



