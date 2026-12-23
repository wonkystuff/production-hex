# WonkyStuff module firmware

This archive contains Intel HEX firmware for WonkyStuff modules. Match both
the module and the processor to your hardware before programming. For example,
`mcc-4_ATtiny412_v2.6.0.hex` is version 2.6.0 for the mcc/4 with an ATtiny412.

## MIDI firmware updates

| Module | Processor | Firmware |
| --- | --- | --- |
| pa/4 | ATtiny1616 | [v1.1.0](pa4_ATtiny1616_v1.1.0.hex) |
| mcc/4 | ATtiny412 | [v2.6.0](mcc-4_ATtiny412_v2.6.0.hex) |
| mco/1 | ATtiny412 | [v3.2.0](mco-1_ATtiny412_v3.2.0.hex) · [Check the clock fuse](#mco1-clock-fuse) |
| mco/1b | ATtiny814 | [v1.2.0](mco-1b_ATtiny814_v1.2.0.hex) |
| mtr/8 | ATtiny412 | [v2.1.0](mtr-8_ATtiny412_v2.1.0.hex) |
| playa | ATtiny3217 | [v1.2.0](playa_ATtiny3217_v1.2.0.hex) |

### mcc/4 v2.6.0

Version 2.6.0 adds SysEx selection of **Pitch Bend Mode**. Output a follows
the pitch wheel and outputs b–d follow CC1–3. In Note Mode the wheel
continues to bend the note on output d.

Send one of these complete SysEx messages in hex to switch modes without
changing the saved configuration.

| Mode | Message |
| --- | --- |
| CC Mode | `F0 00 22 13 00 05 01 00 bb F7` |
| Note Mode | `F0 00 22 13 00 05 01 01 F7` |
| Pitch Bend Mode | `F0 00 22 13 00 05 01 02 F7` |

Replace `bb` with the first controller number from `01` to `7C` (1–124
decimal). For example, `0A` selects CC10–13. In Pitch Bend Mode, send
`E0 00 40` to set output a to the centre position after switching.

Each selection clears held notes, cancels any trigger, centres pitch bend
and zeros all four outputs, even when reselecting the current mode.
It also ends Learn. To make a change permanent, use Learn and Save on the
module. A long press alone saves the locally learned mode. Power cycling
restores the saved settings.

The previous [v2.5.0](mcc-4_ATtiny412_v2.5.0.hex) and
[v2.4.0](mcc-4_ATtiny412_v2.4.0.hex) images remain available.

### pa/4 v1.1.0

PA/4 now switches outputs during the MIDI stop bit for more reliable
routing during sustained traffic. Retriggers reuse the assigned voice,
and unmatched releases leave other assignments intact. All Sound Off
(CC 120) and All Notes Off (CC 123) clear assignments. After a receive
error, PA/4 clears assignments and queues All Notes Off on the last
known channel, if available.

A short button press cycles modes. To select a mode over MIDI, send
`F0 00 22 13 00 04 01 mm F7` (hex). Use `00` for UNISON, `01` for LOWEST,
`02` for NEXT or `03` for PROF. Held assignments stay in place. A long
press saves the selection. Otherwise, power cycling recalls the saved mode.

PA/4 forwards the command to all outputs, so chained PA/4 units can
respond too. Avoid sending it to [v1.0.0](pa4_ATtiny1616_v1.0.0.hex)
units, which can interpret SysEx data as notes.

### mcc/4 v2.4.0, mco/1 v3.2.0 and mco/1b v1.2.0

All Notes Off (CC 123) releases held notes, lowers gate and trigger, and
cancels any pending gate pulse on all three modules.

- **mcc/4** applies All Notes Off in Note Mode and keeps the last pitch
  and velocity. In CC Mode, CC 123 is still available for mapping.
- **mco/1 and mco/1b** now play all 128 MIDI notes. Notes outside 1–105
  move by whole octaves into range. For example, 0 plays as 12 and 106
  plays as 94. Note Off still uses the original key number.
- Both oscillators stop at their pitch limits when bending or modulating
  a note. To set the bend range, send CC 101 and CC 100 both with value 0,
  then CC 6 with the range in semitones. At power-up, CC 6 alone leaves
  the range unchanged.
- **mco/1b** keeps the original note numbers when forwarding MIDI in
  poly-chain mode. CC 123 frees the local voice for the next note.

### Earlier MIDI fixes included in these downloads

All five modules preserve queued MIDI bytes if another byte arrives
when the receive buffer is full. Previously, a write at the end of the
buffer could make all 31 waiting bytes disappear.

The mco/1 and mco/1b also restore the correct held note and velocity
when overlapping keys are released. In poly-chain mode the mco/1b
preserves System Exclusive data and real-time messages such as MIDI Clock
even when a clock tick arrives between the pitch and velocity bytes.

The current mcc/4 firmware also includes the changes below.

## mcc/4 v2.2.0

[Download mcc/4 v2.2.0 for ATtiny412](mcc-4_ATtiny412_v2.2.0.hex)

- Fixed a lockup in Note Mode that could occur when playing chords or rapidly overlapping notes.
- Releasing a note now restores the most recently played key still held, with its original velocity.
- All 128 MIDI notes now work in Note Mode. Notes 24–72 cover 0–4 V at
  1 V/octave with pitch bend centred. Notes outside that range move by whole
  octaves until they fit. For example, 23 plays as 35 and 73 plays as 61.
  Keys that produce the same pitch can still be released independently.
- The Learn button now filters switch bounce and saves while held. The MIDI
  parser also handles interrupted messages and System Exclusive data more reliably.

### Selecting and saving a mode

1. Tap and release Learn. Send one of the following within four seconds.
   If the window expires, the current settings stay active.
   - **CC Mode** — send a CC from 1 to 124 to select four consecutive
     controllers starting with that number.
   - **Pitch Bend Mode** — move the pitch wheel. Output a follows the
     wheel and outputs b–d follow CC1–3.
   - **Note Mode** — play a note. Outputs a–d provide gate, trigger,
     velocity CV and note CV.
2. In Note Mode, send CC 68 with value 127 for legato or 0 for a brief
   gate retrigger on each new note.
3. To keep the settings after power-off, hold Learn until the LED goes out
   (about four seconds), then release. The module saves once during the hold.

## Programming

Download the raw `.hex` file and keep its original filename. Use the
programming interface for your module (UPDI or ICSP).

### MCO/1 clock fuse

**Original MCO/1 (ATtiny412) only.** Do not use this procedure for the
MCO/1b or other modules with the same processor.

MCO/1 versions 3.0.0 through 3.2.0 require a 20 MHz oscillator. The earlier
1.x and 2.x files here expect 16 MHz. Uploading the HEX alone leaves the
clock fuse unchanged. If MIDI stops working after upgrading to v3, check
the oscillator setting before reflashing.

With [AVRDUDE](https://github.com/avrdudes/avrdude) and Serial UPDI,
replace `PORT` with your programmer's serial port. First read the
oscillator fuse (OSCCFG).

```sh
avrdude -p t412 -c serialupdi -P PORT -U fuse2:r:-:h
```

- **`0x2` (20 MHz)** is already correct for v3. No change is needed.
- **`0x1` (16 MHz)** needs the command below for v3.
- For any other value or a read error, stop and check before writing.

Only if you read `0x1` and are using v3, set the oscillator to 20 MHz.

```sh
avrdude -p t412 -c serialupdi -P PORT -U fuse2:w:0x02:m
```

This writes only fuse 2. Check that AVRDUDE verifies the write, then
power-cycle the module and try MIDI again. If v3 is already installed,
there is no need to upload the HEX again. Returning to a 1.x or 2.x
image also requires restoring the 16 MHz setting.

### Serial UPDI example for mcc/4

Use [AVRDUDE](https://github.com/avrdudes/avrdude) with support for
`serialupdi` and the ATtiny412. Connect the programmer to the module.
From the directory containing the HEX file, replace `PORT` with your
programmer's serial port. The first command checks communication. The
second writes the firmware and verifies it.

```sh
avrdude -p t412 -c serialupdi -P PORT -n
avrdude -p t412 -c serialupdi -P PORT -U flash:w:mcc-4_ATtiny412_v2.6.0.hex:i
```

Check that verification succeeds before disconnecting the programmer.

### Included UPDI helper

With AVRDUDE on your PATH, the two-argument form selects the ATtiny part
from the original filename and uses Serial UPDI.

```sh
./progUpdi.sh PORT mcc-4_ATtiny412_v2.6.0.hex
```

If you have megaTinyCore installed through the Arduino IDE, you can also
use the included [progUpdi.sh](progUpdi.sh) and [progUpdi.py](progUpdi.py).
Run the wrapper from the repository directory with the Arduino packages
directory, serial port and HEX filename. For example, on macOS:

```sh
bash progUpdi.sh ~/Library/Arduino15 /dev/cu.usbserial-21130 mcc-4_ATtiny412_v2.6.0.hex
```

The helper reads the processor name from the filename. For ICSP modules,
use your ICSP programmer's instructions for the target processor.

## Checking downloads

Compare your file's SHA-256 digest with [SHA256SUMS](SHA256SUMS).
For example, on macOS run `shasum -a 256 mcc-4_ATtiny412_v2.6.0.hex`.

When preparing a release, stage the chosen HEX and README together.
Run `python3 checksums.py --write`, stage `SHA256SUMS`, then run
`python3 checksums.py`. The check uses the Git index so local development
images stay outside the manifest.

## Earlier updates

- 2023/12/10 - Initial commit of all MIDI hex files
- 2023/12/10 - Corrected Note Mode on mcc/4 (v1.1.1)
- 2023/12/11 - Added ATTiny85 and ATTiny25-based firmware
- 2024/03/10 - updated all MIDI modules with improved state machine (note on/off processing was faulty in the case of running status).
- 2024/03/23 - Version 1.3.0 of mb/1 — improved system-exclusive handling and other small improvements
- 2024/03/24 - Added hacky script to program UPDI devices.
  - Usage: "python3 prog.py <hex-name> <serial-port>" where hex name is one of the files in this directory and serial port is where your updi-programmer is attached. Only 'tested' on MacOS.
  - Needs the arduino 'MegaTinyCore' package installed.
- 2024/03/25 - added wrapper shell script which sorts out paths to the megaTinyCore package and its embedded python installation. An attempt to be cross-platform
  - Usage : `./progUpdi.sh <Arduino package directory> <serial port> <hex file>`
    - e.g. (on MacOS) `./progUpdi.sh ~/Library/Arduino15 /dev/cu.usbserial-21130 mdiv_ATtiny412_v1.1.0.hex`
- 2024/03/26 - Version 1.2.0 of mdiv — improved system-exclusive handling and other small improvements
- 2024/04/01 - Big update to mco/1 firmware:
  - Preset waveforms added - 32 combinations mapped across the 128 program numbers
  - Velocity-sensitivity added - output amplitude can be affected by note-on velocity, depending upon sensitivity setting
  - MIDI CC implementation improved in line with implementation proposal by S. Luke, myself and Mathias Brüssel
    - CC 4  - Sawtooth amplitude;
    - CC 5  - Square/pulse amplitude;
    - CC 65 - Pulse width;
    - CC 66 - PWM amount;
    - CC 67 - Sub oscillator amplitude;
    - CC 69 - Noise amplitude;
    - CC 37 - LFO rate;
    - CC 36 - Velocity sensitivity
  - Legato CC implemented - normal mode retriggers GATE for each new note, Legato mode does not
  - Mod wheel adds pitch modulation from LFO
  - Last selected preset and Legato-state are preserved across power cycles (automatically saved 8 seconds after the last update)
  - Increased base sample rate to 60kHz from 40kHz to reduce some aliasing (oscillators still create aliasing)
  - Miscellaneous code tidying
- 2024/10/19 - Addition of mco-1b; drumplayer (aka 'playa' module) hex files; update of other MIDI code to use new MIDI library
- 2025/09/11 - multiple updates:
  - Updated mco* hex files as they have been reported as not working correctly (sorry about that).
  - Added hex files for pa/4, env4 and umdx modules
- 2026/04/27 - Updated mcc/4 firmware (mcc-4_ATtiny412_v2.1.0.hex):
  -  Note Mode now supports legato. Default is that the gate signal drops for 5ms on each new note. MIDI CC 68 is used to enable/disable this.
