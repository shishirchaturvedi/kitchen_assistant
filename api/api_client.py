import requests

class BackendClient:
    def __init__(self, server_url="http://192.168.0.25:8080"):
        self.server_url = server_url

    def motion_detected(self):
        try:
            requests.post(f"{self.server_url}/api/motion-detected")
        except Exception as e:
            print("Failed to notify backend:", e)
