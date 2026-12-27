<div align="center">

# Photon: the scintillation record

**What Photon and Positron put on the NodBus.**

↑ [Photon](README.md) · [NIC-Heimdall](../../../README.md)

</div>

---

> What the units are: [`../../README.md`](../../README.md),
> [`../positron/README.md`](../positron/README.md). The bus itself — framing, addressing, TDMA — is
> [`../../../core/blocks/nodbus.md`](../../../core/blocks/nodbus.md), which wins on any bus
> question; the tube unit's mini frame is [`../../tubes/BUS.md`](../../tubes/BUS.md).

**Photon (NodBus type 9) · Positron (11)** are classic NODs behind a Bifrost — counts *and*
energy do not fit an 8 B payload. **One unit, one NUMBER, one 32 B record a frame.** The contract,
decided:

| bytes | field | Photon | Positron |
|---|---|---|---|
| 0–1 | **count**, `uint16` | ✓ | ✓ |
| 2–5 | **the sum of the events' energies, keV**, `uint32` | ✓ | ✓ |
| 6–7 | **the largest single event, keV**, `uint16` | ✓ | ✓ |
| 8–9 | **the thermal neutron count**, `uint16` — the `⁶LiF/ZnS(Ag)` screen | — | **✓** |
| 10–11 | **the epithermal neutron count**, `uint16` — the second screen behind the PMMA | — | **✓** |
| the rest | **energy bands, counts, `uint16` each** | **12** | **10** |

- **Every field is an ACCUMULATOR reset on the second boundary.** Frame 127 carries the whole
  second, the difference of two neighbouring frames carries one frame, and a lost frame costs
  nothing because the next still holds the running total. **No frame is sent to close a second** —
  the second is already there.
- **Only what can be ADDED rides a frame.** A count, a maximum, a sum and band counts all add. The
  **mean** is that sum ÷ that count and the **median** is interpolated in the band crossing the
  50 % mark, both downstream and exact; the **dose is the same sum** × a calibration constant. A
  mean cannot be re-averaged over 128 frames and a median cannot be combined at all, so neither is
  sent. **Σ(bands) must equal the count** — the bands span the whole range, under- and over-range
  included, so that identity is an integrity check that costs nothing.
- **A `uint16` that passes 65 535 goes on from zero**, so the difference of two frames, taken modulo
  2¹⁶, stays right in a burst too.
- **No flags in the payload.** The frame header already carries a `status` byte, one code at the
  instant of the frame, and `6 CLIPPED` is exactly *a value hit its range* — which is what pile-up
  makes of a count. The codes are `../../../core/PROTOCOL.md` §1's.
- **The bands' upper edges, in keV**, are the same in every unit, constants of the image:

  | | |
  |---|---|
  | Photon, 12 | 45 · 70 · 105 · 160 · 265 · 420 · 550 · 850 · 1 250 · 2 000 · 3 000 · all above |
  | Positron, 10 | 65 · 110 · 185 · 310 · 520 · 860 · 1 450 · 2 400 · 4 000 · all above |

  The steps are even on a logarithmic scale, and Photon's edges are moved to lie between the lines
  of `SCINTILLATION.md`, so that no line is cut in two. Over 3 MeV there is no natural line, and
  over 4 MeV no beta: the top band is the muons', the captures' and a TGF's.
- **On Photon the two channels are ONE measurement, switched per event by its energy** — the SiPM's
  up to 2 700 keV, the PIN's from 2 900, a linear blend between (`FIRMWARE.md`, *The handover*). Two
  instruments with overlapping windows give one reading, not two series: the SiPM is the finer one
  to the end of its range, and the PIN, coarse under it, goes on where the SiPM has no more. The
  ratio of the two areas is measured on the events between 1 000 and 2 700 keV and watched against
  the persisted constant; a departure over 10 % is `HEALTH` DEGRADED, which is how a saturating
  channel reports itself without a second address.
- **On `Quark-Neutron/Positron` there is nothing to switch and no handover**: the board carries two
  charge-stage channels — the block's SiPM and the photomultiplier's anode — and no PIN at all. Its
  **25 mm plastic block** contains every beta in the band — Y-90's 2.28 MeV ranges 10.7 mm — and a
  contained Y-90 beta sits at **~2 % cell occupancy** against the ~30 % where the response bends, so
  there is nothing to hand over to (`../positron/HARDWARE.md`).
- **`Quark-Neutron/Positron` is ONE unit and one NUMBER**, `Positron`. The neutron channel has no
  energy to send — two screens, a threshold and two height windows give two counts, thermal and
  epithermal (`../neutron/HARDWARE.md`) — so it is four bytes of the record and not an address that
  would carry twenty-eight empty ones. **NodBus type 10 is reserved for `Neutron`**: a build that
  wants the channel on a NUMBER of its own takes type 10.
- **A build that wants a finer spectrum may take a SECOND NUMBER carrying bands alone**: 32 B of
  `uint16`, **16 more bands**, for 28 on Photon and 26 on Positron. It is not the base build and
  the firmware need not implement it — **the reason it is not default is the counting statistics,
  not the bytes**: at ~500 events/s a second spreads ~18 events over 28 bands, ±23 % Poisson,
  against ~42 and ±15 % over twelve. Finer bands earn their keep only integrated over minutes, and
  downstream can integrate twelve as well as twenty-eight, where a slot once spent is spent.
- **`List` stays, for calibration and commissioning only**: up to 16 particle energies `uint16` a
  frame in order of arrival, a ceiling of 2048 particles/s, the whole payload. The `MODE` register
  picks it.
- A TGF is counted in the same stream as ordinary particles — no special channel.
