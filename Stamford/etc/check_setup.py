#import re
#import yaml
#import os
#import glob
#import subprocess
#
#
## ============================================================
## CONFIGURATION
## ============================================================
#
#BASE_DIR = os.path.dirname(os.path.abspath(__file__))
#YAML_PATH = os.path.join(BASE_DIR, "..", "setup.yaml")
#
#
## ============================================================
## HELPERS
## ============================================================
#
#def run_command(cmd):
#    result = subprocess.run(cmd, capture_output=True, text=True)
#    return result.returncode, result.stdout.strip(), result.stderr.strip()
#
#
#def select_from_list(items, title):
#    if not items:
#        return None
#
#    print(f"\nAvailable {title} devices:\n")
#    for idx, item in enumerate(items):
#        print(f"{idx}: {item}")
#
#    while True:
#        choice = input(f"Select {title} index (or 'q' to skip): ")
#        if choice.lower() == 'q':
#            return None
#        if choice.isdigit() and int(choice) < len(items):
#            return items[int(choice)]
#        print("Invalid selection. Try again.")
#
#
## ============================================================
## UART DETECTION
## ============================================================
#
#def get_available_uart_ports():
#    ports = glob.glob("/dev/ttyACM*") + glob.glob("/dev/ttyUSB*")
#    return ports
#
#
## ============================================================
## CP2112 I2C DETECTION
## ============================================================
#
#def get_cp2112_buses():
#    rc, out, err = run_command(["i2cdetect", "-l"])
#    if rc != 0:
#        print("[ERROR] Failed to run i2cdetect -l")
#        return []
#
#    buses = []
#    for line in out.splitlines():
#        if "CP2112" in line:
#            match = re.search(r"i2c-(\d+)", line)
#            if match:
#                buses.append(match.group(1))
#
#    return buses
#
#
#def get_slave_addresses(bus):
#    rc, out, err = run_command(["i2cdetect", "-y", "-r", bus])
#    if rc != 0:
#        return []
#
#    slaves = []
#    for line in out.splitlines()[1:]:
#        tokens = line.split()[1:]
#        for token in tokens:
#            if token != "--":
#                slaves.append("0x" + token)
#
#    return slaves
#
#
#def is_valid_switchtec(device):
#    rc, _, _ = run_command(["switchtec", "info", device])
#    return rc == 0
#
#
#def resolve_i2c_device():
#    buses = get_cp2112_buses()
#    if not buses:
#        return None
#
#    valid_devices = []
#
#    for bus in buses:
#        slaves = get_slave_addresses(bus)
#        for slave in slaves:
#            device = f"/dev/i2c-{bus}@{slave}"
#            if is_valid_switchtec(device):
#                valid_devices.append(device)
#
#    if not valid_devices:
#        return None
#
#    return select_from_list(valid_devices, "CP2112 I2C")
#
#
## ============================================================
## YAML UPDATE
## ============================================================
#
#def update_yaml(uart=None, i2c=None):
#
#    if not os.path.exists(YAML_PATH):
#        print(f"[ERROR] YAML file not found at {YAML_PATH}")
#        return
#
#    with open(YAML_PATH, "r") as f:
#        config = yaml.safe_load(f) or {}
#
#    if uart:
#        config["com_port"] = str(uart)
#
#    if i2c:
#        config["i2cslaveaddress"] = str(i2c)
#
#    print("\nSelected Configuration:")
#    print(f"  UART: {uart if uart else 'Not Selected'}")
#    print(f"  I2C : {i2c if i2c else 'Not Selected'}")
#
#    confirm = input("\nConfirm overwrite YAML? (y/n): ").lower()
#    if confirm != "y":
#        print("Aborted. YAML not modified.")
#        return
#
#    with open(YAML_PATH, "w") as f:
#        yaml.dump(config, f, sort_keys=False)
#
#    print("\nYAML updated successfully.\n")
#
#
## ============================================================
## MAIN
## ============================================================
#
#def run_check_setup():
#
#    print("\n========== DEVICE SETUP ==========\n")
#
#    uart = None
#    i2c = None
#
#    # UART
#    uart_ports = get_available_uart_ports()
#    if uart_ports:
#        uart = select_from_list(uart_ports, "UART")
#    else:
#        print("No UART devices detected. Skipping UART selection.")
#
#    # I2C
#    i2c = resolve_i2c_device()
#    if not i2c:
#        print("No valid I2C devices detected. Skipping I2C selection.")
#
#    if not uart and not i2c:
#        print("\nNo devices selected. Setup aborted.\n")
#        return None, None
#
#    update_yaml(uart, i2c)
#
#    print("========== SETUP COMPLETE ==========\n")
#
#    return uart, i2c
#
#
#if __name__ == "__main__":
#    run_check_setup()
#
#
#
#import re
#import yaml
#import os
#import glob
#import subprocess
#
## ============================================================
## CONFIGURATION
## ============================================================
#BASE_DIR = os.path.dirname(os.path.abspath(__file__))
#YAML_PATH = os.path.join(BASE_DIR, "..", "setup.yaml")
#
## ============================================================
## HELPERS
## ============================================================
#def run_command(cmd):
#    result = subprocess.run(cmd, capture_output=True, text=True)
#    return result.returncode, result.stdout.strip(), result.stderr.strip()
#
#def select_from_list(items, title):
#    if not items:
#        return None
#
#    print(f"\nAvailable {title} devices:\n")
#    for idx, item in enumerate(items):
#        print(f"{idx}: {item}")
#
#    while True:
#        choice = input(f"Select {title} index (or 'q' to skip): ")
#        if choice.lower() == 'q':
#            return None
#        if choice.isdigit() and int(choice) < len(items):
#            return items[int(choice)]
#        print("Invalid selection. Try again.")
#
## ============================================================
## UART DETECTION
## ============================================================
#def get_available_uart_ports():
#    ports = glob.glob("/dev/ttyACM*") + glob.glob("/dev/ttyUSB*")
#    return sorted(ports)
#
#def is_valid_uart(device):
#    rc, out, err = run_command(["velocitypci", "info", device])
#    return rc == 0
#
#def resolve_uart_device():
#    ports = get_available_uart_ports()
#    valid_ports = []
#
#    for port in ports:
#        if is_valid_uart(port):
#            valid_ports.append(port)
#
#    if not valid_ports:
#        return None
#
#    return select_from_list(valid_ports, "UART")
#
## ============================================================
## CP2112 I2C DETECTION
## ============================================================
#def get_cp2112_buses():
#    rc, out, err = run_command(["i2cdetect", "-l"])
#    if rc != 0:
#        print("[ERROR] Failed to run i2cdetect -l")
#        return []
#
#    buses = []
#    for line in out.splitlines():
#        if "CP2112" in line:
#            match = re.search(r"i2c-(\d+)", line)
#            if match:
#                buses.append(match.group(1))
#    return buses
#
#def get_slave_addresses(bus):
#    rc, out, err = run_command(["i2cdetect", "-y", "-r", bus])
#    if rc != 0:
#        return []
#
#    slaves = []
#    for line in out.splitlines()[1:]:
#        tokens = line.split()[1:]
#        row_match = re.match(r"([0-9a-f]{2}):", line.strip(), re.IGNORECASE)
#        if not row_match:
#            continue
#
#        row_base = int(row_match.group(1), 16)
#        for idx, token in enumerate(tokens):
#            if token not in ["--", "UU"]:
#                addr = row_base + idx
#                slaves.append(f"0x{addr:02x}")
#    return slaves
#
#def is_valid_switchtec(device):
#    rc, out, err = run_command(["velocitypci", "info", device])
#    return rc == 0
#
#def resolve_i2c_device():
#    buses = get_cp2112_buses()
#    if not buses:
#        return None
#
#    valid_devices = []
#    for bus in buses:
#        slaves = get_slave_addresses(bus)
#        for slave in slaves:
#            device = f"/dev/i2c-{bus}@{slave}"
#            if is_valid_switchtec(device):
#                valid_devices.append(device)
#
#    if not valid_devices:
#        return None
#
#    return select_from_list(valid_devices, "CP2112 I2C")
#
## ============================================================
## MGMT DETECTION
## ============================================================
#def get_mgmt_devpaths():
#    return sorted(glob.glob("/dev/switchtec*"))
#
#def is_valid_mgmt(device):
#    rc, out, err = run_command(["velocitypci", "info", device])
#    return rc == 0
#
#def resolve_mgmt_device():
#    devpaths = get_mgmt_devpaths()
#    valid = []
#
#    for dev in devpaths:
#        if is_valid_mgmt(dev):
#            valid.append(dev)
#
#    if not valid:
#        return None, None, None
#
#    selected = select_from_list(valid, "Management Endpoint")
#    if not selected:
#        return None, None, None
#
#    # derive index from /dev/switchtecX
#    idx_match = re.search(r"switchtec(\d+)", selected)
#    devindex = idx_match.group(1) if idx_match else None
#
#    # get PCI address from velocitypci info output if possible
#    rc, out, err = run_command(["velocitypci", "status", "-f", "normal", "-v", selected])
#    devaddress = None
#    for line in out.splitlines():
#        if "Bus-Dev-Func:" in line:
#            devaddress = line.split(":", 1)[1].strip()
#            break
#
#    return selected, devindex, devaddress
#
## ============================================================
## YAML UPDATE
## ============================================================
#def update_yaml(uart=None, i2c=None, mgmt_devpath=None, mgmt_index=None, mgmt_address=None):
#    if not os.path.exists(YAML_PATH):
#        print(f"[ERROR] YAML file not found at {YAML_PATH}")
#        return
#
#    with open(YAML_PATH, "r") as f:
#        config = yaml.safe_load(f) or {}
#
#    if uart:
#        config["com_port"] = str(uart)
#    if i2c:
#        config["i2cslaveaddress"] = str(i2c)
#    if mgmt_devpath:
#        config["devpath"] = str(mgmt_devpath)
#    if mgmt_index is not None:
#        config["devindex"] = str(mgmt_index)
#    if mgmt_address:
#        config["devaddress"] = str(mgmt_address)
#
#    print("\nSelected Configuration:")
#    print(f"  UART      : {uart if uart else 'Not Selected'}")
#    print(f"  I2C       : {i2c if i2c else 'Not Selected'}")
#    print(f"  MGMT Path : {mgmt_devpath if mgmt_devpath else 'Not Selected'}")
#    print(f"  MGMT Index: {mgmt_index if mgmt_index else 'Not Selected'}")
#    print(f"  MGMT Addr : {mgmt_address if mgmt_address else 'Not Selected'}")
#
#    confirm = input("\nConfirm overwrite YAML? (y/n): ").lower()
#    if confirm != "y":
#        print("Aborted. YAML not modified.")
#        return
#
#    with open(YAML_PATH, "w") as f:
#        yaml.dump(config, f, sort_keys=False)
#
#    print("\nYAML updated successfully.\n")
#
## ============================================================
## MAIN
## ============================================================
#def run_check_setup():
#    print("\n========== DEVICE SETUP ==========\n")
#
#    uart = resolve_uart_device()
#    if not uart:
#        print("No valid UART device detected. Skipping UART selection.")
#
#    i2c = resolve_i2c_device()
#    if not i2c:
#        print("No valid I2C device detected. Skipping I2C selection.")
#
#    mgmt_devpath, mgmt_index, mgmt_address = resolve_mgmt_device()
#    if not mgmt_devpath:
#        print("No valid Management Endpoint detected. Skipping MGMT selection.")
#
#    if not uart and not i2c and not mgmt_devpath:
#        print("\nNo devices selected. Setup aborted.\n")
#        return None, None, None
#
#    update_yaml(uart, i2c, mgmt_devpath, mgmt_index, mgmt_address)
#
#    print("========== SETUP COMPLETE ==========\n")
#    return uart, i2c, mgmt_devpath
#
#
#if __name__ == "__main__":
#    run_check_setup()





