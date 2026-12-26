"""The uplink session's messages, the Python reference, as `core/PROTOCOL.md` §6 fixes them:
HELLO, CURSOR, ARCHIVE with its chained tag, ACK, LIVE, WINDOW, COMMAND, SET_K1 and IMAGE; the head's cut
of a file for a cursor or a window, and the server's rebuilding of the file from the packets. The C
(`c/session.c`) writes the same bytes, and `tests/test_c.py` compares them."""

from __future__ import annotations

import hashlib
import hmac
import struct
import zlib
from typing import Dict, List, Optional, Sequence, Tuple

import hmlf

HELLO, CURSOR, ARCHIVE, ACK, LIVE, WINDOW, RETIRED_7, COMMAND, SET_K1, IMAGE = range(1, 11)   # 7 was BOARD
NONE_ENTRY = 0xFFFFFFFF


def work_key(k0: bytes, k1: bytes, station: int) -> bytes:
    """The key every tag but SET_K1's is made under: the first 16 B of HMAC-SHA-256 under K0‖K1
    over the station. A handset is given this one and neither of the two."""
    return hmac.new(k0 + k1, station.to_bytes(3, "little"), hashlib.sha256).digest()[:16]


def tag(key: bytes, data: bytes) -> bytes:
    """HMAC-SHA-256 under the work key, or K0 alone for SET_K1; its first 8 B."""
    return hmac.new(key, data, hashlib.sha256).digest()[:8]


def message(raw: bytes) -> bytes:
    return hmlf.framed(raw)


def unframe(framed_without_zero: bytes) -> Tuple[int, bytes]:
    raw = hmlf.cobs_decode(framed_without_zero)
    if not raw:
        raise ValueError("session: an empty message")
    return raw[0], raw[1:]


def split(stream: bytes) -> List[Tuple[int, bytes]]:
    """A byte stream's whole messages; a damaged one is skipped to the next zero."""
    out = []
    for chunk in stream.split(b"\x00"):
        if chunk:
            try:
                out.append(unframe(chunk))
            except ValueError:
                pass
    return out


# ---------------------------------------------------------------- the messages

def hello(key: bytes, station: int, counter: int, nonce: bytes) -> Tuple[bytes, bytes]:
    """(the message, its tag — the chain's start). The byte after the nonce is reserved, 0."""
    raw = bytes([HELLO, 1]) + station.to_bytes(3, "little") + struct.pack("<I", counter) + nonce \
        + bytes([0])
    t = tag(key, raw)
    return message(raw + t), t


def parse_hello(key: bytes, body: bytes) -> dict:
    if len(body) != 25 or body[0] != 1:
        raise ValueError("session: not a HELLO")
    if not hmac.compare_digest(tag(key, bytes([HELLO]) + body[:17]), body[17:]):
        raise ValueError("session: HELLO's tag fails")
    return {"station": int.from_bytes(body[1:4], "little"), "counter": struct.unpack_from("<I", body, 4)[0],
            "nonce": body[8:16], "tag": body[17:]}


def marks(type_: int, held: Sequence[Tuple[int, int, int]]) -> bytes:
    """CURSOR or ACK: (address, sequence, entry) per file."""
    return message(bytes([type_]) + struct.pack("<H", len(held))
                   + b"".join(struct.pack("<BHI", a, s, e) for a, s, e in held))


def parse_marks(body: bytes) -> List[Tuple[int, int, int]]:
    if len(body) < 2 or len(body) != 2 + 7 * struct.unpack_from("<H", body)[0]:
        raise ValueError("session: a cursor cut short")
    return [struct.unpack_from("<BHI", body, 2 + 7 * i) for i in range(struct.unpack_from("<H", body)[0])]


