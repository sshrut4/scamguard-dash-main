from sqlalchemy.orm import sessionmaker
from models.base import engine, Base
from models.scam_attempts import ScamAttempt
from models.reports import Report
from datetime import datetime, timedelta
import json
import random

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def seed_initial_data():
    """Initialize database with empty tables (no demo data)"""
    db = SessionLocal()
    
    try:
        # Database is already initialized with empty tables
        # No demo data is added - users will enter their own data
        print("✅ Database initialized successfully (empty tables)")
        print("📝 Users can now enter their own data through the API")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error initializing database: {e}")
        raise
    finally:
        db.close()
