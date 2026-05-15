from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re

class Test_Port_Status_TWI:
    '''Verify the status of all ports using VelocityPCI CLI commands using TWI interface'''

    @pytest.mark.sanity
    def test_port_status(self):
        '''
        1.Bring up the DUT with valid images
        2.Verify the device is enumerated successfully
        3.Verify the status of all ports using velocityPCI CLI commands. Ex : switchtec status -f normal -v /dev/i2c-4@0x10
        4.Verify all the below mentioned details are present the status output for all the ports that are in UP state in all partitions using TWI interface
        Phys Port ID:          
        Status:              
        LTSSM:                 
        Max-Width:             
        Neg Width:              
        Lane Reversal:          
        First Act Lane:         
        Lanes:                
        Rate:                   
        Out Bytes:              
        In Bytes:     
        '''
        interface = i2cslaveaddress
        output = ""
        #Execute the command 'switchtec mfg ping /dev/i2c-3@0x58' on linux with i2cslaveaddress taken from setup.yaml file
        output = velocity_cli_run(f"status -f normal -v", interface, "Execute Status Switchtec CLI command")
        print(output)
        verify_status_command(output, "Verify that status command is successful")
        #Verify the Generation, HW revision, Device ID and FW Version from the command output
#        verify_ping_command(output, "Check if ping is successful")


