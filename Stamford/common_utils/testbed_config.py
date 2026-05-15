import yaml
from common import *

testbed_path = BASEDIR + "/../Stamford/setup.yaml"

with open(testbed_path, "r") as file:
    testbed_info_file = yaml.safe_load(file)
    for key in testbed_info_file.keys():
        try:
            temp = eval(testbed_info_file[key])
            exec(f"{key} = {temp}")
        except TypeError:
            if type(testbed_info_file[key]) == list:
                exec(f"{key} = {testbed_info_file[key]}")
        except:
            exec(f'{key} = "{testbed_info_file[key]}"')
