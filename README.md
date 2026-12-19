# Scorpio star hair clip  (`scorpio-jlcpcb`)

PCB made by JLCPCB, hand-soldered with parts from Reichelt (Germany).

![front](hardware/scorpio/fab/preview-front.png) ![back](hardware/scorpio/fab/preview-back.png)

12 warm-white LEDs laid out as Scorpio. They are driven by an ATtiny412 and
powered by a CR2032 coin cell. When off, the clip sleeps at well under 1 µA.
The other boards are on their own branches; see `main`.

## Button

| Press | Does |
|---|---|
| Hold | brightness sweeps dim ↔ bright; let go to keep it |
| 1 tap | next effect |
| 2 taps | previous effect |
| 3 taps | 2-hour auto-off on/off (Antares blinks 2× on, 1× off) |
| 4 taps | off (deep sleep); any press wakes it |

The effects, in order:
1. **Twinkle**
2. **Steady**
3. **Breathe**
4. **Shooting star**: runs D1 → D12
5. **Heartbeat**: Antares beats

Brightness, effect and timer survive a battery swap.

## Files

| Path | What it is |
|---|---|
| `hardware/scorpio/scorpio-clip.kicad_pro` | KiCad project (open this) |
| `hardware/scorpio/fab/scorpio-clip-gerbers.zip` | Upload this to the PCB maker |
| `hardware/scorpio/fab/scorpio-clip-BOM.csv` | Bill of materials |
| `hardware/scorpio/fab/scorpio-clip-ibom.html` | Interactive BOM: open in a browser while soldering |
| `hardware/scorpio/fab/scorpio-clip-schematic.pdf` | Schematic |
| `hardware/scorpio/led_map.json` | Which LED is which star |
| `firmware/scorpio_twinkle/` | Firmware (ATtiny412, megaTinyCore) |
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

## Extras

- `firmware/scorpio_led_test/`: lights all 12 LEDs, then each one alone (D1 to D12),
  to find bad solder joints. If every LED on one charlieplex line stays dark, check
  that line's 47 Ω resistor and ATtiny pin.
- `hardware/scorpio/fab/placement/scorpio-L2-probe-points.png`: where to probe
  line L2 with a multimeter.
- LED polarity: the cathode is the pad next to the silkscreen bracket. With
  SCORPIO readable, every cathode is on the left, except D8 (vertical, cathode down).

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

Upload `firmware/scorpio_twinkle` with **Sketch → Upload Using Programmer**.

No USB-serial adapter? Flash `firmware/updi_bridge_esp32s3` to any ESP32-S3 board
with native USB, then use its GPIO15 as TX and GPIO16 as RX.
