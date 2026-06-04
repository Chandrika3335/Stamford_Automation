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




#import subprocess
#import os, sys
#from custom_exceptions import *
#import allure
#import pytest
#from common.logger import get_logger
# 
#class system_command_execution():
#    '''
#    This is for execute commands in linux bash
#    '''
#    def __init__(self, timeout = 1):
#        self.timeout = timeout
#        #self.conn = rpyc.classic.connect("10.61.56.56", 18812)
#        #self.serial = self.conn.modules.serial
# 
#    def run(self, command, allure_step="Bash command"):
#        self.res = subprocess.run(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
#        log = get_logger()
#        return_code = self.res.returncode
#        command_out = self.res.stdout.strip()
#        command_err = self.res.stderr.strip()
#        log.info(f"{command} \n {command_out} \n {command_err}")
#        with allure.step(allure_step):
#            if return_code == 0:
#                # Attach both outputs for reference
#                allure.attach(str(command_out), name="Output", attachment_type=allure.attachment_type.TEXT)
#                allure.attach(str(command_err), name="Error Output", attachment_type=allure.attachment_type.TEXT)
#                # Return both outputs for further checking
#                return command_out + "\n" + command_err
#            else:
#
#                allure.attach(str(command_out), name="command_Output", attachment_type=allure.attachment_type.TEXT)
#                allure.attach(str(command_err), name="command_Error", attachment_type=allure.attachment_type.TEXT)
#                pytest.fail(f"command {command} execution failed", pytrace=True)
#                # Or, if not using pytest.fail, raise your custom exception:
#                # raise CommandExecutionError(f"Command execution failed... output: '{command_out}' and Error: '{command_err}'")
# 
# 
#LINUX_CMD = system_command_execution()



import subprocess
import os
import sys
import allure
import pytest

from custom_exceptions import *
from common.logger import get_logger


class system_command_execution():
    """
    Execute commands in Linux bash.

    Routes to remote PC via SSH when execution_mode == 'remote'
    in Stamford/setup.yaml. Otherwise runs locally on the server.
    """

    def __init__(self, timeout=1):
        self.timeout = timeout

    # ---------- helpers ----------

    def _is_remote(self):
        """Read execution_mode live from testbed_config every call."""
        try:
            from Stamford.common_utils import testbed_config as cfg
            mode = getattr(cfg, "execution_mode", "local")
            return str(mode).strip().lower() == "remote"
        except Exception:
            return False

    def _run_remote(self, command, allure_step):
        """Run command on remote PC via SSH (paramiko)."""
        from Stamford.common_utils.remote_utils import remote_run
        log = get_logger()

        if log:
            log.info(f"[REMOTE] {command}")
        else:
            print(f"[REMOTE] {command}")

        try:
            return remote_run(command, allure_step)
        except Exception as e:
            if log:
                log.info(f"[REMOTE ERROR] {e}")
            else:
                print(f"[REMOTE ERROR] {e}")

            try:
                allure.attach(
                    str(e),
                    name="Remote Error",
                    attachment_type=allure.attachment_type.TEXT,
                )
            except Exception:
                pass

            try:
                pytest.fail(
                    f"Remote command '{command}' failed: {e}",
                    pytrace=True,
                )
            except Exception:
                raise


    def _run_local(self, command, allure_step):
        """Run command locally on the server."""
        log = get_logger()

        self.res = subprocess.run(
            command,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        return_code = self.res.returncode
        command_out = self.res.stdout.strip()
        command_err = self.res.stderr.strip()

        # This is the important line for your expected log format
        if log:
            log.info(f"{command} \n {command_out} \n {command_err}")
        else:
            print(f"{command}\n{command_out}\n{command_err}")
 
        try:
            with allure.step(allure_step):
                if return_code == 0:
                    allure.attach(
                        str(command_out),
                        name="Output",
                        attachment_type=allure.attachment_type.TEXT,
                    )
                    allure.attach(
                        str(command_err),
                        name="Error Output",
                        attachment_type=allure.attachment_type.TEXT,
                    )
                    return command_out + "\n" + command_err
                else:
                    allure.attach(
                        str(command_out),
                        name="command_Output",
                        attachment_type=allure.attachment_type.TEXT,
                    )
                    allure.attach(
                        str(command_err),
                        name="command_Error",
                        attachment_type=allure.attachment_type.TEXT,
                    )
                    pytest.fail(
                        f"command {command} execution failed",
                        pytrace=True,
                    )

        except RuntimeError:
            if return_code == 0:
                return command_out + "\n" + command_err
            raise RuntimeError(
                f"Command '{command}' failed: {command_err or command_out}"
            )    



#    def _run_local(self, command, allure_step):
#        """Run command locally on the server."""
#        log = get_logger()
#
#        self.res = subprocess.run(
#            command,
#            shell=True,
#            stdout=subprocess.PIPE,
#            stderr=subprocess.PIPE,
#            text=True,
#        )
#        return_code = self.res.returncode
#        command_out = self.res.stdout.strip()
#        command_err = self.res.stderr.strip()
#
#        if log:
#            log.info(f"{command} \n {command_out} \n {command_err}")
#        else:
#            print(f"{command}\n{command_out}\n{command_err}")
#
#        try:
#            with allure.step(allure_step):
#                if return_code == 0:
#                    allure.attach(
#                        str(command_out),
#                        name="Output",
#                        attachment_type=allure.attachment_type.TEXT,
#                    )
#                    allure.attach(
#                        str(command_err),
#                        name="Error Output",
#                        attachment_type=allure.attachment_type.TEXT,
#                    )
#                    return command_out + "\n" + command_err
#                else:
#                    allure.attach(
#                        str(command_out),
#                        name="command_Output",
#                        attachment_type=allure.attachment_type.TEXT,
#                    )
#                    allure.attach(
#                        str(command_err),
#                        name="command_Error",
#                        attachment_type=allure.attachment_type.TEXT,
#                    )
#                    pytest.fail(
#                        f"command {command} execution failed",
#                        pytrace=True,
#                    )
#        except RuntimeError:
#            # allure.step may fail outside a pytest session; fall back gracefully
#            if return_code == 0:
#                return command_out + "\n" + command_err
#            raise RuntimeError(
#                f"Command '{command}' failed: {command_err or command_out}"
#            )

    # ---------- public ----------

    def run(self, command, allure_step="Bash command"):
        if self._is_remote():
            return self._run_remote(command, allure_step)
        return self._run_local(command, allure_step)


LINUX_CMD = system_command_execution()
