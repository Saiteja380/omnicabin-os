import sqlite3
import pandas as pd
import os
import time

DB_PATH = "backend/database/omnicabin_local.db"

def run_audit_dashboard():
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print("==================================================")
        print("   OMNICABIN OS - REAL-TIME SECURITY AUDIT LOG    ")
        print("   (Displaying Tier 2 Persistent Data)            ")
        print("==================================================\n")
        
        if not os.path.exists(DB_PATH):
            print("⏳ Waiting for first intervention log...")
        else:
            conn = sqlite3.connect(DB_PATH)
            # Query the logs and join with the driver name
            query = """
                SELECT L.timestamp, D.name as Driver, L.trigger_agent as Agent, L.action_taken as Action
                FROM intervention_logs L
                JOIN driver_profiles D ON L.driver_id = D.driver_id
                ORDER BY L.timestamp DESC
                LIMIT 10
            """
            df = pd.read_sql_query(query, conn)
            
            if df.empty:
                print("🟢 SYSTEM STATUS: SECURE. No interventions recorded.")
            else:
                print(df.to_string(index=False))
                print("\n" + "-"*50)
                print(f"Total Interventions Logged: {len(df)}")
            
            conn.close()
        
        print("\n[Ctrl+C to Exit Audit Mode]")
        time.sleep(2) # Refresh the view every 2 seconds

if __name__ == "__main__":
    try:
        run_audit_dashboard()
    except KeyboardInterrupt:
        print("\nExiting Audit View.")