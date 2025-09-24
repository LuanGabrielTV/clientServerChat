import threading

class EventSingleton:
    ws_closed_event = threading.Event()