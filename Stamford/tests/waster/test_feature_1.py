from Stamford.common_utils.stamford_common import *
from Stamford.common_utils.boot_loader import *


@pytest.mark.sanity
def test_connection():
    '''
    This is a basic example
    steps:
      1. AAAA
      2. BBBB
    '''
    boot_option_numbers("4")


class Test_Basic:
    '''This is example'''
    @pytest.mark.sanity
    @pytest.mark.functional
    def test_connection1(self):
        '''
        This is a basic example
        steps:
        1. AAAA
        2. BBBB
        '''
        boot_option_numbers("\r")
        boot_option_string("Show Partition Status")

    @pytest.mark.sanity
    def test_transfer(self):
        '''
        This is a basic example
        steps:
        1. AAAA
        2. BBBB
        '''
        image_transfer_xmodem("1","/home/stmfd/Rajini/v05_00_20_30/external/images/unsigned/","cfg_pci1003_evb_revC.fwimg")
        boot_option_string("Show Partition Status")