import re
import yaml
import os
import glob
import subprocess

# ============================================================
# CONFIGURATION
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
YAML_PATH = os.path.join(BASE_DIR, "..", "setup.yaml")

# ============================================================
# HELPERS
# ============================================================
def run_command(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def select_from_list(items, title):
    if not items:
        return None

    print(f"\nAvailable {title} devices:\n")
    for idx, item in enumerate(items):
        print(f"{idx}: {item}")

    while True:
        choice = input(f"Select {title} index (or 'q' to skip): ")
        if choice.lower() == 'q':
            return None
        if choice.isdigit() and int(choice) < len(items):
            return items[int(choice)]
        print("Invalid selection. Try again.")


# ============================================================
# UART DETECTION
# ============================================================
def get_available_uart_ports():
    ports = glob.glob("/dev/ttyACM*") + glob.glob("/dev/ttyUSB*")
    return sorted(ports)


def is_valid_uart(device):
    rc, out, err = run_command(["velocitypci", "info", device])
    return rc == 0


def resolve_uart_device():
    ports = get_available_uart_ports()
    valid_ports = []

    for port in ports:
        if is_valid_uart(port):
            valid_ports.append(port)

    if not valid_ports:
        return None

    return select_from_list(valid_ports, "UART")


# ============================================================
# CP2112 I2C DETECTION
# ============================================================
def get_cp2112_buses():
    rc, out, err = run_command(["i2cdetect", "-l"])
    if rc != 0:
        print("[ERROR] Failed to run i2cdetect -l")
        return []

    buses = []
    for line in out.splitlines():
        if "CP2112" in line:
            match = re.search(r"i2c-(\d+)", line)
            if match:
                buses.append(match.group(1))
    return buses


def get_slave_addresses(bus):
    rc, out, err = run_command(["i2cdetect", "-y", "-r", bus])
    if rc != 0:
        return []

    slaves = []
    for line in out.splitlines()[1:]:
        row_match = re.match(r"([0-9a-fA-F]{2}):", line.strip())
        if not row_match:
            continue

        row_base = int(row_match.group(1), 16)
        tokens = line.split()[1:]

        for idx, token in enumerate(tokens):
            if token not in ["--", "UU"]:
                addr = row_base + idx
                slaves.append(f"0x{addr:02x}")

    return slaves


def is_valid_switchtec(device):
    rc, out, err = run_command(["velocitypci", "info", device])
    return rc == 0


def resolve_i2c_device():
    buses = get_cp2112_buses()
    if not buses:
        return None

    valid_devices = []
    for bus in buses:
        slaves = get_slave_addresses(bus)
        for slave in slaves:
            device = f"/dev/i2c-{bus}@{slave}"
            if is_valid_switchtec(device):
                valid_devices.append(device)

    if not valid_devices:
        return None

    return select_from_list(valid_devices, "CP2112 I2C")


# ============================================================
# MGMT DETECTION
# ============================================================
def get_mgmt_devpaths():
    return sorted(glob.glob("/dev/switchtec*"))


def is_valid_mgmt(device):
    rc, out, err = run_command(["velocitypci", "info", device])
    return rc == 0


def get_mgmt_pci_address(devpath):
    """
    Resolve PCI address for /dev/switchtecX using udevadm.
    Returns address like '24:00.1'
    """
    rc, out, err = run_command(["udevadm", "info", "-q", "path", "-n", devpath])
    if rc != 0 or not out:
        return None

    matches = re.findall(r"0000:([0-9a-fA-F]{2}:[0-9a-fA-F]{2}\.[0-9a-fA-F])", out)
    if matches:
        return matches[-1]

    return None


def resolve_mgmt_device():
    devpaths = get_mgmt_devpaths()
    valid = []

    for dev in devpaths:
        if is_valid_mgmt(dev):
            valid.append(dev)

    if not valid:
        return None, None, None

    selected = select_from_list(valid, "Management Endpoint")
    if not selected:
        return None, None, None

    idx_match = re.search(r"switchtec(\d+)", selected)
    devindex = idx_match.group(1) if idx_match else None

    devaddress = get_mgmt_pci_address(selected)

    return selected, devindex, devaddress


# ============================================================
# YAML UPDATE
# ============================================================
def update_yaml(uart=None, i2c=None, mgmt_devpath=None, mgmt_index=None, mgmt_address=None):
    if not os.path.exists(YAML_PATH):
        print(f"[ERROR] YAML file not found at {YAML_PATH}")
        return

    with open(YAML_PATH, "r") as f:
        config = yaml.safe_load(f) or {}

    if uart:
        config["com_port"] = str(uart)
    if i2c:
        config["i2cslaveaddress"] = str(i2c)
    if mgmt_devpath:
        config["devpath"] = str(mgmt_devpath)
    if mgmt_index is not None:
        config["devindex"] = str(mgmt_index)
    if mgmt_address:
        config["devaddress"] = str(mgmt_address)

    print("\nSelected Configuration:")
    print(f"  UART      : {uart if uart else 'Not Selected'}")
    print(f"  I2C       : {i2c if i2c else 'Not Selected'}")
    print(f"  MGMT Path : {mgmt_devpath if mgmt_devpath else 'Not Selected'}")
    print(f"  MGMT Index: {mgmt_index if mgmt_index else 'Not Selected'}")
    print(f"  MGMT Addr : {mgmt_address if mgmt_address else 'Not Selected'}")

    confirm = input("\nConfirm overwrite YAML? (y/n): ").lower()
    if confirm != "y":
        print("Aborted. YAML not modified.")
        return

    with open(YAML_PATH, "w") as f:
        yaml.dump(config, f, sort_keys=False)

    print("\nYAML updated successfully.\n")


# ============================================================
# MAIN
# ============================================================
def run_check_setup():
    print("\n========== DEVICE SETUP ==========\n")

    uart = resolve_uart_device()
    if not uart:
        print("No valid UART device detected. Skipping UART selection.")

    i2c = resolve_i2c_device()
    if not i2c:
        print("No valid I2C device detected. Skipping I2C selection.")

    mgmt_devpath, mgmt_index, mgmt_address = resolve_mgmt_device()
    if not mgmt_devpath:
        print("No valid Management Endpoint detected. Skipping MGMT selection.")

    if not uart and not i2c and not mgmt_devpath:
        print("\nNo devices selected. Setup aborted.\n")
        return None, None, None

    update_yaml(uart, i2c, mgmt_devpath, mgmt_index, mgmt_address)

    print("========== SETUP COMPLETE ==========\n")
    return uart, i2c, mgmt_devpath


if __name__ == "__main__":
    run_check_setup()


