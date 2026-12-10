import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests
import cv2
import base64
import json

BASE_URL = "http://localhost:8000/api/v1"

print("=" * 60)
print("🎭 COMPLETE INTERVIEW TEST WITH FACE ANALYSIS")
print("=" * 60)

# Capture face photo
print("\n📷 Capturing your photo...")
cap = cv2.VideoCapture(0)
ret, frame = cap.read()
cap.release()

if not ret:
    print("❌ Camera not available!")
    exit()

_, buffer = cv2.imencode('.jpg', frame)
face_image = base64.b64encode(buffer).decode('utf-8')
print(f"✅ Photo captured!")

# Step 1: Start Interview
print("\n🚀 Step 1: Starting interview...")
try:
    response = requests.post(f"{BASE_URL}/interview/start", json={
        "job_role": "Python Developer",
        "difficulty": "easy",
        "num_questions": 3
    })
    
    print(f"📥 Response status: {response.status_code}")
    result = response.json()
    
    if "error" in result:
        print(f"❌ Error: {result['error']}")
        exit()
    
    # Handle both formats
    if "data" in result:
        data = result["data"]
    else:
        data = result
    
    interview_id = data["interview_id"]
    question1 = data["question"]

    print(f"✅ Interview started! ID: {interview_id}")
    print(f"❓ Question 1: {question1}")

except Exception as e:
    print(f"❌ Start interview error: {e}")
    print(f"📥 Response: {response.text}")
    exit()

# Step 2: Answer Question 1 with Face Image
print("\n📝 Step 2: Submitting answer 1 with face image...")
try:
    response = requests.post(f"{BASE_URL}/interview/answer", json={
        "interview_id": interview_id,
        "question_number": 1,
        "answer": "Lists in Python are mutable sequences that can contain elements of different types. Unlike tuples which are immutable, lists can be modified after creation using methods like append, remove, and insert. Lists are created using square brackets and support indexing and slicing operations.",
        "face_image": face_image
    })

    result = response.json()
    
    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        data = result.get("data", result)
        
        print(f"✅ Answer evaluated!")
        print(f"   Score: {data['score']}/10")
        print(f"   Feedback: {data['feedback'][:100]}...")

        if data.get("has_next_question"):
            question2 = data["next_question"]
            print(f"❓ Question 2: {question2}")
            
            # Step 3: Answer Question 2 with Face Image
            print("\n📝 Step 3: Submitting answer 2 with face image...")
            response = requests.post(f"{BASE_URL}/interview/answer", json={
                "interview_id": interview_id,
                "question_number": 2,
                "answer": "Decorators in Python are functions that modify other functions without permanently changing them. They wrap a function to add additional functionality. You create a decorator by defining a function that takes another function as an argument and returns a modified version. The @ symbol is used as syntactic sugar to apply decorators.",
                "face_image": face_image
            })
            
            result = response.json()
            data = result.get("data", result)
            
            print(f"✅ Answer evaluated!")
            print(f"   Score: {data['score']}/10")

except Exception as e:
    print(f"❌ Answer error: {e}")
    import traceback
    traceback.print_exc()

# Step 4: End Interview
print("\n🏁 Step 4: Ending interview...")
try:
    response = requests.post(f"{BASE_URL}/interview/end", params={"interview_id": interview_id})

    result = response.json()
    data = result.get("data", result)

    print("\n" + "=" * 60)
    print("📊 FINAL RESULTS")
    print("=" * 60)

    print(f"\n🎯 Overall Score: {data.get('overall_score', 'N/A')}/10")
    
    feedback = data.get("feedback", {})
    
    print(f"\n💪 Strengths:")
    for strength in feedback.get("strengths", []):
        print(f"   ✅ {strength}")

    print(f"\n📝 Areas to Improve:")
    for area in feedback.get("areas_to_improve", []):
        print(f"   📌 {area}")

    print(f"\n💡 Recommendations:")
    print(f"   {feedback.get('recommendations', 'Keep practicing!')}")

    # Face Analysis Results
    face_data = data.get("face_analysis", {})
    if face_data.get("total_frames", 0) > 0:
        print(f"\n🎭 FACE ANALYSIS:")
        print(f"   Overall Score: {face_data.get('overall_score', 0):.1f}%")
        print(f"   Confidence:    {face_data.get('confidence_avg', 0):.1f}%")
        print(f"   Eye Contact:   {face_data.get('eye_contact_avg', 0):.1f}%")
        print(f"   Emotion:       {face_data.get('dominant_emotion', 'N/A')}")
        print(f"   Frames:        {face_data.get('total_frames', 0)}")
    else:
        print(f"\n⚠️ No face data collected")

    print("\n" + "=" * 60)
    print("✅ Complete interview test finished!")

except Exception as e:
    print(f"❌ End interview error: {e}")
    import traceback
    traceback.print_exc()