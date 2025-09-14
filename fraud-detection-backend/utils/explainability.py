from typing import List, Dict, Any, Tuple
import re
import json
from collections import Counter

def highlight_suspicious_keywords(text: str, keywords: List[str]) -> List[Dict[str, Any]]:
    """
    Find and highlight suspicious keywords in text with context
    
    Args:
        text: Input text to analyze
        keywords: List of suspicious keywords to find
    
    Returns:
        List of dictionaries with keyword matches and context
    """
    matches = []
    text_lower = text.lower()
    
    for keyword in keywords:
        keyword_lower = keyword.lower()
        
        # Find all occurrences of the keyword
        for match in re.finditer(re.escape(keyword_lower), text_lower):
            start = match.start()
            end = match.end()
            
            # Get context around the keyword (50 characters before and after)
            context_start = max(0, start - 50)
            context_end = min(len(text), end + 50)
            context = text[context_start:context_end]
            
            # Highlight the keyword in context
            highlighted_context = context.replace(
                text[start:end], 
                f"**{text[start:end]}**"
            )
            
            matches.append({
                "keyword": keyword,
                "position": start,
                "context": highlighted_context,
                "severity": get_keyword_severity(keyword)
            })
    
    return matches

def get_keyword_severity(keyword: str) -> str:
    """
    Determine severity level of a keyword
    
    Args:
        keyword: Keyword to analyze
    
    Returns:
        Severity level: 'High', 'Medium', or 'Low'
    """
    high_severity_keywords = [
        "urgent", "immediately", "suspended", "locked", "expired",
        "verify", "confirm", "update", "click here", "act now",
        "limited time", "exclusive offer", "guaranteed", "free money"
    ]
    
    medium_severity_keywords = [
        "account", "security", "payment", "billing", "invoice",
        "refund", "transaction", "login", "password", "personal"
    ]
    
    keyword_lower = keyword.lower()
    
    if any(high in keyword_lower for high in high_severity_keywords):
        return "High"
    elif any(medium in keyword_lower for medium in medium_severity_keywords):
        return "Medium"
    else:
        return "Low"

def analyze_urgency_patterns(text: str) -> Dict[str, Any]:
    """
    Analyze text for urgency patterns that might indicate scams
    
    Args:
        text: Input text to analyze
    
    Returns:
        Dictionary with urgency analysis results
    """
    urgency_indicators = {
        "time_pressure": [
            r"within \d+ (hours?|days?|minutes?)",
            r"expires? (soon|today|tomorrow)",
            r"limited time",
            r"act now",
            r"don't wait"
        ],
        "threats": [
            r"account (will be|is) (suspended|locked|closed)",
            r"immediate action required",
            r"consequences",
            r"penalty",
            r"fine"
        ],
        "exclusivity": [
            r"exclusive offer",
            r"limited spots",
            r"only for you",
            r"special deal",
            r"one-time"
        ]
    }
    
    results = {
        "urgency_score": 0.0,
        "patterns_found": [],
        "total_indicators": 0
    }
    
    text_lower = text.lower()
    
    for category, patterns in urgency_indicators.items():
        category_matches = 0
        for pattern in patterns:
            matches = re.findall(pattern, text_lower)
            category_matches += len(matches)
            if matches:
                results["patterns_found"].append({
                    "category": category,
                    "pattern": pattern,
                    "matches": matches
                })
        
        # Weight different categories
        if category == "threats":
            results["urgency_score"] += category_matches * 0.4
        elif category == "time_pressure":
            results["urgency_score"] += category_matches * 0.3
        elif category == "exclusivity":
            results["urgency_score"] += category_matches * 0.2
        
        results["total_indicators"] += category_matches
    
    # Normalize urgency score to 0-1 range
    results["urgency_score"] = min(1.0, results["urgency_score"] / 10)
    
    return results

