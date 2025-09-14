import React, { useState, useEffect } from 'react';
import { AlertTriangle, X, Shield, Phone, Video, FileText, Ban, Flag, EyeOff } from 'lucide-react';

interface Alert {
  alert_id: string;
  type: string;
  risk_level: string;
  confidence: number;
  detected_clues: string[];
  recommendation: string;
  input_data?: string;
  filename?: string;
  timestamp: string;
}

interface AlertSystemProps {
  userId?: string;
}

const AlertSystem: React.FC<AlertSystemProps> = ({ userId = 'default_user' }) => {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [ws, setWs] = useState<WebSocket | null>(null);
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    // Connect to WebSocket
    const websocket = new WebSocket(`ws://localhost:8000/alerts/ws/current_user`);
    
    websocket.onopen = () => {
      setConnected(true);
      setWs(websocket);
      console.log('Alert WebSocket connected');
    };

    websocket.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        
        if (message.type === 'fraud_alert') {
          setAlerts(prev => [message.data, ...prev]);
          
          // Show browser notification if permission granted
          if (Notification.permission === 'granted') {
            new Notification(`🚨 ${message.data.type.toUpperCase()} Fraud Alert`, {
              body: `Risk: ${message.data.risk_level.toUpperCase()} - ${message.data.recommendation}`,
              icon: '/favicon.ico'
            });
          }
        } else if (message.type === 'alert_action') {
          // Remove alert from UI if action was taken
          setAlerts(prev => prev.filter(alert => alert.alert_id !== message.data.alert_id));
        } else if (message.type === 'alerts_cleared') {
          setAlerts([]);
        }
      } catch (error) {
        console.error('Error parsing WebSocket message:', error);
      }
    };

    websocket.onclose = () => {
      setConnected(false);
      setWs(null);
      console.log('Alert WebSocket disconnected');
    };

    websocket.onerror = (error) => {
      console.error('WebSocket error:', error);
      setConnected(false);
    };

    // Request notification permission
    if (Notification.permission === 'default') {
      Notification.requestPermission();
    }

    return () => {
      if (websocket.readyState === WebSocket.OPEN) {
        websocket.close();
      }
    };
  }, [userId]);

  const handleAction = async (alertId: string, action: 'block' | 'report' | 'ignore') => {
    try {
      const response = await fetch('/alerts/action', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          alert_id: alertId,
          action: action,
          user_id: userId
        })
      });

      if (response.ok) {
        // Remove alert from local state
        setAlerts(prev => prev.filter(alert => alert.alert_id !== alertId));
      }
    } catch (error) {
      console.error('Error handling alert action:', error);
    }
  };

  const getRiskColor = (riskLevel: string) => {
    switch (riskLevel.toLowerCase()) {
      case 'high': return 'border-red-500 bg-red-50';
      case 'medium': return 'border-yellow-500 bg-yellow-50';
      case 'low': return 'border-green-500 bg-green-50';
      default: return 'border-gray-500 bg-gray-50';
    }
  };

  const getRiskIcon = (riskLevel: string) => {
    switch (riskLevel.toLowerCase()) {
      case 'high': return <AlertTriangle className="w-6 h-6 text-red-600" />;
      case 'medium': return <AlertTriangle className="w-6 h-6 text-yellow-600" />;
      case 'low': return <Shield className="w-6 h-6 text-green-600" />;
      default: return <AlertTriangle className="w-6 h-6 text-gray-600" />;
    }
  };

  const getTypeIcon = (type: string) => {
    switch (type.toLowerCase()) {
      case 'text': return <FileText className="w-5 h-5" />;
      case 'audio': return <Phone className="w-5 h-5" />;
      case 'video': return <Video className="w-5 h-5" />;
      default: return <AlertTriangle className="w-5 h-5" />;
    }
  };

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleString();
  };

  if (alerts.length === 0) {
    return (
      <div className="fixed top-4 right-4 z-50">
        <div className={`px-3 py-2 rounded-md text-sm ${connected ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
          Alert System: {connected ? 'Connected' : 'Disconnected'}
        </div>
      </div>
    );
  }

  return (
    <div className="fixed top-4 right-4 z-50 max-w-md space-y-3">
      {/* Connection Status */}
      <div className={`px-3 py-2 rounded-md text-sm ${connected ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
        Alert System: {connected ? 'Connected' : 'Disconnected'}
      </div>

      {/* Alert Cards */}
      {alerts.map((alert) => (
        <div
          key={alert.alert_id}
          className={`border-l-4 rounded-lg shadow-lg p-4 bg-white ${getRiskColor(alert.risk_level)} animate-pulse`}
        >
          {/* Alert Header */}
          <div className="flex items-start justify-between mb-3">
            <div className="flex items-center space-x-2">
              {getRiskIcon(alert.risk_level)}
              <div>
                <div className="flex items-center space-x-2">
                  {getTypeIcon(alert.type)}
                  <h3 className="font-bold text-gray-900">
                    {alert.type.charAt(0).toUpperCase() + alert.type.slice(1)} Fraud Detected
                  </h3>
                </div>
                <p className="text-sm text-gray-600">
                  Risk: <span className={`font-semibold ${
                    alert.risk_level === 'high' ? 'text-red-600' :
                    alert.risk_level === 'medium' ? 'text-yellow-600' : 'text-green-600'
                  }`}>
                    {alert.risk_level.toUpperCase()}
                  </span>
                  {' '}• Confidence: {(alert.confidence * 100).toFixed(1)}%
                </p>
              </div>
            </div>
          </div>

          {/* Detected Clues */}
          <div className="mb-3">
            <h4 className="font-medium text-gray-900 mb-1">🔍 Detected Clues:</h4>
            <ul className="text-sm text-gray-700 space-y-1">
              {alert.detected_clues.map((clue, index) => (
                <li key={index} className="flex items-start">
                  <span className="text-red-500 mr-2">•</span>
                  {clue}
                </li>
              ))}
            </ul>
          </div>

          {/* Input Data Preview */}
          {alert.input_data && (
            <div className="mb-3 p-2 bg-gray-100 rounded text-sm">
              <strong>Content:</strong> {alert.input_data.length > 100 ? 
                `${alert.input_data.substring(0, 100)}...` : alert.input_data}
            </div>
          )}

          {alert.filename && (
            <div className="mb-3 p-2 bg-gray-100 rounded text-sm">
              <strong>File:</strong> {alert.filename}
            </div>
          )}

          {/* Recommendation */}
          <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded">
            <h4 className="font-medium text-blue-900 mb-1">✅ Recommendation:</h4>
            <p className="text-sm text-blue-800">{alert.recommendation}</p>
          </div>

          {/* Action Buttons */}
          <div className="flex space-x-2">
            <button
              onClick={() => handleAction(alert.alert_id, 'block')}
              className="flex items-center px-3 py-1 bg-red-600 text-white rounded text-sm hover:bg-red-700 transition-colors"
            >
              <Ban className="w-4 h-4 mr-1" />
              Block
            </button>
            <button
              onClick={() => handleAction(alert.alert_id, 'report')}
              className="flex items-center px-3 py-1 bg-orange-600 text-white rounded text-sm hover:bg-orange-700 transition-colors"
            >
              <Flag className="w-4 h-4 mr-1" />
              Report
            </button>
            <button
              onClick={() => handleAction(alert.alert_id, 'ignore')}
              className="flex items-center px-3 py-1 bg-gray-600 text-white rounded text-sm hover:bg-gray-700 transition-colors"
            >
              <EyeOff className="w-4 h-4 mr-1" />
              Ignore
            </button>
          </div>

          {/* Timestamp */}
          <div className="mt-2 text-xs text-gray-500">
            {formatTimestamp(alert.timestamp)}
          </div>
        </div>
      ))}
    </div>
  );
};

export default AlertSystem;
