<div align="center">

# Contributing

**How a change comes into NIC-Heimdall.**

↑ [NIC-Heimdall](README.md)

</div>

---

NIC-Heimdall is a concept, and its pages are the design: the parts, the values, the pins and the
arithmetic behind them, and the reasons for each choice. Helping means making that description
truer, or taking it one step towards hardware. This repository holds the published design; the
work goes on in a private repository and comes here in whole steps. A change is welcome all the
same: open an issue or a discussion with what you found, or a pull request against `main`. It is
read, taken into the work, and comes out with the next step, credited in its commit.

## What helps most

| you can | how |
|---|---|
| **find a mistake** | the most useful thing anyone can do. Open an issue naming the file and the section, what is wrong, and the source that shows it — a datasheet page, a measurement, a calculation |
| **draw a board** | from its `HARDWARE.md`, into [`schematics/`](schematics/README.md), one folder per board, saying which state of the description you drew from |
| **build and measure** | a board's `HARDWARE.md` says what it must meet, many in a bench-criteria section; a measured number against one of them settles more than any page of reasoning |
| **write firmware** | against the unit's `FIRMWARE.md` and [`core/PROTOCOL.md`](core/PROTOCOL.md), once its board exists |
| **write a reader of the archive** | an exporter as [`core/archive/EXPORTERS.md`](core/archive/EXPORTERS.md) enters it, on the MLF reference |
| **site a station** | where one would fill a gap — [`gaia/`](gaia/README.md) |

## The pages

- **One page owns each fact.** A change goes into the page that owns it; another page may repeat
  it, never contradict it. When two disagree, the owner is right until it is corrected.
- **A page states the design alone:** what is, not what was or what else was weighed. What was
  tried, rejected or superseded goes into the part's `WHY.md`, where nothing is deleted; what is
  not yet decided into [`STATUS.md`](STATUS.md), *What is open*.
- **Every fact cites its source:** a part's sheet, a standard, a measurement, a calculation shown
  in the text. "About" is allowed; unsourced is not.
- **The form:** English; lines of 100 characters at most outside tables and links; names as
  [`NAMES.md`](NAMES.md) has them. No prices and no stock: they change faster than the pages.
- **The three READMEs go together:** a change to `README.md` is made in `README.cs.md` and
  `README.ru.md` too, in the same place.
- **Links hold:** relative links and `#anchors` keep working; a moved section takes its links with
  it.
- **Our own parts are reference points, not a mandate,** and **bought sensors are specified by what
  they must meet,** never by type ([`PARTS.md`](PARTS.md)).

## The code

- **The protocol's core,** [`core/proto/`](core/proto/), is C99: `make check` runs its tests on a
  PC, `make cross` builds it for the processors.
- **The archive's reference library,** [`core/archive/ref/`](core/archive/ref/), is Python and C
  writing the same bytes; each of its tests runs as `python3 tests/test_<name>.py` in that folder.
- A change to the design and a change to the code go together: the page first, the code to it.

## Safety

Some units work with lethal voltages — the radiation tubes run at 400–2400 V — and with toxic
materials, never machined beryllium and BF₃ among them. Each project's README says what it asks
for. Nothing here replaces the judgement of the person at the bench.

## Licence

By contributing you agree that your contribution is licensed as the repository is: the software
under the MIT licence ([`LICENSE`](LICENSE)); the hardware design, the pages and the pictures under
the CERN-OHL-P v2 ([`LICENSE-HW`](LICENSE-HW)).
