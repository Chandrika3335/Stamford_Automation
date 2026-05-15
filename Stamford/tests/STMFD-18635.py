import pytest
from Stamford.common_utils.stamford_common import log_dump, log_parse, i2cslaveaddress

class Test_log_dump_parse:
    @pytest.mark.sanity
    def test_log_dump_and_parse(self):
        log1 = "/home/stmfd/switchtec.log"
        log2 = "/home/stmfd/switchtec_log.data"
        
        log_dump(i2cslaveaddress, log1)
        
        log_dump(i2cslaveaddress, log2)

        output = log_parse(log1, log2, options="-t APP -g GEN4", outtxt="final.txt")
        if "error" not in output.lower():
            print("Test Passed: log-parse completed without errors.")
        else:
            print("Test Failed: log-parse encountered errors.")

