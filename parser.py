import re
import sys

from iperf_client import client


ROW = re.compile(
    r"\[\s*\d+\]\s+(\d+\.\d+-\d+\.\d+)\s+sec\s+"
    r"(\d+(?:\.\d+)?)\s+([KMG]?)Bytes\s+"
    r"(\d+(?:\.\d+)?)\s+([KMG]?)bits/sec\s+"
    r"(\d+)\s+(\d+(?:\.\d+)?)\s+([KMG]?)Bytes"
)
BYTES = {"": 1, "K": 1024, "M": 1024**2, "G": 1024**3}
BITS = {"": 1, "K": 1000, "M": 1000**2, "G": 1000**3}


def parser(stdout):
    intervals = []
    for line in stdout.splitlines():
        match = ROW.fullmatch(line.strip())
        if match is None:
            continue
        interval, transfer, transfer_unit, rate, rate_unit, retr, cwnd, cwnd_unit = match.groups()
        intervals.append({
            "Interval": interval,
            "Transfer": float(transfer) * BYTES[transfer_unit] / BYTES["M"],
            "Bitrate": float(rate) * BITS[rate_unit] / BITS["M"],
            "Retr": int(retr),
            "Cwnd": float(cwnd) * BYTES[cwnd_unit] / BYTES["K"],
        })
    return intervals


if __name__ == "__main__":
    stdout, stderr = client("10.10.10.1")
    if stderr:
        sys.exit(stderr)
    rows = parser(stdout)
    if not rows:
        sys.exit("No TCP intervals in iperf3 output")
    for row in rows:
        if row["Transfer"] > 2 and row["Bitrate"] > 20:
            print(row)

