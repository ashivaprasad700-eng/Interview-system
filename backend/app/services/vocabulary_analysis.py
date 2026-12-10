import re
import nltk
from collections import Counter
from textstat import flesch_reading_ease, flesch_kincaid_grade
from app.database import database
import time


class VocabularyAnalysisService:
    """Vocabulary and Communication Analysis Service"""

    # Common filler words
    FILLER_WORDS = [
        "um", "uh", "er", "ah", "like", "you know", "i mean",
        "basically", "actually", "literally", "sort of", "kind of",
        "really", "very", "just", "so", "well", "right", "okay"
    ]

    # Technical terms for different roles
    TECHNICAL_TERMS = {
        "Python Developer": [
            "function", "class", "method", "variable", "list", "tuple", "dictionary",
            "loop", "condition", "exception", "module", "package", "decorator",
            "generator", "iterator", "async", "await", "lambda", "comprehension",
            "inheritance", "polymorphism", "encapsulation", "algorithm", "data structure"
        ],
        "JavaScript Developer": [
            "function", "variable", "const", "let", "var", "promise", "async", "await",
            "callback", "closure", "prototype", "event", "dom", "api", "json",
            "arrow function", "destructuring", "spread", "react", "node", "npm"
        ],
        "Java Developer": [
            "class", "object", "method", "interface", "abstract", "inheritance",
            "polymorphism", "encapsulation", "thread", "collection", "stream",
            "lambda", "spring", "maven", "jvm", "garbage collection"
        ],
    }

    @staticmethod
    def analyze_text(text, job_role=None):
        """Complete vocabulary analysis of text"""
        
        if not text or len(text.strip()) < 10:
            return VocabularyAnalysisService._minimal_result()

        # Clean text
        text_lower = text.lower()
        
        # Tokenize
        try:
            words = nltk.word_tokenize(text)
        except:
            words = text.split()
        
        # Filter out punctuation
        words_only = [w for w in words if w.isalnum()]
        
        # Word count
        word_count = len(words_only)
        
        if word_count < 5:
            return VocabularyAnalysisService._minimal_result()

        # 1. FILLER WORDS ANALYSIS
        filler_count, filler_list = VocabularyAnalysisService._count_filler_words(text_lower)
        
        # 2. VOCABULARY DIVERSITY
        unique_words = len(set([w.lower() for w in words_only]))
        diversity_ratio = unique_words / word_count if word_count > 0 else 0
        
        # 3. WORD COMPLEXITY
        complexity_score = VocabularyAnalysisService._calculate_complexity(text)
        
        # 4. GRAMMAR QUALITY
        grammar_score = VocabularyAnalysisService._estimate_grammar(text, words)
        
        # 5. TECHNICAL TERMINOLOGY
        technical_score = VocabularyAnalysisService._technical_term_usage(
            text_lower, job_role
        )
        
        # 6. SENTENCE STRUCTURE
        sentence_count = max(1, text.count('.') + text.count('!') + text.count('?'))
        avg_sentence_length = word_count / sentence_count
        
        # 7. READABILITY
        try:
            readability = flesch_reading_ease(text)
        except:
            readability = 60  # Default
        
        # 8. OVERALL SCORE
        overall_score = VocabularyAnalysisService._calculate_overall_score(
            filler_count, word_count, diversity_ratio, complexity_score,
            grammar_score, technical_score, avg_sentence_length
        )

        return {
            "word_count": word_count,
            "unique_words": unique_words,
            "vocabulary_diversity": round(diversity_ratio, 3),
            "filler_words_count": filler_count,
            "filler_words_list": filler_list,
            "complexity_score": round(complexity_score, 2),
            "grammar_score": round(grammar_score, 2),
            "technical_score": round(technical_score, 2),
            "avg_sentence_length": round(avg_sentence_length, 1),
            "sentence_count": sentence_count,
            "readability": round(readability, 1),
            "overall_score": round(overall_score, 2)
        }

    @staticmethod
    def _count_filler_words(text_lower):
        """Count filler words in text"""
        found_fillers = []
        count = 0
        
        for filler in VocabularyAnalysisService.FILLER_WORDS:
            pattern = r'\b' + re.escape(filler) + r'\b'
            matches = re.findall(pattern, text_lower)
            if matches:
                count += len(matches)
                found_fillers.extend(matches)
        
        return count, list(set(found_fillers))

    @staticmethod
    def _calculate_complexity(text):
        """Calculate word complexity score"""
        try:
            words = nltk.word_tokenize(text.lower())
            words_only = [w for w in words if w.isalnum()]
            
            if not words_only:
                return 50
            
            # Average word length
            avg_length = sum(len(w) for w in words_only) / len(words_only)
            
            # Long words (> 6 chars) percentage
            long_words = sum(1 for w in words_only if len(w) > 6)
            long_word_ratio = long_words / len(words_only)
            
            # Score based on both
            complexity = min(100, (avg_length * 10) + (long_word_ratio * 50))
            
            return complexity
        except:
            return 50

    @staticmethod
    def _estimate_grammar(text, words):
        """Estimate grammar quality (simplified)"""
        score = 100
        
        # Check for basic issues
        # Lowercase sentence starts
        sentences = re.split(r'[.!?]+', text)
        for sentence in sentences:
            sentence = sentence.strip()
            if sentence and sentence[0].islower():
                score -= 5
        
        # Missing punctuation at end
        if text and text[-1] not in '.!?':
            score -= 10
        
        # Very short sentences might indicate incomplete thoughts
        if len(words) < 10:
            score -= 20
        
        # Multiple spaces
        if '  ' in text:
            score -= 5
        
        return max(0, min(100, score))

    @staticmethod
    def _technical_term_usage(text_lower, job_role):
        """Check usage of technical terminology"""
        if not job_role:
            return 50
        
        terms = VocabularyAnalysisService.TECHNICAL_TERMS.get(job_role, [])
        if not terms:
            return 50
        
        found_terms = sum(1 for term in terms if term.lower() in text_lower)
        ratio = found_terms / len(terms)
        
        # Score: 0-3 terms = low, 4-7 = medium, 8+ = high
        score = min(100, ratio * 200)
        
        return score

    @staticmethod
    def _calculate_overall_score(
        filler_count, word_count, diversity, complexity,
        grammar, technical, avg_sentence_length
    ):
        """Calculate overall vocabulary score"""
        
        # Filler words penalty
        filler_ratio = filler_count / max(1, word_count)
        filler_score = max(0, 100 - (filler_ratio * 300))
        
        # Diversity score
        diversity_score = min(100, diversity * 150)
        
        # Sentence length score (optimal: 15-25 words)
        if 15 <= avg_sentence_length <= 25:
            length_score = 100
        elif avg_sentence_length < 15:
            length_score = max(50, avg_sentence_length * 5)
        else:
            length_score = max(50, 100 - (avg_sentence_length - 25) * 2)
        
        # Weighted average
        overall = (
            filler_score * 0.15 +
            diversity_score * 0.15 +
            complexity * 0.15 +
            grammar * 0.25 +
            technical * 0.15 +
            length_score * 0.15
        )
        
        return overall

    @staticmethod
    def _minimal_result():
        """Return minimal result for very short text"""
        return {
            "word_count": 0,
            "unique_words": 0,
            "vocabulary_diversity": 0,
            "filler_words_count": 0,
            "filler_words_list": [],
            "complexity_score": 0,
            "grammar_score": 0,
            "technical_score": 0,
            "avg_sentence_length": 0,
            "sentence_count": 0,
            "readability": 0,
            "overall_score": 0
        }

    @staticmethod
    async def save_analysis(interview_id, question_number, analysis_data):
        """Save vocabulary analysis to database"""
        try:
            db = database.get_db()
            
            filler_words_str = ','.join(analysis_data.get('filler_words_list', []))
            
            await db.execute(
                """INSERT INTO vocabulary_analysis 
                (interview_id, question_number, grammar_score, complexity_score,
                 filler_words_count, filler_words_list, vocabulary_diversity, word_count)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    int(interview_id),
                    question_number,
                    analysis_data.get('grammar_score', 0),
                    analysis_data.get('complexity_score', 0),
                    analysis_data.get('filler_words_count', 0),
                    filler_words_str,
                    analysis_data.get('vocabulary_diversity', 0),
                    analysis_data.get('word_count', 0)
                )
            )
            await db.commit()
            print(f"✅ Vocabulary analysis saved!")
        except Exception as e:
            print(f"❌ Save vocab error: {e}")

    @staticmethod
    async def get_interview_vocabulary_data(interview_id):
        """Get all vocabulary analysis for an interview"""
        try:
            db = database.get_db()
            cursor = await db.execute(
                "SELECT * FROM vocabulary_analysis WHERE interview_id = ?",
                (int(interview_id),)
            )
            rows = await cursor.fetchall()
            data = [dict(row) for row in rows]

            if not data:
                return {
                    "overall_score": 0,
                    "grammar_avg": 0,
                    "complexity_avg": 0,
                    "total_filler_words": 0,
                    "vocabulary_diversity_avg": 0,
                    "total_words": 0
                }

            grammar_avg = sum(d.get('grammar_score', 0) for d in data) / len(data)
            complexity_avg = sum(d.get('complexity_score', 0) for d in data) / len(data)
            total_filler = sum(d.get('filler_words_count', 0) for d in data)
            diversity_avg = sum(d.get('vocabulary_diversity', 0) for d in data) / len(data)
            total_words = sum(d.get('word_count', 0) for d in data)

            overall = (grammar_avg + complexity_avg) / 2

            return {
                "overall_score": round(overall, 2),
                "grammar_avg": round(grammar_avg, 2),
                "complexity_avg": round(complexity_avg, 2),
                "total_filler_words": total_filler,
                "vocabulary_diversity_avg": round(diversity_avg, 3),
                "total_words": total_words,
                "total_answers": len(data)
            }

        except Exception as e:
            print(f"❌ Get vocab data error: {e}")
            return {"overall_score": 0, "error": str(e)}


vocab_service = VocabularyAnalysisService()