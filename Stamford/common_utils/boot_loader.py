from Stamford.common_utils.stamford_common import write_cmd

bootloader_options = {"Update Image Through Xmodem WITHOUT activate": 1, \
                      "Dump Image Through Xmodem": 2, \
                      "Dump Raw Flash Through Xmodem": 3, \
                      "Show Partition Status": 4, \
                      "Toggle Images": 5, \
                      "Set Redundant flag": 6, \
                      "Print Mailbox Log": 7, \
                      "Exit and Reset": 8}


def boot_option_numbers(inp,comment=""):
    return write_cmd(inp,comment)

def boot_option_string(inp,comment=""):
    return write_cmd(bootloader_options[inp],comment)
