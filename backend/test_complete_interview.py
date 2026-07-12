import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests

BASE_URL = "http://localhost:8000/api/v1"

print("=" * 60)
print("🎭 COMPLETE INTERVIEW WITH VOCABULARY ANALYSIS")
print("=" * 60)

# Start Interview
print("\n🚀 Starting interview...")
response = requests.post(f"{BASE_URL}/interview/start", json={
    "job_role": "Python Developer",
    "difficulty": "easy",
    "num_questions": 3
})

result = response.json()
data = result.get("data", result)
interview_id = data["interview_id"]
question1 = data["question"]

print(f"✅ Interview ID: {interview_id}")
print(f"❓ Q1: {question1}")

# Answer 1: Good answer with no fillers
print("\n📝 Answering Q1 (good answer)...")
response = requests.post(f"{BASE_URL}/interview/answer", json={
    "interview_id": interview_id,
    "question_number": 1,
    "answer": "Lists in Python are mutable sequence data structures that can contain elements of different types. They support various operations including indexing, slicing, and methods like append and remove. Lists are created using square brackets and can be modified after creation, unlike tuples which are immutable."
})

result = response.json()
data = result.get("data", result)
print(f"✅ Score: {data['score']}/10")
print(f"📝 Vocabulary: {data.get('vocabulary_score', 'N/A')}/100")
print(f"🗣️ Fillers: {data.get('filler_words', 0)}")
print(f"💬 Feedback: {data['feedback'][:100]}...")

if data.get("next_question"):
    question2 = data["next_question"]
    print(f"\n❓ Q2: {question2}")
    
    # Answer 2: Poor answer with many fillers
    print("\n📝 Answering Q2 (with fillers)...")
    response = requests.post(f"{BASE_URL}/interview/answer", json={
        "interview_id": interview_id,
        "question_number": 2,
        "answer": "Um, well, like, decorators are basically, you know, just functions that, uh, kind of wrap other functions. I mean, they're actually really useful for, like, adding functionality without, um, you know, changing the original function."
    })
    
    result = response.json()
    data = result.get("data", result)
    print(f"✅ Score: {data['score']}/10")
    print(f"📝 Vocabulary: {data.get('vocabulary_score', 'N/A')}/100")
    print(f"🗣️ Fillers: {data.get('filler_words', 0)}")
    
    if data.get("next_question"):
        question3 = data["next_question"]
        print(f"\n❓ Q3: {question3}")
        
        # Answer 3: Excellent technical answer
        print("\n📝 Answering Q3 (excellent)...")
        response = requests.post(f"{BASE_URL}/interview/answer", json={
            "interview_id": interview_id,
            "question_number": 3,
            "answer": "List comprehension provides a concise syntax for creating lists in Python. The syntax follows the pattern [expression for item in iterable if condition]. It offers better performance than traditional for loops because it's optimized at the C level. For example, [x**2 for x in range(10) if x % 2 == 0] creates a list of squares of even numbers from 0 to 8."
        })
        
        result = response.json()
        data = result.get("data", result)
        print(f"✅ Score: {data['score']}/10")
        print(f"📝 Vocabulary: {data.get('vocabulary_score', 'N/A')}/100")
        print(f"🗣️ Fillers: {data.get('filler_words', 0)}")

# End Interview
print("\n🏁 Ending interview...")
response = requests.post(f"{BASE_URL}/interview/end", params={"interview_id": interview_id})

result = response.json()
data = result.get("data", result)

print("\n" + "=" * 60)
print("📊 FINAL RESULTS")
print("=" * 60)

print(f"\n🎯 Overall Score: {data.get('overall_score', 'N/A')}/10")

feedback = data.get("feedback", {})
print(f"\n💪 Strengths:")
for s in feedback.get("strengths", []):
    print(f"   ✅ {s}")

print(f"\n📝 Areas to Improve:")
for a in feedback.get("areas_to_improve", []):
    print(f"   📌 {a}")

print(f"\n💡 Recommendations:")
print(f"   {feedback.get('recommendations', 'Keep practicing!')}")

# Vocabulary Analysis
vocab = data.get("vocabulary_analysis", {})
if vocab.get("total_words", 0) > 0:
    print(f"\n📝 VOCABULARY ANALYSIS:")
    print(f"   Overall Score:     {vocab.get('overall_score', 0):.1f}/100")
    print(f"   Grammar Average:   {vocab.get('grammar_avg', 0):.1f}/100")
    print(f"   Complexity:        {vocab.get('complexity_avg', 0):.1f}/100")
    print(f"   Total Words:       {vocab.get('total_words', 0)}")
    print(f"   Filler Words:      {vocab.get('total_filler_words', 0)}")
    print(f"   Vocabulary Diversity: {vocab.get('vocabulary_diversity_avg', 0):.2f}")
    print(f"   Answers Analyzed:  {vocab.get('total_answers', 0)}")