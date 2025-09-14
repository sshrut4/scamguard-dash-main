import requests
import json

# Test data
data = {
    'case_id': 'TEST123',
    'analysis_results': [{
        'analysis_type': 'text',
        'result': {'prediction': 'fraudulent', 'confidence': 0.95, 'risk_level': 'high'},
        'input_data': 'test message',
        'timestamp': '2025-09-14T10:15:00Z'
    }],
    'user_info': {'generated_by': 'test'},
    'additional_notes': 'test report'
}

# Test PDF endpoint
print("Testing PDF endpoint...")
response = requests.post('http://localhost:8000/reports/generate/pdf', json=data)

print(f'Status: {response.status_code}')
print(f'Content-Type: {response.headers.get("content-type")}')
print(f'Content-Length: {response.headers.get("content-length")}')
print(f'Content-Disposition: {response.headers.get("content-disposition")}')

if 'application/json' in response.headers.get('content-type', ''):
    print('ERROR: Server returned JSON:')
    print(response.json())
else:
    print(f'SUCCESS: Got binary file, size: {len(response.content)} bytes')
    # Save to file to verify it's a real PDF
    with open('test_output.pdf', 'wb') as f:
        f.write(response.content)
    print('Saved as test_output.pdf')
