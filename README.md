# Metin2AutoLoot — simplified Z-only edition

A minimal English-language macro assistant. This project replaces the previous multi-key interface with Start and Stop; only Z is emitted. It uses ordinary software-generated Windows input.

## Run on Windows

Install Python 3.11+ (including Tkinter), extract this ZIP, double-click run.bat, or from the extracted project's directory:

    py -m pip install -r requirements.txt
    py main.py

F5: Start immediately with the intended external target window focused.
F6: Stop and release Z.
The Start button allows three seconds to focus the target. The macro stops on focus change or loss of its hotkey listener. The shortcuts may also reach the focused application. Test in Notepad first; use automation only where permitted.

## Timing

Each press independently selects an integer duration in the 80–110 ms hold range and a 150–200 ms start-to-start interval. For example, an interval of 170 ms and hold of 90 ms results in an 80 ms released period. The hold is included within the selected interval. The next key-down occurs after the interval elapses. Windows scheduling/API overhead can make actual durations longer; stopping may shorten a hold. The code sends ordinary synthetic input and does not guarantee indistinguishability from physical hardware.

All four timing constants are defined in engine.py. No settings controls are exposed in the UI.

## Files

- main.py — minimalist Tkinter interface and global F5/F6 shortcuts.
- engine.py — simple worker, timing, interruptible waits and key release.
- windows_input.py — standard Windows input backend, with Z as the only supported key.
- requirements.txt — dependency list.
- test_engine.py — simulated input tests.
- run.bat and build.bat — launch and package locally.

## Build the executable

Double-click build.bat on Windows or use:

    py -m pip install -r requirements.txt pyinstaller
    py -m PyInstaller --onefile --windowed --name Metin2AutoLoot main.py

The exe will be in dist/. No Windows exe is included in this source archive.

## Validation and limitations

Run `py -m unittest -v test_engine`. This project was tested with a mock keyboard and Python syntax checks, not against live Windows applications. The macro attempts to release held keys on stop, focus change, error and exit. An OS-level failure or forced shutdown can prevent delivery of a key-up event; press and release the physical Z key if needed. No anti-cheat evasion or hardware impersonation is implemented.

Original v2 application credited to Halil Ural. This version is an independent, visually distinct implementation.
