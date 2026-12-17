"""Standard Windows input injection, not a hardware emulator."""
import ctypes as C
import sys

# Fixed-width Windows ABI types, including pointer-sized dwExtraInfo.
WORD = C.c_uint16
DWORD = C.c_uint32
LONG = C.c_int32
ULONG_PTR = C.c_size_t

class MOUSEINPUT(C.Structure):
    _fields_ = [("dx", LONG), ("dy", LONG), ("mouseData", DWORD),
                ("dwFlags", DWORD), ("time", DWORD), ("dwExtraInfo", ULONG_PTR)]
class KEYBDINPUT(C.Structure):
    _fields_ = [("wVk", WORD), ("wScan", WORD), ("dwFlags", DWORD),
                ("time", DWORD), ("dwExtraInfo", ULONG_PTR)]
class HARDWAREINPUT(C.Structure):
    _fields_ = [("uMsg", DWORD), ("wParamL", WORD), ("wParamH", WORD)]
class INPUTUNION(C.Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("hi", HARDWAREINPUT)]
class INPUT(C.Structure):
    _fields_ = [("type", DWORD), ("u", INPUTUNION)]

class WindowsBackend:
    def __init__(self):
        if sys.platform != "win32":
            raise RuntimeError("Live output is available on Windows only.")
        self.user32 = C.WinDLL("user32", use_last_error=True)
        self.user32.SendInput.argtypes = [C.c_uint, C.POINTER(INPUT), C.c_int]
        self.user32.SendInput.restype = C.c_uint
        self.user32.GetForegroundWindow.argtypes = []
        self.user32.GetForegroundWindow.restype = C.c_void_p

    def foreground(self):
        return self.user32.GetForegroundWindow()

    def _send(self, release):
        # Standard scan code for the Z key.
        scan_code = 0x2C
        event = INPUT()
        event.type = 1  # INPUT_KEYBOARD
        event.u.ki = KEYBDINPUT(0, scan_code, 0x0008 | (0x0002 if release else 0), 0, 0)
        C.set_last_error(0)
        if self.user32.SendInput(1, C.byref(event), C.sizeof(INPUT)) != 1:
            raise RuntimeError(f"Windows rejected input (error {C.get_last_error()}).")

    def down(self):
        self._send(False)
    def up(self):
        self._send(True)

    def external_target(self):
        """Return the foreground window unless it belongs to this process."""
        import os
        hwnd = self.foreground()
        pid = DWORD()
        self.user32.GetWindowThreadProcessId.argtypes = [C.c_void_p, C.POINTER(DWORD)]
        self.user32.GetWindowThreadProcessId.restype = DWORD
        if not hwnd or not self.user32.GetWindowThreadProcessId(hwnd, C.byref(pid)):
            raise RuntimeError("No foreground target window.")
        if pid.value == os.getpid():
            raise RuntimeError("Focus the intended target application and press F5.")
        return hwnd
