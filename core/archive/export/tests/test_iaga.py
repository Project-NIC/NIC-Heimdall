"""Heimdall's files to IAGA-2002 through NIC-SDK's `tools/mlf2iaga.py` and Heimdall's glue: a
synthetic 32 Hz magnetometer, 20 minutes with one frame CLIPPED and two seconds missing, written,
read back by an independent fixed-column parser — the station from `STATION`, GPS − UTC from
`TIME`, the gap's minute missing, a minute where the sine through the Gaussian says. The filters
themselves are NIC-SDK's to test (its `tests/test_iaga_reference.py`)."""
import math, os, random, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "ref"))
import hmlf
from hmlf import Header, LayoutField
import mlfseries, mlf2iaga, iaga

T0 = 1_790_812_800 + 3 * 3600          # 2026-10-01 03:00:00 UTC


def parse(text):
    """Fixed columns, as the format lays them: date, time, then four values of ten."""
    head, rows = [], {}
    for line in text.splitlines():
        assert len(line) == 70, (len(line), line)
        if line.startswith(" "):
            head.append((line[1:24].strip(), line[24:69].strip()))
        elif line.startswith("DATE"):
            names = [line[32:42].strip(), line[42:52].strip(), line[52:62].strip(), line[62:69].strip()]
        else:
            rows[line[:23]] = [float(line[30 + 10 * k:40 + 10 * k]) for k in range(4)]
    return dict(head), names, rows


def main():
    rng = random.Random(1)
    fields = [LayoutField(3 * c, 3, True, False, c, 0, -2, 1, 0, b"mag" + bytes("XYZ"[c], "ascii"), b"nT")
              for c in range(3)]
    header = Header(0x11, 1, T0, 0x123456, 2, [
        hmlf.station_section(b"Test", 490_719_000, 140_190_000, 496), hmlf.unit_section(1, 1, 1, 1, 1, 32),
        hmlf.layout_section(1, 1, 1, 0, fields), hmlf.time_section(18)])
    w = hmlf.Writer(header)
    recs, base = [], [2_040_000, 166_000, 4_460_000]
    for i in range(32 * 1200):
        sec, fr = T0 + 18 + i // 32, i % 32
        if 600 <= i // 32 < 602:
            continue
        pl = bytearray(32)
        for c in range(3):
            v = base[c] + int(500 * math.sin(2 * math.pi * (i / 32) / 600 + c)) + rng.randint(-3, 3)
            pl[3 * c:3 * c + 3] = (v & 0xFFFFFF).to_bytes(3, "little")
        recs.append((sec, fr, 0, 6 if i == 32 * 300 + 5 else 0, 0, bytes(pl)))
        if len(recs) == 300:
            assert w.segment(recs)
            recs = []
    if recs:
        assert w.segment(recs)
    tmp = tempfile.mkdtemp()
    path = os.path.join(tmp, "mag.mlf")
    open(path, "wb").write(bytes(w.image))
    g = mlfseries.load_glue(os.path.join(HERE, "..", "glue.py"))
    ch, _, v = mlfseries.series([path], g, "magX")
    assert ch["rate_num"] == 32 and v[0][0] == T0 * 32           # GPS − UTC taken off
    out, = mlf2iaga.export(g, tmp, "TST", "a test", "minute", "magX,magY,magZ", [path])
    assert os.path.basename(out) == "tst20261001vmin.min"
    head, names, rows = parse(open(out).read())
    assert head["IAGA Code"] == "TST" and head["Reported"].startswith("XYZ")
    assert head["Geodetic Longitude"] == "014.019" and len(rows) == 1440
    assert names[:3] == ["TSTX", "TSTY", "TSTZ"]
    gw = iaga.gaussian()
    for c in range(3):
        assert rows["2026-10-01 03:10:00.000"][c] == 99999.0       # the two missing seconds' minute
        assert rows["2026-10-01 00:00:00.000"][c] == 99999.0
        filled = sum(1 for k, r in rows.items() if k.startswith("2026-10-01 03:") and r[c] != 99999.0)
        assert filled == 18, filled          # the first and the last minute cannot fill, nor the gap's
        truth = base[c] / 100 + sum(wk * 5 * math.sin(2 * math.pi * (300 + k - 45) / 600 + c)
                                    for k, wk in enumerate(gw))
        assert abs(rows["2026-10-01 03:05:00.000"][c] - truth) < 0.03
    print("a 32 Hz day through NIC-SDK and Heimdall's glue, read back by its columns: the station, "
          "the gap, the minutes the filters give")


