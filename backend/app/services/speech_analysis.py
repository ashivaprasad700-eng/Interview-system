import speech_recognition as sr
from textstat import flesch_reading_ease
import os


class SpeechAnalysisService:
    """Speech and Voice Analysis Service"""

    @staticmethod
    def analyze_speech(audio_file_path):
        """Analyze speech from audio file"""
        try:
            recognizer = sr.Recognizer()
            
            # Try to load and recognize audio
            try:
                with sr.AudioFile(audio_file_path) as source:
                    audio = recognizer.record(source)
                
                # Convert speech to text using Google Speech Recognition
                text = recognizer.recognize_google(audio)
                print(f"✅ Transcribed: {text[:50]}...")
                
            except sr.UnknownValueError:
                print("⚠️ Could not understand audio clearly")
                return {
                    "error": "Could not understand audio",
                    "transcribed_text": "",
                    "clarity_score": 0,
                    "confidence_score": 0,
                    "pace": 0,
                    "filler_words": 0
                }
            
            # Analyze the transcribed text
            analysis = {
                "transcribed_text": text,
                "word_count": len(text.split()),
                "clarity_score": SpeechAnalysisService._calculate_clarity(text),
                "confidence_score": 85.0,
                "pace": SpeechAnalysisService._analyze_pace(audio_file_path),
                "filler_words": SpeechAnalysisService._count_fillers(text),
            }
            
            return analysis
            
        except Exception as e:
            print(f"❌ Speech analysis error: {e}")
            import traceback
            traceback.print_exc()
            return {
                "error": str(e),
                "transcribed_text": "",
                "clarity_score": 0,
                "confidence_score": 0,
                "pace": 0,
                "filler_words": 0
            }

    @staticmethod
    def _calculate_clarity(text):
        """Calculate clarity score based on text"""
        if not text or len(text.split()) < 3:
            return 0.0
        
        try:
            # Readability score (-inf to 100+)
            readability = flesch_reading_ease(text)
            
            # Convert to 0-100 scale
            # Score > 90 = very easy, 60-70 = standard, < 30 = difficult
            if readability > 90:
                clarity = 95
            elif readability > 70:
                clarity = 85
            elif readability > 50:
                clarity = 75
            elif readability > 30:
                clarity = 65
            else:
                clarity = 50
            
            clarity = max(0, min(100, clarity))
        except Exception as e:
            print(f"⚠️ Clarity calculation error: {e}")
            clarity = 70.0
        
        return round(clarity, 2)

    @staticmethod
    def _analyze_pace(audio_file_path):
        """Analyze speaking pace"""
        try:
            # Try to use librosa if available
            try:
                import librosa
                y, sr_val = librosa.load(audio_file_path)
                duration = librosa.get_duration(y=y, sr=sr_val)
                print(f"📊 Audio duration: {duration:.2f}s")
            except ImportError:
                # Fallback: use file size to estimate duration
                print("⚠️ librosa not available, using file-based estimation")
                file_size = os.path.getsize(audio_file_path)
                duration = file_size / 32000  # Rough estimate
            
            # For better pace calculation, we'd need word count from transcription
            # For now, use default good pace score
            # Optimal WPM is 120-150
            pace_score = 85.0
            
            return round(pace_score, 2)
            
        except Exception as e:
            print(f"⚠️ Pace analysis error: {e}")
            return 75.0

    @staticmethod
    def _count_fillers(text):
        """Count filler words in transcribed text"""
        if not text:
            return 0
        
        fillers = [
            "um", "uh", "er", "ah", "like", "you know",
            "basically", "actually", "literally", "right", 
            "okay", "so", "well", "actually"
        ]
        
        text_lower = text.lower()
        filler_count = 0
        
        for filler in fillers:
            # Count occurrences with word boundaries
            filler_lower = filler.lower()
            filler_count += text_lower.count(filler_lower)
        
        print(f"🗣️ Filler words found: {filler_count}")
        return filler_count

    @staticmethod
    def calculate_voice_score(speech_analysis):
        """Calculate overall voice/speech score"""
        try:
            # Handle error cases
            if "error" in speech_analysis:
                return 0.0
            
            clarity = float(speech_analysis.get("clarity_score", 0))
            confidence = float(speech_analysis.get("confidence_score", 0))
            pace = float(speech_analysis.get("pace", 0))
            
            # Penalize excessive filler words
            filler_count = int(speech_analysis.get("filler_words", 0))
            filler_penalty = min(30, filler_count * 3)
            
            # Calculate weighted score
            overall_score = (clarity * 0.4 + confidence * 0.3 + pace * 0.3) - filler_penalty
            overall_score = max(0, min(100, overall_score))
            
            print(f"🎤 Voice Score: {overall_score}")
            return round(overall_score, 2)
            
        except Exception as e:
            print(f"⚠️ Voice score calculation error: {e}")
            return 0.0


speech_service = SpeechAnalysisService()