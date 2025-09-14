from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.sql import func
from .base import Base

class ScamAttempt(Base):
    __tablename__ = "scam_attempts"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String(50), nullable=False)  # 'text', 'audio', 'video'
    sender = Column(String(255), nullable=True)  # Email, phone, username, etc.
    content = Column(Text, nullable=True)  # Text content or file path
    risk_score = Column(Float, nullable=False)  # 0-100
    risk_level = Column(String(20), nullable=False)  # 'Low', 'Medium', 'High'
    highlighted_indicators = Column(Text, nullable=True)  # JSON string of indicators
    recommendation = Column(Text, nullable=True)
    confidence = Column(Float, nullable=True)  # ML model confidence
    analysis_details = Column(Text, nullable=True)  # JSON string of detailed analysis
    is_verified_scam = Column(Boolean, default=False)  # User verification
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<ScamAttempt(id={self.id}, type={self.type}, risk_level={self.risk_level})>"
