# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

This file is scoped to `Stamford/common_utils/` — the shared helper module imported by every test under `sqa-sw-test/Stamford/tests/STMFD-*.py`. Top-level project context (build commands, the broader Stamford/Switchtec layout, the `setup.yaml` plaintext-password caveat) lives in `/home/stmfd/CLAUDE.md`.

## What this module is

Tests don't talk to the DUT directly. They import from this package and call helpers that wrap three I/O channels:

- **UART console** via `common.serial_connection.SerialConnection` — for bootloader / Main FW console interaction (`write_cmd`, `image_transfer_xmodem`, UART-capture helpers).
- **`velocitypci` CLI** over MGMT EP (`/dev/switchtec*`) or TWI (`/dev/i2c-N@0xXX`) — wrapped by `velocity_*` helpers in `cli_utils.py`. These shell out via `sudo -S` with the password from `setup.yaml`.
- **`switchtec` CLI** for fw-transfer / fw-execute / fw-update / fw-toggle / fw-info.

Each helper is decorated with `@allure.step(...)` so it shows up as a step in the Allure report; verifications use `validate_output(...)` (from `common.validation`) which fails the test on mismatch.

## Import graph (load order matters)

```
testbed_config.py   ← reads ../setup.yaml, installs every key as a module-level var
   ↓
cli_utils.py + verify_utils.py + precondition_utils.py + gpio_utils.py   ← all import * from testbed_config (transitively)
   ↓
stamford_common.py   ← single aggregator: import * from the modules above
   ↓
__init__.py          ← re-exports stamford_common + boot_loader (publishes DUT, write_cmd, …)
```

A test typically does `from Stamford.common_utils.stamford_common import *` and gets every helper plus every `setup.yaml` key as a global. **Do not reorder these imports** — `cli_utils` and friends reference `setup.yaml`-derived names (`com_port`, `pc_pwd`, `i2cslaveaddress`, `devpath`, `version`, …) that only exist after `testbed_config` runs.

## The `testbed_config` magic

`testbed_config.py` does `exec(f"{key} = {value}")` for every key in `setup.yaml`. This means:
- New keys added to `setup.yaml` automatically become module-level names — no Python change needed.
- The values are passed through `eval()` first, so unquoted YAML scalars become Python literals (numbers stay numbers); strings without quotes that fail `eval` fall back to a quoted-string assignment.
- Type changes in `setup.yaml` silently change the type of the resulting Python variable. If a helper assumes `i2cslaveaddress` is a string, don't make it a YAML list.

Path resolution uses `BASEDIR` from `common/__init__.py`, which splits `cwd` on `"sqa-sw-test"`. Imports work when run from anywhere inside the repo, but break if you symlink the package outside it.

## Important file-by-file notes

- **`stamford_common_old.py`** — frozen backup of a prior version of `stamford_common`. Not imported anywhere. Do not edit it and do not import from it; if you need historical context, read it once and move on.
- **`setup_validation.py`** — empty placeholder. The repo README mentions running it; it currently does nothing.
- **`precondition_utils.py`** — about half the file is commented-out historical code (driver-reload-over-SSH, PC-reboot recovery, serial-port liberation). The active surface is small: `is_device_accessible`, `ensure_setup_alive`, `ensure_boot_phase`, `ensure_main_firmware`, `ensure_valid_images`, `ensure_main_fw_with_valid_images`, `ensure_mgmt_ep_ready`. Don't resurrect commented blocks without checking why they were dropped.
- **`testcase_flow_utils.py`** — provides `log_step`, `log_test_steps`, `log_pass`. **Not** re-exported by `__init__.py` / `stamford_common.py` — tests must import it explicitly.
- **`boot_loader.py`** — `bootloader_options` dict maps menu strings to integers. Use `boot_option_string("Toggle Images")` rather than hardcoding `5`.
- **`cli_utils.py`** — `DUT` is a lazy singleton; `get_dut()` opens the serial port on first call. `write_cmd` always goes through `get_dut()`. The `_uart_capture` dict-based background reader is a single global — only one capture can run at a time per process.
- **`gpio_utils.py`** — `boot_rcvry_strap_settings(st)` drives the BL1/BL2/PE-mode straps on a Raspberry Pi host via `RPi.GPIO` (BCM pins 17/27/25). Imports `RPi.GPIO` at module load, so this package only imports cleanly when the test PC is the Pi wired to the DUT. Accepted `st` values: `'BL1'`, `'BL2'`, `'MF'` (Main FW); anything else falls through to PE mode.

## Conventions when adding helpers here

- New `velocitypci` wrappers follow the pattern in `cli_utils.py`: build a `f"echo {pc_pwd} | sudo -S velocitypci ..."` string and dispatch through `LINUX_CMD.run(cmd, teststep)`. `LINUX_CMD.run` already handles Allure attachment and `pytest.fail` on non-zero return; only use `subprocess.run` directly if you need to keep the test alive after a non-zero rc (see `velocity_cli_run_safe` for the pattern).
- New verifiers in `verify_utils.py` parse output line-by-line (`for line in output.splitlines(): if ":" not in line: continue; key, value = line.split(":", 1)`) and call `validate_output(actual, "== expected", "Error: ...")`. Match this style rather than introducing new assertion idioms.
- Re-export anything new in `stamford_common.py` (it's the single import surface tests rely on). The `__init__.py` `__all__` list is narrower and only needs an entry if you want it included via `from Stamford.common_utils import *` rather than the explicit `stamford_common` import.
- Keep `@allure.step("...")` on user-facing helpers — the Allure report is the primary test artifact, and missing steps make failures hard to triage.
