import redis
import json

# Node A: Micro Edge Server [cite: 26]
# Connects to the local Redis instance for high-speed state management
try:
    # decode_responses=True ensures we get strings, not byte data
    redis_db = redis.Redis(host='localhost', port=6379, decode_responses=True)
except Exception as e:
    print(f"CRITICAL: Redis connection failed: {e}")

def update_telemetry(key, data):
    """Updates high-frequency telemetry in the ephemeral state[cite: 82]."""
    # Key format example: 'telemetry:vhal' or 'telemetry:icms'
    redis_db.set(f"telemetry:{key}", json.dumps(data))

def get_telemetry(key):
    """Retrieves the latest state for AI Agents or the Gateway[cite: 116, 117]."""
    data = redis_db.get(f"telemetry:{key}")
    return json.loads(data) if data else None