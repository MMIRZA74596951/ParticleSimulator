import math
import random
import tkinter as tk
from dataclasses import dataclass


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    radius: int
    color: str
    shape_id: int


class ParticleSimulatorWindow:
    def __init__(self, root: tk.Toplevel) -> None:
        self.default_particle_count = 40
        self.default_speed_multiplier = 4.0
        self.root = root
        self.root.title("Particle Simulator")
        self.root.geometry("900x600")
        self.root.configure(bg="#0f172a")

        self.canvas_width = 700
        self.canvas_height = 520
        self.running = False
        self.animation_job: str | None = None
        self.particles: list[Particle] = []

        self._build_layout()
        self._create_particles()
        self._draw_particles()
        self.toggle_run()

    def _build_layout(self) -> None:
        container = tk.Frame(self.root, padx=12, pady=12, bg="#0f172a")
        container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(
            container,
            width=self.canvas_width,
            height=self.canvas_height,
            bg="#101820",
            highlightthickness=0,
        )
        self.canvas.pack(side="left", fill="both", expand=True)

        panel = tk.Frame(container, width=190, padx=10, pady=10, bg="#dbeafe")
        panel.pack(side="right", fill="y")

        tk.Label(
            panel,
            text="Controls",
            font=("Segoe UI", 12, "bold"),
            bg="#dbeafe",
            fg="#0f172a",
        ).pack(anchor="w")

        tk.Label(panel, text="Particle Count", bg="#dbeafe", fg="#0f172a").pack(
            anchor="w", pady=(12, 0)
        )
        self.count_var = tk.IntVar(value=self.default_particle_count)
        tk.Scale(
            panel,
            from_=10,
            to=150,
            orient="horizontal",
            variable=self.count_var,
            length=155,
            bg="#dbeafe",
            fg="#0f172a",
            highlightthickness=0,
        ).pack(anchor="w")

        tk.Label(panel, text="Speed Multiplier", bg="#dbeafe", fg="#0f172a").pack(
            anchor="w", pady=(12, 0)
        )
        self.speed_var = tk.DoubleVar(value=self.default_speed_multiplier)
        tk.Scale(
            panel,
            from_=0.5,
            to=8.0,
            resolution=0.1,
            orient="horizontal",
            variable=self.speed_var,
            length=155,
            bg="#dbeafe",
            fg="#0f172a",
            highlightthickness=0,
        ).pack(anchor="w")

        self.start_button = tk.Button(
            panel,
            text="Start",
            width=16,
            command=self.toggle_run,
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            relief="flat",
        )
        self.start_button.pack(anchor="w", pady=(16, 6))

        tk.Button(
            panel,
            text="Resume",
            width=16,
            command=self.resume_particles,
            bg="#10b981",
            fg="white",
            activebackground="#059669",
            activeforeground="white",
            relief="flat",
        ).pack(anchor="w", pady=(0, 6))

        tk.Button(
            panel,
            text="Reset",
            width=16,
            command=self.reset_to_defaults,
            bg="#f59e0b",
            fg="white",
            activebackground="#d97706",
            activeforeground="white",
            relief="flat",
        ).pack(anchor="w")

    def _create_particles(self) -> None:
        self.particles.clear()
        colors = ["#00D1FF", "#7CFC00", "#FFD166", "#FF6B6B", "#C77DFF"]

        for _ in range(self.count_var.get()):
            radius = random.randint(3, 7)
            x = random.randint(radius, self.canvas_width - radius)
            y = random.randint(radius, self.canvas_height - radius)
            vx = random.uniform(-1.0, 1.0)
            vy = random.uniform(-1.0, 1.0)
            if vx == 0 and vy == 0:
                vx = 0.5

            self.particles.append(
                Particle(
                    x=x,
                    y=y,
                    vx=vx,
                    vy=vy,
                    radius=radius,
                    color=random.choice(colors),
                    shape_id=-1,
                )
            )

    def _draw_particles(self) -> None:
        self.canvas.delete("all")
        for particle in self.particles:
            particle.shape_id = self.canvas.create_oval(
                particle.x - particle.radius,
                particle.y - particle.radius,
                particle.x + particle.radius,
                particle.y + particle.radius,
                fill=particle.color,
                outline="",
            )

    def get_particle_data(self) -> list[dict[str, float | str | int]]:
        data: list[dict[str, float | str | int]] = []
        speed_multiplier = self.speed_var.get()

        for index, particle in enumerate(self.particles, start=1):
            vx = particle.vx * speed_multiplier
            vy = particle.vy * speed_multiplier
            speed = math.sqrt(vx**2 + vy**2)
            data.append(
                {
                    "id": index,
                    "speed": speed,
                    "vx": vx,
                    "vy": vy,
                    "color": particle.color,
                }
            )
        return data

    def toggle_run(self) -> None:
        self.running = not self.running
        self.start_button.config(text="Pause" if self.running else "Start")
        if self.running:
            self._animate_particles()
        elif self.animation_job is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None

    def resume_particles(self) -> None:
        if not self.running:
            self.running = True
            self.start_button.config(text="Pause")
            self._animate_particles()

    def reset_to_defaults(self) -> None:
        self.count_var.set(self.default_particle_count)
        self.speed_var.set(self.default_speed_multiplier)

        was_running = self.running
        self.running = False
        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None
        self._create_particles()
        self._draw_particles()
        if was_running:
            self.running = True
            self.start_button.config(text="Pause")
            self._animate_particles()
        else:
            self.start_button.config(text="Start")

    def _animate_particles(self) -> None:
        if not self.running:
            self.animation_job = None
            return

        speed = self.speed_var.get()
        for particle in self.particles:
            particle.x += particle.vx * speed
            particle.y += particle.vy * speed

            if (
                particle.x - particle.radius <= 0
                or particle.x + particle.radius >= self.canvas_width
            ):
                particle.vx *= -1
                particle.x = max(
                    particle.radius,
                    min(self.canvas_width - particle.radius, particle.x),
                )

            if (
                particle.y - particle.radius <= 0
                or particle.y + particle.radius >= self.canvas_height
            ):
                particle.vy *= -1
                particle.y = max(
                    particle.radius,
                    min(self.canvas_height - particle.radius, particle.y),
                )

            self.canvas.coords(
                particle.shape_id,
                particle.x - particle.radius,
                particle.y - particle.radius,
                particle.x + particle.radius,
                particle.y + particle.radius,
            )

        self.animation_job = self.root.after(16, self._animate_particles)
