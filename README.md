# Capricorn star hair clip  (`capricorn-jlcpcb`)

PCB made by JLCPCB, hand-soldered with parts from Reichelt (Germany).

![front](hardware/capricorn/fab/preview-front.png) ![back](hardware/capricorn/fab/preview-back.png)

8 warm-white LEDs laid out as Capricorn. They are driven by an ATtiny412 and
powered by a CR2032 coin cell. When off, the clip sleeps at well under 1 µA.
The other boards are on their own branches; see `main`.

## Button

| Press | Does |
|---|---|
| Hold | brightness sweeps dim ↔ bright; let go to keep it |
| 1 tap | next effect |
| 2 taps | previous effect |
| 3 taps | 2-hour auto-off on/off (Deneb Algedi blinks 2× on, 1× off) |
| 4 taps | off (deep sleep); any press wakes it |

The effects, in order:
1. **Twinkle**
2. **Steady**
3. **Breathe**
4. **Shooting star**: runs D1 → D8
5. **Heartbeat**: Deneb Algedi beats

Brightness, effect and timer survive a battery swap.

## Files

| Path | What it is |
|---|---|
| `hardware/capricorn/capricorn-clip.kicad_pro` | KiCad project (open this) |
| `hardware/capricorn/fab/capricorn-clip-gerbers.zip` | Upload this to the PCB maker |
| `hardware/capricorn/fab/capricorn-clip-BOM.csv` | Bill of materials |
| `hardware/capricorn/fab/capricorn-clip-ibom.html` | Interactive BOM: open in a browser while soldering |
| `hardware/capricorn/fab/capricorn-clip-schematic.pdf` | Schematic |
| `hardware/capricorn/led_map.json` | Which LED is which star |
| `firmware/capricorn_twinkle/` | Firmware (ATtiny412, megaTinyCore) |
| `firmware/updi_bridge_esp32s3/` | Use an ESP32-S3 board as the programmer |

## Parts

| Ref | Part | Reichelt # |
|---|---|---|
| U1 | ATtiny412-SSN, SOIC-8 | ATTINY412-SSN |
| D | Warm-white LED, 0603 | LED LL 0603 WW |
| R1-R4 | 47 Ω, 0805 | SMD-0805 47,0 |
| R5 | 470 Ω, 0805 (programming resistor) | SMD-0805 470 |
| C1 | 100 nF, 0805 | CL21B104KBCNNNC |
| SW1 | Omron B3S-1000P tactile button | OMR B3S-1000P |
| BT1 | Keystone CR2032 SMD holder | KZH 20SMD |

`parts/order-reichelt-v2-5x.csv` is the order list for 5 Scorpio + 5 Capricorn
(Scorpio and Capricorn use exactly the same parts).

PCB settings:
- 2 layers, 1.6 mm (1.2 mm is a little lighter in hair)
- any solder-mask colour
- HASL or ENIG (ENIG is nicer for the coin-cell contact)

LED polarity: the cathode is the pad next to the silkscreen bracket. With
CAPRICORN readable, every cathode is on the left.

## Flashing

You need Arduino IDE (or arduino-cli) with [megaTinyCore](https://github.com/SpenceKonde/megaTinyCore).
Use these settings:
- Board: ATtiny412/402/212/202
- Chip: ATtiny412
- Clock: 5 MHz internal
- BOD: disabled
- Programmer: SerialUPDI 57600

Take the coin cell out first. Then connect your programmer to the clip:
- 3.3 V to the VCC pad
- GND to the GND pad
- adapter TX to the clip's TX pad
- adapter RX to the clip's RX pad

Upload `firmware/capricorn_twinkle` with **Sketch → Upload Using Programmer**.

No USB-serial adapter? Flash `firmware/updi_bridge_esp32s3` to any ESP32-S3 board
with native USB, then use its GPIO15 as TX and GPIO16 as RX.
