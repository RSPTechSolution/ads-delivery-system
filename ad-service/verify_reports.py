import requests
import json
import time

base_url = "http://localhost:8000"

def fetch_report(endpoint):
    try:
        res = requests.get(f"{base_url}{endpoint}")
        print(f"\n--- {endpoint} ---")
        if res.status_code == 200:
            print(json.dumps(res.json(), indent=2))
        else:
            print(f"Error: {res.status_code} - {res.text}")
    except Exception as e:
        print(f"Error fetching {endpoint}: {e}")

time.sleep(1) # Wait for background tasks
fetch_report("/reports/system/integrity")
fetch_report("/reports/system/latency")
fetch_report("/reports/system/rejections")
