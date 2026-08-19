import subprocess
import time
import sys
import os

print("==================================================")
print("   OMNICABIN OS - MASTER IGNITION SEQUENCE        ")
print("==================================================")

root_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(root_dir)

processes = [
    # FIX 1: Point to the fixed gateway.py instead of mqtt_bridge.py
    {"name": "MQTT-Redis Bridge", "cmd": f"{sys.executable} backend/gateway.py"},
    {"name": "Edge Orchestrator", "cmd": f"{sys.executable} backend/main.py"},
    {"name": "VHAL Simulator", "cmd": f"{sys.executable} backend/vhal_simulator.py"},
    {"name": "Safety Agent", "cmd": f"{sys.executable} backend/agents/safety_agent.py"},
    {"name": "Geo-Context Agent", "cmd": f"{sys.executable} backend/agents/geocontext_agent.py"},
    {"name": "Ambient Agent", "cmd": f"{sys.executable} backend/agents/ambient_agent.py"},
    {"name": "Infotainment UI", "cmd": "npm start", "cwd": os.path.join(root_dir, "frontend", "infotainment")},
    # FIX 2: Added the Mobile Camera UI server
    {"name": "Driver Monitor UI", "cmd": f"{sys.executable} -m http.server 8080", "cwd": os.path.join(root_dir, "frontend", "driver_monitor")}
]

active_processes = []

def start_engine():
    print("⚠️  PRE-FLIGHT: Ensure Redis and Mosquitto are running in the background!\n")
    
    for p in processes:
        print(f"🚀 Booting {p['name']}...")
        proc = subprocess.Popen(p['cmd'], shell=True, cwd=p.get('cwd', root_dir))
        active_processes.append((p['name'], proc))
        time.sleep(2) 
    
    print("\n✅ ALL SYSTEMS ONLINE. DO NOT CLOSE THIS TERMINAL.")
    print("Press Ctrl+C here to safely shut down the vehicle OS.\n")
    
    try:
        while True: time.sleep(1) 
    except KeyboardInterrupt:
        print("\n🛑 INITIATING EMERGENCY SHUTDOWN...")
        for name, proc in active_processes:
            proc.terminate()

if __name__ == "__main__":
    start_engine()