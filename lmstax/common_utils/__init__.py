import yaml
import os
import sys
import pytest
BASEDIR = os.path.abspath(os.getcwd()).split("sqa-sw-test")[0]+"sqa-sw-test/lmstax/common_utils"
sys.path.insert(1,BASEDIR)
from common_utils.lmstax import *
#from common.start_end import *
#from common.setup_validation import *
#from common.tclp import *
from lmstax_return_codes import *
import allure
import tkinter
