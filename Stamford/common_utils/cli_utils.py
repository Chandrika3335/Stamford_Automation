import os
import re
import time
import uuid
import yaml
import pexpect
import pytest
import allure
import subprocess

import threading
import time
import allure


from common import *
from common.logger import get_logger
from common.serial_connection import SerialConnection
from Stamford.common_utils.testbed_config import *
from Stamford.common_utils.verify_utils import verify_no_fw_assert_in_console
from Stamford.common_utils.remote_utils import remote_run


_uart_capture = {
    "running": False,
    "buffer": "",
    "thread": None,
}



#DUT = SerialConnection(com_port)
#DUT.connect()

DUT = None

def get_dut():
    global DUT
    if DUT is None:
        DUT = SerialConnection(com_port)
        DUT.connect()
    return DUT

def write_cmd(command, comment=""):
    return get_dut().write_command(command, comment)

def image_transfer_xmodem(option, filepath, filename, success_pattern="File transfer successfully!"):
    dut = get_dut()
    dut.write_command(option)
    dut.xmodem_send(com_port, filepath + "/" + filename)



#def write_cmd(command, comment=""):
#    return DUT.write_command(command, comment)


#def image_transfer_xmodem(option, filepath, filename, success_pattern="File transfer successfully!"):
#    DUT.write_command(option)
#    DUT.xmodem_send(com_port, filepath + "/" + filename)


def velocity_cli_run(command, interface, teststep):
    cmd = "echo " + pc_pwd + " | sudo -S velocitypci " + command + " " + str(interface)
    return LINUX_CMD.run(cmd, teststep)


#def velocity_cli_run(command, interface, teststep):
#    cmd = "echo " + pc_pwd + " | sudo -S velocitypci " + command + " " + str(interface)

#    if "execution_mode" in globals() and execution_mode == "remote":
#        return remote_run(cmd, teststep)

#    return LINUX_CMD.run(cmd, teststep)




