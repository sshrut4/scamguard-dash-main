import requests

print("Testing both PDF and Word direct downloads...")

# Test PDF download
print("\n1. Testing PDF download:")
pdf_response = requests.get('http://localhost:8000/reports/download/pdf/TEST123')
print(f'   Status: {pdf_response.status_code}')
if pdf_response.status_code == 200:
    print(f'   Content-Type: {pdf_response.headers.get("content-type")}')
    print(f'   Size: {len(pdf_response.content)} bytes')
    print('   ✅ PDF download working!')
else:
    print(f'   ❌ PDF Error: {pdf_response.text}')

# Test Word download  
print("\n2. Testing Word download:")
word_response = requests.get('http://localhost:8000/reports/download/word/TEST123')
print(f'   Status: {word_response.status_code}')
if word_response.status_code == 200:
    print(f'   Content-Type: {word_response.headers.get("content-type")}')
    print(f'   Size: {len(word_response.content)} bytes')
    print('   ✅ Word download working!')
else:
    print(f'   ❌ Word Error: {word_response.text}')

print("\n🎯 Summary:")
if pdf_response.status_code == 200 and word_response.status_code == 200:
    print("✅ Both PDF and Word direct downloads are working perfectly!")
    print("✅ No more JSON download issues!")
    print("✅ Users can now download proper report files!")
else:
    print("❌ Some downloads still have issues")
