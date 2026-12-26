<div align="center">

# Iris and Huginn: the board

**The board: its parts, values and pins, and the arithmetic behind them.**

↑ [Iris](README.md) · [NIC-Heimdall](../../README.md)

</div>

---

**One board, always fitted whole**, in two boxes: Iris the sealed one, Huginn the plain one for
indoors. It takes 12 V or USB, whichever is there, hears both of Njord's channels at once, and hands
the data on over whatever is at hand — a 485 pair, Ethernet, Wi-Fi or USB.

## 1 The board

| block | parts | why |
|---|---|---|
| the 12 V in | 2× `5.0SMDJ18A` across the input, the MOD's basic set | the arm's 12 V reaches 16.2 V; the 18 V transils stand it |
| the USB in | a USB-C socket, 5.1 kΩ on each `CC`, `SMF5.0A` on `VBUS`, `H5VUT2U` on the data pair, 10 kΩ across `VBUS` | a supply, a way out for the data, and the service |
| the two joined | a `PMEG10020ELR` from each input to the one node | either feeds the board, neither feeds the other; the 10 kΩ takes the diode's leakage, so a cable that is out reads as out |
| 3.3 V | `LMR43610R3RPER`, the house buck, 1 A, 3.6–36 V in | one converter for 5 V and for 12 V: both stand over 3.3 V, so nothing has to boost |
| the module | Fanstel **`WM02C20C`** — Nordic's `nRF54LM20A` with the `nRF7002` | the processor, Wi-Fi at 2.4 and 5 GHz, USB; the module's supply 1.7–3.5 V, its Wi-Fi 2.9 V at the least: 3.3 V |
| the radios | **two Seeed Wio-SX1262**, 11.6 × 11 mm, an antenna each | A for channel A, far and small data; B for channel B, near and large (`../LINK.md` §1) |
| the 485 | `THVD1450`, 2× 10 Ω in series, `SM712` across the pair | a ModBus slave for Palatine, or for any other master |
| **Ethernet** | WIZnet **`W5500`**, 10/100, its TCP/IP inside, on a serial bus; its 25 MHz crystal; `TPD4E02B04` on the line; the house jack `HR911105A` | where Wi-Fi does not reach or is not allowed: a steel cabinet, a company's network |
| Ethernet's supply | `TPS22917`, the house load switch | the `W5500` takes 13 mA even powered down (its maker's table), so it is off unless used |
| the board's own sensors | `SHT45` (on a tongue, slotted off the board) and `BMP585` on one I²C | every Njord unit carries them: the box's own climate, the pressure |
| the button | one, inside | opens the set-up page |

**The worst load on the 3.3 V:** the module 283 mA with its Wi-Fi sending, radio A 125 mA at 22 dBm,
radio B taken as the same — **~0.54 A**, under the buck's 1 A; from USB ~0.47 A at 4.5 V. **Ethernet
does not add to it:** the `W5500` takes 132 mA sending at 100 Mb/s, and with a cable in the Wi-Fi is
off. **The module behind a `BLM18PG121SN1D` bead with 100 µF + 100 nF** at its pads, as its maker
asks for a supply free of ripple; 10 µF + 100 nF at each radio.

**The `THVD1450` has `RE#` on a pin**; a MOD's ties it low. **The beat of the units' slots is the
module's own 32.768 kHz crystal.**

## 2 The pins — the module's pads

`P1.04`–`P1.14` serve the `nRF7002` inside the module and nothing here uses them. Each serial block
of the processor carries one bus:

| function | block | pads |
|---|---|---|
| radio A | `SPIM21` | C3 `P3.04` SCK · H2 `P3.05` MOSI · D8 `P3.06` MISO · C9 `P3.07` NSS · D4 `P3.08` NRST · K7 `P3.09` BUSY · K2 `P3.10` DIO1 · D5 `P3.11` RF_SW |
| radio B | `SPIM20` | A7 `P3.03` SCK · D7 `P3.02` MOSI · E6 `P3.01` MISO · K5 `P3.00` NSS · G3 `P1.28` NRST · F7 `P1.29` BUSY · J5 `P1.30` DIO1 · K9 `P1.31` RF_SW |
| Ethernet | `SPIM00` | B2 `P2.01` SCK · E2 `P2.02` MOSI · B5 `P2.04` MISO · B6 `P2.05` CS · B4 `P2.03` reset · F9 `P1.18` interrupt · E9 `P1.16` its supply on |
| the 485 | `UARTE23` | J9 `P1.26` TX · J8 `P1.27` RX · E8 `P1.25` DE · F8 `P1.17` RE# |
| `SHT45`, `BMP585` | `TWIM30` | C2 `P0.04` SCL · E7 `P0.03` SDA |
| the button | wake | A3 `P0.06` |
| the status LED | GPIO | A5 `P0.00` |
| USB · SWD | | G7, G6 the pair, H7 `VBUS` · J3, K3 and G2 the reset |

The Wi-Fi takes `SPIM22` inside the module. The interrupt sits on `P1`, as `P2` neither wakes the
processor nor senses a level. **With Ethernet's supply off its six lines are held low**, so none
feeds the chip through its inputs.

## 3 The two boxes

| | Iris, sealed | Huginn, plain |
|---|---|---|
| where | outside, on the station's mast | a room, a cabinet |
| 12 V and the 485 pair | an M12 male, wired to the board's terminal | the terminal |
| Ethernet | an ordinary cable through a gland to the jack inside | the jack in the wall of the box |
| USB | under the lid, for service | in the wall of the box |
| the antennas | two N bulkheads, joints under self-amalgamating tape | two SMA |

**No sealed Ethernet or USB connector is bought:** a gland keeps the water out for a fraction of its
price. **The M12, A-coded, four poles (IEC 61076-2-101):** 1 brown 12 V · 2 white A · 3 blue 0 V · 4
black B, the side that feeds female. **The two antennas stand at least 12 dB apart:** radio A sends
22 dBm while B listens, and an SX1262 takes 10 dBm at its input at the most (SX1261/2 rev 1.2, table
3-2).

## 4 The sealed box

**Sealed, opened only for service, made for ten years outside:** an **ePTFE pressure-equalising
vent**, so the lid and the gaskets do not flex with each day's heat and the barometer reads the air;
the board **conformal-coated** against the dew a cold night brings, upright, never under the coldest
wall; as little free air inside as the parts allow. The box under a white roof against the sun by
day and the clear sky by night.

## 5 Power

| | |
|---|---|
| on Palatine's arm | both radios receiving, 4.6 mA each, a 485 receiver and the processor, the Wi-Fi and Ethernet off — **~1 Wh a day** off the arm's 12 V (`../calc/power.py`) |
| as a gateway | a USB supply of 0.5 A, or 12 V |

## 6 Open

- **The `WM02C20C`'s working temperature** and its approvals, asked of its maker before an Iris is
  hung on a mast.
- **`DE`'s fall after the last stop bit** — by the `UARTE`'s own event, checked on the first board.
- **The buck's ripple beside a listening radio**: the `LMR43610` skips pulses at a light load;
  measured on the first board.
- **The two antennas' isolation**, measured in both boxes.
- **The `W5500`'s own parts** — its bias resistor, its line's terminations with this jack — from its
  maker's reference circuit when the board is drawn.
- **The jack's range**: its sellers list the `HR911105A` at 0…+70 °C; for a box on a mast its
  maker's sheet decides, or a jack made for −40 °C takes its place.
