# Power board — diagrams

Visual summary of [nets-and-testpoints.md](nets-and-testpoints.md). If a diagram and a
table disagree, **the tables win**: they record what was measured.

**Orientation used everywhere here:** component side up, with the **U/V/W edge at the bottom**
and A/B/C at the top. This is [the top photo](../../photos/2026-12-20_top_overview.jpg) rotated 90°
anticlockwise, and it's how the pins were counted.

Colour key: 🟥 HIN (high-side input) · 🟦 LIN (low-side input) · ⬛ GND · 🟧 +12 V ·
🟪 VBUS (raw battery) · ⬜ not connected / unknown

---

## 1. Physical layout (approximate)

```mermaid
block-beta
  columns 6
  bat["🔋 Battery + / −<br/>(red / black leads)"]:1
  A["Phase A pad<br/>U1A IR2101S<br/>D1A RS1M"]:1
  B["Phase B pad<br/>U1B IR2101S"]:1
  C["Phase C pad<br/>U1C IR2101S"]:1
  space:1
  fbABC["2×3 J4D<br/>A/B/C phase<br/>feedback"]:1

  shuntABC["Shunt loop<br/>(A/B/C side?)"]:1
  space:2
  J1D["J1D 2×4<br/>A/B/C gate drive"]:2
  bulk2["Bulk caps<br/>C5D / C6D"]:1

  nichicon["Nichicon<br/>2× 470 µF 63 V"]:1
  buck["U1D LM2596HVS-12<br/>33 µH · C100"]:2
  RN["RN1–RN4<br/>4× 10 kΩ ×4<br/>pull-downs"]:1
  space:2

  shuntUVW["Shunt loop R2D<br/>(U/V/W side?)"]:1
  J3D["J3D 2×4<br/>VBUS · 12 V · GND"]:1
  space:1
  J2D["J2D 2×4<br/>U/V/W gate drive"]:2
  bulk2b[" "]:1

  space:1
  U["Phase U pad<br/>U1U IR2101S<br/>D1U RS1M"]:1
  V["Phase V pad<br/>U1V IR2101S"]:1
  W["Phase W pad<br/>U1W IR2101S"]:1
  space:1
  fbUVW["2×3<br/>U/V/W phase<br/>feedback"]:1

  classDef phase fill:#fff3cd,stroke:#b8860b,color:#000
  classDef gate fill:#f8d7da,stroke:#c00,color:#000
  classDef power fill:#ffe0b2,stroke:#e65100,color:#000
  classDef bus fill:#e1bee7,stroke:#6a1b9a,color:#000
  classDef other fill:#eeeeee,stroke:#777,color:#000
  class A,B,C,U,V,W phase
  class J1D,J2D,RN gate
  class buck,J3D power
  class bat,nichicon,bulk2,shuntABC,shuntUVW bus
  class fbABC,fbUVW,bulk2b other
```

Positions are approximate, and the shunts' motor assignment is unconfirmed. The MOSFETs (not shown)
are on the underside, on the heatsink.

---

## 2. Signal and power flow

```mermaid
flowchart LR
  subgraph PWR["Power"]
    BAT(["Battery<br/>12S LiPo, ≤ 50.4 V"]) --> BUS[["VBUS<br/>bulk caps"]]
    BUS --> BUCK["U1D<br/>LM2596HVS-12"]
    BUCK --> V12[["+12 V rail"]]
  end

  subgraph CTRL["Our controller (MVP)"]
    MCU["MCU<br/>2 PWM: H + L<br/>with dead-time"] --> BUF["5 V buffer<br/>74AHCT125"]
  end

  subgraph HDR["Gate headers"]
    J1D["J1D<br/>A/B/C HIN+LIN"]
    J2D["J2D<br/>U/V/W HIN+LIN"]
  end

  subgraph DRV["6× IR2101S"]
    DA["A"]
    DB["B"]
    DC["C"]
    DU["U"]
    DV["V"]
    DW["W"]
  end

  subgraph BR["6 half-bridges (MOSFETs on heatsink)"]
    HA["A"]
    HB["B"]
    HC["C"]
    HU["U"]
    HV["V"]
    HW["W"]
  end

  BUF --> J1D & J2D
  J1D --> DA & DB & DC
  J2D --> DU & DV & DW
  V12 --> DRV
  V12 -.->|J3D 3,4| CTRL
  BUS -.->|J3D 1, sense via divider| MCU
  DA --> HA
  DB --> HB
  DC --> HC
  DU --> HU
  DV --> HV
  DW --> HW
  BUS --> BR
  BR --> OUT(["Phase pads<br/>MVP: all 6 tied → motor +<br/>motor − → battery −"])
  BR --> SH["Wire shunts<br/>→ GND"]
```

