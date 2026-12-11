<div align="center">

# The principle

**How a station works: the time, the buses, the addresses and the power.**

↑ [NIC-Heimdall](README.md)

</div>

---

Each block in short; the node core, [`core/`](core/README.md), holds them in full, with every
link in [`core/COMMS.md`](core/COMMS.md), the protocol in [`core/PROTOCOL.md`](core/PROTOCOL.md)
and the power in [`core/POWER.md`](core/POWER.md).

## Two principles

- **A node depends only on the NodBus:** it is a thing that speaks NodBus, and what it senses is a
  detail of its front's glue; it runs on any NIC bus, mixed freely with any other node, behind any
  master ([`core/`](core/README.md#the-load-bearing-principle--a-node-depends-only-on-the-nodbus)).
- **A unit survives interference without knowing what it is:** no unit in the station ever
  identifies the interferer, and none needs to
  ([`core/`](core/README.md#the-second-load-bearing-principle--a-unit-survives-interference-without-knowing-what-it-is)).

## Time

**Time comes from one place.** Kronos disciplines the network clock to GNSS and every node counts
*that*, never its own crystal. Remote units hang behind a card on point-to-point spurs, each spur
its own ranged timing domain; the delivered precision is **±1 µs** across the station.

## The three buses

| bus | frame | who carries it | who hangs on it |
|---|---|---|---|
| **NodBus** | 40 B frame, 32 B payload, TDMA, clocked | a **Bifrost** card: one trunk up, four spur ports down | the full-size units — Quake, Tesla, Marconi, Sputnik, Palatine, Photon, Positron, Pip, Steinmetz, Argus |
| **NodBus mini** | 16 B frame, 8 B payload, TDMA, clocked | an **Argus** card: one link up, four segments down | the small clocked units — Gauss, Quark-Tubes, Pascal |
| **ModBus** | Modbus RTU, polled, 9 600 or 19 200 | **Palatine**, four isolated arms and `PWR EXT`, one rate per arm | every bought sensor, and the house MODs — Pluvius, Ceres, Sakura, Babel, Iris |

**Identity is the address**: `TYPE«4 | NUMBER` on NodBus and mini, `TYPE«2 | NUMBER` on ModBus, one
byte, self-describing, never translated. NodBus types: 1 Mayak · 2 Bifrost · 3 Argus · 4 Marconi · 5
Quake · 6 Palatine · 7 Tesla · 8 Sputnik · 9 Photon · 10 reserved for `Neutron` · 11 Positron · 12
Pip · 13 Steinmetz. Mini: 1 Gauss · 2 Quark-Tubes · 3 Pascal. ModBus: 4 Babel, bare · 5 Pluvius · 6
Ceres · 7 Sakura · 8 Iris, then one type per bought quantity at a position (`core/PROTOCOL.md`).

## Power

The battery rail is the station's 12 V, a star from the enclosure's fuse field, one fuse a board;
every board makes its own low rails from it. A fed run leaves the enclosure at **48 V**, or **300
V** where 48 does not carry the load that far, made by a Galvani source cell and converted back to
12 V by the unit board at the far end. A run's trip point is measured at commissioning and
programmed into an `INA237` at the source end, under the cell's ceiling — ~26 W at 48 V, ~47 W at
300 V. Copper to 500 m, glass beyond. **The concept is built on what is normally on sale**: stock
outdoor Cat 6, not a specialist cable (`galvani/README.md`).
