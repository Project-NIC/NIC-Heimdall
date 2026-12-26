"""Njord — Iris, Arke and Ratatoskr: the power budgets. A rough calculation, run as it
stands; every figure from a sheet is named, every guess is bracketed and marked GUESS.

Sources: Semtech SX1261/2 rev 1.2 (Table 3-5 receive 4.6 mA, sleep 0.6 uA; Table 3-6 +14 dBm 45 mA,
+22 dBm 118 mA); Seeed Wio-SX1262 V1.0 (sleep 1.62 uA, 22 dBm 125 mA); Nordic nPM1300 PS v1.1 (IQBAT
0.8 uA); Nordic nRF54LM20A v1.0 (System ON idle, all RAM kept, 4.3 uA); Sensirion SHT4x V7.3 (SHT45 0.4 uA at 1 Hz, idle 80 nA); Bosch BMP585 DS003 (1.3 uA at 1 Hz);
TI TMP117 (3.5 uA at 1 Hz, as NIC-Heimdall cites it). LoRa time on air by Semtech's formula."""
import math

def airtime(pl, sf, bw=125e3, cr=1, preamble=8, crc=1):
    de = 1 if sf >= 11 else 0
    ts = 2**sf / bw
    n = 8 + max(math.ceil((8*pl - 4*sf + 28 + 16*crc) / (4*(sf - 2*de))) * (cr + 4), 0)
    return (preamble + 4.25) * ts + n * ts

WAKES = 144                     # a day, every ten minutes
UP, ACK = 27, 14                # B on the air — ../LINK.md §3, the 8 B tag included (Imber's tips: 29 B)
RX_MARGIN = 0.05                # s the receive window stays open beyond the acknowledgement — GUESS

def radio_mAs(sf, tx_mA, bw=125e3):
    """One wake's radio: the packet sent, the acknowledgement's window."""
    return tx_mA * airtime(UP, sf, bw) + 4.6 * (airtime(ACK, sf, bw) + RX_MARGIN)

# ---------------- Ratatoskr: one sodium-ion cell, the nPM1300, the nRF54LM20A asleep between wakes -------
SLEEP_uA = 4.3 + 0.8 + 1.62 + 0.55            # nRF54LM20A · nPM1300 · Wio-SX1262 · BMP585 deep standby — the SHT45s' branches switched off
SENSE_uAs = 2 * 0.4 + 1.3                     # two SHT45 · BMP585 — a reading each, from the 1 Hz figures
MCU_mA, MCU_S = 5.0, 0.1                      # the processor running, 0.1 s a wake — GUESS both, to be measured
CELL_mAh = 1300 * 0.72                        # the cell is open (../ratatoskr/HARDWARE.md §1): an 18650's 1 300 mAh, the lower bound, 72 % of it between 2.75 and 3.6 V (../../core/POWER.md §3)

print("RATATOSKR — a day")
for label, sf, tx, bw in (("B, 5 mW SF7/250 (14 dBm's current the ceiling)", 7, 45, 250e3),
                      ("A, 22 dBm SF7", 7, 125, 125e3),
                      ("A, 22 dBm SF9", 9, 125, 125e3),
                      ("A, 22 dBm SF10", 10, 125, 125e3)):
    sleep = SLEEP_uA * 24 / 1000
    wake = WAKES * (radio_mAs(sf, tx, bw) + MCU_mA * MCU_S + SENSE_uAs / 1000) / 3600
    day = sleep + wake
    print(f"  {label:44} sleep {sleep:4.2f} + wakes {wake:4.2f} = {day:4.2f} mAh"
          f" ({day*3.2:5.1f} mWh); the cell alone {CELL_mAh/day:4.0f} days")
for pct in (2, 5):                            # % a month — GUESS until the cell's sheet: sodium-ion's own loss
    print(f"  the cell's self-discharge at {pct} % a month: {1300*pct/100/30:4.2f} mAh a day")
print(f"  time on air: {UP} B up {', '.join(f'SF{s} {airtime(UP, s)*1e3:.0f} ms' for s in (7, 9, 10))};"
      f" {ACK} B ack SF7 {airtime(ACK, 7)*1e3:.0f} ms")
