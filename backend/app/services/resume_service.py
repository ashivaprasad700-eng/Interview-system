import io
import PyPDF2
import docx
import google.generativeai as genai
from app.config import settings


class ResumeService:

    @staticmethod
    def extract_text_from_file(file_bytes: bytes, filename: str) -> str:
        text = ""

        try:
            if filename.lower().endswith(".pdf"):
                reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"

            elif filename.lower().endswith(".docx"):
                doc = docx.Document(io.BytesIO(file_bytes))
                for para in doc.paragraphs:
                    text += para.text + "\n"

            else:
                text = file_bytes.decode("utf-8", errors="ignore")

        except Exception as e:
            print(f"⚠️ File reading error: {e}")
            text = ""

        return text[:4000]

    @staticmethod
    async def extract_skills_from_text(text: str) -> str:
        if not text.strip():
            return "General Software Engineering"

        try:
            genai.configure(api_key=settings.GOOGLE_GEMINI_API_KEY)
            model = genai.GenerativeModel("models/gemini-2.5-flash")

            prompt = f"""
Analyze this resume text and extract the top 3 to 5 technical skills or technologies the candidate knows.

Return ONLY a comma-separated list of skills. No explanation, no numbering, no extra text.

Example output: Python, React, SQL, Machine Learning, AWS

Resume Text:
{text}
"""

            response = model.generate_content(prompt)

            if response and hasattr(response, "text"):
                skills = response.text.strip()
                return skills
            else:
                return "General Software Engineering"

        except Exception as e:
            print(f"⚠️ Skill extraction error: {e}")
            return "General Software Engineering"


resume_service = ResumeService()