---

## 3. Header pinouts

J1D/J2D use **silkscreen numbering**, corrected on 2026-12-20. Pin 1 is the silkscreen circle, at the
**top-right** in this view. Odd pins run along the top row, even pins along the bottom, and pin 2
sits under pin 1. Each phase is an odd/even pair. The old IC-style labels are converted in
[nets-and-testpoints.md](nets-and-testpoints.md).

### J1D: A/B/C motor gate drive

```mermaid
block-beta
  columns 4
  j1p7["7 · A HIN"] j1p5["5 · B HIN"] j1p3["3 · SHUNT"] j1p1["1● · C HIN"]
  j1p8["8 · A LIN"] j1p6["6 · B LIN"] j1p4["4 · GND"] j1p2["2 · C LIN"]
  classDef hin fill:#f8d7da,stroke:#c00,color:#000
  classDef lin fill:#cfe2ff,stroke:#0a58ca,color:#000
  classDef gnd fill:#343a40,stroke:#000,color:#fff
  classDef shunt fill:#fff3cd,stroke:#b8860b,color:#000
  class j1p7,j1p5,j1p1 hin
  class j1p8,j1p6,j1p2 lin
  class j1p4 gnd
  class j1p3 shunt
```

### J2D: U/V/W motor gate drive (mirrored: top row is LIN)

```mermaid
block-beta
  columns 4
  j2p7["7 · U LIN"] j2p5["5 · V LIN"] j2p3["3 · GND"] j2p1["1● · W LIN"]
  j2p8["8 · U HIN"] j2p6["6 · V HIN"] j2p4["4 · SHUNT"] j2p2["2 · W HIN"]
  classDef hin fill:#f8d7da,stroke:#c00,color:#000
  classDef lin fill:#cfe2ff,stroke:#0a58ca,color:#000
  classDef gnd fill:#343a40,stroke:#000,color:#fff
  classDef shunt fill:#fff3cd,stroke:#b8860b,color:#000
  class j2p8,j2p6,j2p2 hin
  class j2p7,j2p5,j2p1 lin
  class j2p3 gnd
  class j2p4 shunt
```

● = silkscreen pin-1 circle.

**SHUNT** = low-side shunt current sense for that motor bridge (J1D-3, J2D-4). Traced by Kurt
with the header housings removed (2026-12-20). It beeps to GND because it sits across a ~mΩ
shunt. **Never connect it to GND or MCU ground:** the header trace would then carry part of
the motor current. True GND is J1D-4 and J2D-3, or J3D 5–8.

### J3D: power

```mermaid
block-beta
  columns 4
  j3p1["1 · VBUS ⚠"] j3p2["2 · NC?"] j3p3["3 · +12 V"] j3p4["4 · +12 V"]
  j3p8["8 · GND"] j3p7["7 · GND"] j3p6["6 · GND"] j3p5["5 · GND"]
  classDef v12 fill:#ffe0b2,stroke:#e65100,color:#000
  classDef vbus fill:#e1bee7,stroke:#6a1b9a,color:#000
  classDef gnd fill:#343a40,stroke:#000,color:#fff
  classDef nc fill:#eeeeee,stroke:#999,color:#000
  class j3p3,j3p4 v12
  class j3p1 vbus
  class j3p5,j3p6,j3p7,j3p8 gnd
  class j3p2 nc
```

