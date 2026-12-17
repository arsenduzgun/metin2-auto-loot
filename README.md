# Metin2AutoLoot — simplified Z-only edition

A minimal English-language macro assistant. This project replaces the previous multi-key interface with Start and Stop; only Z is emitted. It uses ordinary software-generated Windows input.

## Run on Windows

Install Python 3.11+ (including Tkinter), extract this ZIP, double-click run.bat, or from the extracted project's directory:

    py -m pip install -r requirements.txt
    py main.py

F5: Start immediately.
F6: Stop and release Z.
The Start and Stop buttons act immediately, just like F5 and F6. The initial status is "Not Started". Switching windows does not stop the macro: Z input goes to the currently focused application until you stop it. It still stops on loss of the hotkey listener, input errors, or application exit. The shortcuts may also reach the focused application. Test in Notepad first, and press F6 before entering text in other apps.

## Timing

Each press independently selects an integer duration in the 40–75 ms hold range and a 111–143 ms start-to-start interval. For example, an interval of 130 ms and hold of 60 ms results in a 70 ms released period. The hold is included within the selected interval. The next key-down occurs after the interval elapses. Windows scheduling/API overhead can make actual durations longer; stopping may shorten a hold. The code sends ordinary synthetic input and does not guarantee indistinguishability from physical hardware.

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

Run `py -m unittest -v test_engine`. This project was tested with a mock keyboard and Python syntax checks, not against live Windows applications. The macro attempts to release held keys on stop, error and exit. An OS-level failure or forced shutdown can prevent delivery of a key-up event; press and release the physical Z key if needed. No anti-cheat evasion or hardware impersonation is implemented.
