"""The uplink session on synthetic files: a file sent forward from the server's cursor rebuilds to
the card's bytes; a packet forged, dropped, reordered or replayed fails its tag; a window carries
the segments that touch it with the configs they need; every message parses back."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import hmlf, session
from session import Chain, Server, NONE_ENTRY
import test_hmlf

K0, K1 = bytes(range(8)), bytes(range(8, 16))
STATION = 0x123456
KEY = session.work_key(K0, K1, STATION)


def send(image, held, nonce, hello_tag):
    head = Chain(KEY, nonce, hello_tag)
    header, _ = session.file_objects(image)
    hb = bytes(image[:header.length])
    out = []
    for k, objs in enumerate(session.forward(image, held)):
        out.append(head.archive(header.address, header.sequence, hb if k == 0 and held == NONE_ENTRY else b"", objs))
    return out


def main():
    # RFC 4231, test case 2
    import hmac, hashlib
    assert hmac.new(b"Jefe", b"what do ya want for nothing?", hashlib.sha256).hexdigest().startswith("5bdcc146bf60754e")
    rng = random.Random(1)
    for name, header, ops in test_hmlf.scenarios():
        w, _ = test_hmlf.write(header, ops)
        image = bytes(w.image)
        nonce = bytes(rng.randrange(256) for _ in range(8))
        msg, htag = session.hello(KEY, STATION, 41, nonce)
        t, body = session.unframe(msg[:-1])
        hl = session.parse_hello(KEY, body)
        assert t == session.HELLO and hl["counter"] == 41 and hl["nonce"] == nonce
        # the whole file forward from no cursor, then a resume from the middle
        packets = send(image, NONE_ENTRY, nonce, htag)
        srv, chain = Server(), Chain(KEY, nonce, hl["tag"])
        for p in packets:
            t, body = session.unframe(p[:-1])
            srv.take(chain.verify(body))
        assert bytes(srv.image) == image, name
        mid = srv.held // 2
        nonce2 = bytes(rng.randrange(256) for _ in range(8))
        msg2, htag2 = session.hello(KEY, STATION, 42, nonce2)
        cur = session.parse_marks(session.unframe(session.marks(session.CURSOR, [(header.address, header.sequence, mid)])[:-1])[1])
        assert cur == [(header.address, header.sequence, mid)]
        part = Server()
        part.image = bytearray(image)
        for i in range(mid + 1, srv.held + 1):          # what the server lost after the cursor
            at = len(image) - hmlf.padded(hmlf.parse_header(image).length) - 16 * (i + 1)
            part.image[at:at + 16] = bytes(16)
        resumed = send(image, mid, nonce2, htag2)
        chain2 = Chain(KEY, nonce2, htag2)
        for p in resumed:
            part.take(chain2.verify(session.unframe(p[:-1])[1]))
        assert bytes(part.image) == image, name
        if resumed:                                     # the same resume to a server without the file
            lost, body = Server(), Chain(KEY, nonce2, htag2).verify(session.unframe(resumed[0][:-1])[1])
            try:
                lost.take(body)
                raise AssertionError("a packet with no header taken by an empty server")
            except ValueError as e:
                assert "no header" in str(e) and lost.image is None
        # a packet forged, dropped, reordered or replayed into another session fails
        if len(packets) >= 2:
            for bad in (lambda ps: [ps[0][:20] + bytes([ps[0][20] ^ 1]) + ps[0][21:]] + ps[1:],
                        lambda ps: ps[1:], lambda ps: [ps[1], ps[0]] + ps[2:]):
                c = Chain(KEY, nonce, htag)
                try:
                    for p in bad(packets):
                        c.verify(session.unframe(p[:-1])[1])
                    raise AssertionError(f"{name}: a bad packet passed")
                except ValueError:
                    pass
            c = Chain(KEY, nonce2, htag2)
            try:
                c.verify(session.unframe(packets[0][:-1])[1])
                raise AssertionError(f"{name}: a replayed packet passed")
            except ValueError:
                pass
        # a window: the segments that touch it, with the configs before them
        r = hmlf.Reader(image)
        segs = [(i, o) for i, (t, o, _) in enumerate(r.objects()) if t == hmlf.SEG]
        mid_sec = segs[len(segs) // 2][1]["first"] + 3
        cut = session.window_cut(image, mid_sec, 5)
        got = [i for i, _, _ in cut]
        want = [i for i, o in segs if o["first"] <= mid_sec + 5 and o["last"] >= mid_sec - 5]
        assert [i for i in got if r.entries[i][3] == hmlf.SEG] == want, name
        assert all(r.entries[i][3] == hmlf.SEG or i < want[-1] for i in got)
        # live, window and the stream
        lv = session.live(test_hmlf.T0, [(0x52, hmlf.segment_bytes(ops[0][1][:50], hmlf.nrc_layout(header.sections)))
                                        if ops[0][0] == "seg" else (0, hmlf.event_segment(ops[0][1][:5]))])
        sec, segs_ = session.parse_live(session.unframe(lv[:-1])[1])
        assert sec == test_hmlf.T0 and len(segs_) == 1
        wm = session.window(KEY, STATION, 43, 0xFF, mid_sec, 5)
        wd = session.parse_window(KEY, STATION, 42, session.unframe(wm[:-1])[1])
        assert wd == {"counter": 43, "address": 0xFF, "second": mid_sec, "window": 5}
        for stored, key in ((43, KEY), (42, bytes(16))):
            try:
                session.parse_window(key, STATION, stored, session.unframe(wm[:-1])[1])
                raise AssertionError("a stale or forged WINDOW passed")
            except ValueError:
                pass
        # a command, a read under counter 0, and the re-key wrapped under K0
        cm = session.command(KEY, STATION, 44, '{"cmd":"recommission"}')
        cd = session.parse_command(KEY, STATION, 43, session.unframe(cm[:-1])[1])
        assert cd == {"counter": 44, "command": '{"cmd":"recommission"}'}
        rf = session.command(KEY, STATION, 0, '{"cmd":"refresh"}')
        assert session.parse_command(bytes(16), STATION, 44, session.unframe(rf[:-1])[1])["counter"] == 0
        img = session.image_stream(5, 0, 0x0102, bytes(range(256)) * 80)
        held, stored = b"", 44
        for m in session.image(KEY, STATION, 45, 0, 0x52, img, 8192):
            p = session.parse_image(KEY, STATION, stored, session.unframe(m[:-1])[1])
            assert (p["bus"], p["address"], p["offset"]) == (0, 0x52, len(held))
            held, stored = held + p["bytes"], p["counter"]
        assert held == img and stored == 47
        for st, key in ((47, KEY), (44, bytes(16))):
            try:
                session.parse_image(key, STATION, st, session.unframe(m[:-1])[1])
                raise AssertionError("a stale or forged IMAGE passed")
            except ValueError:
                pass
        new_k1 = bytes(range(0xA1, 0xA9))
        sk = session.set_k1(K0, STATION, 45, new_k1)
        assert new_k1 not in sk
        sd = session.parse_set_k1(K0, STATION, 44, session.unframe(sk[:-1])[1])
        assert sd == {"counter": 45, "k1": new_k1}
        for stored, k0 in ((45, K0), (44, bytes(8))):
            try:
                session.parse_set_k1(k0, STATION, stored, session.unframe(sk[:-1])[1])
                raise AssertionError("a stale or forged SET_K1 passed")
            except ValueError:
                pass
        fk = session.wrap_field_key(K0, STATION, 0x20, 7, bytes(8), KEY)
        assert KEY not in fk and session.unwrap_field_key(K0, STATION, 0x20, 7, fk) == KEY
        for k0, st, iris, unit, k in ((K1, STATION, 0x20, 7, fk), (K0, STATION + 1, 0x20, 7, fk),
                                      (K0, STATION, 0x21, 7, fk), (K0, STATION, 0x20, 8, fk),
                                      (K0, STATION, 0x20, 7, fk[:9] + bytes([fk[9] ^ 1]) + fk[10:])):
            try:
                session.unwrap_field_key(k0, st, iris, unit, k)
            except ValueError:
                continue
            raise AssertionError("another's field key, or a changed one, passed")
        stream = msg + packets[0][:7] + b"\x00" + lv + wm
        got = session.split(stream)                     # the cut packet unframes, but does not parse
        assert [t for t, _ in got if t != session.ARCHIVE] == [session.HELLO, session.LIVE, session.WINDOW], name
        for t, body in got:
            if t == session.ARCHIVE:
                try:
                    session.parse_archive(body)
                    raise AssertionError(f"{name}: a cut ARCHIVE parsed")
                except ValueError:
                    pass
        print(f"{name:20s} {len(packets):3d} packets rebuild the file; resumed from entry {mid}: {len(resumed)}")
    print("every session rebuilds its files")


if __name__ == "__main__":
    main()
