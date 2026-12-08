import tkinter as tk
from tkinter import ttk
from pathlib import Path
from time import perf_counter
import numpy as np

CSV_FILE = Path(__file__).parent / "led_simulation.csv"

UPDATE_INTERVAL_MS = 20

LED_FULL_BRIGHTNESS_CURRENT = 0.0084

class LEDAnimator:

    def __init__(self, root_):

        self.root = root_
        self.root.title("KiCad Visual Simulator")
        self.root.geometry("460x450")

        # Load simulation data.
        data = np.loadtxt(
            CSV_FILE,
            delimiter=";",
            skiprows=1,
            usecols=(0, 1)
        )

        self.time_data = data[:, 0]

        self.current_data = data[:, 1]

        self.time_data -= self.time_data[0]

        self.duration = self.time_data[-1]

        if self.duration <= 0:

            raise ValueError("Invalid simulation duration")

        # Animation variables.
        self.running = False
        self.simulation_time = 0.0
        self.last_update_time = perf_counter()

        self.playback_speed = tk.DoubleVar(value=1.0)

        # Canvas for drawing the LED.
        self.canvas = tk.Canvas(
            self.root,
            width=300,
            height=220,
            bg="#202020",
            highlightthickness=0
        )

        # LED dome.
        self.led_dome = self.canvas.create_arc(
            95, 20, 205, 130,
            start=0,
            extent=180,
            style=tk.PIESLICE,
            fill="#300000",
            outline=""
        )

        # LED cylindrical body.
        self.led_body = self.canvas.create_rectangle(
            95, 75, 205, 150,
            fill="#300000",
            outline=""
        )

        # LED base flange.
        self.led_flange = self.canvas.create_rectangle(
            87, 140, 213, 155,
            fill="#300000",
            outline="#802020",
            width=2
        )

        # Reflection on the curved plastic dome.
        self.led_reflection = self.canvas.create_oval(
            110, 38, 130, 70,
            fill="#804040",
            outline=""
        )

        # Simulation time display.
        self.time_label = ttk.Label(
            self.root,
            text="Time: 0.000 s"
        )

        # LED current display.
        self.current_label = ttk.Label(
            self.root,
            text="LED current: 0.000 mA",
            font=("Arial", 16)
        )

        self.create_widgets()

        self.update_animation()

    def create_widgets(self):

        ttk.Label(
            self.root,
            text="LED D1",
            font=("Arial", 20, "bold")
        ).pack(pady=15)

        self.canvas.pack()

        # Anode (longer lead).
        self.canvas.create_line(
            135, 155, 135, 210,
            fill="#AAAAAA",
            width=5
        )

        # Cathode (shorter lead).
        self.canvas.create_line(
            165, 155, 165, 190,
            fill="#AAAAAA",
            width=5
        )

        self.current_label.pack(pady=5)

        self.time_label.pack()

        # Playback controls.
        controls = ttk.Frame(self.root)
        controls.pack(pady=10)

        ttk.Button(
            controls,
            text="Start",
            command=self.start
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            controls,
            text="Pause",
            command=self.pause
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            controls,
            text="Reset",
            command=self.reset
        ).pack(side=tk.LEFT, padx=5)

        # Playback speed control.
        ttk.Label(
            self.root,
            text="Playback speed"
        ).pack()

        ttk.Combobox(
            self.root,
            textvariable=self.playback_speed,
            values=("0.001", "0.01", "0.1", "0.5", "1.0", "2.0"),
            state="readonly",
            width=10
        ).pack()

    def start(self):

        self.last_update_time = perf_counter()
        self.running = True

    def pause(self):

        self.running = False

    def reset(self):

        self.running = False
        self.simulation_time = 0.0

    def get_led_current(self):

        return float(
            np.interp(
                self.simulation_time,
                self.time_data,
                self.current_data
            )
        )

    def update_led(self, current):

        brightness: float = max(
            0.0,
            min(
                1.0,
                current / LED_FULL_BRIGHTNESS_CURRENT
            )
        )

        red = int(48 + 207 * brightness)
        green = int(40 * brightness)
        blue = int(40 * brightness)

        colour = f"#{red:02x}{green:02x}{blue:02x}"

        def update_led(self, current: float) -> None:
            brightness: float = max(
                0.0,
                min(
                    1.0,
                    current / LED_FULL_BRIGHTNESS_CURRENT
                )
            )

            # Main LED colour.
            red = int(48 + 207 * brightness)
            green = int(40 * brightness)
            blue = int(40 * brightness)

            colour = f"#{red:02x}{green:02x}{blue:02x}"

            # Darker colour for the base flange.
            flange_colour = (
                f"#{int(red * 0.75):02x}"
                f"{int(green * 0.75):02x}"
                f"{int(blue * 0.75):02x}"
            )

            # Lighter colour for the reflection.
            reflection_colour = (
                f"#{min(255, red + 80):02x}"
                f"{min(255, green + 65):02x}"
                f"{min(255, blue + 65):02x}"
            )

            # Update the LED dome.
            self.canvas.itemconfigure(
                self.led_dome,
                fill=colour
            )

            # Update the LED body.
            self.canvas.itemconfigure(
                self.led_body,
                fill=colour
            )

            # Update the base flange.
            self.canvas.itemconfigure(
                self.led_flange,
                fill=flange_colour
            )

            # Update the reflection.
            self.canvas.itemconfigure(
                self.led_reflection,
                fill=reflection_colour
            )

    def update_animation(self):

        now = perf_counter()

        elapsed_time = now - self.last_update_time

        self.last_update_time = now

        if self.running:

            self.simulation_time += (
                elapsed_time * self.playback_speed.get()
            )

            self.simulation_time %= self.duration

        current = self.get_led_current()

        self.update_led(current)

        self.current_label.configure(
            text=f"LED current: {current * 1000:.3f} mA"
        )

        self.time_label.configure(
            text=f"Time: {self.simulation_time:.3f} s"
        )

        self.root.after(
            UPDATE_INTERVAL_MS,
            self.update_animation
        )

if __name__ == "__main__":

    root = tk.Tk()

    application = LEDAnimator(root)

    root.mainloop()
