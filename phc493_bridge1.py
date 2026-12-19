import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests
import tinytuya

# --- General Configuration ---
HTTP_HOST = "127.0.0.1"
HTTP_PORT = 8765
OUTPUT_FILE = "latest_hydrolink_packet.json"
POLL_SECONDS = 60
STALE_AFTER_SECONDS = 180  # Mark sensor stale if no fresh reading in 3 min

# --- PHC-493 (Tuya) Configuration ---
TARGET_DEVICE_ID = "eb2b2c501b63d40792mgfs"
DP_TEMP_C10 = "8"   # 250 -> 25.0 C -> 77.0 F
DP_PH = "106"       # 567 -> 5.67 pH
DP_EC_US = "116"    # 1394 -> 1.39 mS/cm

# --- AC Infinity Configuration ---
ACI_BASE_URL = "https://www.acinfinityserver.com"
ACI_HEADERS = {
    "User-Agent": "ACController/1.8.2 (com.acinfinity.humiture; build:489; iOS 16.5.0) Alamofire/5.4.4",
    "Content-Type": "application/x-www-form-urlencoded; charset=utf-8",
}

# --- Shared State ---
packet_lock = threading.Lock()
latest_packet = {
    "deviceId": "PHC-493-TOTE-01",
    "protocol": "local-http-v2",
    "source": "phc493+aci-controller-79",
    "slot": "mid",
    "timestamp": None,
    "staleAfterSeconds": STALE_AFTER_SECONDS,
    "readings": {
        "resPh": None,
        "resEc": None,
        "waterTempF": None,
        "airTempF": None,
        "rhPct": None,
        "vpdKpa": None,
    },
    "phc": {
        "deviceId": TARGET_DEVICE_ID,
        "ip": None,
        "mode": "offline",
        "lastUpdated": None,
        "lastUpdatedEpoch": None,
        "lastError": None,
    },
    "aci": {
        "deviceId": None,
        "mode": "offline",
        "lastUpdated": None,
        "lastUpdatedEpoch": None,
        "lastError": None,
    },
}


def now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def save_packet_locked():
    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        json.dump(latest_packet, out, indent=2)


# --- AC Infinity Client with Token Caching ---
class ACInfinityClient:
    def __init__(self):
        self.token = None

    def login(self):
        email = os.getenv("ACI_EMAIL")
        password = os.getenv("ACI_PASSWORD")
        if not email or not password:
            raise RuntimeError("Missing ACI_EMAIL or ACI_PASSWORD environment variables.")

        login_resp = requests.post(
            f"{ACI_BASE_URL}/api/user/appUserLogin",
            data={"appEmail": email, "appPasswordl": password},
            headers=ACI_HEADERS,
            timeout=15,
        )
        login_data = login_resp.json()
        if login_data.get("code") != 200:
            raise RuntimeError(f"ACI login failed: {login_data}")

        self.token = login_data["data"]["appId"]

    def fetch_first_device(self):
        if not self.token:
            self.login()

        dev_resp = requests.post(
            f"{ACI_BASE_URL}/api/user/devInfoListAll",
            data={"userId": self.token},
            headers={**ACI_HEADERS, "token": self.token},
            timeout=15,
        )
        dev_data = dev_resp.json()

        # Re-authenticate once if token expired or was rejected
        if dev_data.get("code") != 200:
            self.token = None
            self.login()
            dev_resp = requests.post(
                f"{ACI_BASE_URL}/api/user/devInfoListAll",
                data={"userId": self.token},
                headers={**ACI_HEADERS, "token": self.token},
                timeout=15,
            )
            dev_data = dev_resp.json()
            if dev_data.get("code") != 200:
                raise RuntimeError(f"ACI device fetch failed: {dev_data}")

        devices = dev_data.get("data", [])
        if not devices:
            raise RuntimeError("No AC Infinity controllers found on this account.")

        d = devices[0]
        info = d.get("deviceInfo") or {}
        name = d.get("devName", "AC Infinity Device")

        temp_f_raw = info.get("temperatureF")
        temp_c_raw = info.get("temperature")
        rh_raw = info.get("humidity")
        vpd_raw = info.get("vpdnums")

        if temp_f_raw is not None:
            air_temp_f = round(temp_f_raw / 100.0, 1)
        elif temp_c_raw is not None:
            air_temp_f = round(((temp_c_raw / 100.0) * 9.0 / 5.0) + 32.0, 1)
        else:
            air_temp_f = None

        rh_pct = round(rh_raw / 100.0, 1) if rh_raw is not None else None
        vpd_kpa = round(vpd_raw / 100.0, 2) if vpd_raw is not None else None
        mode = "live" if d.get("online") == 1 else "cached"

        return {
            "deviceId": name,
            "mode": mode,
            "airTempF": air_temp_f,
            "rhPct": rh_pct,
            "vpdKpa": vpd_kpa,
        }


