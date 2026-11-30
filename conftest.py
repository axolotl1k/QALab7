import os
from getpass import getpass, getuser

import paramiko
import pytest

from iperf_client import client as run_client


HOST = "10.10.10.1"
PORT = 5201


@pytest.fixture
def server():
    if os.environ.get("IPERF_CASE") == "offline":
        yield HOST
        return

    with paramiko.SSHClient() as ssh:
        ssh.load_system_host_keys()
        ssh.connect(
            HOST, username=getuser(), password=getpass("SSH password: "),
            timeout=5, auth_timeout=10, look_for_keys=False, allow_agent=False,
        )
        command = f"exec timeout 45s iperf3 -s -1 --forceflush -B {HOST} -p {PORT} 2>&1"
        _, stdout, _ = ssh.exec_command(command, timeout=10)
        try:
            for line in stdout:
                print(line.rstrip())
                if "Server listening on" in line:
                    break
            else:
                pytest.fail("The iPerf3 server did not start")
            yield HOST
        finally:
            stdout.channel.close()


@pytest.fixture
def client(server):
    bitrate = os.environ.get("IPERF_BITRATE", "40M")
    return run_client(server, port=PORT, bitrate=bitrate)