def velocity_cli_run_safe(command, interface, teststep):
    """
    Run velocitypci command safely without immediate pytest.fail on non-zero rc.
    Returns (return_code, combined_output)
    """
    cmd = "echo " + pc_pwd + " | sudo -S velocitypci " + command + " " + str(interface)
    res = subprocess.run(
        cmd,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    output = (res.stdout.strip() + "\n" + res.stderr.strip()).strip()

    msg = get_logger()
    if msg:
        msg.info(f"{cmd}\n{output}")
    else:
        print(cmd)
        print(output)

    try:
        allure.attach(
            output if output else "(no output)",
            name=f"{teststep} Output",
            attachment_type=allure.attachment_type.TEXT
        )
    except Exception:
        pass

    return res.returncode, output










def capture_uart_console_snapshot(max_duration=20, idle_timeout=3):
    """
    Capture UART console output until no new data arrives for idle_timeout seconds
    or max_duration is reached.
    """
    msg = get_logger()

    try:
        dut = get_dut()
    except Exception as e:
        if msg:
            msg.info(f"Unable to create/get DUT for UART console capture: {e}")
        else:
            print(f"Unable to create/get DUT for UART console capture: {e}")
        return ""

    try:
        try:
            dut.Device.write(b"\r")
        except Exception:
            pass

        start = time.time()
        last_data_time = time.time()
        data = ""

        while time.time() - start < max_duration:
            chunk = dut.receive(timeout=1)
            if chunk:
                data += chunk
                last_data_time = time.time()
            else:
                if time.time() - last_data_time >= idle_timeout:
                    break
            time.sleep(0.2)

        if msg:
            msg.info("Captured UART console snapshot")
        else:
            print("Captured UART console snapshot")

        return data

    except Exception as e:
        if msg:
            msg.info(f"Failed to capture UART console snapshot: {e}")
        else:
            print(f"Failed to capture UART console snapshot: {e}")
        return ""




def capture_and_attach_fw_assert_context(teststep="FW Assert Check"):
    """
    Capture UART console output and attach it to Allure/logs.
    """
    msg = get_logger()
    console_output = capture_uart_console_snapshot(max_duration=20, idle_timeout=3)

    if console_output:
        if msg:
            msg.info(f"UART console snapshot for {teststep}:\n{console_output}")
        else:
            print(f"UART console snapshot for {teststep}:\n{console_output}")
    else:
        if msg:
            msg.info(f"No UART console output captured for {teststep}")
        else:
            print(f"No UART console output captured for {teststep}")

    try:
        allure.attach(
            console_output if console_output else "(no UART console output captured)",
            name=f"{teststep} - UART Console",
            attachment_type=allure.attachment_type.TEXT
        )
    except Exception:
        pass

    return console_output



def run_command_with_fw_assert_capture(command, interface, teststep):
    """
    Run a velocitypci command safely.
    If command fails, capture UART console and attach FW_ASSERT / minimal mode context.
    """
    rc, output = velocity_cli_run_safe(command, interface, teststep)

    if rc != 0:
        console_output = capture_and_attach_fw_assert_context(teststep)
        try:
            from Stamford.common_utils.verify_utils import verify_no_fw_assert_in_console
            verify_no_fw_assert_in_console(console_output, teststep)
        except Exception:
            pass

        pytest.fail(f"{teststep} failed. Command output:\n{output}")

    return output





def start_uart_background_capture():
    #global _uart_capture_state

    """
    Start capturing UART console continuously before a risky command.
    This is required to capture full FW_ASSERT logs.
    """
    msg = get_logger()

    try:
        dut = get_dut()
    except Exception as e:
        if msg:
            msg.info(f"Unable to start UART background capture: {e}")
        else:
            print(f"Unable to start UART background capture: {e}")
        return False

    _uart_capture["running"] = True
    _uart_capture["buffer"] = ""

    def _reader():
        while _uart_capture["running"]:
            try:
                data = dut.receive(timeout=0.5)
                if data:
                    _uart_capture["buffer"] += data
            except Exception:
                pass
            time.sleep(0.05)

    thread = threading.Thread(target=_reader, daemon=True)
    _uart_capture["thread"] = thread
    thread.start()

    if msg:
        msg.info("Started UART background capture")
    else:
        print("Started UART background capture")

    return True




def stop_uart_background_capture(teststep="UART Capture"):
    """
    Stop UART background capture and attach captured console output to Allure.
    """
    msg = get_logger()

    _uart_capture["running"] = False

    thread = _uart_capture.get("thread")
    if thread:
        thread.join(timeout=2)

    console_output = _uart_capture.get("buffer", "")

    if console_output:
        if msg:
            msg.info(f"UART background capture for {teststep}:\n{console_output}")
        else:
            print(f"UART background capture for {teststep}:\n{console_output}")
    else:
        if msg:
            msg.info(f"No UART console output captured for {teststep}")
        else:
            print(f"No UART console output captured for {teststep}")

    try:
        allure.attach(
            console_output if console_output else "(no UART console output captured)",
            name=f"{teststep} - UART Background Console",
            attachment_type=allure.attachment_type.TEXT
        )
    except Exception:
        pass

    return console_output





def velocity_mfg_info(interface, teststep="Execute mfg info"):
    return velocity_cli_run("mfg info", interface, teststep)

def velocity_mfg_ping(interface, teststep="Execute mfg ping"):
    return velocity_cli_run("mfg ping", interface, teststep)

def velocity_fw_info(interface, teststep="Execute fw-info"):
    return velocity_cli_run("fw-info", interface, teststep)

def velocity_test(interface, teststep="Execute test command"):
    return velocity_cli_run("test", interface, teststep)

def velocity_status(interface, teststep="Execute status command"):
    return velocity_cli_run("status -f normal -v", interface, teststep)

def velocity_temp(interface, teststep="Execute temp command"):
    return velocity_cli_run("temp", interface, teststep)

def velocity_hard_reset(interface, teststep="Execute hard reset"):
    return velocity_cli_run("hard-reset --yes", interface, teststep)


def velocity_ltssm_log(interface, port, teststep="LTSSM log"):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci diag ltssm-log {interface} --port={port}"
    return LINUX_CMD.run(cmd, teststep)

# =========================
# event counter creation/deletion
# =========================
def velocity_evcntr_setup(interface, stack, event, ports=None, threshold=None, teststep="Event counter setup"):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci evcntr-setup {interface} --stack={stack} --event={event}"
    if ports is not None:
        cmd += f" -p {ports}"
    if threshold is not None:
        cmd += f" -t {threshold}"
    return LINUX_CMD.run(cmd, teststep)
def velocity_evcntr_show(interface, stack, counter, teststep="Event counter show"):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci evcntr-show {interface} --stack={stack} --counter={counter}"
    return LINUX_CMD.run(cmd, teststep)
def velocity_evcntr_list(interface, stack, teststep="Event counter list"):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci evcntr {interface} --stack={stack}"
    return LINUX_CMD.run(cmd, teststep)
def velocity_evcntr_del(interface, stack, counter, teststep="Event counter delete"):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci evcntr-del {interface} --stack={stack} --counter={counter}"
    res = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    output = (res.stdout.strip() + "\n" + res.stderr.strip()).strip()
    return res.returncode, output
def get_lspci_output(teststep="Get lspci output"):
    return LINUX_CMD.run("lspci", teststep)



def velocity_ltssm_log(interface, port, teststep="LTSSM log"):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci diag ltssm-log {interface} --port={port}"
    return LINUX_CMD.run(cmd, teststep)


def run_and_verify_latency(interface, label, egress, measure_time, ingress=None):
    if ingress is None:
        cmd = f"latency --egress={egress} --time={measure_time}"
        step = f"Latency via {label}, egress={egress}"
    else:
        cmd = f"latency --egress={egress} --time={measure_time} --ingress={ingress}"
        step = f"Latency via {label}, egress={egress}, ingress={ingress}"

    output = velocity_cli_run(cmd, interface, step)
    validate_output(output is not None and output.strip() != "", "== True", f"Error: No output from latency command ({step})")
    validate_output("Minimum:" in output, "== True", f"Error: Minimum latency missing ({step})")
    validate_output("Maximum:" in output, "== True", f"Error: Maximum latency missing ({step})")

    min_match = re.search(r"Minimum:\s*(\d+)\s*ns", output)
    max_match = re.search(r"Maximum:\s*(\d+)\s*ns", output)
    validate_output(min_match is not None, "== True", f"Error: Unable to parse Minimum latency ({step})")
    validate_output(max_match is not None, "== True", f"Error: Unable to parse Maximum latency ({step})")

    if min_match and max_match:
        min_val = int(min_match.group(1))
        max_val = int(max_match.group(1))
        validate_output(min_val <= max_val, "== True", f"Error: Minimum {min_val} ns > Maximum {max_val} ns ({step})")


def gas_write_read_verify(interface, label, address, value, size=4):
    step = f"GAS read/write via {label}, addr=0x{address:X}, value=0x{value:X}, bytes={size}"
    expected_value = f"0x{value:0{size * 2}X}".lower()

    read_before_cmd = f"gas read {interface} -a 0x{address:X} -b {size} -c 1 -p hex"
    velocity_cli_run(read_before_cmd, "", f"GAS initial read via {label}")

    write_cmd_str = f"gas write {interface} -a 0x{address:X} -b {size} -v 0x{value:X} --yes"
    velocity_cli_run(write_cmd_str, "", f"GAS write via {label}")

    read_after_cmd = f"gas read {interface} -a 0x{address:X} -b {size} -c 1 -p hex"
    read_after_output = velocity_cli_run(read_after_cmd, "", f"GAS read back via {label}")

    validate_output(
        expected_value in read_after_output.lower(),
        "== True",
        f"GAS read-back value mismatch ({step}). Expected: {expected_value}, Output: {read_after_output}"
    )


def gas_dump_verify(interface, label, timeout=10):
    msg = get_logger()
    cmd = f"velocitypci gas dump {interface} -t"
    child = pexpect.spawn(cmd, encoding="utf-8", timeout=timeout, dimensions=(40, 160))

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
        allure.attach(clean_output, name=f"GAS Dump - {label}", attachment_type=allure.attachment_type.TEXT)

        validate_output(clean_output.strip() != "", "== True", f"GAS dump output is empty for {label}")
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


def run_diag_w2h_with_pexpect(interface, label, lane):
    cmd = f"velocitypci diag w2h {interface} -l {lane}"
    step = f"Run diag w2h via {label}, lane={lane}"
    child = pexpect.spawn(cmd, encoding="utf-8", timeout=30)
    output = ""

    try:
        idx = child.expect(["Press 'q' to quit", "Unknown MRPC error", "Invalid argument", pexpect.EOF])
        if idx == 0:
            child.send("q")
            child.expect(pexpect.EOF)
        output = child.before or ""
        if isinstance(child.after, str):
            output += child.after
    except pexpect.TIMEOUT:
        child.close(force=True)
        pytest.fail(f"Timeout running diag w2h ({step})")

    validate_output(output.strip() != "", "== True", f"No output from diag w2h ({step})")

    if 0 <= lane <= 7:
        validate_output("Unknown MRPC error" in output, "== True", f"Expected MRPC error not seen for lane {lane}")
    elif 8 <= lane <= 15:
        validate_output("Eye Left" in output and "Eye Right" in output, "== True", f"Eye data missing for lane {lane}")
        validate_output("W2H" in output, "== True", f"W2H score missing for lane {lane}")
    else:
        validate_output(
            "Invalid argument" in output or "EOM Status Not Running" in output,
            "== True",
            f"Expected invalid lane error for lane {lane}"
        )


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
            r"Press\s+'q'\s+to\s+quit",
            r"Eye Left|Eye Right|Eye top|Eye Bottom",
            r"Unknown MRPC error",
            r"Invalid argument",
            r"Device or resource busy",
            pexpect.EOF,
            pexpect.TIMEOUT,
        ], timeout=180)

        if idx in (0, 1):
            output = child.before + str(child.after or "")
            msg.info(f"Raw output before quit:\n{output}")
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


