# IoT-Sensor-Monitoring-System

This project is a Simple IoT Sensor Collector where multiple simulated sensor clients send environmental readings to a central server. The server acts as a hub, storing the latest readings received from each sensor, while a separate viewer client can connect to request and display the current data in real-time.

# Problem Description and Intended Users

Managing data from distributed sensors often requires a centralized system to prevent data fragmentation. This system solves that by:
* Collecting readings from multiple simulated sensors in one central place.
* Storing and updating the latest reading received from each sensor.
* Allowing viewer clients to request and view the current sensor readings.
* Supporting multiple clients communicating with the server at the same time.

Intended Users:
* This system is designed for users who need to monitor environmental information—such as temperature, humidity, and other metrics—and view the latest aggregated data from multiple remote sensors in a single interface.

# Main Features

* **Sensor Connection:** Multiple simulated sensors will be able to connect to the server at the same time.
* **Sensor Identification:** Each sensor will identify itself when connecting so the server can recognize where each reading is coming from.
* **Sending Sensor Readings:** The sensor clients will automatically send readings to the server every few seconds.
* **Storing the Latest Readings:** The server will keep the most recent reading received from each connected sensor.
* **Viewer Client:** A separate viewer client will be able to connect to the server and request the latest sensor readings.
* **Displaying Current Readings:** When requested, the server will send the stored readings to the viewer so they can be displayed clearly.
* **Graphical User Interface:** A graphical viewer displays temperature and humidity readings from multiple sensors.
* **Client Disconnection:** Sensor and viewer clients will be able to disconnect without interrupting the server or the other connected clients.
* **Basic Error Handling:** The server will handle incorrect messages or unexpected disconnections without crashing.

# System Architecture & Protocol

The system utilizes a client-server architecture communicating over TCP sockets. All data exchanged between the server, sensors, and viewers is formatted as JSON messages. To handle multiple simultaneous connections, the server utilizes Python's threading capabilities.

# Tools and Libraries

**Python 3:** The core programming language used for the project.

**Built-in Python Modules:**

* **socket:** For establishing TCP communication between the server and clients.
* **threading:** To allow the server to manage multiple client connections concurrently.
* **json:** For encoding and decoding the message payloads.
* **time:** To manage the frequency of automated sensor data transmissions.
* **random:** To generate simulated temperature and humidity readings.
* **sys:** To allow sensor IDs to be specified through command-line arguments.
* **tkinter:** To create the graphical user interface for displaying sensor readings.
* **unittest:** To test message validation, encoding, and sensor data storage.

**Wireshark:** Used for network packet analysis to capture and inspect TCP traffic during testing and debugging.

**Git & GitHub:** For version control and team collaboration.

# How to Run

Make sure Python 3 is installed and open the project folder in VS Code.

## 1. Start the Server

Open a terminal and run:

```bash
python server.py
```

The server listens on IP address 127.0.0.1 and TCP port 6000.

## 2. Start the Sensor Clients

Open three separate terminals and run one of the following commands in each terminal:

```bash
python sensor_client.py S1
```

```bash
python sensor_client.py S2
```

```bash
python sensor_client.py S3
```

Each sensor sends simulated temperature and humidity readings to the server every two seconds.

## 3. Start the Viewer Client

Open another terminal and run:

```bash
python viewer_client.py
```

The viewer requests and displays the latest readings from all sensors every two seconds.

## 4. Start the Graphical Viewer

Open another terminal and run:

```bash
python viewer_gui.py
```

Click Start Monitoring to connect to the server and display the latest sensor readings.

Click Stop Monitoring to disconnect from the server.

## 5. Run the Unit Tests

To test message validation, message encoding, and sensor data storage, run:

```bash
python -m unittest -v test_messages
```

The test file contains 18 unit tests.

## 6. Network Traffic Analysis

Open Wireshark and select the loopback capture interface.

Apply the following display filter:

```text
tcp.port == 6000
```

This allows the TCP communication between the server, sensor clients, and viewer clients to be inspected.

## 7. Stop the System

Press Ctrl+C in the sensor or console viewer terminals to disconnect normally.

For the graphical viewer, click Stop Monitoring or close the window.

Press Ctrl+C in the server terminal to stop the server.
