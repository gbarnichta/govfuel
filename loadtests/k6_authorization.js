import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  vus: 200,
  duration: "5m",
  thresholds: {
    http_req_duration: ["p(95)<800"],
    http_req_failed: ["rate<0.02"],
  },
};

const BASE_URL = __ENV.BASE_URL || "http://localhost:8000";

export default function () {
  const payload = JSON.stringify({
    vehicle_id: 1,
    station_id: 1,
    liters: 30,
    price_per_liter: 290,
    odometer: 10000,
    transaction_time: new Date().toISOString(),
    gps_lat: 18.4861,
    gps_lon: -69.9312,
    receipt_number: null,
  });

  const params = {
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${__ENV.TOKEN || ""}`,
    },
  };

  const res = http.post(`${BASE_URL}/approvals/evaluate`, payload, params);
  check(res, {
    "status 200/201": (r) => r.status === 200 || r.status === 201,
  });
  sleep(0.3);
}
