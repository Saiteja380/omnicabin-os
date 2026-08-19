import time
import json
import redis
import sys
import os

# Add backend directory to path to access the database module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.models import log_intervention

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

class SafetyAgent:
    def __init__(self):
        # We no longer need to manually manage the DB session here
        self.drowsy_active = False
        self.speed_active = False

    def monitor(self):
        print("🛡️ Safety Agent (Guardian-Alpha): Monitoring Speed & Fatigue...")
        while True:
            v_raw = r.get("omnicabin/telemetry/vhal")
            f_raw = r.get("omnicabin/telemetry/facemesh")
            v = json.loads(v_raw) if v_raw else {}
            f = json.loads(f_raw) if f_raw else {}

            speed = v.get("speed_kmh", 0)
            drowsy = f.get("drowsy", False)

            # 1. Drowsiness Logic (Red Alert)
            if speed > 10 and drowsy:
                if not self.drowsy_active:
                    action_msg = f"FATIGUE ALERT triggered at {speed}km/h"
                    print(f"🚨 [PRIORITY 0] {action_msg}")
                    log_intervention("Guardian-Alpha", action_msg)
                    self.drowsy_active = True
            else: 
                self.drowsy_active = False

            # 2. Speeding Logic (Yellow Alert)
            if speed > 120:
                if not self.speed_active:
                    action_msg = f"SPEEDING WARNING: {speed}km/h exceeds 120km/h limit"
                    print(f"⚠️ [PRIORITY 1] {action_msg}")
                    log_intervention("Guardian-Alpha", action_msg)
                    self.speed_active = True
            else: 
                self.speed_active = False

            time.sleep(0.5)

if __name__ == "__main__":
    SafetyAgent().monitor()