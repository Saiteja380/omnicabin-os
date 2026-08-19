from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime
import uuid
import os

# Ensure the database directory exists
DB_DIR = os.path.join(os.getcwd(), "backend", "database")
if not os.path.exists(DB_DIR):
    os.makedirs(DB_DIR)

Base = declarative_base()

class DriverProfile(Base):
    """Persistent driver settings for Honda's 'Man Maximum' philosophy."""
    __tablename__ = 'driver_profiles'
    
    driver_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    base_temp_c = Column(Integer, default=22)
    ui_theme = Column(String, default='dark')

class InterventionLog(Base):
    """Audit logs for Tier 2 Dealership SaaS insights."""
    __tablename__ = 'intervention_logs'
    
    log_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    driver_id = Column(String, ForeignKey('driver_profiles.driver_id'))
    timestamp = Column(DateTime, default=datetime.datetime.now)
    trigger_agent = Column(String, nullable=False)
    action_taken = Column(String, nullable=False)

# Connection to our localized Micro Edge Data Center
DATABASE_URL = f"sqlite:///{os.path.join(DB_DIR, 'omnicabin_local.db')}"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initializes the persistent schema and a default demo driver."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    # Create a Default Driver for the demo if none exists
    if not db.query(DriverProfile).filter(DriverProfile.name == "Demo Driver").first():
        demo_driver = DriverProfile(name="Demo Driver", base_temp_c=22)
        db.add(demo_driver)
        db.commit()
    db.close()
    print("✅ Database Tier 2 (Persistent) & Demo Profile Initialized.")

def log_intervention(agent_name, action_desc):
    """Simple helper for agents to log events without boilerplate code."""
    db = SessionLocal()
    driver = db.query(DriverProfile).first() # Grab the demo driver
    new_log = InterventionLog(
        driver_id=driver.driver_id if driver else None,
        trigger_agent=agent_name,
        action_taken=action_desc
    )
    db.add(new_log)
    db.commit()
    db.close()