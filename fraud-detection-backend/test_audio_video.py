import requests
import os

print("Testing Audio and Video Analysis Endpoints...")

# Create a small test audio file (empty for testing)
with open('test_audio.wav', 'wb') as f:
    # Write minimal WAV header for testing
    f.write(b'RIFF\x24\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00\x44\xac\x00\x00\x88X\x01\x00\x02\x00\x10\x00data\x00\x00\x00\x00')

# Test audio analysis
print("\n1. Testing Audio Analysis:")
try:
    with open('test_audio.wav', 'rb') as f:
        files = {'file': ('test_audio.wav', f, 'audio/wav')}
        response = requests.post('http://localhost:8000/multimodal/analyze/audio', files=files)
    
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"   Success: {result.get('success', False)}")
        print(f"   Analysis Type: {result.get('analysis_type', 'N/A')}")
        print("   ✅ Audio analysis working!")
    else:
        print(f"   ❌ Error: {response.text}")
except Exception as e:
    print(f"   ❌ Exception: {e}")

# Create a small test video file (empty for testing) 
with open('test_video.mp4', 'wb') as f:
    # Write minimal MP4 header for testing
    f.write(b'\x00\x00\x00\x20ftypmp41\x00\x00\x00\x00mp41isom\x00\x00\x00\x08free')

# Test video analysis
print("\n2. Testing Video Analysis:")
try:
    with open('test_video.mp4', 'rb') as f:
        files = {'file': ('test_video.mp4', f, 'video/mp4')}
        response = requests.post('http://localhost:8000/multimodal/analyze/video', files=files)
    
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"   Success: {result.get('success', False)}")
        print(f"   Analysis Type: {result.get('analysis_type', 'N/A')}")
        print("   ✅ Video analysis working!")
    else:
        print(f"   ❌ Error: {response.text}")
except Exception as e:
    print(f"   ❌ Exception: {e}")

# Cleanup
try:
    os.remove('test_audio.wav')
    os.remove('test_video.mp4')
except:
    pass

print("\n🎯 Summary:")
print("If you see errors above, the audio/video analysis needs debugging.")
print("The frontend file upload should work if the backend endpoints are functional.")
