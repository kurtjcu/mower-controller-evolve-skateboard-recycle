# Design notes — BLDC bridge → brushed DC driver

Working notes on the approach. Options stay open until recon gives us evidence.

## Electrical idea

A brushed DC motor sits between two half-bridge outputs (phases A and B):

```
        VBUS                VBUS
         |                   |
       [HA]                [HB]
         |----(  M  )--------|
       [LA]                [LB]
         |                   |
        GND                 GND
```

| State | HA | LA | HB | LB | Result |
|---|---|---|---|---|---|
| Forward drive | PWM | !PWM | off | on | current A→B |
| Reverse drive | off | on | PWM | !PWM | current B→A |
| Brake | off | on | off | on | motor shorted through low sides |
| Coast | off | off | off | off | freewheel through body diodes |

Phase C is spare. It could be paralleled with A or B for extra current
(only if the driver allows synchronised switching), or left unused.

If the mower only ever runs one direction, a single half-bridge (motor
between the phase output and VBUS or GND) is enough.

## Control options

1. **Keep the original MCU, reflash it** — only viable if the MCU is a common
   part with an open debug port (e.g. an STM32 with SWD exposed). Simplest wiring.
2. **Replace the MCU's role** — isolate or remove the original MCU and drive the
   gate-driver inputs from our own board. Requires the gate-driver pin map
   ([nets-and-testpoints.md](recon/nets-and-testpoints.md)).
3. **Use only the MOSFETs** — bypass the on-board gate drive with our own
   driver. Last resort; most rework.

## Decision log

| Date | Decision | Evidence | Notebook entry |
|---|---|---|---|
| | | | |
