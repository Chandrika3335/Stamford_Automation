#from Stamford.common_utils.stamford_common import *
#from Stamford.common_utils.boot_loader import *
import re
from common import *

def test_linux_val():
    LINUX_CMD.run("ls -l")
    LINUX_CMD.run("ls -l")
