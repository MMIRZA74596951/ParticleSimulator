import tkinter as tk

from data_analysis import DataAnalysisGUI
from particle_simulator import ParticleSimulatorWindow


class WelcomeGUI(DataAnalysisGUI):
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Welcome")
        self.root.geometry("640x420")
        self.root.configure(bg="#e2e8f0")

        self.simulator_window: tk.Toplevel | None = None
        self.simulator_app: ParticleSimulatorWindow | None = None
        self.analysis_window: tk.Toplevel | None = None

        self._build_layout()

    def _build_layout(self) -> None:
        card = tk.Frame(self.root, bg="#f8fafc", padx=32, pady=28)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            card,
            text="Particle Motion Studio",
            font=("Segoe UI", 20, "bold"),
            bg="#f8fafc",
            fg="#0f172a",
        ).pack(pady=(0, 8))

        tk.Label(
            card,
            text="Choose what you want to open.",
            font=("Segoe UI", 11),
            bg="#f8fafc",
            fg="#475569",
        ).pack(pady=(0, 24))

        tk.Button(
            card,
            text="Data Analysis",
            width=24,
            height=2,
            command=self.open_analysis_overlay,
            bg="#16a34a",
            fg="white",
            activebackground="#15803d",
            activeforeground="white",
            relief="flat",
        ).pack(pady=8)

        tk.Button(
            card,
            text="Particle Simulator",
            width=24,
            height=2,
            command=self.open_particle_simulator,
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            relief="flat",
        ).pack(pady=8)

        tk.Button(
            card,
            text="Exit",
            width=24,
            height=2,
            command=self.root.destroy,
            bg="#dc2626",
            fg="white",
            activebackground="#b91c1c",
            activeforeground="white",
            relief="flat",
        ).pack(pady=8)

    def get_analysis_data(self) -> list[dict[str, float | str | int]]:
        if self.simulator_app is None:
            return []
        return sorted(
            self.simulator_app.get_particle_data(),
            key=lambda particle: float(particle["speed"]),
            reverse=True,
        )

    def open_particle_simulator(self) -> None:
        if self.simulator_window is not None and self.simulator_window.winfo_exists():
            self.simulator_window.lift()
            self.simulator_window.focus_force()
            return

        self.simulator_window = tk.Toplevel(self.root)
        self.simulator_app = ParticleSimulatorWindow(self.simulator_window)
        self.simulator_window.protocol("WM_DELETE_WINDOW", self._close_simulator)

    def _close_simulator(self) -> None:
        if self.simulator_app is not None:
            self.simulator_app.running = False
            if self.simulator_app.animation_job is not None:
                self.simulator_app.root.after_cancel(self.simulator_app.animation_job)
                self.simulator_app.animation_job = None
        if self.simulator_window is not None and self.simulator_window.winfo_exists():
            self.simulator_window.destroy()
        self.simulator_window = None
        self.simulator_app = None


def main() -> None:
    root = tk.Tk()
    WelcomeGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
