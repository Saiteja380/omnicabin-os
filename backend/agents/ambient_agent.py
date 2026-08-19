import time
import json
import redis
import sys
import os

# Add the parent directory to the path so we can import the database models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.models import SessionLocal, DriverProfile

# Tier 1 Connection
r = redis.Redis(host='localhost', port=6379, decode_responses=True)

class AmbientAgent:
    def __init__(self):
        self.agent_name = "Ambient-Beta"
        print(f"🌡️  {self.agent_name} is online. Managing cabin climate and lighting...")
        
        # Connect to Tier 2 (SQLite) to get the driver's preferences
        self.db = SessionLocal()
        self.driver_profile = self.get_active_driver()
        
        self.current_ac_temp = self.driver_profile.base_temp_c if self.driver_profile else 22
        print(f"👤 Active Profile: {self.driver_profile.name if self.driver_profile else 'Guest'}")
        print(f"❄️  Base AC Target: {self.current_ac_temp}°C")

    def get_active_driver(self):
        """Fetches the first driver profile from SQLite for the demo."""
        profile = self.db.query(DriverProfile).first()
        if not profile:
            print("⚠️ No driver profile found in SQLite. Creating default 'J Sai Teja' profile.")
            profile = DriverProfile(name="J Sai Teja", base_temp_c=22, ui_theme="dark")
            self.db.add(profile)
            self.db.commit()
            self.db.refresh(profile)
        return profile

    def get_data(self, topic):
        raw = r.get(topic)
        return json.loads(raw) if raw else None

    def monitor_loop(self):
        cooldown = 0
        
        while True:
            face = self.get_data("omnicabin/telemetry/facemesh")
            is_drowsy = face.get("drowsy", False) if face else False

            # --- AMBIENT LOGIC ---
            if is_drowsy and cooldown == 0:
                # Emergency Wake-Up Protocol
                target_temp = 16 
                print(f"❄️ [AMBIENT ACTION] Biometric stress detected! Dropping HVAC to {target_temp}°C.")
                print(f"💡 [AMBIENT ACTION] Shifting cabin lighting to High-Contrast RED.")
                
                # Broadast to the React Frontend
                ambient_state = {"hvac_temp": target_temp, "lighting": "RED"}
                r.set("omnicabin/telemetry/ambient", json.dumps(ambient_state))
                
                # Set a 10-second cooldown so we don't spam the AC controls
                cooldown = 20 
            
            elif not is_drowsy and cooldown == 0:
                # Return to baseline comfort if the driver is awake
                base = self.driver_profile.base_temp_c if self.driver_profile else 22
                target_temp = base
                
                ambient_state = {"hvac_temp": target_temp, "lighting": "NORMAL"}
                r.set("omnicabin/telemetry/ambient", json.dumps(ambient_state))

            if cooldown > 0:
                cooldown -= 1

            time.sleep(0.5)

if __name__ == "__main__":
    agent = AmbientAgent()
    try:
        agent.monitor_loop()
    except KeyboardInterrupt:
        print("\nStopping Ambient Agent...")