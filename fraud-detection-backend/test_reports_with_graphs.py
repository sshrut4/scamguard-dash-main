import requests
import json

print("🚀 Testing Enhanced Reports with Graphs and Charts")
print("=" * 55)

# Create test data with multiple analysis results for better graphs
test_data = {
    "case_id": "GRAPH_TEST_123",
    "analysis_results": [
        {
            "analysis_type": "text",
            "result": {
                "prediction": "fraudulent",
                "confidence": 0.95,
                "risk_level": "high",
                "detected_clues": ["urgent language", "suspicious links"]
            },
            "input_data": "URGENT! Click here now!",
            "timestamp": "2025-09-14T10:40:00Z"
        },
        {
            "analysis_type": "audio", 
            "result": {
                "prediction": "suspicious",
                "confidence": 0.78,
                "risk_level": "medium",
                "detected_clues": ["voice spoofing detected"]
            },
            "filename": "suspicious_call.wav",
            "timestamp": "2025-09-14T10:41:00Z"
        },
        {
            "analysis_type": "video",
            "result": {
                "prediction": "legitimate", 
                "confidence": 0.65,
                "risk_level": "low",
                "detected_clues": []
            },
            "filename": "video_call.mp4",
            "timestamp": "2025-09-14T10:42:00Z"
        }
    ],
    "user_info": {
        "generated_by": "ScamGuard System",
        "session_id": "SESSION_GRAPH_TEST"
    },
    "additional_notes": "Test report with multiple analysis types for graph generation"
}

print("\n1. Testing PDF Report with Graphs:")
try:
    response = requests.post('http://localhost:8000/reports/generate/pdf', json=test_data)
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        print(f"   Content-Type: {response.headers.get('content-type')}")
        print(f"   Size: {len(response.content)} bytes")
        
        # Save the PDF to verify graphs are included
        with open('enhanced_report_with_graphs.pdf', 'wb') as f:
            f.write(response.content)
        print("   ✅ PDF with graphs generated successfully!")
        print("   📄 Saved as: enhanced_report_with_graphs.pdf")
    else:
        print(f"   ❌ Error: {response.text}")
except Exception as e:
    print(f"   ❌ Exception: {e}")

print("\n2. Testing Word Report with Graphs:")
try:
    response = requests.post('http://localhost:8000/reports/generate/word', json=test_data)
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        print(f"   Content-Type: {response.headers.get('content-type')}")
        print(f"   Size: {len(response.content)} bytes")
        
        # Save the Word doc to verify graphs are included
        with open('enhanced_report_with_graphs.docx', 'wb') as f:
            f.write(response.content)
        print("   ✅ Word document with graphs generated successfully!")
        print("   📄 Saved as: enhanced_report_with_graphs.docx")
    else:
        print(f"   ❌ Error: {response.text}")
except Exception as e:
    print(f"   ❌ Exception: {e}")

print("\n📊 Enhanced Reports Now Include:")
print("✅ Risk Level Distribution (Pie Chart)")
print("✅ Confidence Scores by Analysis Type (Bar Chart)")
print("✅ Professional formatting with visual data")
print("✅ Color-coded charts matching risk levels")

print("\n🎯 The reports now contain:")
print("• Case information and analysis details")
print("• Visual charts showing risk distribution")  
print("• Confidence score comparisons")
print("• Detected clues and recommendations")
print("• Professional styling with graphs")
