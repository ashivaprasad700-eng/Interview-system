import aiosqlite
import os


class Database:
    def __init__(self):
        self.db = None
        self.db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "interview.db")

    async def connect(self):
        if self.db is None:
            self.db = await aiosqlite.connect(self.db_path)
            self.db.row_factory = aiosqlite.Row
            await self.create_tables()
            print(f"✅ Database connected: {self.db_path}")

    async def create_tables(self):
        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                interviews_count INTEGER DEFAULT 0,
                average_score REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS interviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                mode TEXT DEFAULT 'interview',
                job_role TEXT,
                branch TEXT,
                semester TEXT,
                subject TEXT,
                difficulty TEXT NOT NULL,
                status TEXT DEFAULT 'in_progress',
                total_questions INTEGER DEFAULT 5,
                overall_score REAL DEFAULT 0,
                vocabulary_score REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS questions_answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                interview_id INTEGER NOT NULL,
                question_number INTEGER NOT NULL,
                question TEXT NOT NULL,
                answer TEXT,
                score REAL DEFAULT 0,
                feedback TEXT,
                coding_language TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (interview_id) REFERENCES interviews(id)
            )
        """)

        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS vocabulary_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                interview_id INTEGER NOT NULL,
                question_number INTEGER NOT NULL,
                overall_score REAL DEFAULT 0,
                grammar_score REAL DEFAULT 0,
                complexity_score REAL DEFAULT 0,
                vocabulary_diversity REAL DEFAULT 0,
                filler_words_count INTEGER DEFAULT 0,
                filler_words_list TEXT DEFAULT '',
                total_words INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (interview_id) REFERENCES interviews(id)
            )
        """)

        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS face_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                interview_id INTEGER NOT NULL,
                dominant_emotion TEXT,
                confidence_score REAL DEFAULT 0,
                eye_contact_score REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (interview_id) REFERENCES interviews(id)
            )
        """)

        await self.db.commit()
        print("✅ Tables created/verified")

    def get_db(self):
        return self.db

    async def disconnect(self):
        if self.db:
            await self.db.close()
            self.db = None
            print("✅ Database disconnected")


database = Database()