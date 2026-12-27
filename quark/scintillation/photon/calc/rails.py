#!/usr/bin/env python3
"""
Photon and Positron — what the board draws, rail by rail, at the sheets' maxima (HARDWARE.md, The
rails).

Needs nothing but Python. Run:  python3 rails.py
"""

F = 21 * 2 ** 22                  # words a second
H523 = 57.0                       # mA: VOS1, 150 MHz, everything on, TJ 105 °C (DS14540 Rev 3, Table 26)
PINS = 5.0 + 3.3 * 20e-12 * F * 1e3             # its pins and the pulls, and the clock into 20 pF, reckoned
DRVDD = 3.3 * 15e-12 * F * 15 * 1e3             # the sheet's V × C × f × N: 15 pF, the 14 bits and DCOA
SMALL = 1.3 + 3 * 0.17            # the LED, the three thermometers
GLASS, COPPER = 125.0, 21.0       # a communication board on NB IN (../../../../galvani/HARDWARE.md)
AMMETER = 20.0

THS4551, SWING = 1.92, 5.0        # an amplifier over temperature, and what its feedback asks for
LTC6268 = 23.0                    # over temperature, one a segment of the PIN, four at the most
AVDD = 66.0                       # both channels at 44 MSPS (AD9251, Rev. B, Figure 57 and Table 1)
GATE = 1.8 * 18e-12 * F * 1e3     # SN74AUC2G34: 13 pF inside, 5 pF at CLK+
BIAS = 2.2 + 33 * 0.11 / 4 / 0.5  # LT3571, and 33 V at its divider, the chip and the PIN, half of it lost

LOSS, MODULE_LOSS = 0.80, 0.88    # the efficiency: the two TPS629206, the TPS62903
MODULE = 1.7                      # W, reckoned (../../../../tesla/HARDWARE.md, What the board draws)


def board(segments, card):
    clean = 2 * (THS4551 + SWING) + segments * LTC6268 + AVDD + GATE
    v33 = H523 + PINS + DRVDD + SMALL + card + AMMETER
    v4 = clean + BIAS
    small = (3.3 * v33 + 4.04 * v4) / LOSS / 1000
    return clean, v4, v33, small, small + MODULE / MODULE_LOSS


if __name__ == '__main__':
    print(f'DRVDD {DRVDD:.0f} mA · the clock gate {GATE:.1f} · AVDD with it {AVDD + GATE:.0f} · the bias {BIAS:.1f} mA')
    print('                                 clean 3.3 V   4.0 V   3.3 V   the two small ones   the 12 V')
    for name, n, card in (('Photon, four segments, glass', 4, GLASS), ('Photon, four segments, copper', 4, COPPER),
                          ('Photon, one segment, glass', 1, GLASS), ('Positron, glass', 0, GLASS),
                          ('Positron, copper', 0, COPPER)):
        clean, v4, v33, small, whole = board(n, card)
        print(f'{name:31s}{clean:8.0f}{v4:10.0f}{v33:8.0f} mA{small:14.2f} W{whole:14.2f} W, {1000 * whole / 12:3.0f} mA')
