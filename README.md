<p align="center">
  <img src=".github/assets/banner.svg" width="100%" alt="fixin simulators. A software car for testing fixin without leaving the desk. Python, OBD-II, ELM327, CAN.">
</p>

<p align="center">
  <img alt="Python 3.11 or later" src="https://img.shields.io/badge/Python-3.11%2B-3E48DA?style=flat-square&logo=python&logoColor=white">
  <img alt="Standard library only" src="https://img.shields.io/badge/dependencies-standard%20library%20only-3E48DA?style=flat-square">
  <img alt="Runs on Mac, Windows, Linux and Raspberry Pi" src="https://img.shields.io/badge/runs%20on-Mac%20%C2%B7%20Windows%20%C2%B7%20Linux%20%C2%B7%20Pi-3E48DA?style=flat-square">
  <img alt="Internal developer tool" src="https://img.shields.io/badge/developer%20tool-internal-24292F?style=flat-square">
</p>

fixin can read live engine data and trouble codes from a car through an OBD-II reader. Testing that used to mean a driveway, a running engine and a laptop on the passenger seat. **The fixin simulator is a software car instead.** It runs on a laptop or a Raspberry Pi, answers like a real engine computer, and shows every request the app makes on a control page in the browser.

> [!NOTE]
> This is a presentation repo. The simulator is an internal tool and its source code is private. This page describes what it does and how it's built.

## What it does

- **Plays a real car.** Four built-in cars (a BMW 3 Series in early and late versions, and two generations of Audi A4), or a profile recorded from a real car.
- **Behaves like an engine computer.** Idle speed follows warm-up, RPM follows road speed through the gear ratios, and the oxygen sensors switch rich and lean at about the rate a real one does. Switch on a fault, such as a stuck thermostat or a vacuum leak, and the live data changes the way it would on the car.
- **Sets trouble codes on a real schedule.** A fault's code goes pending first, then stored with the check-engine light, then permanent. Clearing codes keeps the permanent ones and resets the readiness monitors, as a real car does, and a fault that's still there sets its code again.
- **Looks like a real reader.** The computer's own Bluetooth can pose as a Bluetooth LE OBD-II reader, in the layouts four common readers use. It also answers over Wi-Fi like a cheap Wi-Fi reader, on a serial port, or on a real CAN bus through a Raspberry Pi with an OBD-II socket wired to it.
- **Shows its work.** The control page switches the ignition, sets speed and faults, adds or clears codes, and keeps a live log of every request and answer.
- **Copies a real car.** A recorder reads a car through any ELM327-type reader and saves what it finds as a new profile. It can only send read-only requests.

## How it fits together

<p align="center">
  <img src=".github/assets/architecture.svg" width="100%" alt="Architecture diagram. What connects: a fixin app or scan tool, a real OBD-II reader, and your browser. Front ends: reader emulation (ELM327 over Bluetooth LE, Wi-Fi or a serial port), a CAN responder (ISO-TP on a real CAN bus), and the control page. The car: a protocol layer feeds a car model with engine physics, faults and the trouble-code lifecycle, loaded from a built-in or recorded car profile.">
</p>

Every front end talks to the same car model, so a fault switched on in the browser shows up at once on Bluetooth, Wi-Fi, serial and CAN.

## What the simulated car speaks

| Layer | What's simulated |
| --- | --- |
| **OBD-II (SAE J1979)** | Live data (52 PIDs), with the "supported PIDs" bitmaps; stored, pending and permanent trouble codes; clearing codes; readiness monitors; vehicle information such as the VIN |
| **Transport** | ISO-TP (ISO 15765-2) on CAN, with real flow control; K-line message framing for older cars |
| **Reader** | ELM327 v1.5 behaviour, about 30 AT commands, and the replies real chips give: `SEARCHING...`, `NO DATA`, `UNABLE TO CONNECT`, multi-frame layouts and protocol errors |

## Engineering highlights

