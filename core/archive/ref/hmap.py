"""The hourly maps of Jansky and Marconi, read from the series of address 01 as `../MLF.md`, *The
hourly map*, fixes it; the head writes them with `../../proto/nic_map.c`.

    python3 hmap.py FILE.mlf          the maps of a file, the mean of every band, as text
"""
import struct, sys
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Tuple

import hmlf

ADDRESS = 0x01
ROW, VALUE, COUNT, RECORD = 1, 2, 3, 4
BAND, STATION = 0, 1
STEP_HZ = {4: 2.0, 14: 2.0 ** -5}           # a frequency's step, by the unit's TYPE


def field_db(v: int) -> Optional[float]:
    """A map's byte in dB under the top of the scale, 10 µT; None where nothing was measured."""
    return None if v == 0 else (v - 255) / 2


@dataclass
class Row:
    frequency: float                        # Hz: a band's lower edge, a station's own
    width: float                            # Hz, 0 for a station
    least: List[int]
    mean: List[int]
    highest: List[int]


@dataclass
class Map:
    source: int                             # the unit's first address
    start: int                              # the hour's first second
    rows: Dict[Tuple[int, int], Row] = field(default_factory=dict)     # (what, row)
    counts: Dict[int, List[int]] = field(default_factory=dict)         # 0 strokes, 1 others


@dataclass
class Value:
    second: int                             # the last second of its minute
    source: int
    what: int
    row: int
    level: int                              # 0 gone
    frequency: float


@dataclass
class Copy:
    second: int                             # the record's own
    frame: int
    source: int
    data: bytes                             # as the unit sent it, 8 or 32 B


def read(records: Iterable[tuple]) -> Tuple[List[Map], List[Value], List[Copy]]:
    """The records of the series, as hmlf.Reader gives them. A map the head wrote in two parts,
    a loss of power between them, comes out as one. A module not known is passed over."""
    maps: Dict[Tuple[int, int], Map] = {}
    values, copies = [], []
    for second, frame, _kind, _status, form, data in records:
        if form != 1 or len(data) < 3 or len(data) != 2 + data[1]:
            continue
        module, d = data[0], bytes(data[2:])
        step = STEP_HZ.get(d[0] >> 4, 1.0)
        if module == ROW and len(d) >= 12:
            n, columns, seconds = d[7], d[8], d[9]
            if n != 3 or len(d) != 12 + n * columns:
                continue
            start = second + 1 - columns * seconds
            m = maps.setdefault((start, d[0]), Map(d[0], start))
            parts = [list(d[12 + k * columns:12 + (k + 1) * columns]) for k in range(3)]
            old = m.rows.get((d[1], d[2]))
            if old:
                parts = [[b or a for a, b in zip(x, y)]
                         for x, y in zip((old.least, old.mean, old.highest), parts)]
            m.rows[d[1], d[2]] = Row(int.from_bytes(d[4:7], "little") * step,
                                     (1 << d[3]) * step if d[3] else 0.0, *parts)
        elif module == COUNT and len(d) == 4 + 2 * d[2]:
            start = second + 1 - d[2] * d[3]
            m = maps.setdefault((start, d[0]), Map(d[0], start))
            c = list(struct.unpack_from(f"<{d[2]}H", d, 4))
            m.counts[d[1]] = [a + b for a, b in zip(m.counts.get(d[1], [0] * d[2]), c)]
        elif module == VALUE and len(d) == 8:
            values.append(Value(second, d[0], d[1], d[2], d[3],
                                int.from_bytes(d[4:7], "little") * step))
        elif module == RECORD and len(d) in (10, 34):
            copies.append(Copy(second - d[1], frame, d[0], d[2:]))
    return [maps[k] for k in sorted(maps)], values, copies


def read_file(image: bytes):
    r = hmlf.Reader(image)
    if r.header.address != ADDRESS:
        raise ValueError("not a file of the head's products")
    return read(rec for _t, _o, recs in r.objects() if isinstance(recs, list) for rec in recs)


if __name__ == "__main__":
    with open(sys.argv[1], "rb") as f:
        found, moved, sent = read_file(f.read())
    for m in found:
        print(f"{m.source:02X} from {m.start}: {len(m.rows)} rows")
        for (what, _), row in sorted(m.rows.items()):
            heard = [v for v in row.mean if v]
            print(f"  {'station' if what else 'band   '} {row.frequency / 1000:10.2f} kHz  "
                  f"{field_db(round(sum(heard) / len(heard))):7.1f} dB, {len(heard)} minutes")
    print(f"{len(moved)} values that moved, {len(sent)} records sent one by one")
