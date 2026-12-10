import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

print("=" * 60)
print("🧪 SIMPLE INTERVIEW END TEST")
print("=" * 60)

# Start
print("\n🚀 Starting interview...")
response = requests.post(f"{BASE_URL}/interview/start", json={
    "job_role": "Python Developer",
    "difficulty": "easy",
    "num_questions": 3
})

result = response.json()
interview_id = result["data"]["interview_id"]
print(f"✅ Interview ID: {interview_id}")

# Answer Q1
print("\n📝 Answering Q1...")
response = requests.post(f"{BASE_URL}/interview/answer", json={
    "interview_id": interview_id,
    "question_number": 1,
    "answer": "Lists are mutable sequences in Python that can contain different types of elements."
})
print(f"✅ Q1 answered")

# Answer Q2
print("📝 Answering Q2...")
response = requests.post(f"{BASE_URL}/interview/answer", json={
    "interview_id": interview_id,
    "question_number": 2,
    "answer": "Decorators are functions that modify other functions without changing their source code."
})
print(f"✅ Q2 answered")

# Answer Q3
print("📝 Answering Q3...")
response = requests.post(f"{BASE_URL}/interview/answer", json={
    "interview_id": interview_id,
    "question_number": 3,
    "answer": "Virtual environments isolate Python project dependencies to avoid conflicts between packages."
})
result = response.json()
print(f"✅ Q3 answered")

# End interview
print("\n🏁 Ending interview...")
response = requests.post(f"{BASE_URL}/interview/end", params={"interview_id": interview_id})

result = response.json()

print("\n" + "=" * 60)
print("📊 FINAL RESPONSE")
print("=" * 60)

if "error" in result:
    print(f"❌ Error: {result['error']}")
else:
    data = result.get("data", result)
    print(f"\n🎯 Overall Score: {data.get('overall_score', 'N/A')}")
    
    vocab = data.get("vocabulary_analysis", {})
    print(f"\n📝 Vocabulary:")
    print(f"   Score: {vocab.get('overall_score', 'N/A')}")
    print(f"   Filler Words: {vocab.get('total_filler_words', 'N/A')}")
    
    feedback = data.get("feedback", {})
    print(f"\n💬 Feedback:")
    print(f"   Summary: {feedback.get('summary', 'N/A')}")

print("\n" + "=" * 60)