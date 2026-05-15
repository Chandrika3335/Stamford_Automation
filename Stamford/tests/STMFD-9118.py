from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re

class Test_bootloader:

    @pytest.mark.sanity
    def test_image_upload(self):
        '''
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

        #Load partmap
        image_transfer_xmodem("1","/home/stmfd/Rajini/v05_00_20_33/external/images/unsigned/","pci100x_partmap.fwimg")
        boot_option_numbers("\r")
        # Load BL2 image and toggle to make the image Active
        image_transfer_xmodem("1","/home/stmfd/Rajini/v05_00_20_33/external/images/unsigned/","pci100x_a0_bl2_fw_v05_00_20_33.fwimg")
        boot_option_numbers("\r")
        boot_option_numbers("5", "Toggle the image")
        boot_option_numbers("\r")
        boot_option_numbers("1", "Toggle BL2")
        boot_option_numbers("\r")
        boot_option_numbers("6", "Return to Main Menu")
        boot_option_numbers("\r")
        output = boot_option_numbers("4", "Show partition Info")
        #Verify if BL2 is loaded successfully
        match = re.search("BL2_1\s+:\s+v\s+-\s+\([a-z0-9]+.([x0-9]+)\)", str(output))
        if match:
            ver = match.group(1)
            validate_output(version[-4:],f"== {ver[-4:]}","Error: BL2 is not loaded successfully")
            #if version[-4:] == ver[-4:]:
            #    print("BL2 is loaded successfully")
        #Toggle BL2
        #Verify if BL2_0 is loaded successfully
        boot_option_numbers("\r")
        image_transfer_xmodem("1","/home/stmfd/Rajini/v05_00_20_33/external/images/unsigned/","pci100x_a0_bl2_fw_v05_00_20_33.fwimg")
        boot_option_numbers("\r")
        
        output = boot_option_numbers("4", "Show partition Info")
        match = re.search("BL2_0\s+:\s+v\s+-\s+\([a-z0-9]+.([x0-9]+)\)", str(output))
        if match:
            ver = match.group(1)
            validate_output(version[-4:],f"== {ver[-4:]}","Error: BL2 is not toggled and loaded successfully")
        # Load FW and Config images and toggle to make the images Active
        boot_option_numbers("\r")

        image_transfer_xmodem("1","/home/stmfd/Rajini/v05_00_20_33/external/images/unsigned/","pci100x_a0_func_fw_v05_00_20_33.fwimg")
        image_transfer_xmodem("1","/home/stmfd/Rajini/v05_00_20_33/external/images/unsigned/","cfg_pci1003_evb_revC.fwimg")
        boot_option_numbers("\r")
        boot_option_numbers("5", "Toggle the image")
        boot_option_numbers("\r")
        boot_option_numbers("4", "Toggle CFG and Main FW")
        boot_option_numbers("\r")
        boot_option_numbers("6", "Return to Main Menu")
        boot_option_numbers("\r")
        output = boot_option_numbers("4", "Show partition Info")
        #Verify if FW and config files are loaded successfully
        match = re.search("DATA1\s+:\s+v\s+-\s+\([a-z0-9]+.([x0-9]+)\)", str(output))
        if match:
            fw = re.search("IMG1\s+:\s+v\s+-\s+\([a-z0-9]+.([x0-9]+)\)", str(output))
            if fw:
                ver1 = match.group(1)
                ver2 = fw.group(1)
                if version[-4:] == ver1[-4:] and version[-4:] == ver2[-4:] :
                    print("FW and config files are loaded successfully")

