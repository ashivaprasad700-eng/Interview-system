import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.speech_analysis import speech_service

print("=" * 60)
print("🎤 VOICE ANALYSIS TEST")
print("=" * 60)

# Test with sample text
test_text = "Hello, my name is John. I am a Python developer with 5 years of experience. I like working with Django and FastAPI frameworks."

print(f"\n📝 Test text: {test_text}\n")

# Test clarity
clarity = speech_service._calculate_clarity(test_text)
print(f"✅ Clarity Score: {clarity}/100")

# Test filler words
fillers = speech_service._count_fillers(test_text)
print(f"✅ Filler Words: {fillers}")

# Test overall voice score
analysis = {
    "clarity_score": clarity,
    "confidence_score": 85.0,
    "pace": 80.0,
    "filler_words": fillers
}

voice_score = speech_service.calculate_voice_score(analysis)
print(f"✅ Overall Voice Score: {voice_score}/100")

print("\n" + "=" * 60)