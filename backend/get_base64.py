import cv2
import base64

cap = cv2.VideoCapture(0)
ret, frame = cap.read()
cap.release()

if ret:
    _, buffer = cv2.imencode('.jpg', frame)
    base64_image = base64.b64encode(buffer).decode('utf-8')
    
    # Save to file
    with open("test_base64.txt", "w") as f:
        f.write(base64_image)
    
    print("✅ Base64 image saved to test_base64.txt")
    print(f"📏 Length: {len(base64_image)} characters")
    print(f"📋 First 100 chars: {base64_image[:100]}...")
else:
    print("❌ Camera not available")