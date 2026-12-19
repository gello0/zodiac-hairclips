# Sagittarius star hair clip  (`sagittarius-robu`)

Hand-solder version with 0805 parts from Robu and Evelta (India). Any PCB fab works.

![front](hardware/sagittarius/fab/preview-front.png) ![back](hardware/sagittarius/fab/preview-back.png)

8 warm-white LEDs laid out as Sagittarius. They are driven by an ATtiny412 and
powered by a CR2032 coin cell. When off, the clip sleeps at well under 1 µA.
The other boards are on their own branches; see `main`.

## Button

| Press | Does |
|---|---|
| Hold | brightness sweeps dim ↔ bright; let go to keep it |
| 1 tap | next effect |
| 2 taps | previous effect |
| 3 taps | 2-hour auto-off on/off (Kaus Australis blinks 2× on, 1× off) |
| 4 taps | off (deep sleep); any press wakes it |

The effects, in order:
1. **Twinkle**
2. **Steady**
3. **Breathe**
4. **Shooting star**: runs D1 → D8
5. **Heartbeat**: Kaus Australis beats

Brightness, effect and timer survive a battery swap.

## Files

| Path | What it is |
|---|---|
| `hardware/sagittarius/sagittarius-clip.kicad_pro` | KiCad project (open this) |
| `hardware/sagittarius/fab/sagittarius-clip-gerbers.zip` | Upload this to the PCB maker |
| `hardware/sagittarius/fab/sagittarius-clip-BOM.csv` | Bill of materials |
| `hardware/sagittarius/sagittarius-clip-ibom.html` | Interactive BOM: open in a browser while soldering |
| `hardware/sagittarius/fab/sagittarius-clip-schematic.pdf` | Schematic |
| `hardware/sagittarius/led_map.json` | Which LED is which star |
| `firmware/sagittarius_twinkle/` | Firmware (ATtiny412, megaTinyCore) |
| `firmware/updi_bridge_esp32s3/` | Use an ESP32-S3 board as the programmer |

## Parts

| Ref | Part | Where |
|---|---|---|
| U1 | ATtiny412-SSN, SOIC-8 | Robu R194840 |
| D1-D8 | XL-2012WWC-DS warm-white LED, 0805 | Robu R199160 |
| R1-R4 | 47 Ω, 0805 | Robu R189290 |
| R5 | 470 Ω, 0805 (programming resistor) | Robu R135914 |
| C1 | 100 nF, 0805 | Robu 595344 |
| SW1 | SHOUHAN TS342A2P-WZ button | Evelta 336-TS342A2P-WZ |
| BT1 | MYOUNG MY-2032-10 CR2032 holder | Evelta 333-MY-2032-10 |

Order lists: `parts/order-robu.csv` and `parts/order-evelta-quick-order.csv`
(both cover Sagittarius and Capricorn); full BOM with links in
`parts/combined-BOM-sagittarius-capricorn.csv`.

PCB settings:
- 2 layers, 1.6 mm (1.2 mm is a little lighter in hair)
- any solder-mask colour
- HASL or ENIG (ENIG is nicer for the coin-cell contact)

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

Upload `firmware/sagittarius_twinkle` with **Sketch → Upload Using Programmer**.

No USB-serial adapter? Flash `firmware/updi_bridge_esp32s3` to any ESP32-S3 board
with native USB, then use its GPIO15 as TX and GPIO16 as RX.
