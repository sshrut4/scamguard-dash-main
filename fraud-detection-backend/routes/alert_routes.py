"""
Real-time alerting system for fraud detection
Handles alert generation, WebSocket connections, and user actions
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import json
import asyncio
from datetime import datetime
import uuid

router = APIRouter()

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.user_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, user_id: str = None):
        await websocket.accept()
        self.active_connections.append(websocket)
        if user_id:
            self.user_connections[user_id] = websocket

    def disconnect(self, websocket: WebSocket, user_id: str = None):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if user_id and user_id in self.user_connections:
            del self.user_connections[user_id]

    async def send_personal_message(self, message: str, user_id: str):
        if user_id in self.user_connections:
            await self.user_connections[user_id].send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove dead connections
                self.active_connections.remove(connection)

manager = ConnectionManager()

# Alert models
class AlertData(BaseModel):
    alert_id: str
    type: str  # "text", "audio", "video", "multimodal"
    risk_level: str  # "high", "medium", "low"
    confidence: float
    detected_clues: List[str]
    recommendation: str
    input_data: Optional[str] = None
    filename: Optional[str] = None
    timestamp: str
    user_id: Optional[str] = None

class UserAction(BaseModel):
    alert_id: str
    action: str  # "block", "report", "ignore"
    user_id: Optional[str] = None
    additional_info: Optional[str] = None

# In-memory alert storage (in production, use database)
active_alerts: Dict[str, AlertData] = {}
alert_history: List[AlertData] = []

def generate_alert_from_analysis(analysis_result: Dict[str, Any], input_data: str = None, filename: str = None) -> AlertData:
    """Generate alert from analysis result"""
    alert_id = str(uuid.uuid4())
    
    # Determine alert type
    analysis_type = analysis_result.get('analysis_type', 'unknown')
    
    # Extract risk information
    result = analysis_result.get('result', {})
    risk_level = result.get('risk_level', 'unknown').lower()
    confidence = result.get('confidence', 0.0)
    label = result.get('label', 'unknown')
    
    # Generate detected clues based on analysis type and result
    detected_clues = []
    recommendation = ""
    
    if analysis_type == 'text':
        if 'fraudulent' in label.lower():
            detected_clues = [
                "Urgent language detected",
                "Suspicious payment requests",
                "Threatening keywords found",
                "Suspicious domain/links"
            ]
            recommendation = "Do not click any links. Do not share personal information. Verify with official sources."
        elif 'suspicious' in label.lower():
            detected_clues = ["Potentially misleading content", "Unusual phrasing detected"]
            recommendation = "Exercise caution. Verify information through official channels."
    
    elif analysis_type == 'audio':
        if 'fraudulent' in label.lower():
            detected_clues = [
                "Voice spoofing detected",
                "Suspicious keywords in speech",
                "Caller ID mismatch possible",
                "Robotic speech patterns"
            ]
            recommendation = "Hang up immediately. Do not share OTP or personal details. Call official helpline."
        elif 'suspicious' in label.lower():
            detected_clues = ["Unusual speech patterns", "Background noise inconsistencies"]
            recommendation = "Be cautious. Verify caller identity through official means."
    
    elif analysis_type == 'video':
        if 'deepfake' in label.lower() or 'fraudulent' in label.lower():
            detected_clues = [
                "Facial inconsistencies detected",
                "Unnatural blink patterns",
                "Lip-sync mismatch",
                "Digital manipulation signs"
            ]
            recommendation = "Do not trust video identity. Verify person through alternative means."
        elif 'suspicious' in label.lower():
            detected_clues = ["Minor facial anomalies", "Video quality inconsistencies"]
            recommendation = "Exercise caution. Confirm identity through other channels."
    
    # Default fallbacks
    if not detected_clues:
        detected_clues = [f"AI model flagged as {label}", f"Confidence: {confidence:.1%}"]
    
    if not recommendation:
        if risk_level == 'high':
            recommendation = "High risk detected. Take immediate precautionary measures."
        elif risk_level == 'medium':
            recommendation = "Moderate risk. Verify information before proceeding."
        else:
            recommendation = "Low risk detected. Stay vigilant."
    
    return AlertData(
        alert_id=alert_id,
        type=analysis_type,
        risk_level=risk_level,
        confidence=confidence,
        detected_clues=detected_clues,
        recommendation=recommendation,
        input_data=input_data,
        filename=filename,
        timestamp=datetime.now().isoformat(),
        user_id=None
    )

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    """WebSocket endpoint for real-time alerts"""
    await manager.connect(websocket, user_id)
    try:
        while True:
            # Keep connection alive and listen for client messages
            data = await websocket.receive_text()
            # Echo back for connection testing
            await websocket.send_text(f"Connected: {user_id}")
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)

@router.post("/generate")
async def generate_alert(analysis_result: Dict[str, Any], input_data: str = None, filename: str = None):
    """Generate and broadcast alert from analysis result"""
    try:
        # Generate alert
        alert = generate_alert_from_analysis(analysis_result, input_data, filename)
        
        # Store alert
        active_alerts[alert.alert_id] = alert
        alert_history.append(alert)
        
        # Broadcast to all connected clients
        alert_message = {
            "type": "fraud_alert",
            "data": alert.dict()
        }
        await manager.broadcast(json.dumps(alert_message))
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "alert_id": alert.alert_id,
                "message": "Alert generated and broadcasted"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Alert generation failed: {str(e)}")

@router.post("/action")
async def handle_user_action(action: UserAction):
    """Handle user action on alert (block, report, ignore)"""
    try:
        if action.alert_id not in active_alerts:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        alert = active_alerts[action.alert_id]
        
        # Process action
        if action.action == "block":
            # In production, add to blocklist
            message = f"Sender/source blocked for alert {action.alert_id}"
        elif action.action == "report":
            # In production, send to law enforcement database
            message = f"Alert {action.alert_id} reported to authorities"
        elif action.action == "ignore":
            message = f"Alert {action.alert_id} dismissed"
        else:
            raise HTTPException(status_code=400, detail="Invalid action")
        
        # Remove from active alerts if not ignored
        if action.action != "ignore":
            del active_alerts[action.alert_id]
        
        # Broadcast action result
        action_message = {
            "type": "alert_action",
            "data": {
                "alert_id": action.alert_id,
                "action": action.action,
                "message": message,
                "timestamp": datetime.now().isoformat()
            }
        }
        await manager.broadcast(json.dumps(action_message))
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "message": message
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Action processing failed: {str(e)}")

@router.get("/active")
async def get_active_alerts():
    """Get all active alerts"""
    return {
        "success": True,
        "alerts": list(active_alerts.values()),
        "count": len(active_alerts)
    }

@router.get("/history")
async def get_alert_history(limit: int = 50):
    """Get alert history"""
    return {
        "success": True,
        "alerts": alert_history[-limit:],
        "total": len(alert_history)
    }

@router.delete("/clear")
async def clear_alerts():
    """Clear all active alerts"""
    global active_alerts
    count = len(active_alerts)
    active_alerts.clear()
    
    # Broadcast clear message
    clear_message = {
        "type": "alerts_cleared",
        "data": {
            "message": f"Cleared {count} alerts",
            "timestamp": datetime.now().isoformat()
        }
    }
    await manager.broadcast(json.dumps(clear_message))
    
    return {
        "success": True,
        "message": f"Cleared {count} active alerts"
    }

@router.get("/health")
async def health_check():
    """Health check for alert system"""
    return {
        "status": "healthy",
        "active_connections": len(manager.active_connections),
        "active_alerts": len(active_alerts),
        "total_alerts_generated": len(alert_history)
    }
