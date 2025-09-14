from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class SafetyTip(BaseModel):
    id: str
    category: str
    title: str
    description: str
    icon: str
    priority: str = "medium"  # low, medium, high
    created_at: datetime = Field(default_factory=datetime.now)

class CyberLaw(BaseModel):
    id: str
    country: str
    law_name: str
    section: str
    description: str
    punishment: str
    fine_amount: Optional[str] = None
    imprisonment: Optional[str] = None

class QuizQuestion(BaseModel):
    id: str
    question: str
    options: List[str]
    correct_answer: int  # Index of correct option
    explanation: str
    category: str
    difficulty: str = "medium"  # easy, medium, hard

class QuizResult(BaseModel):
    score: int
    total_questions: int
    percentage: float
    badge: str
    feedback: str

class SafetyAlert(BaseModel):
    id: str
    title: str
    message: str
    alert_type: str  # warning, info, critical
    active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class TipsResponse(BaseModel):
    tips: List[SafetyTip]
    total: int

class LawsResponse(BaseModel):
    laws: List[CyberLaw]
    total: int

class QuizResponse(BaseModel):
    questions: List[QuizQuestion]
    total: int