@allure.step("Run FW Transfer")
def fw_transfer(interface, image_path, step_msg="FW transfer"):
    cmd = f"echo y | sudo switchtec mfg fw-transfer {interface} {image_path}"
    return LINUX_CMD.run(cmd, step_msg)


@allure.step("Run FW Execute")
def fw_execute(interface, step_msg="FW execute"):
    cmd = f"echo y | sudo switchtec mfg fw-execute {interface}"
    return LINUX_CMD.run(cmd, step_msg)


@allure.step("Run FW Update")
def fw_update(interface, image_path, step_msg="FW update"):
    cmd = f"echo y | sudo switchtec fw-update {interface} {image_path}"
    return LINUX_CMD.run(cmd, step_msg)


@allure.step("Run FW Toggle")
def fw_toggle(interface, option, step_msg="FW toggle"):
    cmd = f"sudo switchtec fw-toggle {interface} {option}"
    return LINUX_CMD.run(cmd, step_msg)


@allure.step("Run FW Info")
def fw_info(interface, step_msg="FW info"):
    cmd = f"sudo switchtec fw-info {interface}"
    return LINUX_CMD.run(cmd, step_msg)


def stamford_manual_reset():
    input("Please press the physical RESET button on the board and press ENTER to continue...")
    time.sleep(20)


