from parser import parser


def test_iperf3_client_connection(client):
    stdout, stderr = client
    assert not stderr, stderr

    intervals = parser(stdout)
    assert intervals, "No TCP intervals in iPerf3 output"

    checked = 0
    for row in intervals:
        start, end = map(float, row["Interval"].split("-"))
        if round(end - start, 2) < 0.90:
            print(f"Short interval {row['Interval']} s, excluded from threshold check")
            continue

        checked += 1
        transfer = row["Transfer"]
        bitrate = row["Bitrate"]
        message = f"{row['Interval']} s: {transfer:.2f} MiB, {bitrate:.1f} Mbit/s"
        print(message)
        assert transfer > 2 and bitrate > 20, (
            f"{message}. Expected Transfer > 2 MiB and Bitrate > 20 Mbit/s."
        )

    assert checked, "No intervals of at least 0.90 s"