class Chain:
    """The ARCHIVE packets' tags: each over the nonce, the previous tag and the packet."""

    def __init__(self, key: bytes, nonce: bytes, hello_tag: bytes):
        self.key, self.nonce, self.last, self.packet = key, nonce, hello_tag, 0

    def archive(self, address: int, sequence: int, header: bytes,
                objects: Sequence[Tuple[int, bytes, bytes]]) -> bytes:
        """objects: (index, entry 16 B, COBS bytes)."""
        self.packet += 1
        raw = bytes([ARCHIVE]) + struct.pack("<BHII", address, sequence, self.packet, len(header)) + header \
            + struct.pack("<H", len(objects)) \
            + b"".join(struct.pack("<I", i) + e + c for i, e, c in objects)
        self.last = tag(self.key, self.nonce + self.last + raw)
        return message(raw + self.last)

    def verify(self, body: bytes) -> dict:
        """The server's side: the packet parsed, its tag checked against the chain."""
        raw = bytes([ARCHIVE]) + body[:-8]
        want = tag(self.key, self.nonce + self.last + raw)
        if len(body) < 8 or not hmac.compare_digest(want, body[-8:]):
            raise ValueError("session: an ARCHIVE packet's tag fails")
        p = parse_archive(body)
        if p["packet"] != self.packet + 1:
            raise ValueError("session: an ARCHIVE packet out of order")
        self.packet, self.last = p["packet"], body[-8:]
        return p


def parse_archive(body: bytes) -> dict:
    try:
        address, sequence, packet, hlen = struct.unpack_from("<BHII", body)
        i = 11
        header = body[i:i + hlen]; i += hlen
        count = struct.unpack_from("<H", body, i)[0]; i += 2
        objects = []
        for _ in range(count):
            index = struct.unpack_from("<I", body, i)[0]
            entry = body[i + 4:i + 20]
            e = hmlf.parse_entry(entry)
            if e is None or i + 20 + e[2] > len(body) - 8:
                raise ValueError
            objects.append((index, entry, body[i + 20:i + 20 + e[2]]))
            i += 20 + e[2]
        if i != len(body) - 8 or len(header) != hlen:
            raise ValueError
    except (struct.error, ValueError):
        raise ValueError("session: an ARCHIVE packet cut short")
    return {"address": address, "sequence": sequence, "packet": packet, "header": header,
            "objects": objects, "tag": body[-8:]}


def live(second: int, segments: Sequence[Tuple[int, bytes]]) -> bytes:
    return message(bytes([LIVE]) + live_body(second, segments))


def live_body(second: int, segments: Sequence[Tuple[int, bytes]]) -> bytes:
    return struct.pack("<IB", second, len(segments)) + \
        b"".join(struct.pack("<BI", a, len(s)) + s for a, s in segments)


def parse_live(body: bytes) -> Tuple[int, List[Tuple[int, bytes]]]:
    try:
        second, count = struct.unpack_from("<IB", body)
        i, out = 5, []
        for _ in range(count):
            a, n = struct.unpack_from("<BI", body, i)
            if i + 5 + n > len(body):
                raise ValueError
            out.append((a, body[i + 5:i + 5 + n])); i += 5 + n
        if i != len(body):
            raise ValueError
    except (struct.error, ValueError):
        raise ValueError("session: a LIVE packet cut short")
    return second, out


def window(key: bytes, station: int, counter: int, address: int, second: int, span: int) -> bytes:
    raw = bytes([WINDOW]) + struct.pack("<IBII", counter, address, second, span)
    return message(raw + tag(key, station.to_bytes(3, "little") + raw))


def parse_window(key: bytes, station: int, stored_counter: int, body: bytes) -> dict:
    if len(body) != 21:
        raise ValueError("session: not a WINDOW")
    raw = bytes([WINDOW]) + body[:13]
    if not hmac.compare_digest(tag(key, station.to_bytes(3, "little") + raw), body[13:]):
        raise ValueError("session: WINDOW's tag fails")
    counter, address, second, span = struct.unpack_from("<IBII", body)
    if counter <= stored_counter:
        raise ValueError("session: WINDOW's counter is not above the stored one")
    return {"counter": counter, "address": address, "second": second, "window": span}


def command(key: bytes, station: int, counter: int, text: str) -> bytes:
    """The handset's JSON command, or the server's, in its counter and tag. Counter 0 is a read:
    a `refresh`, taken unchecked, moving nothing; its tag is zeros."""
    raw = bytes([COMMAND]) + struct.pack("<I", counter) + text.encode("utf-8")
    t = bytes(8) if counter == 0 else tag(key, station.to_bytes(3, "little") + raw)
    return message(raw + t)