⚠ **J3D pin 1 is raw battery voltage** (up to 50.4 V on 12S), right next to the 12 V pins.
It must never reach an MCU pin directly.

> J3D is still labelled with the old scheme (pin 1 = top-left, counted by Kurt). Its pads
> haven't been checked against a silkscreen pin-1 marker yet, so its **numbers** are
> unconfirmed. The **positions** shown here are as measured. The VBUS pin is the top-left one in this view.

---

## 4. IR2101S orientation on the board

The driver chips aren't all the same way round. **Find pins by the pin-1 dot.**

```mermaid
block-beta
  columns 9
  t1["A / B / C"]:1 a8["8 VB"] a7["7 HO"] a6["6 VS"] a5["5 LO"] space:1 u4["4 COM"] u3["3 LIN"] u2["2 HIN"]
  t2["(dot bottom-left)"]:1 a1["1● VCC"] a2["2 HIN"] a3["3 LIN"] a4["4 COM"] space:1 u5["5 LO"] u6["6 VS"] u7["7 HO"]
  classDef hin fill:#f8d7da,stroke:#c00,color:#000
  classDef lin fill:#cfe2ff,stroke:#0a58ca,color:#000
  classDef gnd fill:#343a40,stroke:#000,color:#fff
  classDef lbl fill:#ffffff,stroke:#ffffff,color:#000
  class a2,u2 hin
  class a3,u3 lin
  class a4,u4 gnd
  class t1,t2 lbl
```

| Driver | Pin-1 dot (U/V/W edge at bottom) | Logic pins (1–4) face | Confirmed by |
|---|---|---|---|
| A, B, C | bottom-left, text upright | the bottom edge, toward J1D | A: the bottom-right corner (pin 4) beeps to GND |
| U, V, W | **top-right**, text upside down | the top edge, toward J2D | U: the top-left corner (pin 4) beeps to GND |

(The right half of the block above is the U/V/W chip: top row 4-3-2-1●, bottom row 5-6-7-8.)

---

## 5. MVP wiring (option B: high-side drive, all 6 half-bridges in parallel)

```mermaid
flowchart LR
  MCU["Arduino Nano<br/>(5 V, no buffer)"] -->|D11: HIN<br/>DRIVE 80 %| HIN["HIN group<br/>J1D 1, 5, 7<br/>J2D 2, 6, 8"]
  MCU -->|D3: LIN<br/>freewheel, complement| LIN["LIN group<br/>J1D 2, 6, 8<br/>J2D 1, 5, 7"]
  GND["GND<br/>J3D 5–8"] --- MCU
  V12["+12 V<br/>J3D 3, 4"] -->|VIN bench / 5 V buck later| MCU
  HIN --> BRIDGE["6 half-bridges"]
  LIN --> BRIDGE
  POS["battery +<br/>via fuse + e-stop"] --> BRIDGE
  BRIDGE --> PH["U V W A B C<br/>tied together"]
  PH --> CB["DC breaker<br/>Deta 6665-20B<br/>20 A 2P"]
  CB -->|motor +| M(("Ryobi 36 V<br/>motor"))
  M -->|motor −, heavy wire| NEG["battery −"]

  classDef hin fill:#f8d7da,stroke:#c00,color:#000
  classDef lin fill:#cfe2ff,stroke:#0a58ca,color:#000
  classDef pwr fill:#ffe0b2,stroke:#e65100,color:#000
  classDef vbus fill:#e1bee7,stroke:#6a1b9a,color:#000
  class HIN hin
  class LIN lin
  class V12 pwr
  class POS vbus
```

Fixed **HIN (drive)** duty: 80 % on the bench firmware, with a 10 s soft-start ramp. LIN fills the
off-time, minus a 2 µs dead time on each side. **Never drive the HIN and LIN groups high at the
same time.** It starts at power-up (no enable input). When off, both motor leads sit at battery −.
See [design-notes.md](../design-notes.md) for the rules.
