import time, json, redis
r = redis.Redis(host='localhost', port=6379, decode_responses=True)

class GeoAgent:
    def __init__(self):
        self.odometer = 0.0
        self.landmarks = [
            {"name": "Vinewood Sign", "fact": "The 1923 icon of Los Santos.", "dist": 0.3},
            {"name": "Maze Bank Tower", "fact": "Tallest skyscraper in San Andreas.", "dist": 1.2},
            {"name": "Del Perro Pier", "fact": "Famous for the Ferris Whale wheel.", "dist": 2.5},
            {"name": "L.S. International", "fact": "The primary hub for state travel.", "dist": 4.5}
        ]
        self.visited = []
        r.delete("omnicabin/telemetry/geo")

    def monitor(self):
        print("🌍 Geo-Gamma Active (Speed-Aware Mode)...")
        while True:
            v_raw = r.get("omnicabin/telemetry/vhal")
            f_raw = r.get("omnicabin/telemetry/facemesh")
            v = json.loads(v_raw) if v_raw else {}
            f = json.loads(f_raw) if f_raw else {}

            # HIERARCHY: Yield ONLY for Drowsiness. 
            # Landmarks SHOULD show during high-speed warnings.
            if f.get("drowsy", False):
                r.set("omnicabin/telemetry/geo", json.dumps({"landmark": None, "fact": None}))
                time.sleep(0.5)
                continue

            speed = v.get("speed_kmh", 0)
            self.odometer += (speed / 3600.0) * 0.5

            for lm in self.landmarks:
                if self.odometer >= lm["dist"] and lm["name"] not in self.visited:
                    r.set("omnicabin/telemetry/geo", json.dumps({"landmark": lm["name"], "fact": lm["fact"]}))
                    self.visited.append(lm["name"])
                    print(f"📍 Landmark: {lm['name']}")
            time.sleep(0.5)

if __name__ == "__main__":
    GeoAgent().monitor()