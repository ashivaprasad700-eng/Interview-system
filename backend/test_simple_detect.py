import cv2
import os

print("🔍 Checking Haar cascade file...")

cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
print(f"📁 Path: {cascade_path}")
print(f"📁 Exists: {os.path.exists(cascade_path)}")

face_cascade = cv2.CascadeClassifier(cascade_path)
print(f"📁 Loaded: {not face_cascade.empty()}")

# Capture one frame
cap = cv2.VideoCapture(0)
ret, frame = cap.read()
cap.release()

if ret:
    print(f"\n📷 Frame captured: {frame.shape}")
    
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    print(f"📷 Gray converted: {gray.shape}")
    
    # Try different scale factors
    for scale in [1.05, 1.1, 1.2, 1.3]:
        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=scale,
            minNeighbors=3,
            minSize=(20, 20)
        )
        print(f"   Scale {scale}: {len(faces)} faces found")
        
        if len(faces) > 0:
            print(f"\n✅ FACE DETECTED with scale={scale}!")
            x, y, w, h = faces[0]
            print(f"   Position: x={x}, y={y}, w={w}, h={h}")
            break
    else:
        print(f"\n❌ No face detected with any scale")
        print(f"💡 Check if your face is visible in camera")
else:
    print("❌ Could not capture frame")