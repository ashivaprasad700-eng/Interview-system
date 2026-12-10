import cv2
import numpy as np
import base64
from datetime import datetime
from app.database import database


class FaceAnalysisService:
    """Simple Face Analysis Service using OpenCV"""

    @staticmethod
    def decode_base64_image(base64_string):
        """Convert base64 string to OpenCV image"""
        try:
            if "," in base64_string:
                base64_string = base64_string.split(",")[1]

            img_bytes = base64.b64decode(base64_string)
            img_array = np.frombuffer(img_bytes, dtype=np.uint8)
            frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
            return frame
        except Exception as e:
            print(f"❌ Image decode error: {e}")
            return None

    @staticmethod
    def analyze_frame(frame):
        """Analyze face using OpenCV"""
        if frame is None:
            return {
                "dominant_emotion": "unknown",
                "emotion_scores": {},
                "confidence": 0,
                "eye_contact": 0,
                "calmness": 0,
                "positivity": 0,
                "face_detected": False,
                "timestamp": datetime.utcnow().isoformat()
            }

        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )

            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )

            if len(faces) == 0:
                return {
                    "dominant_emotion": "no_face",
                    "emotion_scores": {},
                    "confidence": 0,
                    "eye_contact": 0,
                    "calmness": 50,
                    "positivity": 50,
                    "face_detected": False,
                    "timestamp": datetime.utcnow().isoformat()
                }

            x, y, w, h = faces[0]
            frame_h, frame_w = frame.shape[:2]

            face_center_x = x + w // 2
            face_center_y = y + h // 2
            frame_center_x = frame_w // 2
            frame_center_y = frame_h // 2

            dist_x = abs(face_center_x - frame_center_x) / frame_w
            dist_y = abs(face_center_y - frame_center_y) / frame_h
            eye_contact = max(0, min(100, 100 - (dist_x + dist_y) * 150))

            face_area = w * h
            frame_area = frame_w * frame_h
            face_ratio = face_area / frame_area
            confidence = min(100, face_ratio * 800)

            face_roi = gray[y:y + h, x:x + w]
            brightness = np.mean(face_roi)

            if brightness > 145:
                emotion = "happy"
                positivity = 85
            elif brightness > 115:
                emotion = "neutral"
                positivity = 65
            else:
                emotion = "serious"
                positivity = 45

            emotions = {
                "happy": 0,
                "sad": 0,
                "angry": 0,
                "surprise": 0,
                "fear": 0,
                "disgust": 0,
                "neutral": 0,
                "serious": 0
            }

            emotions[emotion] = 80
            if emotion != "neutral":
                emotions["neutral"] = 20
            else:
                emotions["neutral"] = 80

            calmness = min(100, confidence + 20)

            return {
                "dominant_emotion": emotion,
                "emotion_scores": emotions,
                "confidence": round(confidence, 2),
                "eye_contact": round(eye_contact, 2),
                "calmness": round(calmness, 2),
                "positivity": round(positivity, 2),
                "face_detected": True,
                "face_position": {
                    "x": int(x),
                    "y": int(y),
                    "w": int(w),
                    "h": int(h)
                },
                "timestamp": datetime.utcnow().isoformat()
            }

        except Exception as e:
            print(f"❌ Analysis error: {e}")
            import traceback
            traceback.print_exc()
            return {
                "dominant_emotion": "error",
                "emotion_scores": {},
                "confidence": 0,
                "eye_contact": 0,
                "calmness": 0,
                "positivity": 0,
                "face_detected": False,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }

    @staticmethod
    async def analyze_base64_frame(base64_image):
        """Analyze a base64 encoded image"""
        frame = FaceAnalysisService.decode_base64_image(base64_image)

        if frame is None:
            return {"error": "Could not decode image", "face_detected": False}

        return FaceAnalysisService.analyze_frame(frame)

    @staticmethod
    async def save_analysis(interview_id, analysis_data):
        """Save face analysis to database"""
        try:
            db = database.get_db()

            emotion = analysis_data.get("dominant_emotion", "unknown")
            confidence = analysis_data.get("confidence", 0)
            eye_contact = analysis_data.get("eye_contact", 0)
            created_at = datetime.utcnow().isoformat()

            # First try new schema
            try:
                await db.execute(
                    """INSERT INTO face_analysis
                    (interview_id, dominant_emotion, confidence_score, eye_contact_score, created_at)
                    VALUES (?, ?, ?, ?, ?)""",
                    (
                        int(interview_id),
                        emotion,
                        confidence,
                        eye_contact,
                        created_at
                    )
                )
                await db.commit()
                print("✅ Face analysis saved using new schema")
                return
            except Exception as e:
                print(f"⚠️ New schema insert failed, trying old schema: {e}")

            # Fallback old schema
            try:
                await db.execute(
                    """INSERT INTO face_analysis
                    (interview_id, timestamp, emotion, confidence, eye_contact)
                    VALUES (?, ?, ?, ?, ?)""",
                    (
                        int(interview_id),
                        datetime.utcnow().timestamp(),
                        emotion,
                        confidence,
                        eye_contact
                    )
                )
                await db.commit()
                print("✅ Face analysis saved using old schema")
            except Exception as e:
                print(f"❌ Save error: {e}")

        except Exception as e:
            print(f"❌ Save analysis outer error: {e}")

    @staticmethod
    async def get_interview_face_data(interview_id):
        """Get all face analysis data for an interview"""
        try:
            db = database.get_db()

            cursor = await db.execute(
                "SELECT * FROM face_analysis WHERE interview_id = ?",
                (int(interview_id),)
            )
            rows = await cursor.fetchall()
            data = [dict(row) for row in rows]

            if not data:
                return {
                    "overall_score": 0,
                    "confidence_avg": 0,
                    "eye_contact_avg": 0,
                    "dominant_emotion": "No data",
                    "total_frames": 0
                }

            confidence_values = []
            eye_contact_values = []
            emotions = []

            for d in data:
                confidence = d.get("confidence_score", d.get("confidence", 0)) or 0
                eye_contact = d.get("eye_contact_score", d.get("eye_contact", 0)) or 0
                emotion = d.get("dominant_emotion", d.get("emotion", "unknown")) or "unknown"

                confidence_values.append(float(confidence))
                eye_contact_values.append(float(eye_contact))

                if emotion not in ["unknown", "no_face", "error", "", None]:
                    emotions.append(emotion)

            confidence_avg = sum(confidence_values) / len(confidence_values) if confidence_values else 0
            eye_contact_avg = sum(eye_contact_values) / len(eye_contact_values) if eye_contact_values else 0
            overall = (confidence_avg + eye_contact_avg) / 2

            if emotions:
                dominant = max(set(emotions), key=emotions.count)
            else:
                dominant = "Neutral / Unclear"

            return {
                "overall_score": round(overall, 2),
                "confidence_avg": round(confidence_avg, 2),
                "eye_contact_avg": round(eye_contact_avg, 2),
                "dominant_emotion": dominant,
                "total_frames": len(data)
            }

        except Exception as e:
            print(f"❌ Get data error: {e}")
            return {
                "overall_score": 0,
                "confidence_avg": 0,
                "eye_contact_avg": 0,
                "dominant_emotion": "Unknown",
                "total_frames": 0,
                "error": str(e)
            }


face_service = FaceAnalysisService()