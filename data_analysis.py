import tkinter as tk


class DataAnalysisGUI:
    def open_analysis_overlay(self) -> None:
        if self.analysis_window is not None and self.analysis_window.winfo_exists():
            self.analysis_window.lift()
            self.analysis_window.focus_force()
            self.refresh_analysis_view()
            return

        self.analysis_window = tk.Toplevel(self.root)
        self.analysis_window.title("Data Analysis")
        self.analysis_window.geometry("860x460")
        self.analysis_window.configure(bg="#0f172a")
        self.analysis_window.transient(self.root)
        self.analysis_window.grab_set()

        shell = tk.Frame(self.analysis_window, bg="#f8fafc", padx=18, pady=18)
        shell.pack(fill="both", expand=True, padx=18, pady=18)

        header = tk.Frame(shell, bg="#f8fafc")
        header.pack(fill="x")

        tk.Label(
            header,
            text="Fastest Particle Analysis",
            font=("Segoe UI", 18, "bold"),
            bg="#f8fafc",
            fg="#0f172a",
        ).pack(side="left")

        tk.Button(
            header,
            text="Refresh",
            command=self.refresh_analysis_view,
            bg="#16a34a",
            fg="white",
            activebackground="#15803d",
            activeforeground="white",
            relief="flat",
            padx=14,
        ).pack(side="right", padx=(8, 0))

        tk.Button(
            header,
            text="Close",
            command=self.analysis_window.destroy,
            bg="#334155",
            fg="white",
            activebackground="#1e293b",
            activeforeground="white",
            relief="flat",
            padx=14,
        ).pack(side="right")

        body = tk.Frame(shell, bg="#f8fafc")
        body.pack(fill="both", expand=True, pady=(18, 0))

        self.graph_canvas = tk.Canvas(
            body,
            width=560,
            height=320,
            bg="#eff6ff",
            highlightthickness=0,
        )
        self.graph_canvas.pack(side="left", fill="both", expand=True)

        side_panel = tk.Frame(body, bg="#e2e8f0", padx=12, pady=12)
        side_panel.pack(side="right", fill="y", padx=(16, 0))

        tk.Label(
            side_panel,
            text="Sorted Speeds",
            font=("Segoe UI", 12, "bold"),
            bg="#e2e8f0",
            fg="#0f172a",
        ).pack(anchor="w")

        self.fastest_label = tk.Label(
            side_panel,
            text="",
            font=("Segoe UI", 10),
            bg="#e2e8f0",
            fg="#1e293b",
            justify="left",
        )
        self.fastest_label.pack(anchor="w", pady=(8, 12))

        self.speed_listbox = tk.Listbox(
            side_panel,
            width=28,
            height=15,
            font=("Consolas", 10),
            bg="white",
            fg="#0f172a",
            activestyle="none",
        )
        self.speed_listbox.pack(fill="y", expand=True)

        self.refresh_analysis_view()

    def refresh_analysis_view(self) -> None:
        if not hasattr(self, "graph_canvas") or not hasattr(self, "speed_listbox"):
            return

        particle_data = self.get_analysis_data()
        self.graph_canvas.delete("all")
        self.speed_listbox.delete(0, tk.END)

        if not particle_data:
            self.fastest_label.config(
                text="No particle data yet.\nOpen the simulator first."
            )
            self.graph_canvas.create_text(
                280,
                160,
                text="No particle data available",
                fill="#475569",
                font=("Segoe UI", 16, "bold"),
            )
            return

        fastest = particle_data[0]
        self.fastest_label.config(
            text=(
                f"Fastest: Particle {fastest['id']}\n"
                f"Speed: {float(fastest['speed']):.2f}"
            )
        )

        for particle in particle_data:
            self.speed_listbox.insert(
                tk.END,
                f"P{particle['id']:02d}  {float(particle['speed']):6.2f}",
            )

        self._draw_speed_graph(particle_data)

    def _draw_speed_graph(self, particle_data: list[dict[str, float | str | int]]) -> None:
        width = int(self.graph_canvas["width"])
        height = int(self.graph_canvas["height"])
        margin_left = 50
        margin_bottom = 40
        margin_top = 30
        margin_right = 20

        plot_width = width - margin_left - margin_right
        plot_height = height - margin_top - margin_bottom
        max_speed = max(float(particle["speed"]) for particle in particle_data)
        if max_speed <= 0:
            max_speed = 1.0

        self.graph_canvas.create_line(
            margin_left,
            height - margin_bottom,
            width - margin_right,
            height - margin_bottom,
            fill="#334155",
            width=2,
        )
        self.graph_canvas.create_line(
            margin_left,
            margin_top,
            margin_left,
            height - margin_bottom,
            fill="#334155",
            width=2,
        )

        bar_count = min(len(particle_data), 12)
        bar_gap = 8
        bar_width = max(16, int((plot_width - (bar_gap * (bar_count - 1))) / bar_count))

        for index in range(5):
            y = margin_top + (plot_height / 4) * index
            label_speed = max_speed * (1 - index / 4)
            self.graph_canvas.create_line(
                margin_left,
                y,
                width - margin_right,
                y,
                fill="#cbd5e1",
                dash=(3, 3),
            )
            self.graph_canvas.create_text(
                margin_left - 10,
                y,
                text=f"{label_speed:.1f}",
                fill="#475569",
                font=("Segoe UI", 9),
            )

        for index, particle in enumerate(particle_data[:bar_count]):
            speed = float(particle["speed"])
            bar_height = (speed / max_speed) * plot_height
            x0 = margin_left + index * (bar_width + bar_gap)
            y0 = height - margin_bottom - bar_height
            x1 = x0 + bar_width
            y1 = height - margin_bottom
            fill = "#ef4444" if index == 0 else "#2563eb"

            self.graph_canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline="")
            self.graph_canvas.create_text(
                (x0 + x1) / 2,
                y0 - 12,
                text=f"{speed:.2f}",
                fill="#0f172a",
                font=("Segoe UI", 9, "bold"),
            )
            self.graph_canvas.create_text(
                (x0 + x1) / 2,
                height - margin_bottom + 14,
                text=f"P{particle['id']}",
                fill="#475569",
                font=("Segoe UI", 9),
            )

    def get_analysis_data(self) -> list[dict[str, float | str | int]]:
        return []
