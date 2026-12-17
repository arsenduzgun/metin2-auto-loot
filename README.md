# Metin2AutoLoot

A lightweight Windows keyboard automation application written in Python. It repeatedly presses the Z key and provides a simple interface with Start and Stop controls.

## Requirements

- Windows
- Python 3.11 or later (with Tkinter)

## Clone the Project

```powershell
git clone https://github.com/arsenduzgun/metin2-auto-loot.git
cd metin2-auto-loot
```

## Run the Application

```powershell
py -m pip install -r requirements.txt
py main.py
```

## Controls

- **F5 / Start:** Start immediately.
- **F6 / Stop:** Stop pressing Z.

Switching applications does not stop the program. Input goes to the currently focused window.

## Build the Executable

```powershell
py -m pip install pyinstaller
py -m PyInstaller --clean --noconfirm --onefile --windowed --name Metin2AutoLoot main.py
```

The executable is created in `dist/Metin2AutoLoot.exe`.

## Run Tests

```powershell
py -m unittest -v test_engine
```
