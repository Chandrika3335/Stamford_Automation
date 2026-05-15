from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re

class Test_Ping_TWI:
    '''Verifies ping to DUT and checks the Boot phase and strap status of the device using TWI interface'''

    @pytest.mark.sanity
    def test_ping(self):
        '''
        1.Connect to the device using TWI interface
        2.Ping the DUT using "switchtec mfg ping " command in BL2 and after loading main FW image. Ex : switchtec mfg ping /dev/i2c-3@0x58
        3.Ping should give the details of DUT boot phase ,FW version, SPI frequency and strap status of  SPI QUAD MODE , INLINE ECC MODE ,WATCHDOG, TWI RECOVERY ADDRESS BIT0, TWI RECOVERY ADDRESS BIT1, SECURE BOOT DRY RUN, PE MODE, MEMBIST,MEMBIST CPU RESET        
        '''

        interface = i2cslaveaddress
        output = ""
        #Execute the command 'switchtec mfg ping /dev/i2c-3@0x58' on linux with i2cslaveaddress taken from setup.yaml file
        output = velocity_cli_run(f"mfg ping", interface, "Execute Ping Switchtec CLI command")
        #Verify the Generation, HW revision, Device ID and FW Version from the command output
        verify_ping_command(output, "Check if ping is successful")


