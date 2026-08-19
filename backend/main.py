from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from database.models import SessionLocal, InterventionLog, init_db
import uvicorn
import redis
import json
import os

print("⚙️ Checking Tier 2 Database...")
init_db()

app = FastAPI(title="OmniCabin OS - Edge Orchestrator")
r = redis.Redis(host='localhost', port=6379, decode_responses=True)

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

script_dir = os.path.dirname(os.path.abspath(__file__))
workspace_root = os.path.dirname(script_dir)
frontend_path = os.path.join(workspace_root, "frontend")

if os.path.exists(frontend_path):
    app.mount("/frontend", StaticFiles(directory=frontend_path), name="frontend")
else:
    print(f"❌ FOLDER ERROR: Could not find frontend at {frontend_path}")

@app.get("/telemetry/live")
def get_live_car_data():
    raw_vhal = r.get("omnicabin/telemetry/vhal")
    raw_face = r.get("omnicabin/telemetry/facemesh")
    raw_geo = r.get("omnicabin/telemetry/geo")
    raw_ambient = r.get("omnicabin/telemetry/ambient") # Fetch the new ambient state
    
    return {
        "vehicle_state": json.loads(raw_vhal) if raw_vhal else {"speed_kmh":0, "rpm":0, "gear":"P"},
        "driver_state": json.loads(raw_face) if raw_face else {"drowsy":False, "eye_gap":"0.000"},
        "geo_state": json.loads(raw_geo) if raw_geo else {"landmark": None, "fact": None},
        "ambient_state": json.loads(raw_ambient) if raw_ambient else {"hvac_temp": 22, "lighting": "NORMAL"}
    }

@app.get("/logs/interventions")
def get_intervention_logs():
    db = SessionLocal()
    logs = db.query(InterventionLog).order_by(InterventionLog.timestamp.desc()).limit(10).all()
    db.close()
    return logs

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)