def detect_phishing_patterns(text: str) -> Dict[str, Any]:
    """
    Detect common phishing patterns in text
    
    Args:
        text: Input text to analyze
    
    Returns:
        Dictionary with phishing pattern analysis
    """
    patterns = {
        "suspicious_links": r"https?://[^\s]+",
        "email_addresses": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "phone_numbers": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
        "fake_organizations": r"\b(?:bank|paypal|amazon|microsoft|apple|google)\b",
        "action_verbs": r"\b(?:click|verify|confirm|update|login|register|subscribe)\b"
    }
    
    results = {
        "suspicious_elements": [],
        "risk_indicators": 0,
        "confidence": 0.0
    }
    
    for pattern_name, pattern in patterns.items():
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            results["suspicious_elements"].append({
                "type": pattern_name,
                "matches": matches,
                "count": len(matches)
            })
            results["risk_indicators"] += len(matches)
    
    # Calculate confidence based on number of risk indicators
    results["confidence"] = min(1.0, results["risk_indicators"] / 20)
    
    return results

def generate_explanation(analysis_results: Dict[str, Any]) -> str:
    """
    Generate human-readable explanation of analysis results
    
    Args:
        analysis_results: Results from various analysis functions
    
    Returns:
        Human-readable explanation string
    """
    explanations = []
    
    # Keyword analysis explanation
    if "keywords_found" in analysis_results:
        keyword_count = analysis_results["keywords_found"]
        if keyword_count > 0:
            explanations.append(f"Found {keyword_count} suspicious keywords that are commonly used in scams.")
    
    # Urgency analysis explanation
    if "urgency_score" in analysis_results:
        urgency_score = analysis_results["urgency_score"]
        if urgency_score > 0.7:
            explanations.append("High urgency language detected, which is a common scam tactic.")
        elif urgency_score > 0.4:
            explanations.append("Some urgency language detected, which could indicate a scam.")
    
    # Pattern analysis explanation
    if "suspicious_patterns" in analysis_results:
        patterns = analysis_results["suspicious_patterns"]
        if patterns:
            pattern_text = ", ".join(patterns[:3])  # Show first 3 patterns
            explanations.append(f"Suspicious patterns detected: {pattern_text}.")
    
    # Confidence explanation
    if "confidence" in analysis_results:
        confidence = analysis_results["confidence"]
        if confidence > 0.8:
            explanations.append("High confidence in scam detection based on multiple indicators.")
        elif confidence > 0.5:
            explanations.append("Moderate confidence in scam detection.")
        else:
            explanations.append("Low confidence in scam detection.")
    
    if not explanations:
        explanations.append("No obvious scam indicators detected.")
    
    return " ".join(explanations)

def create_risk_breakdown(risk_score: float, indicators: List[str], analysis_details: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create a detailed breakdown of risk factors
    
    Args:
        risk_score: Overall risk score
        indicators: List of risk indicators
        analysis_details: Detailed analysis results
    
    Returns:
        Dictionary with risk breakdown
    """
    breakdown = {
        "overall_risk": risk_score,
        "risk_level": "High" if risk_score >= 80 else "Medium" if risk_score >= 50 else "Low",
        "contributing_factors": [],
        "recommendations": []
    }
    
    # Analyze contributing factors
    if analysis_details.get("keywords_found", 0) > 5:
        breakdown["contributing_factors"].append("High number of suspicious keywords")
    
    if analysis_details.get("urgency_score", 0) > 0.7:
        breakdown["contributing_factors"].append("High urgency language")
    
    if len(indicators) > 3:
        breakdown["contributing_factors"].append("Multiple risk indicators present")
    
    # Generate specific recommendations
    if risk_score >= 80:
        breakdown["recommendations"].extend([
            "Do not click any links or provide personal information",
            "Contact the organization directly through official channels",
            "Report this as a potential scam"
        ])
    elif risk_score >= 50:
        breakdown["recommendations"].extend([
            "Verify the sender through official channels",
            "Be cautious with any requests for personal information",
            "Look for additional verification methods"
        ])
    else:
        breakdown["recommendations"].extend([
            "This appears to be legitimate content",
            "Continue to verify important communications through official channels"
        ])
    
    return breakdown
