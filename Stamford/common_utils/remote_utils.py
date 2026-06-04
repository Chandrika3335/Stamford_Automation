import paramiko
import allure

from common.logger import get_logger
from Stamford.common_utils.testbed_config import *


class RemoteSSH:
    def __init__(self, host, user, password, port=22):
        self.host = host
        self.user = user
        self.password = password
        self.port = port
        self.ssh = None

    def connect(self):
        if self.ssh:
            return

        self.ssh = paramiko.SSHClient()
        self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.ssh.connect(
            hostname=self.host,
            port=self.port,
            username=self.user,
            password=self.password,
            timeout=60
        )
    
 
    
    def run(self, command, allure_step="Remote command"):
        msg = get_logger()
        self.connect()

        if msg:
            msg.info(f"[REMOTE:{self.host}] COMMAND START")
            msg.info(command)
        else:
            print(f"[REMOTE:{self.host}] COMMAND START")
            print(command)

        with allure.step(allure_step):
            stdin, stdout, stderr = self.ssh.exec_command(command)

            out = stdout.read().decode(errors="ignore")
            err = stderr.read().decode(errors="ignore")
            rc = stdout.channel.recv_exit_status()

            output = (out.strip() + "\n" + err.strip()).strip()

            if msg:
                msg.info("[REMOTE OUTPUT START]")
                msg.info(output if output else "(no output)")
                msg.info("[REMOTE OUTPUT END]")
            else:
                print("[REMOTE OUTPUT START]")
                print(output if output else "(no output)")
                print("[REMOTE OUTPUT END]")

            try:
                allure.attach(
                    output if output else "(no output)",
                    name=f"{allure_step} Output",
                    attachment_type=allure.attachment_type.TEXT
                )
            except Exception:
                pass

            if rc != 0:
                raise RuntimeError(f"Remote command failed rc={rc}: {command}\n{output}")

            return output

    



    def close(self):
        if self.ssh:
            self.ssh.close()
            self.ssh = None


_REMOTE_CONN = None


def get_remote_conn():
    global _REMOTE_CONN

    if _REMOTE_CONN is None:
        _REMOTE_CONN = RemoteSSH(
            host=remote_host,
            user=remote_user,
            password=remote_pwd
        )
        _REMOTE_CONN.connect()

    return _REMOTE_CONN


def remote_run(command, allure_step="Remote command"):
    return get_remote_conn().run(command, allure_step)
