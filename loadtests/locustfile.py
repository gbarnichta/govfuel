from locust import HttpUser, task, between
import random
from datetime import datetime, timezone


class GovFuelUser(HttpUser):
    wait_time = between(0.1, 0.8)

    @task(4)
    def list_transactions(self):
        self.client.get("/transactions", headers=self._headers())

    @task(3)
    def list_dashboard(self):
        self.client.get("/dashboard/national-summary", headers=self._headers())

    @task(2)
    def evaluate_approval(self):
        payload = {
            "vehicle_id": random.randint(1, 50),
            "station_id": random.randint(1, 20),
            "liters": round(random.uniform(15, 60), 2),
            "price_per_liter": 290.0,
            "odometer": random.randint(1000, 200000),
            "transaction_time": datetime.now(timezone.utc).isoformat(),
            "gps_lat": 18.4861,
            "gps_lon": -69.9312,
            "receipt_number": None,
        }
        self.client.post("/approvals/evaluate", json=payload, headers=self._headers())

    def _headers(self):
        token = self.environment.parsed_options and getattr(self.environment.parsed_options, "token", None)
        if token:
            return {"Authorization": f"Bearer {token}"}
        return {}
