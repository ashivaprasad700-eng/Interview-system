import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cv2
import base64
import requests
import time

print("=" * 60)
print("🎭 FACE ANALYSIS TEST - IMPROVED VERSION")
print("=" * 60)

# Check server
print("\n🔍 Checking server...")
try:
    health = requests.get("http://localhost:8000/health", timeout=5)
    print(f"✅ Server running!")
except:
    print("❌ Server not running! Run: python run.py")
    sys.exit(1)

# Open camera
print("\n📷 Opening camera...")
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Camera not available!")
    sys.exit(1)

# Wait for camera to warm up
print("⏳ Warming up camera (3 seconds)...")
print("👀 Look at your camera now!")
time.sleep(3)

# Capture multiple frames and use the best one
print("\n📸 Capturing 5 frames...")
frames = []
for i in range(5):
    ret, frame = cap.read()
    if ret:
        frames.append(frame)
        print(f"   Frame {i+1} captured!")
    time.sleep(0.3)

cap.release()

if not frames:
    print("❌ No frames captured!")
    sys.exit(1)

# Use the last frame (most likely you're looking at camera)
frame = frames[-1]
print(f"\n✅ Using frame: {frame.shape}")

# Save frame to see what camera captured
cv2.imwrite("captured_face.jpg", frame)
print("📷 Saved as 'captured_face.jpg' - Check this file!")

# Convert to base64
_, buffer = cv2.imencode('.jpg', frame)
base64_image = base64.b64encode(buffer).decode('utf-8')
print(f"✅ Converted to base64 ({len(base64_image)} chars)")

# Send to API
print("\n📤 Sending to Face Analysis API...")

try:
    response = requests.post(
        "http://localhost:8000/api/v1/face/analyze",
        json={
            "interview_id": "1",
            "image": base64_image
        },
        timeout=60
    )

    result = response.json()
    data = result.get("data", {})

    print(f"\n" + "=" * 50)
    print("📊 FACE ANALYSIS RESULTS")
    print("=" * 50)
    
    if data.get("face_detected"):
        print(f"\n✅ FACE DETECTED!")
        print(f"\n🎭 Emotion:     {data.get('dominant_emotion', 'N/A')}")
        print(f"💪 Confidence:  {data.get('confidence', 0):.1f}%")
        print(f"👀 Eye Contact: {data.get('eye_contact', 0):.1f}%")
        print(f"😌 Calmness:    {data.get('calmness', 0):.1f}%")
        print(f"😊 Positivity:  {data.get('positivity', 0):.1f}%")
        
        face_pos = data.get("face_position", {})
        if face_pos:
            print(f"\n📍 Face Position:")
            print(f"   X: {face_pos.get('x', 0)}, Y: {face_pos.get('y', 0)}")
            print(f"   Width: {face_pos.get('w', 0)}, Height: {face_pos.get('h', 0)}")
    else:
        print(f"\n❌ NO FACE DETECTED!")
        print(f"\n💡 Tips:")
        print(f"   1. Make sure your face is visible in camera")
        print(f"   2. Look directly at the camera")
        print(f"   3. Have good lighting")
        print(f"   4. Don't be too far from camera")
        print(f"\n📷 Check 'captured_face.jpg' to see what camera captured!")

except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 60)