def find_new_slave_address(retries=5, delay=10):
    msg = get_logger()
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
    msg = get_logger()
    for line in output.splitlines():
        if re.match(r'^\s*\d+% \[=+', line):
            continue
        if re.match(r'^\s*\[=+', line):
            continue
        msg.info(line)


def capture_ncurses_gui(interface, label, timeout=10):
    msg = get_logger()
    cmd = f"velocitypci gui {interface} -a"
    child = pexpect.spawn(cmd, encoding="utf-8", timeout=timeout, dimensions=(40, 160))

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
        allure.attach(summary_output, name=f"GUI Summary - {label}", attachment_type=allure.attachment_type.TEXT)
        allure.attach(clean_output, name=f"GUI Full Output - {label}", attachment_type=allure.attachment_type.TEXT)

        validate_output(clean_output.strip() != "", "== True", f"GUI output is empty for {label}")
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
        pytest.fail(f"GUI capture failed for {label}")




def find_endpoint_bdf(endpoint_keyword="Sandisk"):
    """
    Find endpoint BDF from lspci output using a keyword.
    Example return: '28:00.0'
    """
    cmd = "lspci"
    output = LINUX_CMD.run(cmd, f"Find endpoint device using keyword '{endpoint_keyword}'")
    for line in output.splitlines():
        if endpoint_keyword.lower() in line.lower():
            return line.split()[0].strip()
    return None

