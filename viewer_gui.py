
import socket
import json
import tkinter as tk
from tkinter import messagebox

from messages import encode_message

HOST = "127.0.0.1"
PORT = 6000


class SensorViewer:

    def __init__(self, root):
        self.root = root
        self.root.title("Sensor Monitoring")
        self.root.geometry("420x380")

        self.client = None
        self.reader = None
        self.running = False

        tk.Label(
            root,
            text="Sensor Monitoring",
            font=("Arial", 20, "bold")
        ).pack(pady=15)

        self.status = tk.Label(
            root,
            text="Disconnected",
            fg="red",
            font=("Arial", 12)
        )
        self.status.pack()

        self.sensor_label = tk.Label(
            root,
            text="Sensor: --",
            font=("Arial", 14)
        )
        self.sensor_label.pack(pady=10)

        self.temperature_label = tk.Label(
            root,
            text="Temperature: -- °C",
            font=("Arial", 16)
        )
        self.temperature_label.pack(pady=10)

        self.humidity_label = tk.Label(
            root,
            text="Humidity: -- %",
            font=("Arial", 16)
        )
        self.humidity_label.pack(pady=10)

        self.start_button = tk.Button(
            root,
            text="Start Monitoring",
            command=self.start_monitoring
        )
        self.start_button.pack(pady=10)

        self.stop_button = tk.Button(
            root,
            text="Stop Monitoring",
            command=self.stop_monitoring,
            state=tk.DISABLED
        )
        self.stop_button.pack(pady=5)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def start_monitoring(self):
        try:
            self.client = socket.socket(
                socket.AF_INET, socket.SOCK_STREAM
            )
            self.client.connect((HOST, PORT))
            self.reader = self.client.makefile("rb")

            login = {"type": "VIEWER_LOGIN"}
            self.client.sendall(encode_message(login))

            response = json.loads(
                self.reader.readline().decode("utf-8")
            )

            if response.get("type") != "OK":
                raise RuntimeError("Viewer login failed")

            self.running = True
            self.status.config(text="Connected", fg="green")
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)

            self.update_readings()

        except Exception as e:
            self.close_connection()
            messagebox.showerror("Connection Error", str(e))

    def update_readings(self):
        if not self.running:
            return

        try:
            request = {"type": "GET_READINGS"}
            self.client.sendall(encode_message(request))

            response = json.loads(
                self.reader.readline().decode("utf-8")
            )

            print("Viewer received:", response)

            if response.get("type") == "READINGS":
                # Corrected: server sends readings under "data"
                readings = response.get("data", {})

                if readings:
                    sensor_id = list(readings.keys())[0]
                    data = readings[sensor_id]

                    self.sensor_label.config(
                        text=f"Sensor: {sensor_id}"
                    )

                    self.temperature_label.config(
                        text=f"Temperature: {data['temperature']} °C"
                    )

                    self.humidity_label.config(
                        text=f"Humidity: {data['humidity']} %"
                    )
                else:
                    self.sensor_label.config(text="Sensor: No data yet")
                    self.temperature_label.config(
                        text="Temperature: -- °C"
                    )
                    self.humidity_label.config(
                        text="Humidity: -- %"
                    )

            self.root.after(3000, self.update_readings)

        except Exception as e:
            self.stop_monitoring()
            messagebox.showerror("Monitoring Error", str(e))

    def close_connection(self):
        if self.reader:
            try:
                self.reader.close()
            except OSError:
                pass

        if self.client:
            try:
                self.client.close()
            except OSError:
                pass

        self.reader = None
        self.client = None

    def stop_monitoring(self):
        self.running = False

        if self.client:
            try:
                self.client.sendall(
                    encode_message({"type": "DISCONNECT"})
                )
                if self.reader:
                    self.reader.readline()
            except (OSError, ValueError):
                pass

        self.close_connection()

        self.status.config(text="Disconnected", fg="red")
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)

    def on_close(self):
        self.stop_monitoring()
        self.root.destroy()


root = tk.Tk()
app = SensorViewer(root)
root.mainloop()
