import cv2
import numpy as np

print("=" * 60)
print("🎭 CAMERA SETUP HELPER")
print("=" * 60)
print("""
This tool will help you position yourself for face detection.

INSTRUCTIONS:
1. Position yourself in front of the camera
2. Adjust lighting (turn on lights if too dark)
3. Move closer/farther until GREEN BOX appears
4. Center your face in the frame
5. Press 'S' to save a good photo
6. Press 'Q' to quit

Starting in 3 seconds...
""")

import time
time.sleep(3)

# Load face detector
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)
eye_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_eye.xml'
)

# Open camera
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Camera not available!")
    exit()

print("✅ Camera opened! Follow the instructions on screen.")
print("📸 Press 'S' to save when you see GREEN box\n")

best_frame = None
best_score = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Create display frame
    display = frame.copy()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect faces with multiple scale factors
    faces = []
    for scale in [1.05, 1.1, 1.2, 1.3]:
        detected = face_cascade.detectMultiScale(
            gray,
            scaleFactor=scale,
            minNeighbors=3,
            minSize=(50, 50)
        )
        if len(detected) > 0:
            faces = detected
            break

    # Draw guide frame (where face should be)
    h, w = frame.shape[:2]
    guide_w = w // 2
    guide_h = int(guide_w * 1.3)
    guide_x = (w - guide_w) // 2
    guide_y = (h - guide_h) // 2
    
    cv2.rectangle(display, 
                  (guide_x, guide_y), 
                  (guide_x + guide_w, guide_y + guide_h),
                  (100, 100, 100), 2)
    
    cv2.putText(display, "Position face here", 
                (guide_x, guide_y - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 100, 100), 2)

    # Check brightness
    brightness = np.mean(gray)
    
    # Status messages
    messages = []
    score = 0

    if len(faces) == 0:
        # No face detected
        cv2.putText(display, "NO FACE DETECTED", 
                    (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
        
        if brightness < 80:
            messages.append("Too dark - Turn on lights!")
        else:
            messages.append("Move closer to camera")
            messages.append("Look directly at camera")
            messages.append("Make sure face is visible")
        
    else:
        # Face detected!
        (x, y, face_w, face_h) = faces[0]
        
        # Draw green box around face
        cv2.rectangle(display, (x, y), (x+face_w, y+face_h), (0, 255, 0), 3)
        
        # Detect eyes for better accuracy
        roi_gray = gray[y:y+face_h, x:x+face_w]
        eyes = eye_cascade.detectMultiScale(roi_gray, 1.1, 3)
        
        for (ex, ey, ew, eh) in eyes:
            cv2.rectangle(display, 
                          (x+ex, y+ey), 
                          (x+ex+ew, y+ey+eh), 
                          (255, 255, 0), 2)
        
        # Calculate quality score
        face_size = face_w * face_h
        frame_size = w * h
        size_ratio = face_size / frame_size
        
        # Check centering
        face_center_x = x + face_w // 2
        face_center_y = y + face_h // 2
        dist_from_center = abs(face_center_x - w//2) + abs(face_center_y - h//2)
        centering_score = max(0, 100 - (dist_from_center / w) * 200)
        
        # Calculate total score
        if size_ratio < 0.05:
            messages.append("Too far - Move closer!")
            score = 20
        elif size_ratio > 0.4:
            messages.append("Too close - Move back!")
            score = 40
        else:
            score = 60
            
        if centering_score < 50:
            messages.append("Not centered - Move to center")
        else:
            score += 20
            
        if brightness < 80:
            messages.append("Dark - Turn on lights")
        elif brightness > 180:
            messages.append("Too bright - Reduce light")
        else:
            score += 20
            
        if len(eyes) >= 2:
            messages.append("Eyes detected - Good!")
            score += 10
        
        # Display score
        color = (0, 255, 0) if score >= 90 else (0, 165, 255) if score >= 70 else (0, 0, 255)
        
        cv2.putText(display, f"FACE DETECTED - Score: {score}/100", 
                    (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 3)
        
        if score >= 90:
            messages = ["PERFECT! Press 'S' to save"]
            cv2.putText(display, "READY TO SAVE!", 
                        (10, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
        
        # Keep track of best frame
        if score > best_score:
            best_score = score
            best_frame = frame.copy()

    # Display messages
    y_offset = 80
    for msg in messages:
        cv2.putText(display, msg, 
                    (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        y_offset += 30

    # Display brightness
    cv2.putText(display, f"Brightness: {int(brightness)}", 
                (w - 200, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    # Show frame
    cv2.imshow("Camera Setup Helper - Press S to save, Q to quit", display)

    key = cv2.waitKey(1) & 0xFF
    
    if key == ord('q'):
        break
    elif key == ord('s') and best_frame is not None:
        cv2.imwrite("perfect_face.jpg", best_frame)
        print(f"\n✅ Perfect photo saved as 'perfect_face.jpg'!")
        print(f"📊 Quality score: {best_score}/100")
        
        # Test detection on saved frame
        saved_gray = cv2.cvtColor(best_frame, cv2.COLOR_BGR2GRAY)
        saved_faces = face_cascade.detectMultiScale(saved_gray, 1.1, 5)
        
        if len(saved_faces) > 0:
            print(f"✅ Face will be detected in this photo!")
            print(f"📸 You can use this for testing")
        
        time.sleep(1)

cap.release()
cv2.destroyAllWindows()

print("\n✅ Camera setup complete!")
if best_score > 0:
    print(f"📊 Best score achieved: {best_score}/100")