def aci_poll_loop():
    client = ACInfinityClient()
    while True:
        try:
            aci = client.fetch_first_device()
            ts = now_iso()
            epoch = int(time.time())
            with packet_lock:
                latest_packet["readings"]["airTempF"] = aci["airTempF"]
                latest_packet["readings"]["rhPct"] = aci["rhPct"]
                latest_packet["readings"]["vpdKpa"] = aci["vpdKpa"]
                latest_packet["aci"]["deviceId"] = aci["deviceId"]
                latest_packet["aci"]["mode"] = aci["mode"]
                latest_packet["aci"]["lastUpdated"] = ts
                latest_packet["aci"]["lastUpdatedEpoch"] = epoch
                latest_packet["aci"]["lastError"] = None
                latest_packet["timestamp"] = ts
                save_packet_locked()
            print(
                f"[{time.strftime('%H:%M:%S')}] [ACI] {aci['deviceId']} ({aci['mode']}): "
                f"{aci['airTempF']} F | {aci['rhPct']}% RH | {aci['vpdKpa']} kPa"
            )
        except Exception as e:
            with packet_lock:
                latest_packet["aci"]["mode"] = "offline"
                latest_packet["aci"]["lastError"] = str(e)
                save_packet_locked()
            print(f"[{time.strftime('%H:%M:%S')}] [ACI ERROR] {e}")

        time.sleep(POLL_SECONDS)


def load_phc493_meter():
    """Load PHC-493 config gracefully without crashing the entire bridge."""
    if not os.path.exists("devices.json"):
        return None, None, "devices.json not found in bridge folder."

    with open("devices.json", "r", encoding="utf-8") as f:
        devices = json.load(f)

    dev_info = next((d for d in devices if d.get("id") == TARGET_DEVICE_ID), None)
    if not dev_info:
        return None, None, f"Device {TARGET_DEVICE_ID} not found in devices.json."

    meter = tinytuya.OutletDevice(
        dev_id=dev_info["id"],
        address=dev_info["ip"],
        local_key=dev_info["key"],
        version=float(dev_info.get("version", 3.3)),
    )
    return meter, dev_info["ip"], None


def phc493_poll_loop():
    meter, ip, err = load_phc493_meter()
    if err:
        with packet_lock:
            latest_packet["phc"]["mode"] = "offline"
            latest_packet["phc"]["lastError"] = err
            save_packet_locked()
        print(f"[{time.strftime('%H:%M:%S')}] [PHC-493 DISABLED] {err}")
        return

    with packet_lock:
        latest_packet["phc"]["ip"] = ip

    print(f"Connected to PHC-493 ({ip}).")

    while True:
        try:
            data = meter.status()
            dps = data.get("dps", {})
            if dps:
                updated = {}
                ts = now_iso()
                epoch = int(time.time())
                with packet_lock:
                    if DP_PH in dps:
                        val = round(float(dps[DP_PH]) / 100.0, 2)
                        latest_packet["readings"]["resPh"] = val
                        updated["resPh"] = val
                    if DP_EC_US in dps:
                        val = round(float(dps[DP_EC_US]) / 1000.0, 2)
                        latest_packet["readings"]["resEc"] = val
                        updated["resEc"] = val
                    if DP_TEMP_C10 in dps:
                        c = float(dps[DP_TEMP_C10]) / 10.0
                        val = round((c * 9.0 / 5.0) + 32.0, 1)
                        latest_packet["readings"]["waterTempF"] = val
                        updated["waterTempF"] = val

                    latest_packet["phc"]["mode"] = "live"
                    latest_packet["phc"]["lastUpdated"] = ts
                    latest_packet["phc"]["lastUpdatedEpoch"] = epoch
                    latest_packet["phc"]["lastError"] = None
                    latest_packet["timestamp"] = ts
                    save_packet_locked()

                print(f"[{time.strftime('%H:%M:%S')}] [PHC-493] {json.dumps(updated)}")
            else:
                with packet_lock:
                    latest_packet["phc"]["mode"] = "stale"
                    latest_packet["phc"]["lastError"] = "No DPS returned (close Tuya Smart app on phone)."
                    save_packet_locked()
                print(
                    f"[{time.strftime('%H:%M:%S')}] [PHC-493] No DPS returned "
                    "(close Tuya Smart app on phone)."
                )
        except Exception as e:
            with packet_lock:
                latest_packet["phc"]["mode"] = "offline"
                latest_packet["phc"]["lastError"] = str(e)
                save_packet_locked()
            print(f"[{time.strftime('%H:%M:%S')}] [PHC-493 ERROR] {e}")

        time.sleep(POLL_SECONDS)


class HydroLinkHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code, payload):
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/latest", "/latest_hydrolink_packet.json"):
            with packet_lock:
                payload = json.loads(json.dumps(latest_packet))
            self._send_json(200, payload)
        else:
            self._send_json(404, {"error": "Not found. Use GET /latest"})

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, format, *args):
        pass


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)

    threading.Thread(target=phc493_poll_loop, daemon=True).start()
    threading.Thread(target=aci_poll_loop, daemon=True).start()

    print(f"HydroLink bridge v2 started.")
    print(f"HTTP endpoint ready at http://localhost:{HTTP_PORT}/latest")
    print("Press Ctrl+C to stop.")

    server = HTTPServer((HTTP_HOST, HTTP_PORT), HydroLinkHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down bridge...")
        server.server_close()


if __name__ == "__main__":
    main()
