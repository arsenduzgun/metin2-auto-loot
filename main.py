"""Metin2AutoLoot — minimal Z-only Windows interface."""

import queue
import sys
import tkinter as tk
from tkinter import messagebox

from engine import Macro
from windows_input import WindowsBackend

BACKGROUND = "#162433"
PANEL = "#22364a"
TEXT = "#f3f7fa"
MUTED = "#a8bbce"


class App:
    def __init__(self, root):
        self.root = root
        self.keyboard = WindowsBackend()
        self.macro = Macro(self.keyboard)
        self.commands = queue.SimpleQueue()
        self.countdown = None
        self.closing = False

        # Build a compact interface with just Start and Stop.
        root.title("Metin2AutoLoot")
        root.geometry("380x235")
        root.resizable(False, False)
        root.configure(bg=BACKGROUND)
        root.attributes("-topmost", True)
        root.protocol("WM_DELETE_WINDOW", self.close)

        tk.Label(root, text="Metin2AutoLoot", bg=BACKGROUND, fg=TEXT,
                 font=("Segoe UI", 18, "bold")).pack(pady=(24, 6))

        self.status = tk.StringVar(value="Stopped")
        tk.Label(root, textvariable=self.status, bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 10), wraplength=330, pady=10).pack(
            fill="x", padx=24, pady=(15, 10)
        )

        buttons = tk.Frame(root, bg=BACKGROUND)
        buttons.pack(fill="x", padx=24)
        self.start_button = tk.Button(
            buttons, text="Start  ·  F5", command=self.start, bg="#78d8c5",
            fg="#132b2a", activebackground="#98e5d5", relief="flat",
            font=("Segoe UI", 11, "bold"), pady=8
        )
        self.start_button.pack(side="left", fill="x", expand=True, padx=(0, 5))
        tk.Button(
            buttons, text="Stop  ·  F6", command=self.stop, bg="#a74f5d",
            fg=TEXT, activebackground="#ba6470", activeforeground=TEXT,
            relief="flat", font=("Segoe UI", 11, "bold"), pady=8
        ).pack(side="right", fill="x", expand=True, padx=(5, 0))

        self.listener = self.install_hotkeys()
        self.root.after(25, self.poll)

    def install_hotkeys(self):
        """Listen only for F5 and F6; never record typed characters."""
        from pynput import keyboard

        # Enqueue commands instead of touching Tkinter from the listener.
        pressed = set()

        def on_press(key):
            if key == keyboard.Key.f5 and key not in pressed:
                pressed.add(key)
                self.commands.put("start")
            elif key == keyboard.Key.f6 and key not in pressed:
                pressed.add(key)
                self.commands.put("stop")

        def on_release(key):
            pressed.discard(key)

        listener = keyboard.Listener(on_press=on_press, on_release=on_release)
        listener.start()
        return listener

    def start(self):
        """Give time to focus another window after clicking Start."""
        if self.macro.running or self.countdown or self.closing:
            return
        self.status.set("Starting in 3 seconds — focus your target")
        self.countdown = self.root.after(3000, self.start_now)

    def start_now(self):
        """F5 starts immediately in the current external foreground window."""
        if self.countdown:
            self.root.after_cancel(self.countdown)
            self.countdown = None
        if self.macro.running or self.closing:
            return
        try:
            if not self.listener.is_alive():
                raise RuntimeError("Global hotkeys are unavailable.")
            target = self.keyboard.external_target()
            self.macro.start(lambda: self.keyboard.foreground() == target)
        except Exception as error:
            self.macro.status = f"Stopped: {error}"

    def stop(self):
        if self.countdown:
            self.root.after_cancel(self.countdown)
            self.countdown = None
        self.macro.stop()
        if not self.macro.running and not self.macro.held:
            self.macro.status = "Stopped"

    def poll(self):
        """Process hotkeys and refresh the display on Tkinter's main thread."""
        while not self.commands.empty():
            command = self.commands.get()
            if command == "stop":
                self.stop()
            elif not self.closing:
                self.start_now()
        if self.macro.running and not self.listener.is_alive():
            self.macro.stop()
        if self.countdown is None:
            self.status.set(self.macro.status)
        self.start_button.config(state="disabled" if (
            self.macro.running or self.countdown is not None or self.macro.held
        ) else "normal")
        if self.closing and not self.macro.running:
            if self.macro.held:
                self.closing = False
                messagebox.showerror("Could not release Z",
                                     "Press Stop to retry before closing.")
            else:
                self.listener.stop()
                self.root.destroy()
                return
        self.root.after(25, self.poll)

    def close(self):
        self.closing = True
        self.stop()


if __name__ == "__main__":
    root = tk.Tk()
    try:
        if sys.platform != "win32":
            raise RuntimeError("Live keyboard input requires Windows.")
        App(root)
        root.mainloop()
    except Exception as error:
        messagebox.showerror("Metin2AutoLoot", str(error))
        root.destroy()
