#!/usr/bin/env python3
"""
NIC-Tesla — what the board draws, rail by rail, at the sheets' maxima (HARDWARE.md §6).

The same board carries Tesla, Pip and Steinmetz with the module CM1, and Jansky with its own module.
The converter is an ADS127L14 with three channels awake or an ADS127L18 with six; from its reset to
the end of the boot all of them are.

Needs nothing but Python. Run:  python3 rails.py
"""

H523 = 57.0                  # mA: VOS1, 150 MHz, everything on, TJ 105 °C (DS14540 Rev 3, Table 26)
PINS = 5.0                   # the processor's pins and the pulls, reckoned
LINES = 1.2                  # the converter's own lines, 10 pF each at 1.8 V, reckoned
FRONTS = 6 * 1.92 + 3 * 4.6  # six THS4551 over temperature, S1's full swing into the ladder
LDO = 1.0                    # what the three LP2985 take themselves
REF6041, VCM = 1.1, 0.1
GLASS, COPPER = 125.0, 21.0  # a communication board on NB IN (../../galvani/HARDWARE.md)
TIME_OUT = 175.0             # one on TIME OUT, Pip's and Jansky's: it sends the second, both lasers lit
AMMETER, TRANSLATORS, RELAYS = 20.0, 1.0, 165.0
SMALL, MODULE = 0.80, 0.88   # the converters' efficiency: the three TPS629206, the TPS62903


def converter(n):
    """(AVDD1, AVDD2, IOVDD) in mA for n channels at max speed on the sinc4 (SBASAM0B §5.5): the core
    2.1 and 2.0 for each one more, two input buffers a channel at 2.1, one REFP buffer at 1.7."""
    return 2.1 + 2.0 * (n - 1) + n * (2 * 2.1 + 1.7) + VCM, 5.1 * n, 0.8 * n + LINES


def board(n, module_w, card=GLASS, out=0.0):
    avdd1, avdd2, iovdd = converter(n)
    v18 = H523 + PINS + iovdd
    v54 = avdd1 + REF6041 + FRONTS + LDO
    v33 = card + out + AMMETER + TRANSLATORS + avdd2
    small = (1.8 * v18 + 5.4 * v54 + 3.3 * v33) / SMALL / 1000
    return v18, v54, v33, v33 + RELAYS, small, small + module_w / MODULE


if __name__ == '__main__':
    print('the converter, mA             AVDD1  AVDD2  IOVDD')
    for name, n in (('ADS127L14, three awake', 3), ('ADS127L18, six awake', 6),
                    ('ADS127L14 from its reset', 4), ('ADS127L18 from its reset', 8)):
        print(f'   {name:26s}' + ''.join(f'{x:7.1f}' for x in converter(n)))
    print('\nthe board                      1.8 V  5.4 V  3.3 V   in the relays\' pulse   the three small ones'
          '   the 12 V')
    for name, n, w, card, out in (('ADS127L14, CM1, glass', 3, 1.7, GLASS, 0), ('ADS127L18, CM1, glass', 6, 1.7, GLASS, 0),
                                  ('ADS127L18, CM1, copper', 6, 1.7, COPPER, 0),
                                  ('Pip, glass on both', 6, 1.7, GLASS, TIME_OUT),
                                  ('Jansky, glass on both', 6, 5.0, GLASS, TIME_OUT)):
        a, b, c, d, low, all_ = board(n, w, card, out)
        print(f'   {name:26s}{a:7.0f}{b:7.0f}{c:7.0f}{d:10.0f} mA{low:20.2f} W{all_:16.2f} W,'
              f'{1000 * all_ / 12:4.0f} mA')
