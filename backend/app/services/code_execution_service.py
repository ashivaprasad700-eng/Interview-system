import httpx
import base64
from app.config import settings


class CodeExecutionService:
    """Judge0 execution service"""

    LANGUAGE_MAP = {
        "python": 71,       # Python 3
        "javascript": 63,   # JavaScript (Node.js)
        "typescript": 74,   # TypeScript
        "java": 62,         # Java
        "csharp": 51,       # C#
        "go": 60,           # Go
        "sql": 82,          # SQL (SQLite)
        "r": 80,            # R
        "plaintext": None   # pseudocode not executable
    }

    @staticmethod
    async def execute_code(source_code: str, language: str):
        """Execute code using Judge0"""
        try:
            language_id = CodeExecutionService.LANGUAGE_MAP.get(language)

            if not language_id:
                return {
                    "success": False,
                    "score": 0,
                    "feedback": f"{language} is not executable in Judge0.",
                    "details": "Language not supported for execution."
                }

            if not settings.JUDGE0_API_URL or not settings.JUDGE0_API_KEY:
                return {
                    "success": False,
                    "score": 0,
                    "feedback": "Judge0 API configuration missing.",
                    "details": "Set JUDGE0_API_URL and JUDGE0_API_KEY in .env"
                }

            headers = {
                "X-RapidAPI-Key": settings.JUDGE0_API_KEY,
                "X-RapidAPI-Host": settings.JUDGE0_API_URL.replace("https://", "").replace("http://", ""),
                "Content-Type": "application/json"
            }

            payload = {
                "source_code": source_code,
                "language_id": language_id,
                "stdin": "",
                "base64_encoded": False
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                submit_response = await client.post(
                    f"{settings.JUDGE0_API_URL}/submissions?base64_encoded=false&wait=true",
                    headers=headers,
                    json=payload
                )

                if submit_response.status_code not in [200, 201]:
                    return {
                        "success": False,
                        "score": 0,
                        "feedback": "Judge0 submission failed.",
                        "details": submit_response.text
                    }

                result = submit_response.json()

            status = result.get("status", {})
            status_id = status.get("id")
            status_desc = status.get("description", "")

            stdout = result.get("stdout")
            stderr = result.get("stderr")
            compile_output = result.get("compile_output")
            time_taken = result.get("time")
            memory = result.get("memory")

            if status_id == 3:
                # Accepted
                score = 8
                feedback = "Code executed successfully."
                if stdout and stdout.strip():
                    score = 9
                    feedback = "Code executed successfully and produced output."

                return {
                    "success": True,
                    "score": score,
                    "feedback": feedback,
                    "details": {
                        "stdout": stdout,
                        "stderr": stderr,
                        "compile_output": compile_output,
                        "time": time_taken,
                        "memory": memory,
                        "status": status_desc
                    }
                }

            elif status_id in [6]:
                return {
                    "success": False,
                    "score": 2,
                    "feedback": "Compilation error in submitted code.",
                    "details": compile_output or stderr or status_desc
                }

            elif status_id in [11, 12]:
                return {
                    "success": False,
                    "score": 2,
                    "feedback": "Runtime error in submitted code.",
                    "details": stderr or status_desc
                }

            elif status_id in [5]:
                return {
                    "success": False,
                    "score": 1,
                    "feedback": "Execution timed out.",
                    "details": status_desc
                }

            else:
                return {
                    "success": False,
                    "score": 3,
                    "feedback": f"Code execution finished with status: {status_desc}",
                    "details": stderr or compile_output or stdout or status_desc
                }

        except Exception as e:
            return {
                "success": False,
                "score": 0,
                "feedback": "Error while executing code.",
                "details": str(e)
            }


code_execution_service = CodeExecutionService()