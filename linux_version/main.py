"""CPU / GPU temperature monitor with an optional overlay mode.

Right-click the window (or press O) to toggle overlay mode:
borderless, always on top, semi-transparent, draggable.
Start directly in overlay mode with:  python main.py --overlay
"""
import sys
import tkinter as tk

if sys.platform.startswith("linux"):
    from sensors_linux import SensorReader
else:
    from sensors import SensorReader

REFRESH_MS = 1000
BG = "#1e1e1e"


def color_for(temp: float | None) -> str:
    if temp is None:
        return "#888888"
    if temp < 60:
        return "#4caf50"
    if temp < 80:
        return "#ffb300"
    return "#f44336"


class App:
    def __init__(self, root: tk.Tk, start_overlay: bool = False) -> None:
        self.root = root
        self.reader = SensorReader()
        self.overlay = False
        self._drag = (0, 0)

        root.title("Temp Monitor")
        root.configure(bg=BG)
        root.geometry("270x150+100+100")

        self.cpu_lbl = tk.Label(root, bg=BG)
        self.gpu_lbl = tk.Label(root, bg=BG)
        self.note_lbl = tk.Label(root, font=("Segoe UI", 8), fg="#aaaaaa",
                                 bg=BG, wraplength=250, justify="left")
        self.cpu_lbl.pack(pady=(12, 2))
        self.gpu_lbl.pack(pady=2)
        self.note_lbl.pack(pady=4)

        self.menu = tk.Menu(root, tearoff=0)
        self.menu.add_command(label="Toggle overlay mode (O)", command=self.toggle_overlay)
        self.menu.add_command(label="Quit", command=self.close)

        root.bind_all("<Button-3>", lambda e: self.menu.tk_popup(e.x_root, e.y_root))
        root.bind_all("<ButtonPress-1>", self._start_drag)
        root.bind_all("<B1-Motion>", self._on_drag)
        root.bind_all("<o>", self.toggle_overlay)
        root.bind_all("<O>", self.toggle_overlay)
        root.protocol("WM_DELETE_WINDOW", self.close)

        self._apply_style()
        if start_overlay:
            self.toggle_overlay()
        self.update_temps()

    # ---------- overlay ----------
    def _apply_style(self) -> None:
        size = 14 if self.overlay else 20
        font = ("Segoe UI", size, "bold")
        self.cpu_lbl.config(font=font)
        self.gpu_lbl.config(font=font)

    def toggle_overlay(self, _event=None) -> None:
        self.overlay = not self.overlay
        self.root.overrideredirect(self.overlay)
        self.root.attributes("-topmost", self.overlay)
        try:
            self.root.attributes("-alpha", 0.85 if self.overlay else 1.0)
        except tk.TclError:
            pass  # some Linux setups have no transparency support
        self._apply_style()
        self.root.geometry("190x80" if self.overlay else "270x150")

    def _start_drag(self, e) -> None:
        self._drag = (e.x_root - self.root.winfo_x(), e.y_root - self.root.winfo_y())

    def _on_drag(self, e) -> None:
        if self.overlay:
            self.root.geometry(f"+{e.x_root - self._drag[0]}+{e.y_root - self._drag[1]}")

    # ---------- readings ----------
    @staticmethod
    def fmt(name: str, temp: float | None) -> str:
        return f"{name}: {temp:.0f} °C" if temp is not None else f"{name}: N/A"

    def update_temps(self) -> None:
        r = self.reader.read()
        self.cpu_lbl.config(text=self.fmt("CPU", r.cpu), fg=color_for(r.cpu))
        self.gpu_lbl.config(text=self.fmt("GPU", r.gpu), fg=color_for(r.gpu))
        self.note_lbl.config(text="" if self.overlay else "\n".join(r.notes))
        self.root.after(REFRESH_MS, self.update_temps)

    def close(self) -> None:
        self.reader.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    App(root, start_overlay="--overlay" in sys.argv)
    root.mainloop()
