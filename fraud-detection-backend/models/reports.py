from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.sql import func
from .base import Base

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    user_input = Column(Text, nullable=False)  # User's description of the incident
    channel = Column(String(50), nullable=False)  # 'text', 'audio', 'video', 'email', 'phone'
    file_path = Column(String(500), nullable=True)  # Path to uploaded file if any
    sender_info = Column(String(255), nullable=True)  # Sender details provided by user
    incident_type = Column(String(100), nullable=True)  # 'phishing', 'voice_spoofing', 'deepfake', etc.
    severity = Column(String(20), nullable=True)  # 'Low', 'Medium', 'High', 'Critical'
    status = Column(String(20), default='pending')  # 'pending', 'reviewed', 'resolved', 'dismissed'
    admin_notes = Column(Text, nullable=True)  # Admin review notes
    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Report(id={self.id}, channel={self.channel}, status={self.status})>"
