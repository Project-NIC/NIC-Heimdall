<div align="center">

# The archive's reference code

**Python and C.**

↑ [NIC Core](../../README.md) · [NIC-Heimdall](../../../README.md)

</div>

---

The reference library `MLF.md` names, in Python and in C: MLF and NRC as `MLF.md` and `NRC.md` fix
them, the two writing the same bytes, and the measurement that settles its ratios against Steim-2 on
recorded series. Nothing here runs on the head yet; the head will write with the C.

**Heimdall's profiles only, on NIC-SDK's cores**: MLF's container and NRC's series coder are
NIC-SDK's (`tools/mlf.py`, `tools/nrc.py`, `mlf/`, `nrc/`), found in a checkout of NIC-SDK beside
this repository or where `NIC_SDK` points; NIC-SDK's own `tests/test_mlf.py` holds the cores alone.

| file | what |
|---|---|
| `hnrc.py` | NRC coder and decoder: the bit stream, the five modes, Rice partitions, the reference channel, a layout composed from fields and the bytes none covers, an Argus NUMBER's layout from its positions |
| `hmlf.py` | MLF in memory: the header and its sections, `LAYOUT` and `UNIT` read into the layout NRC codes with, segments coded raw and by NRC and the shorter kept, configs, the COBS framing, the description's entries and their binary search, the event log, the path, the recording and send rules over frames and ModBus blocks; a reader that recovers a file's objects from the zeros when its description is lost |
| `session.py` | the uplink session's messages as `../../PROTOCOL.md` §6 fixes them — HELLO, CURSOR, ARCHIVE with its chained tag, ACK, LIVE, WINDOW, COMMAND, SET_K1, IMAGE — and the wrap of a field unit's key; the head's cut of a file forward from a cursor and for a window, and the server's file rebuilt from the packets |
| `hmap.py` | the hourly maps of Jansky and Marconi read from the series of address `01`: the maps, the values that moved, the records sent one by one; run on a file, it prints its maps |
| `sdk.py` | where NIC-SDK's cores are found — beside this repository or at `NIC_SDK`; imported first by `hnrc.py` and `hmlf.py` |
| `tests/test_hnrc.py` | the cases `NRC.md` lists, on synthetic records; every one round-trips byte for byte |
| `tests/test_damaged.py` | streams cut, extended, bit-flipped, overwritten and invented: every one is refused with `ValueError` or decodes, never crashes or hangs; a cut or extended one always reads as damaged. `NRC_FUZZ_SEED` and `NRC_FUZZ_ROUNDS` widen it |
| `tests/test_hmlf.py` | MLF on synthetic files: a Quake whose layout changes mid-file, a Palatine's blocks, an Argus NUMBER, the event log, a file filled to its end — each read back record for record; a damaged object read past; a lost description recovered; what each rule keeps |
| `tests/test_session.py` | every test file sent forward and from a cursor, rebuilt to the card's bytes; a packet forged, dropped, reordered or replayed refused; a window's cut; every message parsed back |
| `tests/test_map.py` | the head's C (`../../proto/nic_map.c`) built and run, its file read by `hmap.py`: every map, frequency and count as they were made; a map in two parts read as one |
| `c/hnrc.h` · `c/hnrc.c` | the same coder and decoder in C99, malloc and free its only dependencies; built with `-ffp-contract=off`, so the predictor rounds every double operation as the Python does, and with exact 128-bit autocorrelation sums |
| `c/hmlf.h` · `c/hmlf.c` | the same container in C99, on `hnrc.c`: the builders, a writer holding the file in memory as the head appends to it, a reader, the rules |
| `c/session.h` · `c/session.c` | the same session in C99, with SHA-256 and HMAC of its own |
| `c/hnrc_tool.c` · `c/Makefile` | the C driven over stdin and stdout, for `tests/test_c.py` |
| `tests/test_c.py` | the C against the Python: the session's messages, HMAC against RFC 4231, ARCHIVE packets verified by both, the cuts; frame streams through a recording and a send rule; MLF's files written by both and compared byte for byte, and read by both whole and with bits flipped; every NRC case above and random segments — every field width, both byte orders, reference channels, extreme and wrapping values, seconds anywhere in 32 bits — coded by both and compared byte for byte, each stream read back by the C, and every damaged stream given the same verdict and the same records by both. `NRC_C_SEED` and `NRC_C_ROUNDS` widen it |

The exporters, which read these files after the fact, are in [`../export/`](../export/).

```
python3 tests/test_hnrc.py
python3 tests/test_damaged.py
python3 tests/test_hmlf.py
python3 tests/test_session.py
python3 tests/test_map.py               # builds ../../proto/nic_map.c with $CC
python3 tests/test_c.py                 # builds c/ with $CC, which may carry flags
NRC_RUN=qemu-arm CC="arm-linux-gnueabihf-gcc -static" python3 tests/test_c.py   # on a 32-bit ARM
```

**NRC is measured on open recordings** by NIC-SDK's `tools/nrcmeasure.py`, Steim-2 beside it;
NIC-SDK's README says how the series are fetched.
