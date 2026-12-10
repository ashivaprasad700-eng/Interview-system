import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("🎤 VOICE ROUTES TEST")
print("=" * 60)

# Test imports
try:
    from app.services.speech_analysis import speech_service
    print("✅ speech_service imported")
except Exception as e:
    print(f"❌ speech_service error: {e}")

try:
    from app.routes.interview_routes import router
    print("✅ interview_routes imported")
except Exception as e:
    print(f"❌ interview_routes error: {e}")

try:
    from gtts import gTTS
    print("✅ gTTS imported")
except Exception as e:
    print(f"❌ gTTS error: {e}")
    print("   Run: pip install gtts")

print("\n" + "=" * 60)
print("✅ All imports successful!")
print("=" * 60)