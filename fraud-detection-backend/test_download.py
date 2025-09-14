import requests

# Test the new download endpoint
response = requests.get('http://localhost:8000/reports/download/pdf/TEST123')
print(f'Status: {response.status_code}')

if response.status_code == 200:
    print(f'Content-Type: {response.headers.get("content-type")}')
    print(f'Content-Length: {response.headers.get("content-length")}')
    print('SUCCESS: PDF download endpoint working!')
    
    # Save the PDF to verify it works
    with open('downloaded_test.pdf', 'wb') as f:
        f.write(response.content)
    print('PDF saved as downloaded_test.pdf')
else:
    print(f'Error: {response.text}')