# On a public LoRaWAN network (../LINK.md §7): a measurement every ten minutes, one unacknowledged uplink an hour,
# six samples in 77 B plus LoRaWAN's 13 B; RX1 and RX2 opened after each (~30 ms each at SF7 — GUESS for the
# preamble's detection), a downlink in a few of them a day, ignored here.
LW = 77 + 13
for label, sf, tx in (("LoRaWAN, 14 dBm SF7, hourly", 7, 45), ("LoRaWAN, 14 dBm SF9, hourly", 9, 45)):
    sleep = SLEEP_uA * 24 / 1000
    meas = WAKES * (MCU_mA * MCU_S + SENSE_uAs / 1000) / 3600
    up = 24 * (tx * airtime(LW, sf) + 4.6 * 0.06) / 3600
    day = sleep + meas + up
    print(f"  {label:44} sleep {sleep:4.2f} + wakes {meas+up:4.2f} = {day:4.2f} mAh"
          f" ({day*3.2:5.1f} mWh); {LW} B {airtime(LW, sf)*1e3:.0f} ms, {24*airtime(LW, sf):.1f} s a day")
# the panel: December near Prague ~1 peak-sun hour on a steep panel; the 5 V stage and the charger ~60 % together (GUESS)
need = 2.6 * 3.2 / 1000 * 1.5                 # Wh a day with half again for margin (channel A's worst day)
print(f"  panel for the worst line with 50 % margin: {need/0.6:.2f} W — any small glass panel of 0.5–1 W carries it")

# ---------------- Iris: at the station, on the arm's 12 V, the radio always listening ------------------
print("\nIRIS — on the Palatine arm's 12 V, through the LMR43610 at ~80 % (GUESS at this load)")
for label, mcu in (("asleep between Palatine's polls", 0.01), ("the processor always awake", 5.0)):
    ma33 = 2 * 4.6 + mcu + 1.0      # both radios receiving · the processor · the THVD1450 listening (GUESS 1 mA)
    w = ma33 * 3.3 / 0.8 / 1000
    print(f"  {label:40} {ma33:4.1f} mA at 3.3 V = {w:4.2f} W, {w*24:4.1f} Wh a day")

# ---------------- Arke: 4S sodium-ion as LiFePO4, ~13 V, a 20–50 W panel ------------------------------
print("\nARKE — a day at ~13 V")
node_W = 0.01 * 3.3 / 0.8 / 1000                       # the processor asleep through the LMR43610
radio_W = WAKES * radio_mAs(9, 125) * 3.3 / 0.8 / 3600 / 1000 / 24   # a day's Wh as an average power
# Arm A the wind: 0.3 W (Rika RK120-09) to 1.2 W (Dragino WSS-09), 0.6 W taken (Rika RK900-09). Arm B the rest, fed for its reads:
# 0.05 W as an average, a minute in ten — GUESS, as are the MPPT's own draw and the BMS's. The weak pack: A a minute in ten as well.
for label, probes_W, mppt_W, bms_W in (("A always 0.6 W, B for reads, quiet", 0.6 + 0.05, 0.10, 0.013),
                                        ("A always 1.2 W, MPPT 0.3 W, BMS 20 mA", 1.2 + 0.05, 0.30, 0.26),
                                        ("weak: A and B for reads, quiet", 0.06 + 0.05, 0.10, 0.013)):
    w = node_W + radio_W + probes_W + mppt_W + bms_W
    print(f"  {label:42} {w:4.2f} W = {w*24:5.1f} Wh; from 20 W {20*0.75:4.1f} Wh, 50 W {50*0.75:4.1f} Wh"
          f" in December; seven dark days {w*24*7/13:4.1f} Ah at 13 V; 80 Wh last {80/(w*24):4.1f} days")
print(f"  of it the node {node_W*24*1000:.0f} mWh and the radio {radio_W*24*1000:.0f} mWh a day —"
      " the wind sensor sets the size, not the node")
