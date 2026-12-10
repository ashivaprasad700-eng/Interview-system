import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import API from '../services/api';
import './VivaDashboard.css';

function VivaDashboard({ onLogout }) {
  const navigate = useNavigate();

  const [branch, setBranch] = useState('CSE');
  const [semester, setSemester] = useState('1');
  const [subject, setSubject] = useState('');
  const [difficulty, setDifficulty] = useState('medium');
  const [numQuestions, setNumQuestions] = useState(5);
  const [history, setHistory] = useState([]);
  const [loadingHistory, setLoadingHistory] = useState(true);
  const [startingViva, setStartingViva] = useState(false);
  const [error, setError] = useState('');
  const [historyError, setHistoryError] = useState('');
  const [userName, setUserName] = useState('User');
  const [deletingId, setDeletingId] = useState(null);

  const cseLabs = {
    "1": [
      "C Programming Lab",
      "Python Programming Lab"
    ],
    "2": [
      "C Programming Lab",
      "Python Programming Lab"
    ],
    "3": [
      "Data Structures Lab",
      "Object Oriented Programming Lab"
    ],
    "4": [
      "DBMS Lab",
      "ADA Lab"
    ],
    "5": [
      "Web Technology Lab",
      "AI/ML Lab"
    ],
    "6": [
      "Software Engineering Lab",
      "Machine Learning Lab"
    ],
    "7": [
      "DevOps Lab",
      "Cloud Computing Lab"
    ],
    "8": [
      "Major Project Viva",
      "Generative AI Lab"
    ]
  };

  const labStructure = {
    CSE: cseLabs,
    AIML: cseLabs,
    AIDS: cseLabs,
    ECE: {
      "1": [
        "Basic Electrical Engineering Lab",
        "C Programming Lab"
      ],
      "2": [
        "Basic Electrical Engineering Lab",
        "Python Programming Lab"
      ],
      "3": [
        "Digital Logic Design Lab",
        "Data Structures Lab"
      ],
      "4": [
        "Analog and Digital Electronics Lab",
        "DBMS Lab"
      ],
      "5": [
        "Microprocessor and Microcontroller Lab",
        "Computer Networks Lab"
      ],
      "6": [
        "Communication Lab",
        "Software Engineering Lab"
      ],
      "7": [
        "VLSI Design Lab",
        "IoT Lab"
      ],
      "8": [
        "Major Project Viva"
      ]
    }
  };

  const availableSubjects = labStructure[branch]?.[semester] || [];

  useEffect(() => {
    fetchHistory();
    const storedName =
      localStorage.getItem('userName') ||
      localStorage.getItem('name') ||
      'User';
    setUserName(storedName);
  }, []);

  useEffect(() => {
    const subjects = labStructure[branch]?.[semester] || [];
    setSubject(subjects[0] || '');
  }, [branch, semester]);

  const fetchHistory = async () => {
    try {
      setLoadingHistory(true);
      setHistoryError('');
      const response = await API.get('/api/v1/interview/history?mode=viva');
      setHistory(response.data?.data || []);
    } catch (err) {
      console.error('History fetch error:', err);
      setHistoryError('Unable to load viva history');
    } finally {
      setLoadingHistory(false);
    }
  };

  const startViva = async (e) => {
    e.preventDefault();
    setError('');

    if (!subject) {
      setError('Please select a subject/lab');
      return;
    }

    try {
      setStartingViva(true);

      const response = await API.post('/api/v1/interview/start', {
        mode: 'viva',
        branch,
        semester,
        subject,
        difficulty,
        num_questions: Number(numQuestions)
      });

      const interviewId = response.data?.data?.interview_id;

      if (!interviewId) {
        setError(response.data?.error || 'Viva could not be started');
        return;
      }

      navigate(`/interview/${interviewId}`);
    } catch (err) {
      console.error('Start viva error:', err);
      setError(err?.response?.data?.error || err?.message || 'Failed to start viva');
    } finally {
      setStartingViva(false);
    }
  };

  const deleteViva = async (vivaId) => {
    const confirmed = window.confirm('Are you sure you want to delete this viva session?');
    if (!confirmed) return;

    try {
      setDeletingId(vivaId);
      await API.delete(`/api/v1/interview/${vivaId}`);
      setHistory((prev) => prev.filter((item) => item.id !== vivaId));
    } catch (err) {
      console.error('Delete error:', err);
      alert(err?.response?.data?.error || err?.message || 'Failed to delete viva');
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
    <div className="viva-page">
      <div className="viva-bg-shape shape-1"></div>
      <div className="viva-bg-shape shape-2"></div>

      <header className="viva-header">
        <div className="brand-block">
          <div className="brand-logo viva-logo">🎓</div>
          <div>
            <h1>Viva Preparation</h1>
            <p>AI-powered lab viva practice for all semesters</p>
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

      <main className="viva-main">
        <div className="mode-toggle-bar">
          <button className="mode-btn" onClick={() => navigate('/dashboard')}>
            💼 Interview Mode
          </button>
          <button className="mode-btn active">
            🎓 Viva Preparation
          </button>
        </div>

        <section className="viva-hero-section">
          <div className="viva-hero-text">
            <span className="viva-badge">Lab Viva Practice Platform</span>
            <h2>
              Practice lab viva questions with AI voice analysis and real-time feedback.
            </h2>
            <p>
              Select your branch, semester, and lab subject to get started with
              AI-generated viva questions based on your syllabus.
            </p>
          </div>

          <div className="viva-hero-stats">
            <div className="stat-card">
              <h3>{history.length}</h3>
              <p>Viva Sessions</p>
            </div>
            <div className="stat-card">
              <h3>
                {history.length > 0
                  ? (
                      history.reduce(
                        (sum, item) => sum + (Number(item.overall_score) || 0),
                        0
                      ) / history.length
                    ).toFixed(1)
                  : '0.0'}
              </h3>
              <p>Average Score</p>
            </div>
            <div className="stat-card">
              <h3>8</h3>
              <p>Semesters Covered</p>
            </div>
          </div>
        </section>

        <section className="viva-grid">
          <div className="viva-start-card glass-card">
            <div className="card-head">
              <h3>Start Viva Session</h3>
              <p>Select your branch, semester and lab</p>
            </div>

            <form className="viva-form" onSubmit={startViva}>
              <div className="form-row">
                <div className="form-group">
                  <label>Branch</label>
                  <select value={branch} onChange={(e) => setBranch(e.target.value)}>
                    <option value="CSE">CSE</option>
                    <option value="AIML">AIML</option>
                    <option value="AIDS">AIDS</option>
                    <option value="ECE">ECE</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Semester</label>
                  <select value={semester} onChange={(e) => setSemester(e.target.value)}>
                    {[1, 2, 3, 4, 5, 6, 7, 8].map((s) => (
                      <option key={s} value={String(s)}>
                        Semester {s}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="form-group">
                <label>Lab / Subject</label>
                <select value={subject} onChange={(e) => setSubject(e.target.value)}>
                  {availableSubjects.length > 0 ? (
                    availableSubjects.map((sub) => (
                      <option key={sub} value={sub}>
                        {sub}
                      </option>
                    ))
                  ) : (
                    <option value="">No labs available</option>
                  )}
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
                  <select
                    value={numQuestions}
                    onChange={(e) => setNumQuestions(e.target.value)}
                  >
                    <option value={3}>3</option>
                    <option value={5}>5</option>
                    <option value={7}>7</option>
                    <option value={10}>10</option>
                  </select>
                </div>
              </div>

              {error && <div className="error-box">{error}</div>}

              <button
                className="start-btn viva-start-btn"
                type="submit"
                disabled={startingViva || !subject}
              >
                {startingViva ? 'Starting Viva...' : 'Start Viva Session'}
              </button>
            </form>
          </div>

          <div className="viva-tips-card glass-card">
            <div className="card-head">
              <h3>Viva Tips</h3>
              <p>How to prepare better</p>
            </div>

            <ul className="tips-list">
              <li>Understand the concepts behind each experiment</li>
              <li>Revise the theory related to the lab subject</li>
              <li>Be ready to explain your code or circuit</li>
              <li>Speak clearly and confidently</li>
              <li>Practice answering in simple and precise language</li>
              <li>Know the applications of what you implemented</li>
            </ul>

            <div className="branch-info-box">
              <h4>Your Branch Info</h4>
              <p>
                <strong>Branch:</strong> {branch}
              </p>
              <p>
                <strong>Semester:</strong> {semester}
              </p>
              <p>
                <strong>Available Labs:</strong> {availableSubjects.length}
              </p>
              {(branch === 'AIML' || branch === 'AIDS') && (
                <p className="branch-note">
                  AIML and AIDS branches follow the same lab structure as CSE.
                </p>
              )}
            </div>
          </div>
        </section>

        <section className="history-section glass-card">
          <div className="section-head">
            <div>
              <h3>Recent Viva Sessions</h3>
              <p>Review or delete your previous viva sessions</p>
            </div>
            <button className="refresh-btn" onClick={fetchHistory}>
              Refresh
            </button>
          </div>

          {loadingHistory ? (
            <div className="history-loading">Loading viva history...</div>
          ) : historyError ? (
            <div className="error-box">{historyError}</div>
          ) : history.length === 0 ? (
            <div className="empty-history">
              <div className="empty-icon">🎓</div>
              <h4>No viva sessions yet</h4>
              <p>Start your first AI viva session to see results here.</p>
            </div>
          ) : (
            <div className="history-grid">
              {history.map((item) => (
                <div className="history-card" key={item.id}>
                  <div className="history-top">
                    <div>
                      <h4>{item.subject || 'Viva Session'}</h4>
                      <div className="viva-history-meta-row">
                        {item.branch && (
                          <span className="branch-badge">{item.branch}</span>
                        )}
                        {item.semester && (
                          <span className="semester-badge">Sem {item.semester}</span>
                        )}
                        <span className={getDifficultyClass(item.difficulty)}>
                          {item.difficulty}
                        </span>
                      </div>
                    </div>

                    <div
                      className="score-pill"
                      style={{
                        backgroundColor: getScoreColor(Number(item.overall_score) || 0)
                      }}
                    >
                      {item.overall_score ?? 0}/10
                    </div>
                  </div>

                  <div className="history-meta">
                    <p><strong>Status:</strong> {item.status}</p>
                    <p>
                      <strong>Created:</strong>{' '}
                      {item.created_at
                        ? new Date(item.created_at).toLocaleString()
                        : 'N/A'}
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
                      onClick={() => deleteViva(item.id)}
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

export default VivaDashboard;