def parse_command(key: bytes, station: int, stored_counter: int, body: bytes) -> dict:
    if len(body) < 12:
        raise ValueError("session: not a COMMAND")
    counter = struct.unpack_from("<I", body)[0]
    text = body[4:-8].decode("utf-8")
    if counter == 0:
        return {"counter": 0, "command": text}
    if counter <= stored_counter:
        raise ValueError("session: COMMAND's counter is not above the stored one")
    raw = bytes([COMMAND]) + body[:-8]
    if not hmac.compare_digest(tag(key, station.to_bytes(3, "little") + raw), body[-8:]):
        raise ValueError("session: COMMAND's tag fails")
    return {"counter": counter, "command": text}


def image_stream(type_: int, slot: int, version: int, body: bytes) -> bytes:
    """What a board takes (`core/PROTOCOL.md` §7): the image header, 32 B, then the body."""
    return struct.pack("<BB2xIIH18x", type_, slot, len(body), zlib.crc32(body), version) + body


def image(key: bytes, station: int, counter: int, bus: int, address: int, stream: bytes,
          piece: int = 16384) -> List[bytes]:
    """The stream to one board in pieces, each a command: the counters from `counter` on."""
    out = []
    for i, off in enumerate(range(0, len(stream), piece)):
        raw = bytes([IMAGE]) + struct.pack("<IBBI", counter + i, bus, address, off) + stream[off:off + piece]
        out.append(message(raw + tag(key, station.to_bytes(3, "little") + raw)))
    return out


def parse_image(key: bytes, station: int, stored_counter: int, body: bytes) -> dict:
    if len(body) < 19:
        raise ValueError("session: not an IMAGE")
    counter, bus, address, offset = struct.unpack_from("<IBBI", body)
    if counter <= stored_counter:
        raise ValueError("session: IMAGE's counter is not above the stored one")
    raw = bytes([IMAGE]) + body[:-8]
    if not hmac.compare_digest(tag(key, station.to_bytes(3, "little") + raw), body[-8:]):
        raise ValueError("session: IMAGE's tag fails")
    return {"counter": counter, "bus": bus, "address": address, "offset": offset, "bytes": body[10:-8]}


def k1_pad(k0: bytes, station: int, counter: int) -> bytes:
    """The wrap: the first 8 B of HMAC-SHA-256 under K0 over the station and the counter."""
    return tag(k0, station.to_bytes(3, "little") + struct.pack("<I", counter))


def set_k1(k0: bytes, station: int, counter: int, k1: bytes) -> bytes:
    """The re-key: the new K1 XOR'd with the wrap, the tag under K0 alone."""
    wrapped = bytes(a ^ b for a, b in zip(k1, k1_pad(k0, station, counter)))
    raw = bytes([SET_K1]) + struct.pack("<I", counter) + wrapped
    return message(raw + tag(k0, station.to_bytes(3, "little") + raw))


def parse_set_k1(k0: bytes, station: int, stored_counter: int, body: bytes) -> dict:
    if len(body) != 20:
        raise ValueError("session: not a SET_K1")
    counter = struct.unpack_from("<I", body)[0]
    if counter <= stored_counter:
        raise ValueError("session: SET_K1's counter is not above the stored one")
    raw = bytes([SET_K1]) + body[:12]
    if not hmac.compare_digest(tag(k0, station.to_bytes(3, "little") + raw), body[12:]):
        raise ValueError("session: SET_K1's tag fails")
    k1 = bytes(a ^ b for a, b in zip(body[4:12], k1_pad(k0, station, counter)))
    return {"counter": counter, "k1": k1}


def _field_mac(k0: bytes, station: int, iris: int, unit: int, rest: bytes) -> bytes:
    return hmac.new(k0, station.to_bytes(3, "little") + bytes([iris, unit]) + rest, hashlib.sha256).digest()


