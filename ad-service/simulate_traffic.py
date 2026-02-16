import requests
import time
import random

url = "http://localhost:8000/ad/request"
placements = ["leaderboard", "sidebar", "popup", "feed"]
platforms = ["mobile", "desktop", "tablet"]

print("Starting traffic simulation...")

for i in range(20):
    payload = {
        "placement_type": random.choice(placements),
        "platform": random.choice(platforms),
        "visitor_id": f"test_user_{i}",
        "focus_area": "technology" if i % 2 == 0 else "finance",
        "capability": "video" if i % 3 == 0 else "image"
    }
    
    try:
        start = time.time()
        res = requests.post(url, json=payload)
        lat = (time.time() - start) * 1000
        print(f"Request {i+1}: Status {res.status_code}, Latency {lat:.2f}ms")
    except Exception as e:
        print(f"Request {i+1} failed: {e}")
    
    time.sleep(0.1)

print("Simulation complete.")
