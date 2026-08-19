import redis
import time
import json
import math
import random # Added missing import

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

def simulate_vhal():
    print("🚀 VHAL Simulator (With 0 km/h Boot Ramp) Started...")
    start_time = time.time()
    
    while True:
        t = time.time()
        elapsed = t - start_time
        
        # Start at 0, ramp up slowly over the first 20 seconds
        if elapsed < 20:
            base_speed = (elapsed / 20.0) * 100  # Accelerate 0 to 100 km/h
        else:
            # Normal sine wave oscillation between 60 and 140
            base_speed = 100 + (math.sin((elapsed - 20) * 0.1) * 40)
        
        # Fixed random module call
        speed = base_speed + (random.random() * 0.5) 
        
        # RPM scales with speed (Idle at 800)
        rpm = 800 + (speed * 30)
        
        data = {
            "speed_kmh": round(max(0, speed), 1),
            "rpm": int(rpm),
            "gear": "D" if speed > 0 else "P",
            "timestamp": t
        }
        
        r.set("omnicabin/telemetry/vhal", json.dumps(data))
        time.sleep(0.2)

if __name__ == "__main__":
    simulate_vhal()