def generate_lspci_endpoint_traffic(bdf, duration=10, interval=0.1):
    """
    Generate repeated endpoint config-space access traffic using watch + lspci -vvv.
    """
    cmd = (
        f"timeout {duration}s watch -n {interval} 'lspci -vvv -s {bdf}' > /dev/null; "
        f"echo endpoint lspci traffic completed"
    )
    return LINUX_CMD.run(cmd, f"Generate endpoint traffic using watch for {bdf}")






# -----------------------------------------------------
# Port Bind/Unbind Helpers
# -----------------------------------------------------
def velocity_port_bind_info(interface, teststep="Port bind info"):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci port-bind-info {interface}"
    return LINUX_CMD.run(cmd, teststep)
def velocity_port_unbind(interface, partition, logical_port, teststep="Port unbind"):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci port-unbind {interface} -p {partition} -l {logical_port}"
    return LINUX_CMD.run(cmd, teststep)
def velocity_port_bind(interface, partition, logical_port, physical_port, teststep="Port bind"):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci port-bind {interface} -p {partition} -l {logical_port} -f {physical_port}"
    return LINUX_CMD.run(cmd, teststep)





# -------------------------------------------------------
# Port Equalisation Helpers
# -------------------------------------------------------
def velocity_port_eq_txfslf(interface, port, teststep="Port EQ TX FS/LF"):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci diag port-eq-txfslf {interface} -f -p {port}"
    return LINUX_CMD.run(cmd, teststep)
def velocity_port_eq_txtable(interface, port, teststep="Port EQ TX Table"):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci diag port-eq-txtable {interface} -p {port}"
    return LINUX_CMD.run(cmd, teststep)
def velocity_port_eq_txcoeff(interface, port, teststep="Port EQ TX Coeff"):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci diag port-eq-txcoeff {interface} -f -p {port}"
    return LINUX_CMD.run(cmd, teststep)






# --------------------------------------------------------
# Pattern generator and monitor Helpers
# --------------------------------------------------------
def velocity_diag_pattern(interface, options="", teststep="Pattern generator/monitor"):
    cmd = f"echo {pc_pwd} | sudo -S velocitypci diag pattern {interface} {options}".strip()
    return LINUX_CMD.run(cmd, teststep)





def velocity_diag_loopback_enable(interface, port, teststep="Enable loopback"):
    cmd = f"diag loopback -p {port} -l -t -s"
    return run_command_with_fw_assert_capture(cmd, interface, teststep)


def velocity_diag_loopback_disable(interface, port, teststep="Disable loopback"):
    cmd = f"diag loopback -p {port} -d -s"
    return run_command_with_fw_assert_capture(cmd, interface, teststep)

