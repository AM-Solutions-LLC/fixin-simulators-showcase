# Selected code

Short excerpts from the fixin simulator's private source, chosen because they are self-contained and say something about how fixin is built. They are trimmed in places and won't build on their own. All rights reserved: see [LICENSE](../LICENSE).

| File | What it shows |
| --- | --- |
| [`isotp.py`](isotp.py) | ISO-TP (ISO 15765-2): cutting a long answer into CAN frames and putting it back together |
| [`pids.py`](pids.py) | OBD-II live data: SAE J1979 encoders and the "supported PIDs" bitmaps |
| [`dtc.py`](dtc.py) | Trouble codes: P0301 to its two bytes on the wire and back |
| [`test_windows_imports.py`](test_windows_imports.py) | A test that guards the Windows build from a Mac by reading every module's imports |
