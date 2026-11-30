import subprocess
import sys


def client(server_ip, port=5201, duration=5, bitrate="40M"):
    command = [
        "iperf3", "-c", server_ip, "-p", str(port),
        "--connect-timeout", "3000",
        "-t", str(duration), "-i", "1", "-b", bitrate,
    ]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=duration + 10
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return "", str(error)

    stderr = result.stderr.strip()
    if result.returncode and not stderr:
        stderr = f"iperf3 exited with code {result.returncode}"
    return result.stdout, stderr


if __name__ == "__main__":
    stdout, stderr = client("10.10.10.1")
    if stderr:
        print(stderr, file=sys.stderr)
        sys.exit(1)
    print(stdout, end="")

