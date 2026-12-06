import socket #lets program communicate over network using tcp
import threading # lets the server handle several clients at once

from messages import ( #imported from the messages class which is done by data lead
    parse_message, #turns a message recieved from client into data that the server can use by turning the bytes recieved from socket into a python dictionary
    encode_message, #converts the response into bytes the socket can transmit.
    make_ok, #creating different response messages
    make_error, 
    make_readings,
    ProtocolError, #used when a message is invalid
    SensorStore # holds the latest readings
)

HOST = "127.0.0.1" #the network address that the server listens on. clients use this address to find the server
PORT = 6000 #is the communication channel number clients connect to.

# Shared storage for all sensor readings
store = SensorStore() #creates one shared place for all sensor readings. every. client handler uses this same store

#this entire first section prepares the serve , it hasnt connected to any clients yet






                           #where client came from 

def handle_client(client, address): #handling one client  , runs for one connected line in its own thread
    print("Client connected:", address)

    role = None 
    sensor_id = None 

    try:
        with client: #ensures the connection gets closed when the handler finishes
            with client.makefile("rb") as reader: #gives the server a way to read incoming bytes from that connection, one line at a time.
                # wraps the socket in a file-like object called reader.

                while True:
                    line = reader.readline() # waits for the client's next message 

                    # Client closed the connection , (readline() returns empty value)
                    if not line:
                        break

                    try:
                        message = parse_message(line) #converts the bytes the server just read into a python dictionary
                        msg_type = message["type"] # gets the message’s type, such as "SENSOR_LOGIN" or "SENSOR_DATA". The server uses it to decide what to do next.

                        print("Received:", message)

                        # Sensor login
                        if msg_type == "SENSOR_LOGIN": # runs when the message's type is sensor_login
                            if role is not None: #if the connection already has a role, the server rejects another login on the same connection
                                response = make_error("Already logged in")
                            else:
                                role = "sensor"
                                sensor_id = message["sensor_id"]
                                
                                print(f"Sensor {sensor_id} logged in")
                                response = make_ok("Sensor logged in")

                        # Viewer login
                        elif msg_type == "VIEWER_LOGIN":
                            if role is not None:
                                response = make_error("Already logged in")
                            else:
                                role = "viewer"
                                response = make_ok("Viewer logged in")

                        # Receive sensor readings
                        elif msg_type == "SENSOR_DATA":
                            if role != "sensor":
                                response = make_error(
                                    "Sensor login required"
                                )

                            elif message["sensor_id"] != sensor_id:
                                response = make_error(
                                    "Sensor ID does not match login"
                                )

                            else:
                                store.update(
                                    sensor_id,
                                    message["temperature"],
                                    message["humidity"]
                                )

                                response = make_ok("Reading saved")

                        # Send readings to viewer
                        elif msg_type == "GET_READINGS":
                            if role != "viewer":
                                response = make_error(
                                    "Viewer login required"
                                )
                            else:
                                readings = store.snapshot()
                                response = make_readings(readings)

                        # Disconnect
                        elif msg_type == "DISCONNECT":
                            response = make_ok("Disconnected")
                            client.sendall(encode_message(response))
                            break
                        else:
                            response = make_error("Unknown message type")

                        # Send response to client
                        client.sendall(encode_message(response))

                    except ProtocolError as e:
                        error = make_error(str(e))
                        client.sendall(encode_message(error))

    except (ConnectionError, OSError) as e:
        print("Connection error:", address, e)

    finally:
        print("Client disconnected:", address)


# Create TCP server
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

server.bind((HOST, PORT))
server.listen()

print(f"Server is listening on {HOST}:{PORT}")

try:
    while True:
        client, address = server.accept()

        thread = threading.Thread(
            target=handle_client,
            args=(client, address),
            daemon=True
        )

        thread.start()

except KeyboardInterrupt:
    print("\nServer stopped.")

finally:
    server.close()
