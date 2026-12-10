import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

print("🚀 Starting interview...")
response = requests.post(f"{BASE_URL}/interview/start", json={
    "job_role": "Python Developer",
    "difficulty": "easy",
    "num_questions": 3
})

result = response.json()
interview_id = result["data"]["interview_id"]
print(f"✅ Interview ID: {interview_id}")

# Answer all 3 questions
for q_num in range(1, 4):
    print(f"\n📝 Answering Q{q_num}...")
    response = requests.post(f"{BASE_URL}/interview/answer", json={
        "interview_id": interview_id,
        "question_number": q_num,
        "answer": "This is a test answer for the interview question."
    })
    result = response.json()
    
    # Check for errors
    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        data = result.get("data", result)
        print(f"✅ Score: {data.get('score', 'N/A')}/10")

# End interview
print("\n🏁 Ending interview...")
print("⏳ Please wait, checking server logs...\n")

response = requests.post(f"{BASE_URL}/interview/end", params={"interview_id": interview_id})

print("\n" + "=" * 60)
print("📥 RESPONSE")
print("=" * 60)

result = response.json()
print(json.dumps(result, indent=2))