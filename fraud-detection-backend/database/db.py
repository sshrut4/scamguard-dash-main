from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.base import Base, engine, SessionLocal
from models.scam_attempts import ScamAttempt
from models.reports import Report
import os

def init_db():
    """Initialize database and create tables"""
    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully")
        
        # Check if we need to seed the database
        db = SessionLocal()
        try:
            # Check if scam_attempts table has any data
            if db.query(ScamAttempt).count() == 0:
                print("📊 Seeding database with initial data...")
                seed_database()
        finally:
            db.close()
            
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        raise

def get_db_session():
    """Get a database session"""
    return SessionLocal()

def seed_database():
    """Seed the database with initial data"""
    from database.seed import seed_initial_data
    seed_initial_data()

def reset_database():
    """Reset database by dropping and recreating all tables"""
    try:
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        print("🔄 Database reset successfully")
        seed_database()
    except Exception as e:
        print(f"❌ Error resetting database: {e}")
        raise
