from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *
import re


class Test_bootloader:
    '''This is ping command using Velocity PCI-CLI commands'''

    @pytest.mark.sanity

    def test_cli_version(self):
        
        output = ""
        output = velocity_cli_run(f"mfg version", "Check Velocity CLI version")
        print("********************************")
        print(output)
        print("********************************")
#        expected_version = "6.1"

#        if re.findall(expected_version, output):
#            print("*********************Test passed************************")
#        else:
#            print("**********************Test Failed**********************")
