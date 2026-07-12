import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import API from '../services/api';
import './Results.css';

function Results() {
  const { interviewId } = useParams();
  const navigate = useNavigate();
  const [interview, setInterview] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchResults();
  }, []);

  const fetchResults = async () => {
    try {
      const response = await API.get(`/api/v1/interview/${interviewId}`);
      console.log('Results response:', response.data);
      setInterview(response.data.data);
    } catch (err) {
      console.error('Error fetching results:', err);
      setError('Unable to load results');
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 8) return '#22c55e';
    if (score >= 5) return '#f59e0b';
    return '#ef4444';
  };

  const getScoreLabel = (score) => {
    if (score >= 8) return 'Outstanding Performance';
    if (score >= 6) return 'Good Performance';
    if (score >= 4) return 'Keep Practicing';
    return 'Needs Improvement';
  };

  const getDifficultyClass = (level) => {
    if (level === 'easy') return 'difficulty easy';
    if (level === 'medium') return 'difficulty medium';
    return 'difficulty hard';
  };

  const getQuestionType = (question) => {
    const q = (question || '').toLowerCase();

    if (q.startsWith('coding question:')) return 'Coding';
    if (
      q.includes('tell me about a time') ||
      q.includes('describe a time') ||
      q.includes('how do you handle') ||
      q.includes('team') ||
      q.includes('conflict') ||
      q.includes('ownership')
    ) {
      return 'Behavioral';
    }
    if (
      q.includes('project') ||
      q.includes('designed') ||
      q.includes('implemented') ||
      q.includes('built') ||
      q.includes('worked on')
    ) {
      return 'Project';
    }
    return 'Theory';
  };

  const formatLanguage = (lang) => {
    if (!lang) return '';
    const map = {
      python: 'Python',
      javascript: 'JavaScript',
      typescript: 'TypeScript',
      java: 'Java',
      sql: 'SQL',
      csharp: 'C#',
      go: 'Go',
      r: 'R',
      plaintext: 'Pseudocode'
    };
    return map[lang] || lang;
  };

  if (loading) {
    return (
      <div className="results-loading-page">
        <div className="results-loading-card">
          <div className="spinner"></div>
          <h2>Loading Results</h2>
          <p>Preparing your performance report...</p>
        </div>
      </div>
    );
  }

  if (error || !interview) {
    return (
      <div className="results-loading-page">
        <div className="results-loading-card">
          <h2>❌ {error || 'Unable to load results'}</h2>
          <button className="back-btn" onClick={() => navigate('/dashboard')}>
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  const interviewData = interview.interview || {};
  const questionsAnswers = interview.questions_answers || [];
  const vocabData = interview.vocabulary_analysis || {};
  const faceData = interview.face_analysis || {};
  const overallScore = Number(interviewData.overall_score || 0);

  const isVivaMode = interviewData.mode === 'viva';
  const sessionTitle = isVivaMode
    ? interviewData.subject || 'Viva Session'
    : interviewData.job_role || 'Interview Session';

  const backPath = isVivaMode ? '/viva' : '/dashboard';
  const backLabel = isVivaMode ? '← Back to Viva Dashboard' : '← Back to Dashboard';

  return (
    <div className="results-page">
      <div className="results-bg-shape shape-one"></div>
      <div className="results-bg-shape shape-two"></div>

      <header className="results-header">
        <div className="results-brand">
          <div className={`results-logo ${isVivaMode ? 'viva-results-logo' : ''}`}>
            {isVivaMode ? '🎓' : 'AI'}
          </div>
          <div>
            <h1>{isVivaMode ? 'Viva Results' : 'Interview Results'}</h1>
            <p>
              {isVivaMode
                ? 'Detailed feedback and analysis from your AI viva session'
                : 'Detailed feedback and analysis from your AI interview session'}
            </p>
          </div>
        </div>

        <button className="back-btn" onClick={() => navigate(backPath)}>
          {backLabel}
        </button>
      </header>

      <main className="results-main">
        <section className="results-hero">
          <div className="hero-left glass-card">
            <div className="hero-top-line">
              <span className={getDifficultyClass(interviewData.difficulty)}>
                {interviewData.difficulty || 'N/A'}
              </span>

              {isVivaMode ? (
                <div className="viva-meta-chips">
                  {interviewData.branch && (
                    <span className="result-branch-badge">{interviewData.branch}</span>
                  )}
                  {interviewData.semester && (
                    <span className="result-semester-badge">
                      Semester {interviewData.semester}
                    </span>
                  )}
                </div>
              ) : (
                <span className="hero-job-role">{interviewData.job_role || ''}</span>
              )}
            </div>

            <h2>{getScoreLabel(overallScore)}</h2>

            {isVivaMode ? (
              <div className="viva-subject-display">
                <span className="viva-subject-label">Subject / Lab</span>
                <h3>{interviewData.subject || 'Viva Session'}</h3>
              </div>
            ) : (
              <p>
                Here is your complete interview performance summary with answer quality,
                communication insights, vocabulary analysis, and face analysis.
              </p>
            )}

            <div className="hero-meta-grid">
              <div className="meta-box">
                <span className="meta-label">Questions</span>
                <span className="meta-value">{questionsAnswers.length}</span>
              </div>
              <div className="meta-box">
                <span className="meta-label">Status</span>
                <span className="meta-value">{interviewData.status || 'completed'}</span>
              </div>
              <div className="meta-box">
                <span className="meta-label">Completed</span>
                <span className="meta-value">
                  {interviewData.completed_at
                    ? new Date(interviewData.completed_at).toLocaleDateString()
                    : 'Today'}
                </span>
              </div>
            </div>
          </div>

          <div className="hero-right glass-card">
            <div
              className="overall-score-ring"
              style={{ borderColor: getScoreColor(overallScore) }}
            >
              <span
                className="score-number"
                style={{ color: getScoreColor(overallScore) }}
              >
                {overallScore}
              </span>
              <span className="score-total">/10</span>
            </div>
            <p className="score-caption">
              {isVivaMode ? 'Overall Viva Score' : 'Overall Interview Score'}
            </p>
          </div>
        </section>

        <section className="metrics-grid">
          <div className="metric-card glass-card">
            <h3>📝 Answer Quality</h3>
            <div className="metric-value">{overallScore}/10</div>
            <div className="metric-progress">
              <div
                className="metric-fill"
                style={{
                  width: `${overallScore * 10}%`,
                  background: getScoreColor(overallScore)
                }}
              ></div>
            </div>
          </div>

          <div className="metric-card glass-card">
            <h3>📖 Vocabulary</h3>
            <div className="metric-value">
              {vocabData.overall_score?.toFixed(0) || 0}/100
            </div>
            <div className="metric-progress">
              <div
                className="metric-fill"
                style={{
                  width: `${vocabData.overall_score || 0}%`,
                  background: '#6366f1'
                }}
              ></div>
            </div>
          </div>

          <div className="metric-card glass-card">
            <h3>✍️ Grammar</h3>
            <div className="metric-value">
              {vocabData.grammar_avg?.toFixed(0) || 0}/100
            </div>
            <div className="metric-progress">
              <div
                className="metric-fill"
                style={{
                  width: `${vocabData.grammar_avg || 0}%`,
                  background: '#10b981'
                }}
              ></div>
            </div>
          </div>

          <div className="metric-card glass-card">
            <h3>🗣️ Filler Words</h3>
            <div className="metric-value">{vocabData.total_filler_words || 0}</div>
            <p className="metric-note">
              {(vocabData.total_filler_words || 0) <= 3
                ? 'Excellent control'
                : (vocabData.total_filler_words || 0) <= 8
                ? 'Can improve slightly'
                : 'Try to reduce fillers'}
            </p>
          </div>
        </section>

        <section className="analysis-grid">
          <div className="analysis-card glass-card">
            <div className="section-title">
              <h3>📊 Communication Analysis</h3>
              <p>Your language and speaking quality summary</p>
            </div>

            <div className="stats-grid">
              <div className="stat-box">
                <span>Total Words</span>
                <strong>{vocabData.total_words || 0}</strong>
              </div>
              <div className="stat-box">
                <span>Vocabulary Diversity</span>
                <strong>
                  {((vocabData.vocabulary_diversity_avg || 0) * 100).toFixed(0)}%
                </strong>
              </div>
              <div className="stat-box">
                <span>Complexity</span>
                <strong>{vocabData.complexity_avg?.toFixed(0) || 0}/100</strong>
              </div>
              <div className="stat-box">
                <span>Answers Analyzed</span>
                <strong>{vocabData.total_answers || 0}</strong>
              </div>
            </div>
          </div>

          {faceData && Object.keys(faceData).length > 0 && (
            <div className="analysis-card glass-card">
              <div className="section-title">
                <h3>🎭 Face Analysis</h3>
                <p>Confidence and presence during the session</p>
              </div>

              <div className="stats-grid">
                <div className="stat-box">
                  <span>Confidence</span>
                  <strong>{(faceData.confidence_avg ?? 0).toFixed(0)}%</strong>
                </div>
                <div className="stat-box">
                  <span>Eye Contact</span>
                  <strong>{(faceData.eye_contact_avg ?? 0).toFixed(0)}%</strong>
                </div>
                <div className="stat-box">
                  <span>Dominant Emotion</span>
                  <strong>{faceData.dominant_emotion || 'Neutral / Unclear'}</strong>
                </div>
                <div className="stat-box">
                  <span>Frames Analyzed</span>
                  <strong>{faceData.total_frames ?? 0}</strong>
                </div>
              </div>
            </div>
          )}
        </section>

        {isVivaMode && (
          <section className="viva-info-section glass-card">
            <div className="section-title">
              <h3>🎓 Viva Session Details</h3>
              <p>Information about this viva preparation session</p>
            </div>

            <div className="viva-details-grid">
              <div className="viva-detail-box">
                <span>Branch</span>
                <strong>{interviewData.branch || 'N/A'}</strong>
              </div>
              <div className="viva-detail-box">
                <span>Semester</span>
                <strong>Semester {interviewData.semester || 'N/A'}</strong>
              </div>
              <div className="viva-detail-box">
                <span>Lab / Subject</span>
                <strong>{interviewData.subject || 'N/A'}</strong>
              </div>
              <div className="viva-detail-box">
                <span>Difficulty</span>
                <strong style={{ textTransform: 'capitalize' }}>
                  {interviewData.difficulty || 'N/A'}
                </strong>
              </div>
            </div>
          </section>
        )}

        {interview.feedback && (
          <section className="glass-card">
            <div className="section-title">
              <h3>🤖 AI Feedback</h3>
              <p>Overall feedback generated by AI based on your performance</p>
            </div>

            <div className="ai-feedback-body">
              {interview.feedback.summary && (
                <div className="feedback-summary-box">
                  <p>{interview.feedback.summary}</p>
                </div>
              )}

              <div className="feedback-columns">
                {interview.feedback.strengths?.length > 0 && (
                  <div className="feedback-col strengths-col">
                    <h4>✅ Strengths</h4>
                    <ul>
                      {interview.feedback.strengths.map((s, i) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {interview.feedback.areas_to_improve?.length > 0 && (
                  <div className="feedback-col improve-col">
                    <h4>📈 Areas to Improve</h4>
                    <ul>
                      {interview.feedback.areas_to_improve.map((s, i) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>

              {interview.feedback.recommendations && (
                <div className="feedback-recommendation-box">
                  <h4>💡 Recommendations</h4>
                  <p>{interview.feedback.recommendations}</p>
                </div>
              )}
            </div>
          </section>
        )}

        <section className="glass-card">
          <div className="section-title">
            <h3>📋 Question by Question Review</h3>
            <p>
              {isVivaMode
                ? 'See how you answered each viva question'
                : 'See how you performed on each answer'}
            </p>
          </div>

          <div className="questions-list">
            {questionsAnswers.map((qa, idx) => {
              const qType = getQuestionType(qa.question);
              const isCoding = qType === 'Coding';

              return (
                <div className="question-card" key={idx}>
                  <div className="question-card-top">
                    <div>
                      <h4>Question {idx + 1}</h4>
                      <div className="question-meta-row">
                        <span className={`question-type-pill ${qType.toLowerCase()}`}>
                          {qType}
                        </span>

                        {isCoding && qa.coding_language && (
                          <span className="coding-language-pill">
                            {formatLanguage(qa.coding_language)}
                          </span>
                        )}
                      </div>
                    </div>

                    <div
                      className="question-score"
                      style={{ background: getScoreColor(Number(qa.score) || 0) }}
                    >
                      {qa.score || 0}/10
                    </div>
                  </div>

                  <div className="question-block">
                    <h5>❓ Question</h5>
                    <p>{qa.question}</p>
                  </div>

                  <div className="question-block">
                    <h5>{isCoding ? '💻 Your Code' : '💬 Your Answer'}</h5>
                    <p className={isCoding ? 'code-answer-block' : ''}>
                      {qa.answer || 'No answer provided'}
                    </p>
                  </div>

                  <div className="question-block">
                    <h5>📝 AI Feedback</h5>
                    <p>{qa.feedback || 'No feedback available'}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        <section className="glass-card">
          <div className="section-title">
            <h3>📈 Score Chart</h3>
            <p>Visual breakdown of your question-wise score</p>
          </div>

          <div className="chart-area">
            {questionsAnswers.map((qa, idx) => (
              <div className="chart-item" key={idx}>
                <div className="chart-bar-track">
                  <div
                    className="chart-bar-fill"
                    style={{
                      height: `${(Number(qa.score) || 0) * 10}%`,
                      background: getScoreColor(Number(qa.score) || 0)
                    }}
                  >
                    <span className="chart-score-label">{qa.score || 0}</span>
                  </div>
                </div>
                <span className="chart-x-label">Q{idx + 1}</span>
              </div>
            ))}
          </div>
        </section>

        <section className="results-actions">
          <button
            className={`action-btn primary ${isVivaMode ? 'viva-action-btn' : ''}`}
            onClick={() => navigate(backPath)}
          >
            {isVivaMode ? 'Start Another Viva Session' : 'Start Another Interview'}
          </button>
        </section>
      </main>
    </div>
  );
}

export default Results;