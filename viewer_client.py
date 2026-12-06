
import socket
import json
import time

from messages import encode_message

HOST = "127.0.0.1"
PORT = 6000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    client.connect((HOST, PORT))
    print("Connected to server!")

    with client.makefile("rb") as reader:

        # Login as a viewer
        login = {
            "type": "VIEWER_LOGIN"
        }

        client.sendall(encode_message(login))

        response = json.loads(reader.readline().decode("utf-8"))
        print("Login response:", response)

        if response["type"] != "OK":
            raise RuntimeError("Viewer login failed")

        print("\nViewer started. Press Ctrl+C to stop.\n")

        try:
            while True:

                # Request latest sensor readings
                request = {
                    "type": "GET_READINGS"
                }

                client.sendall(encode_message(request))

                response = json.loads(reader.readline().decode("utf-8"))

                if response["type"] == "READINGS":

                    print("========== SENSOR READINGS ==========")

                    readings = response["data"]

                    if not readings:
                        print("No sensor readings available yet.")

                    for sensor_id, values in readings.items():
                        print(f"\nSensor: {sensor_id}")
                        print(f"Temperature: {values['temperature']} °C")
                        print(f"Humidity: {values['humidity']} %")

                    print("=====================================\n")

                else:
                    print("Server response:", response)

                time.sleep(2)

        except KeyboardInterrupt:
            print("\nStopping viewer...")

        # Disconnect
        client.sendall(encode_message({
            "type": "DISCONNECT"
        }))

        response = json.loads(reader.readline().decode("utf-8"))
        print("Disconnect response:", response)

except (OSError, RuntimeError, ValueError) as e:
    print("Error:", e)

finally:
    client.close()
    print("Connection closed")
