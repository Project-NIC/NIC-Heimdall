"""Quark-Tubes — a GM pulse at the cathode, into the transistor beside the tube. A rough calculation, run as it stands.

Three nodes: the anode behind Ra, the cathode with Rk and what the tube's body has against ground, the
transistor's base behind Rs. A discharge pulls the tube's own voltage down by dV within a microsecond and Ra
puts it back; what comes out at the cathode is that current, dV / Ra at the most, never 400 V / Ra.

Sources: SBM-20 (gstube.com's parameters as mightyohm.com copies them): 4.2 pF, 5.1 Mohm, 50 V of pulse at
the least, dead time 190 us. SI-22G (pocketmagic.net's sheet): 10 pF, 9-13 Mohm, start 285-335 V, so a pulse
of 65-115 V down to the start and about as much again under it. MMBT3904 (onsemi MMBT3904LT1/D Rev. 15): hFE
40 at 0.1 mA, Cibo 8 pF, Cobo 4 pF. GUESS, to be measured: the body's 10-50 pF, hFE halved at -40 C."""

SUPPLY, PULLUP = 3.3, 100e3                   # the line's far end, on Quark-Tubes
RS, C_AG, C_BASE = 99e3, 1.5e-12, 12e-12      # 3 x 33 kohm · the anode's own strays · the base

def pulse(dV, Ra, Ct, Ck, Rk, hfe, vbe, T=600e-6, dt=5e-8):
    """The base's turn-on after the discharge, how long the line stays low, the cathode's peak."""
    det = (Ct + C_AG) * (Ct + Ck) - Ct * Ct
    a, b, d = (Ct + Ck) / det, Ct / det, (Ct + C_AG) / det        # the inverse of the capacitance matrix
    q = dV / ((d - b) - (b - a))                                  # the charge that makes the tube fall by dV
    va = vk = vb = peak = 0.0
    need, first, low = SUPPLY / PULLUP / hfe, None, 0
    for i in range(int(T / dt)):
        inj = q / 1e-6 if i * dt < 1e-6 else 0.0
        ib = max(0.0, (vb - vbe) / 500.0)
        ia, ik = -va / Ra - inj, -vk / Rk - (vk - vb) / RS + inj
        va, vk, vb = va + dt * (a * ia + b * ik), vk + dt * (b * ia + d * ik), vb + dt * ((vk - vb) / RS - ib) / C_BASE
        peak = max(peak, vk)
        if ib > need:
            low += 1
            first = i * dt if first is None else first
    return first, low * dt, peak

TUBES = (("SBM-20", 5.1e6, 4.2e-12, (50, 280)), ("SI-22G", 10e6, 10e-12, (65, 230)), ("SI-22G, 13 Mohm", 13e6, 10e-12, (65,)))

if __name__ == "__main__":
    for label, hfe, vbe in (("+60 C", 40, 0.57), ("+25 C", 40, 0.65), ("-40 C", 20, 0.78)):
        print(label)
        for name, Ra, Ct, volts in TUBES:
            for dV in volts:
                for Ck in (10e-12, 50e-12):
                    on, low, peak = pulse(dV, Ra, Ct, Ck, 330e3, hfe, vbe)
                    print(f"  {name:16} {dV:3} V, body {Ck*1e12:2.0f} pF: line low after"
                          f" {on*1e6:3.1f} us for {low*1e6:4.0f} us, cathode {peak:4.1f} V")
    print("without the transistor, Rk 100 kohm, 50 pF of body and wire: the cathode's peak against the pin's 2.31 V")
    for name, Ra, Ct, volts in TUBES[:2]:
        for dV in volts:
            print(f"  {name:16} {dV:3} V: {pulse(dV, Ra, Ct, 50e-12, 100e3, 40, 99.0)[2]:3.1f} V")
    print("the charge, SI-22G: " + ", ".join(f"{dV} V {dV*10e-12*1e9:3.1f} nC" for dV in (65, 230))
          + f"; sixteen tubes at 5 000 a second {16*5e3*230*10e-12*1e6:.0f} uA, {16*5e3*230*10e-12*400*1e3:.0f} mW"
          + f"; on 100 nF {230*10e-12/100e-9*1e3:.0f} mV a pulse, thirteen at once {13*230*10e-12/100e-9:.2f} V")
