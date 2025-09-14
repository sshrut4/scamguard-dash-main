from typing import List, Dict, Any
import json

def format_risk_level(risk_score: float) -> str:
    """Convert risk score to risk level"""
    if risk_score >= 80:
        return "High"
    elif risk_score >= 50:
        return "Medium"
    else:
        return "Low"

def generate_recommendation(risk_level: str, indicators: List[str], content_type: str) -> str:
    """Generate user-friendly recommendations based on analysis results"""
    
    base_recommendations = {
        "High": "🚨 HIGH RISK: This content contains multiple scam indicators. Do not engage, click links, or provide personal information.",
        "Medium": "⚠️ MEDIUM RISK: This content shows some suspicious patterns. Proceed with caution and verify through official channels.",
        "Low": "✅ LOW RISK: This content appears legitimate, but always verify important communications through official channels."
    }
    
    specific_recommendations = {
        "text": {
            "phishing": "Contact the organization directly through their official website or phone number to verify.",
            "urgent_action": "Be suspicious of urgent requests for personal information or immediate action.",
            "fake_link": "Never click on suspicious links. Type the official website address directly in your browser."
        },
        "audio": {
            "voice_spoofing": "Hang up immediately and call the organization back using their official number.",
            "urgent_tone": "Legitimate organizations rarely use aggressive or threatening language.",
            "personal_info_request": "Never provide personal information over the phone unless you initiated the call."
        },
        "video": {
            "deepfake": "Be cautious of video calls or messages that seem unusual. Verify the person's identity through other means.",
            "manipulation": "Look for inconsistencies in facial movements, lighting, or audio quality.",
            "urgent_video": "Legitimate organizations rarely request urgent action through video messages."
        }
    }
    
    recommendation = base_recommendations.get(risk_level, "Please review this content carefully.")
    
    # Add specific recommendations based on indicators
    if indicators:
        for indicator in indicators:
            if indicator in specific_recommendations.get(content_type, {}):
                recommendation += f" {specific_recommendations[content_type][indicator]}"
    
    return recommendation

def format_analysis_details(analysis_data: Dict[str, Any]) -> Dict[str, Any]:
    """Format analysis details for consistent API response"""
    return {
        "keywords_found": analysis_data.get("keywords_found", 0),
        "urgency_score": analysis_data.get("urgency_score", 0.0),
        "suspicious_patterns": analysis_data.get("suspicious_patterns", []),
        "confidence_breakdown": analysis_data.get("confidence_breakdown", {}),
        "processing_notes": analysis_data.get("processing_notes", [])
    }

def create_alert_message(risk_level: str, content_type: str, indicators: List[str]) -> str:
    """Create a formatted alert message for notifications"""
    
    alert_icons = {
        "High": "🚨",
        "Medium": "⚠️", 
        "Low": "ℹ️"
    }
    
    content_icons = {
        "text": "📧",
        "audio": "🎤",
        "video": "🎥"
    }
    
    icon = alert_icons.get(risk_level, "ℹ️")
    content_icon = content_icons.get(content_type, "📄")
    
    message = f"{icon} {content_icon} {risk_level} Risk Detected in {content_type.title()}"
    
    if indicators:
        message += f"\n\nSuspicious indicators found:\n• " + "\n• ".join(indicators[:5])  # Limit to 5 indicators
    
    return message

def format_indicators_for_display(indicators: List[str], max_display: int = 10) -> List[str]:
    """Format indicators for user display with length limits"""
    if not indicators:
        return []
    
    # Sort by length (shorter first for better display)
    sorted_indicators = sorted(indicators, key=len)
    
    # Limit the number of indicators shown
    return sorted_indicators[:max_display]

def generate_explanation_text(risk_score: float, indicators: List[str], confidence: float) -> str:
    """Generate human-readable explanation of the analysis"""
    
    if risk_score >= 80:
        explanation = f"This content received a high risk score of {risk_score:.0f} due to multiple suspicious indicators."
    elif risk_score >= 50:
        explanation = f"This content received a medium risk score of {risk_score:.0f} with some concerning patterns detected."
    else:
        explanation = f"This content received a low risk score of {risk_score:.0f} with minimal suspicious indicators."
    
    if indicators:
        explanation += f" The analysis found {len(indicators)} suspicious indicators with {confidence:.0%} confidence."
    else:
        explanation += f" The analysis found no suspicious indicators with {confidence:.0%} confidence."
    
    return explanation
