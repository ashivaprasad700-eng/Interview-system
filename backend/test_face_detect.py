import cv2
import time

print("=" * 60)
print("🎭 LIVE FACE DETECTION TEST")
print("=" * 60)
print("\n👀 Look at your camera!")
print("🟢 Green box = Face detected")
print("Press 'Q' to quit\n")

# Load face detector
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)

# Open camera
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Camera not available!")
    exit()

print("✅ Camera opened!")
print("📷 Starting live detection...\n")

frame_count = 0
face_count = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_count += 1

    # Convert to gray
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect faces
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )

    # Draw rectangles around faces
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 3)
        face_count += 1

    # Show face count
    status = f"Faces: {len(faces)}"
    color = (0, 255, 0) if len(faces) > 0 else (0, 0, 255)
    cv2.putText(frame, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    # Show frame
    cv2.imshow("Face Detection - Press Q to quit", frame)

    # Print to terminal every 30 frames
    if frame_count % 30 == 0:
        if len(faces) > 0:
            print(f"✅ Frame {frame_count}: {len(faces)} face(s) detected!")
        else:
            print(f"❌ Frame {frame_count}: No face detected")

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

print(f"\n📊 Summary:")
print(f"   Total frames: {frame_count}")
print(f"   Faces detected: {face_count} times")