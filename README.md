# Zodiac star hair clips

56 mm star-shaped circuit boards worn as hair clips. Warm-white LEDs are laid
out as a zodiac constellation and twinkle softly. Each clip has an ATtiny412,
one push button and a CR2032 coin cell, and sleeps at well under 1 µA when off.

## Boards: one branch each

| Branch | Sign | Stars | PCB | Parts |
|---|---|---|---|---|
| [`scorpio-jlcpcb`](../../tree/scorpio-jlcpcb) | Scorpio | 12 | JLCPCB | 0603 LEDs, 0805 passives, Omron B3S-1000P button, Keystone holder (Reichelt, Germany) |
| [`capricorn-jlcpcb`](../../tree/capricorn-jlcpcb) | Capricorn | 8 | JLCPCB | same parts as Scorpio (Reichelt) |
| [`capricorn-robu`](../../tree/capricorn-robu) | Capricorn | 8 | any fab | 0805 parts, SHOUHAN button, MYOUNG holder (Robu / Evelta, India) |
| [`sagittarius-robu`](../../tree/sagittarius-robu) | Sagittarius | 8 | any fab | 0805 parts (Robu / Evelta, India) |

Each branch has that board's KiCad project, Gerbers, BOM, interactive BOM,
order list and firmware. This `main` branch holds what they share.

## Button (same firmware on every board)

| Press | Does |
|---|---|
| Hold | brightness sweeps dim ↔ bright; let go to keep it |
| 1 tap | next effect |
| 2 taps | previous effect |
| 3 taps | 2-hour auto-off on/off (the brightest star blinks 2× on, 1× off) |
| 4 taps | off (deep sleep); any press wakes it |

Effects: **Twinkle**, **Steady**, **Breathe**, **Shooting star** (runs along the
figure) and **Heartbeat** (the brightest star beats: Antares, Deneb Algedi or
Kaus Australis). Brightness, effect and timer are saved in EEPROM.

## Circuit

- ATtiny412 at 5 MHz internal, BOD off, so it runs down to 1.8 V.
- LEDs charlieplexed on 4 lines: PA6, PA7, PA1, PA2, each through 47 Ω.
- Button on PA3 to GND, using the internal pull-up.
- UPDI on PA0: the RX pad connects directly, the TX pad through 470 Ω.

## What's here

| Path | What it is |
|---|---|
| `tools/signs.py` | Star positions and settings for every sign |
| `tools/build.py` | Rebuilds a board, its BOMs and its firmware (run with KiCad's Python) |
| `tools/twinkle_template.ino` | The firmware source; `build.py` fills in each sign's star table |
| `hardware/lib/clip.pretty/` | Custom footprints (button, coin-cell holder) |
| `firmware/updi_bridge_esp32s3/` | Turns an ESP32-S3 board into a SerialUPDI programmer |
| `hardware/hair-slide/` | 3D-printed hair slide that glues to the back of a clip |
| `hardware/clip-case/` | 3D-printed gift case for one clip, with a lid per sign |

## 3D-printed parts

All three boards share one outline, so these parts fit every clip. Each part
comes as STL (for printing), STEP (for CAD) and `.sc` (the SolidCraft source).

**Hair slide** (`hair-slide.stl`, 56.5 × 7 × 11.8 mm): print in PETG, lying on
its side so the layers run round the bend, 100% infill, no supports. Glue its
two feet to the side arms just above the battery holder's tabs with 2-part
epoxy; the bar bridges over the holder, so the cell can still be changed.

**Case** (74 × 80 × 22 mm closed): print `clip-case.stl` (the tray) plus the
lid for the sign, `clip-case-lid-scorpio.stl`, `-capricorn` or `-sagittarius`.
The lid has the constellation and name engraved and snaps on with a click.
Print the lid top-face-down and the tray pockets-up, no supports. The clip
lies face up in the star pocket with its hair slide underneath, and two spare
CR2032 cells sit in the round pockets below it. Each pocket has a bevelled rim
and a notch that goes 1.5 mm below the cell, so a fingertip slides under the
edge and flips it out.

The star pocket has small notches beside the button and the lid has 0.6 mm
recesses above it, so the tallest button (Omron B3S-1000P, 4.3 mm, on the
v2 boards) still has about 0.9 mm of room with the lid shut. The slot for the
hair slide leaves 1.5 mm each side and 4.5 mm at the ends for your fingers.

Made for a 0.4 mm nozzle at 0.2 mm layers: walls are 1.8 mm or more, the
snap ridge and groove leave 0.15 mm of clearance, outside edges are 45°
chamfers instead of rounds so nothing overhangs, and the engraving is 0.8 mm
deep with lines at least 0.8 mm wide so it survives the first layers on the
bed.

![Closed cases for all three signs](hardware/clip-case/case-closed-all.png)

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

Upload with **Sketch → Upload Using Programmer**.

No USB-serial adapter? Any ESP32-S3 board with native USB can act as one:
flash `firmware/updi_bridge_esp32s3` to it and use its GPIO15 (TX) and GPIO16 (RX).