- **It copies the quirks on purpose.** Apps break on the details real hardware gets wrong or does differently, so the simulator reproduces them: an unsupported PID gets silence rather than an error, a broadcast request never gets a negative answer, and the reader prints the multi-frame layout and fill bytes a real ELM327 chip prints.
- **Small and dependency-free.** About 6,000 lines of standard-library Python, built on `asyncio`. Bluetooth and CAN hardware are optional extras, and a missing one doesn't stop the rest from starting.
- **Tested without hardware.** About 120 tests run with a fake clock, a seeded random generator, an in-memory CAN bus, pretend Bluetooth radios and a pseudo-terminal standing in for a serial port. A test reads every module's imports to catch anything that would only load on Mac or Linux, so the suite protects the Windows build without a Windows machine. The Windows installer runs the suite before first use.
- **Time is pulled, not pushed.** Nothing ticks in the background: each request moves the model forward by the time that has passed. With an injected clock, a test can wait twenty simulated seconds for a code to confirm without waiting at all.
- **Safe by design.** The recorder checks every command against an allowlist of read-only requests before sending it to a real car. The simulated car refuses anything that would write, code or drive an actuator.
- **Careful with network input.** Frames longer than any real one are rejected instead of buffered, and the control page only loads the cars it offers, never a path from a request. Tests feed it path-traversal attempts.
- **Says what went wrong.** When something can't start, a missing CAN adapter or a missing Bluetooth permission, it explains why in plain words and keeps the other front ends running.

## Tech stack

| | |
| --- | --- |
| **Language** | Python 3.11+, standard library (`asyncio`, `struct`, `dataclasses`, `argparse`) |
| **Optional hardware** | python-can (SocketCAN, slcan, PEAK), Bluetooth through Core Bluetooth on Mac, WinRT on Windows and BlueZ on Linux |
| **Control page** | Hand-written HTTP on `asyncio` streams; plain HTML, CSS and JavaScript with no libraries |
| **Tests** | `unittest`, including `IsolatedAsyncioTestCase` |
| **Runs on** | macOS, Windows 10 and 11, Linux, and Raspberry Pi 4 or 5 with a CAN HAT under `systemd` |

## Selected code

A few short excerpts from the private source, trimmed in places. More in [samples/](samples/).

- ISO-TP (ISO 15765-2): cutting a long answer into CAN frames and putting it back together ([`isotp.py`](samples/isotp.py))
- OBD-II live data: SAE J1979 encoders and the "supported PIDs" bitmaps ([`pids.py`](samples/pids.py))
- Trouble codes: P0301 to its two bytes on the wire and back ([`dtc.py`](samples/dtc.py))
- A test that guards the Windows build from a Mac by reading every module's imports ([`test_windows_imports.py`](samples/test_windows_imports.py))

## More from fixin

| | |
| --- | --- |
| [fixin-showcase](https://github.com/AM-Solutions-LLC/fixin-showcase) | What fixin is and how it all fits together |
| [fixin-ios-showcase](https://github.com/AM-Solutions-LLC/fixin-ios-showcase) | fixin for iPhone and iPad |
| [fixin-android-showcase](https://github.com/AM-Solutions-LLC/fixin-android-showcase) | fixin for Android |
| [fixin-core-showcase](https://github.com/AM-Solutions-LLC/fixin-core-showcase) | fixin Core for Windows |
| [fixin-web-showcase](https://github.com/AM-Solutions-LLC/fixin-web-showcase) | fixin Web and the API the apps share |
| [fixin-engines-showcase](https://github.com/AM-Solutions-LLC/fixin-engines-showcase) | The on-device diagnosis engines |
| [fixin-admin-showcase](https://github.com/AM-Solutions-LLC/fixin-admin-showcase) | The internal tools behind fixin |

---

<sub>© 2026 AM Solutions, LLC, Seattle, WA. All rights reserved. The simulator's source code is not public, and the text and images in this repository may not be reused without permission; see <a href="LICENSE">LICENSE</a>. BMW, Audi and ELM327 are named only to describe what is simulated; they are trademarks of their owners.</sub>