def argus():
    """Two sondes under one Argus NUMBER: each its own series by name and position, a missing one's
    zeros no sample, nor a frame under WARMUP."""
    mini = [LayoutField(2 * c, 2, True, False, c, 0, -2, 1, 0, b"XYZ"[c:c + 1], b"nT") for c in range(3)]
    w = hmlf.Writer(Header(0x30, 1, T0, 0x123456, 0, [
        hmlf.unit_section(1, 3, 1, 1, 1, 32, (0x11, 0x12, 0, 0)), hmlf.layout_section(2, 1, 1, 0, mini),
        hmlf.time_section(18)]))
    recs = []
    for i in range(320):
        gone = 64 <= i < 96                                       # the second sonde silent a second
        warm = 128 <= i < 144                                     # a sensor settling half of one
        pl = b"".join(v.to_bytes(2, "little", signed=True) for v in (i, -i, 7)) + bytes(2)
        pl += bytes(8) if gone else b"".join(v.to_bytes(2, "little", signed=True) for v in (1000 + i, i, 8)) + bytes(2)
        recs.append((T0 + 18 + i // 32, i % 32, 0, 0x42 if gone else 4 if warm else 0, 0, pl + bytes(16)))
    assert w.segment(recs)
    path = os.path.join(tempfile.mkdtemp(), "argus.mlf")
    open(path, "wb").write(bytes(w.image))
    g = mlfseries.load_glue(os.path.join(HERE, "..", "glue.py"))
    ch, _, v = mlfseries.series([path], g, "Y@0")
    assert ch["name"] == "Y" and ch["rate_num"] == 32
    assert [(x[0], x[1]) for x in v] == [(T0 * 32 + i, -i) for i in range(320) if not 128 <= i < 144]
    _, _, v = mlfseries.series([path], g, "X@1")
    assert [(x[0], x[1]) for x in v] == [(T0 * 32 + i, 1000 + i) for i in range(320)
                                         if not 64 <= i < 96 and not 128 <= i < 144]
    assert mlfseries.series([path], g, "#3")[2] == v
    sec = hmlf.Reader(bytes(w.image)).header.sections
    assert g.channel(sec, "X") is None and g.channel(sec, "X@2") is None
    print("an Argus's two sondes, each by its position, a missing one a gap")


def faulty():
    """A unit with one of its two sensors dead for two seconds, `FAULT` up as it is then: its zeros are no
    samples, and a zero the other one measured in the same frames is; a clipped frame keeps its bit under
    `ALARM`."""
    fields = [LayoutField(2 * c, 2, True, False, c, 0, 0, 1, 0, b"AB"[c:c + 1], b"") for c in range(2)]
    w = hmlf.Writer(Header(0x11, 1, T0, 0x123456, 0, [
        hmlf.unit_section(1, 1, 1, 1, 1, 32), hmlf.layout_section(1, 1, 1, 0, fields), hmlf.time_section(18)]))
    recs = []
    for i in range(320):
        dead = 64 <= i < 128
        a, b = 0 if dead else 500 + i, i % 3 - 1                  # B crosses zero every third sample
        recs.append((T0 + 18 + i // 32, i % 32, 0, 0x42 if dead else 0x16 if i == 200 else 0, 0,
                     a.to_bytes(2, "little", signed=True) + b.to_bytes(2, "little", signed=True) + bytes(28)))
    assert w.segment(recs)
    path = os.path.join(tempfile.mkdtemp(), "faulty.mlf")
    open(path, "wb").write(bytes(w.image))
    g = mlfseries.load_glue(os.path.join(HERE, "..", "glue.py"))
    assert [(x[0], x[1]) for x in mlfseries.series([path], g, "A")[2]] == [
        (T0 * 32 + i, 500 + i) for i in range(320) if not 64 <= i < 128]
    b = mlfseries.series([path], g, "B")[2]
    assert [x[1] for x in b] == [i % 3 - 1 for i in range(320)]
    assert [x[0] - T0 * 32 for x in b if x[2]] == [200] and b[200][2] == 0x02
    print("a faulty sensor's zeros a gap, the other sensor's zeros its values")


if __name__ == "__main__":
    argus()
    faulty()
    main()
