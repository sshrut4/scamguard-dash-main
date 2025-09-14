from typing import List, Dict, Any, Optional
from database import safety_db
from models import SafetyTip, CyberLaw, QuizQuestion, QuizResult, SafetyAlert
import random

class TipsService:
    def __init__(self):
        self.db = safety_db
    
    def get_all_tips(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all safety tips, optionally filtered by category"""
        return self.db.get_tips(category)
    
    def get_tips_by_category(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get tips organized by category"""
        all_tips = self.db.get_tips()
        categories = {}
        
        for tip in all_tips:
            category = tip.get('category', 'General')
            if category not in categories:
                categories[category] = []
            categories[category].append(tip)
        
        return categories
    
    def get_featured_tips(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get featured/high priority tips"""
        all_tips = self.db.get_tips()
        high_priority_tips = [tip for tip in all_tips if tip.get('priority') == 'high']
        
        # If we don't have enough high priority tips, add medium priority ones
        if len(high_priority_tips) < limit:
            medium_priority_tips = [tip for tip in all_tips if tip.get('priority') == 'medium']
            high_priority_tips.extend(medium_priority_tips)
        
        return high_priority_tips[:limit]

class LawsService:
    def __init__(self):
        self.db = safety_db
    
    def get_all_laws(self, country: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all cyber laws, optionally filtered by country"""
        return self.db.get_laws(country)
    
    def get_laws_by_country(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get laws organized by country"""
        all_laws = self.db.get_laws()
        countries = {}
        
        for law in all_laws:
            country = law.get('country', 'Unknown')
            if country not in countries:
                countries[country] = []
            countries[country].append(law)
        
        return countries

class QuizService:
    def __init__(self):
        self.db = safety_db
    
    def get_quiz_questions(self, category: Optional[str] = None, difficulty: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Get quiz questions with optional filters"""
        questions = self.db.get_quiz_questions(category, limit * 2)  # Get more to filter
        
        if difficulty:
            questions = [q for q in questions if q.get('difficulty') == difficulty]
        
        # Randomize questions
        random.shuffle(questions)
        return questions[:limit]
    
    def calculate_quiz_result(self, answers: List[int], questions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate quiz results and determine badge"""
        if len(answers) != len(questions):
            raise ValueError("Number of answers must match number of questions")
        
        correct_count = 0
        for i, answer in enumerate(answers):
            if answer == questions[i].get('correct_answer'):
                correct_count += 1
        
        total_questions = len(questions)
        percentage = (correct_count / total_questions) * 100
        
        # Determine badge based on score
        if percentage >= 90:
            badge = "Cyber Security Expert"
            feedback = "Outstanding! You have excellent cyber security awareness."
        elif percentage >= 75:
            badge = "Cyber Smart"
            feedback = "Great job! You have good cyber security knowledge."
        elif percentage >= 60:
            badge = "Cyber Aware"
            feedback = "Good work! Keep learning to improve your cyber security skills."
        elif percentage >= 40:
            badge = "Needs Practice"
            feedback = "You're on the right track. Practice more to enhance your cyber security awareness."
        else:
            badge = "Cyber Beginner"
            feedback = "Don't worry! Everyone starts somewhere. Keep learning and practicing."
        
        return {
            "score": correct_count,
            "total_questions": total_questions,
            "percentage": round(percentage, 1),
            "badge": badge,
            "feedback": feedback
        }
    
    def get_quiz_categories(self) -> List[str]:
        """Get available quiz categories"""
        questions = self.db.get_quiz_questions(limit=100)  # Get all questions
        categories = set()
        
        for question in questions:
            category = question.get('category')
            if category:
                categories.add(category)
        
        return sorted(list(categories))

class AlertsService:
    def __init__(self):
        self.db = safety_db
    
    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get all active safety alerts"""
        return self.db.get_alerts(active_only=True)
    
    def get_critical_alerts(self) -> List[Dict[str, Any]]:
        """Get critical alerts only"""
        alerts = self.db.get_alerts(active_only=True)
        return [alert for alert in alerts if alert.get('alert_type') == 'critical']

# Service instances
tips_service = TipsService()
laws_service = LawsService()
quiz_service = QuizService()
alerts_service = AlertsService()
