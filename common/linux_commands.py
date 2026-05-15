#import subprocess
#import os, sys
#from custom_exceptions import *
#import allure
#import pytest
#from common.logger import get_logger

#class system_command_execution():
    
    #This is for execute commands in linux bash
    
#    def __init__(self, timeout = 1):
#        self.timeout = timeout
        #self.conn = rpyc.classic.connect("10.61.56.56", 18812)
        #self.serial = self.conn.modules.serial

#    def run(self,command,allure_step="Bash command"):
#        self.res = subprocess.run(command,shell=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
#        log = get_logger()
#        return_code = self.res.returncode
#        command_out = self.res.stdout.strip()
#        command_err = self.res.stderr.strip()
        #if "switchtec mfg version" in command and "switchtec cli version" in command_err:
        #    command_out = command_err
        #    command_err = None
        #if "switchtec test" in command and "test: success" in command_err:
        #    command_out = command_err
        #    command_err = None
#        log.info(f"{command} \n {command_out} \n {command_err}")
#        with allure.step(allure_step):
#            if not command_err:
#                allure.attach(str(command_out), name="Output",attachment_type=allure.attachment_type.TEXT)
#            elif return_code != 0:
#                allure.attach(str(command_out), name="command_Output",attachment_type=allure.attachment_type.TEXT)
#                allure.attach(str(command_err), name="command_Error",attachment_type=allure.attachment_type.TEXT)
#                pytest.fail(f"command {command} execution failed", pytrace=True)
#            else:
#                #raise TimeoutError(f"Timeout: Waiting in executing...'{command}'")
#                raise CommandExecutionError(f"Command execution failed... output: '{command_out}' and Error: '{command_err}'")
#        return command_out
    
#    def check_out(self, command, allure_step="Bash command"):
#        subprocess.check_output(command, shell=True)

#LINUX_CMD = system_command_execution()




import subprocess
import os, sys
from custom_exceptions import *
import allure
import pytest
from common.logger import get_logger
 
class system_command_execution():
    '''
    This is for execute commands in linux bash
    '''
    def __init__(self, timeout = 1):
        self.timeout = timeout
        #self.conn = rpyc.classic.connect("10.61.56.56", 18812)
        #self.serial = self.conn.modules.serial
 
    def run(self, command, allure_step="Bash command"):
        self.res = subprocess.run(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        log = get_logger()
        return_code = self.res.returncode
        command_out = self.res.stdout.strip()
        command_err = self.res.stderr.strip()
        log.info(f"{command} \n {command_out} \n {command_err}")
        with allure.step(allure_step):
            if return_code == 0:
                # Attach both outputs for reference
                allure.attach(str(command_out), name="Output", attachment_type=allure.attachment_type.TEXT)
                allure.attach(str(command_err), name="Error Output", attachment_type=allure.attachment_type.TEXT)
                # Return both outputs for further checking
                return command_out + "\n" + command_err
            else:

                allure.attach(str(command_out), name="command_Output", attachment_type=allure.attachment_type.TEXT)
                allure.attach(str(command_err), name="command_Error", attachment_type=allure.attachment_type.TEXT)
                pytest.fail(f"command {command} execution failed", pytrace=True)
                # Or, if not using pytest.fail, raise your custom exception:
                # raise CommandExecutionError(f"Command execution failed... output: '{command_out}' and Error: '{command_err}'")
 
 
LINUX_CMD = system_command_execution()

 