def wrap_field_key(k0: bytes, station: int, iris: int, unit: int, nonce: bytes, key: bytes) -> bytes:
    """A Njord unit's key on its way to its Iris, a `fieldkey` command's `k`: the server's random
    nonce, 8 B · the key XOR'd with the wrap, 16 B · the tag under K0, 8 B. No command counter is in
    it, so it is made ahead and waits in the handset."""
    if len(nonce) != 8 or len(key) != 16:
        raise ValueError("session: a field key is 16 B under a nonce of 8")
    raw = nonce + bytes(a ^ b for a, b in zip(key, _field_mac(k0, station, iris, unit, nonce)))
    return raw + _field_mac(k0, station, iris, unit, raw)[:8]


def unwrap_field_key(k0: bytes, station: int, iris: int, unit: int, k: bytes) -> bytes:
    if len(k) != 32 or not hmac.compare_digest(_field_mac(k0, station, iris, unit, k[:24])[:8], k[24:]):
        raise ValueError("session: a field key's tag fails")
    return bytes(a ^ b for a, b in zip(k[8:24], _field_mac(k0, station, iris, unit, k[:8])))


# ---------------------------------------------------------------- the files

def file_objects(image: bytes) -> Tuple[hmlf.Header, List[Tuple[int, bytes, bytes, Tuple]]]:
    """A file's objects as an ARCHIVE packet carries them: (index, entry, COBS bytes, entry)."""
    r = hmlf.Reader(image)
    pad = hmlf.padded(r.header.length)          # the description ends where the header's mirror begins
    out = []
    for i, e in enumerate(r.entries):
        if e is None:
            continue
        at = len(image) - pad - 16 * (i + 1)
        out.append((i, bytes(image[at:at + 16]), bytes(image[e[1]:e[1] + e[2]]), e))
    return r.header, out


def forward(image: bytes, held: int, budget: int = 16384) -> List[List[Tuple[int, bytes, bytes]]]:
    """The head's packets from the entry after `held` on, each up to `budget` bytes of objects."""
    _, objs = file_objects(image)
    packets, cur, size = [], [], 0
    for i, e, c, _ in objs:
        if held != NONE_ENTRY and i <= held:
            continue
        if cur and size + 20 + len(c) > budget:
            packets.append(cur); cur, size = [], 0
        cur.append((i, e, c)); size += 20 + len(c)
    if cur:
        packets.append(cur)
    return packets


def window_cut(image: bytes, second: int, span: int) -> List[Tuple[int, bytes, bytes]]:
    """The segments whose first to last second touches [second − span, second + span], and the
    configs before the last of them."""
    _, objs = file_objects(image)
    lo, hi = second - span, second + span
    segs = []
    for i, e, c, ent in objs:
        if ent[3] != hmlf.SEG:
            continue
        try:
            t, o = hmlf.parse_object(hmlf.cobs_decode(c))
        except ValueError:
            continue
        if t == hmlf.SEG and o["first"] <= hi and o["last"] >= lo:
            segs.append(i)
    if not segs:
        return []
    return [(i, e, c) for i, e, c, ent in objs
            if i in segs or (ent[3] == hmlf.CFG and i < segs[-1])]


class Server:
    """The server's file, rebuilt from ARCHIVE packets: the header first and its mirror at the
    file's end, then each object at its entry's offset and the entry in its place."""

    def __init__(self):
        self.image: Optional[bytearray] = None
        self.held = NONE_ENTRY
        self.pad = 0

    def take(self, p: dict) -> None:
        if p["header"]:
            h = hmlf.parse_header(p["header"])
            if self.image is None:
                self.image = bytearray(hmlf.MB << h.size)
            self.pad = hmlf.padded(len(p["header"]))
            self.image[:len(p["header"])] = p["header"]
            end = len(self.image) - self.pad
            self.image[end:end + len(p["header"])] = p["header"]
        if self.image is None:                          # a resume of a file the server has not got
            raise ValueError("session: no header, and no file to add to: ask from the beginning")
        if not self.pad:                                # a file the server held before: its header says
            self.pad = hmlf.padded(hmlf.parse_header(self.image).length)
        for index, entry, cobs in p["objects"]:
            e = hmlf.parse_entry(entry)
            self.image[e[1]:e[1] + e[2]] = cobs
            self.image[e[1] + e[2]] = 0
            at = len(self.image) - self.pad - 16 * (index + 1)
            self.image[at:at + 16] = entry
            self.held = index if self.held == NONE_ENTRY else max(self.held, index)
