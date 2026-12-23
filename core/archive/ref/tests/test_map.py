"""The hourly maps as the head's C writes them, read by hmap.py: ../../../proto/test/test_map.c is
built with $CC (cc by default) into a temporary directory and leaves its file, the counts and the
levels it heard are known."""
import os, shlex, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import hmap

SDK = os.environ.get("NIC_SDK") or os.path.join(HERE, "..", "..", "..", "..", "..", "NIC-SDK")
PROTO = os.path.join(HERE, "..", "..", "..", "proto")
REF = os.path.join(HERE, "..", "c")
T0 = 1790856000


def main():
    with tempfile.TemporaryDirectory() as d:
        tool, name = os.path.join(d, "test_map"), os.path.join(d, "maps.mlf")
        subprocess.run(shlex.split(os.environ.get("CC", "cc")) + [
            "-std=c99", "-O2", "-ffp-contract=off", "-I" + REF, "-I" + os.path.join(SDK, "mlf"),
            "-I" + os.path.join(SDK, "nrc"), "-o", tool, os.path.join(PROTO, "nic_map.c"),
            os.path.join(PROTO, "test", "test_map.c"), os.path.join(REF, "hmlf.c"),
            os.path.join(REF, "hnrc.c"), os.path.join(SDK, "mlf", "mlf.c"),
            os.path.join(SDK, "nrc", "nrc.c"), "-lm"], check=True)
        subprocess.run([tool, name], check=True, stdout=subprocess.DEVNULL)
        with open(name, "rb") as f:
            maps, values, copies = hmap.read_file(f.read())
    assert [(m.source, m.start) for m in maps] == [
        (a, T0 + 3600 * h) for h in range(3) for a in (0x41, 0xE1)]
    marconi, jansky = maps[0], maps[1]
    assert len(marconi.rows) == 129 and marconi.rows[0, 127].width == 262144.0
    assert marconi.rows[0, 127].frequency == 127 * 262144.0
    assert marconi.rows[1, 0].frequency == 4996000.0 and marconi.rows[1, 0].width == 0
    b = jansky.rows[0, 5]
    assert (b.frequency, b.width) == (20480.0, 4096.0)
    # 8000 and 9600 of 16383, 2^-6 dB a step: 131 and 106 dB under the top, the first off the scale
    assert b.mean[19] == 1 and hmap.field_db(b.mean[20]) == -105.5
    assert jansky.rows[0, 9].mean[29] and not any(jansky.rows[0, 9].mean[30:])
    assert jansky.counts == {0: [240] * 60, 1: [30] * 60} and maps[3].counts == {1: [30] * 60}
    assert not any(maps[5].rows[0, 5].mean[30:]) and maps[5].rows[0, 5].mean[29]
    assert any(v.source == 0xE1 and v.row == 9 and v.level == 0 for v in values)
    texts = [c for c in copies if c.data[0] == 145]
    assert len(texts) == 150 and texts[0].second == T0 + 7 and texts[0].data[4:8] == b"RWM "
    # a map in two parts is one
    row = lambda lo, hi: (T0 + 3599, 0, 0, 0, 1, bytes([1, 192, 0xE1, 0, 0, 17, 0, 0, 0, 3, 60, 60, 0, 0])
                          + bytes(9 if lo <= c < hi else 0 for c in range(60)) * 3)
    two, _, _ = hmap.read([row(0, 20), row(21, 60)])
    assert len(two) == 1 and two[0].rows[0, 0].mean == [9] * 20 + [0] + [9] * 39
    print("test_map: all passed")


main()
