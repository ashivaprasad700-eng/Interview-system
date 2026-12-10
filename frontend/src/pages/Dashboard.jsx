import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import API from '../services/api';
import './Dashboard.css';

function Dashboard({ onLogout }) {
  const navigate = useNavigate();
  const [resumeFile, setResumeFile] = useState(null);
  const [resumeUploading, setResumeUploading] = useState(false);
  const [resumeError, setResumeError] = useState('');
  const [jobRole, setJobRole] = useState('Frontend Developer');
  const [difficulty, setDifficulty] = useState('medium');
  const [numQuestions, setNumQuestions] = useState(5);
  const [history, setHistory] = useState([]);
  const [loadingHistory, setLoadingHistory] = useState(true);
  const [startingInterview, setStartingInterview] = useState(false);
  const [error, setError] = useState('');
  const [historyError, setHistoryError] = useState('');
  const [userName, setUserName] = useState('User');
  const [deletingId, setDeletingId] = useState(null);


  const startResumeInterview = async (e) => {
  e.preventDefault();
  setResumeError('');

  if (!resumeFile) {
    setResumeError('Please select a resume file (PDF or DOCX)');
    return;
  }

  try {
    setResumeUploading(true);

    const formData = new FormData();
    formData.append('file', resumeFile);
    formData.append('difficulty', difficulty);
    formData.append('num_questions', numQuestions);

    const response = await API.post('/api/v1/interview/start-resume', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });

    const interviewId = response.data?.data?.interview_id;

    if (!interviewId) {
      setResumeError(response.data?.error || 'Failed to start resume interview');
      return;
    }

    navigate(`/interview/${interviewId}`);
  } catch (err) {
    console.error('Resume interview error:', err);
    setResumeError(err?.response?.data?.error || err?.message || 'Failed to upload resume');
  } finally {
    setResumeUploading(false);
  }
};
  const jobRoles = [
    'Frontend Developer',
    'Backend Developer',
    'Full Stack Developer',
    'Python Developer',
    'JavaScript Developer',
    'Java Developer',
    'Data Scientist',
    'Data Analyst'
  ];

  useEffect(() => {
    fetchHistory();
    const storedName =
      localStorage.getItem('userName') ||
      localStorage.getItem('name') ||
      'User';
    setUserName(storedName);
  }, []);

  const fetchHistory = async () => {
    try {
      setLoadingHistory(true);
      setHistoryError('');
      const response = await API.get('/api/v1/interview/history?mode=interview');
      setHistory(response.data?.data || []);
    } catch (err) {
      console.error('History fetch error:', err);
      setHistoryError('Unable to load interview history');
    } finally {
      setLoadingHistory(false);
    }
  };

  const startInterview = async (e) => {
    e.preventDefault();
    setError('');

    try {
      setStartingInterview(true);

      const response = await API.post('/api/v1/interview/start', {
        mode: 'interview',
        job_role: jobRole,
        difficulty,
        num_questions: Number(numQuestions)
      });

      const interviewId = response.data?.data?.interview_id;
      if (!interviewId) {
        setError(response.data?.error || 'Interview could not be started');
        return;
      }

      navigate(`/interview/${interviewId}`);
    } catch (err) {
      console.error('Start interview error:', err);
      setError(err?.response?.data?.error || err?.message || 'Failed to start interview');
    } finally {
      setStartingInterview(false);
    }
  };

  const deleteInterview = async (interviewId) => {
    const confirmed = window.confirm('Are you sure you want to delete this interview?');
    if (!confirmed) return;

    try {
      setDeletingId(interviewId);
      await API.delete(`/api/v1/interview/${interviewId}`);
      setHistory((prev) => prev.filter((item) => item.id !== interviewId));
    } catch (err) {
      console.error('Delete error:', err);
      alert(err?.response?.data?.error || err?.message || 'Failed to delete interview');
    } finally {
      setDeletingId(null);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 8) return '#22c55e';
    if (score >= 5) return '#f59e0b';
    return '#ef4444';
  };

  const getDifficultyClass = (level) => {
    if (level === 'easy') return 'difficulty easy';
    if (level === 'medium') return 'difficulty medium';
    return 'difficulty hard';
  };

  return (
    <div className="dashboard-page">
      <div className="dashboard-bg-shape shape-1"></div>
      <div className="dashboard-bg-shape shape-2"></div>

      <header className="dashboard-header">
        <div className="brand-block">
          <div className="brand-logo">AI</div>
          <div>
            <h1>AI Interview Simulator</h1>
            <p>Practice smarter. Improve faster.</p>
          </div>
        </div>

        <div className="header-user-actions">
          <div className="user-chip">
            <div className="user-avatar">
              {userName?.charAt(0)?.toUpperCase() || 'U'}
            </div>
            <div className="user-info">
              <span className="user-label">Welcome</span>
              <span className="user-name">{userName}</span>
            </div>
          </div>

          <button className="logout-btn" onClick={onLogout}>
            Logout
          </button>
        </div>
      </header>

      <main className="dashboard-main">
        <div className="mode-toggle-bar">
          <button className="mode-btn active">
            💼 Interview Mode
          </button>
          <button className="mode-btn" onClick={() => navigate('/viva')}>
            🎓 Viva Preparation
          </button>
        </div>

        <section className="hero-section">
          <div className="hero-text">
            <span className="hero-badge">Interview Training Platform</span>
            <h2>Get real-time interview practice with AI voice, face and answer analysis.</h2>
            <p>
              Start a new mock interview, improve your confidence, and review detailed
              performance reports after each session.
            </p>
          </div>

          <div className="hero-stats">
            <div className="stat-card">
              <h3>{history.length}</h3>
              <p>Total Interviews</p>
            </div>
            <div className="stat-card">
              <h3>
                {history.length > 0
                  ? (
                      history.reduce((sum, item) => sum + (Number(item.overall_score) || 0), 0) /
                      history.length
                    ).toFixed(1)
                  : '0.0'}
              </h3>
              <p>Average Score</p>
            </div>
            <div className="stat-card">
              <h3>AI</h3>
              <p>Voice + Face Analysis</p>
            </div>
          </div>
        </section>

        <section className="dashboard-grid">
          <div className="start-card glass-card">
  <div className="card-head">
    <h3>📄 Resume-Based Interview</h3>
    <p>Upload your resume and get questions based on your skills</p>
  </div>

  <form className="interview-form" onSubmit={startResumeInterview}>
    <div className="form-group">
      <label>Upload Resume (PDF / DOCX)</label>
      <input
        type="file"
        accept=".pdf,.docx,.doc"
        onChange={(e) => setResumeFile(e.target.files[0])}
        className="file-input"
      />
    </div>

    <div className="form-row">
      <div className="form-group">
        <label>Difficulty</label>
        <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
          <option value="easy">Easy</option>
          <option value="medium">Medium</option>
          <option value="hard">Hard</option>
        </select>
      </div>

      <div className="form-group">
        <label>Questions</label>
        <select value={numQuestions} onChange={(e) => setNumQuestions(e.target.value)}>
          <option value={3}>3</option>
          <option value={5}>5</option>
          <option value={7}>7</option>
          <option value={10}>10</option>
        </select>
      </div>
    </div>

    {resumeError && <div className="error-box">{resumeError}</div>}

    <button className="start-btn resume-start-btn" type="submit" disabled={resumeUploading}>
      {resumeUploading ? 'Scanning Resume...' : 'Upload & Start Interview'}
    </button>
  </form>
</div>
          <div className="start-card glass-card">
            <div className="card-head">
              <h3>Start New Interview</h3>
              <p>Configure your next mock interview session</p>
            </div>

            <form className="interview-form" onSubmit={startInterview}>
              <div className="form-group">
                <label>Job Role</label>
                <select value={jobRole} onChange={(e) => setJobRole(e.target.value)}>
                  {jobRoles.map((role) => (
                    <option key={role} value={role}>
                      {role}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>Difficulty</label>
                  <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
                    <option value="easy">Easy</option>
                    <option value="medium">Medium</option>
                    <option value="hard">Hard</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Questions</label>
                  <select value={numQuestions} onChange={(e) => setNumQuestions(e.target.value)}>
                    <option value={3}>3</option>
                    <option value={5}>5</option>
                    <option value={7}>7</option>
                    <option value={10}>10</option>
                  </select>
                </div>
              </div>

              {error && <div className="error-box">{error}</div>}

              <button className="start-btn" type="submit" disabled={startingInterview}>
                {startingInterview ? 'Starting Interview...' : 'Start Interview'}
              </button>
            </form>
          </div>

          <div className="tips-card glass-card">
            <div className="card-head">
              <h3>Quick Tips</h3>
              <p>Improve your interview performance</p>
            </div>

            <ul className="tips-list">
              <li>Maintain eye contact with the camera</li>
              <li>Answer clearly and avoid filler words</li>
              <li>Use structured responses with examples</li>
              <li>Speak confidently and at a steady pace</li>
              <li>Practice role-specific vocabulary</li>
            </ul>
          </div>
        </section>

        <section className="history-section glass-card">
          <div className="section-head">
            <div>
              <h3>Recent Interviews</h3>
              <p>Review or delete your previous interview sessions</p>
            </div>
            <button className="refresh-btn" onClick={fetchHistory}>
              Refresh
            </button>
          </div>

          {loadingHistory ? (
            <div className="history-loading">Loading interview history...</div>
          ) : historyError ? (
            <div className="error-box">{historyError}</div>
          ) : history.length === 0 ? (
            <div className="empty-history">
              <div className="empty-icon">🎯</div>
              <h4>No interviews yet</h4>
              <p>Start your first AI mock interview to see results here.</p>
            </div>
          ) : (
            <div className="history-grid">
              {history.map((item) => (
                <div className="history-card" key={item.id}>
                  <div className="history-top">
                    <div>
                      <h4>{item.job_role}</h4>
                      <span className={getDifficultyClass(item.difficulty)}>
                        {item.difficulty}
                      </span>
                    </div>

                    <div
                      className="score-pill"
                      style={{ backgroundColor: getScoreColor(Number(item.overall_score) || 0) }}
                    >
                      {item.overall_score ?? 0}/10
                    </div>
                  </div>

                  <div className="history-meta">
                    <p><strong>Status:</strong> {item.status}</p>
                    <p><strong>Vocabulary:</strong> {item.vocabulary_score ?? 0}</p>
                    <p>
                      <strong>Created:</strong>{' '}
                      {item.created_at ? new Date(item.created_at).toLocaleString() : 'N/A'}
                    </p>
                  </div>

                  <div className="history-actions">
                    <button
                      className="view-results-btn"
                      onClick={() => navigate(`/results/${item.id}`)}
                    >
                      View Results
                    </button>

                    <button
                      className="delete-btn"
                      onClick={() => deleteInterview(item.id)}
                      disabled={deletingId === item.id}
                    >
                      {deletingId === item.id ? 'Deleting...' : 'Delete'}
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

export default Dashboard;