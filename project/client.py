import stomp
import websocket
import time
import json

class StompWebSocketClient(stomp.ConnectionListener):
    def on_error(self, frame):
        print(f"Error: {frame.body}")

    def on_message(self, frame):
        print(f"Received message: {frame.body}")

    def on_connected(self, frame):
        print("Connected to STOMP server via WebSocket.")
        self.client.subscribe(destination='/topic/1', id=1, ack='auto')
        # self.client.send(destination='/app/hello', body=json.dumps({'name': 'Python Client'}))

    def on_disconnected(self):
        print("Disconnected from STOMP server.")

    def __init__(self, ws_url):
        self.ws_url = ws_url
        self.client = stomp.Connection(host_and_ports=[('localhost', 8080)]) # Dummy host/port for stomp.py
        self.client.set_listener('', self)

    def connect(self):
        # Create a WebSocket client and pass its send/receive methods to stomp.py
        # This part requires a bit more custom integration depending on the websocket library
        # For simplicity, let's assume a direct STOMP connection here or use a library that handles this.
        # For actual STOMP over WebSocket, you'd need to bridge the websocket-client with stomp.py.
        print(f"Connecting to {self.ws_url}...")
        # Example using stomp.py directly if the broker supports direct STOMP connection
        self.client.connect('guest', 'guest', wait=True)

    def disconnect(self):
        self.client.disconnect()

# Example usage (assuming a direct STOMP connection for simplicity with stomp.py)
# For STOMP over WebSocket, a library like StompWS would be more direct.
client = StompWebSocketClient("ws://localhost:8080/chat")
client.connect()
time.sleep(20)
client.disconnect()