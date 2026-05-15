import paramiko
import time
import allure
import pytest
from common.logger import get_logger


class SSHConnection:
    def __init__(self, host, username="admin", password=None, port=22, timeout=10):
        self.host = host
        self.username = username
        self.password = password
        self.port = port
        self.timeout = timeout
        self.client = None

    def connect(self):
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.log = get_logger()
        try:
            self.client.connect(
                hostname=self.host,
                port=self.port,
                username=self.username,
                password=self.password,
                timeout=self.timeout
                )
        except paramiko.AuthenticationException as e:
            self.log.error(f"Authentication Failed for user {self.username}: {e}")

        except paramiko.ssh_exception.NoValidConnectionsError as e:
            self.log.error(f"No valid connection: {e}")

        except socket.timeout:
            self.log.error(f"Connection timed out: {e}")

        except paramiko.SSHException as e:
            self.log.error(f"SSH Error: {e}")

        except socket.error as e:
            self.log.error(f"Socket Error: {e}")

        except Exception as e:
            self.log.error(f"An unexpected error occurred: {e}")

        if not self.client:
            raise RuntimeError(f"Not able to connect SSH to {self.host}")

    def run(self, command, allure_step = "SSH command execution", timeout=10):
        self.log.debug(command)
        try:
            stdin, stdout, stderr = self.client.exec_command(command, timeout=timeout)
            command_out = stdout.read().decode().strip()
            command_err = stderr.read().decode().strip()
            with allure.step(allure_step):
                if not command_err:
                    self.log.info(command_out)
                    allure.attach(str(command_out), name="Output",attachment_type=allure.attachment_type.TEXT)
                    return command_out
                else:
                    self.log.error(str(command_err))
                    allure.attach(str(command_out), name="command_Output",attachment_type=allure.attachment_type.TEXT)
                    allure.attach(str(command_err), name="command_Error",attachment_type=allure.attachment_type.TEXT)
                    pytest.fail(f"command {command} execution failed", pytrace=True)
                    raise CommandExecutionError(f"Command execution failed... output: '{command_out}' and Error: '{command_err}'")
        except Exception as e:
            self.log.error("An unexpected error occurred: {e}")
            raise

    def upload_file(self, local_path, remote_path):
        try:
            self.log.info(f"===Uploading file from {local_path} to {remote_path}===")
            sftp = self.client.open_sftp()
            sftp.put(local_path, remote_path)
            sftp.close()
        except FileNotFoundError:
            self.log.error(f"Local file not found: {local_path}")
        except Exception:
            self.log.exception("File upload failed")
            raise

    def download_file(self, remote_path, local_path):
        try:
            self.log.info(f"===Downloading file from {remote_path} to {local_path}===")
            sftp = self.client.open_sftp()
            sftp.get(remote_path, local_path)
        except FileNotFoundError:
            self.log.error(f"Remote file not found: {remote_path}")
        except Exception:
            self.log.error("File download failed")
            raise
        sftp.close()

    def close(self):
        if self.client:
            self.client.close()
            self.client = None
