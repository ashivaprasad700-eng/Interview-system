import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import './Home.css';

function Home({ onLogout }) {
  const navigate = useNavigate();
  const [userName, setUserName] = useState('User');

  useEffect(() => {
    const storedName =
      localStorage.getItem('userName') ||
      localStorage.getItem('name') ||
      'User';
    setUserName(storedName);
  }, []);

  return (
    <div className="home-page">
      <div className="home-bg-shape shape-one"></div>
      <div className="home-bg-shape shape-two"></div>
      <div className="home-bg-shape shape-three"></div>

      <header className="home-header">
        <div className="home-brand">
          <div className="home-logo">P</div>
          <div>
            <h1>PrepAI</h1>
            <p>AI-Powered Preparation Platform</p>
          </div>
        </div>

        <div className="home-user-actions">
          <div className="home-user-chip">
            <div className="home-user-avatar">
              {userName?.charAt(0)?.toUpperCase() || 'U'}
            </div>
            <div className="home-user-info">
              <span className="home-user-label">Welcome</span>
              <span className="home-user-name">{userName}</span>
            </div>
          </div>

          <button className="home-logout-btn" onClick={onLogout}>
            Logout
          </button>
            <button className="logout-btn" onClick={() => navigate('/home')} style={{ background: '#6366f1' }}>
        ← Home
        </button>
        </div>
      </header>

      <main className="home-main">
        <div className="home-hero">
          <span className="home-badge">AI-Powered Preparation</span>
          <h2>What would you like to prepare for today?</h2>
          <p>Choose your preparation mode below and start practicing with our AI-powered interview and viva simulator.</p>
        </div>

        <div className="mode-cards">
          <div className="mode-card interview-card" onClick={() => navigate('/dashboard')}>
            <div className="mode-icon">💼</div>
            <h3>Interview Preparation</h3>
            <p>Practice mock interviews for your dream job role with AI-generated questions, voice analysis, face analysis, and coding challenges.</p>

            <div className="mode-features">
              <span>🎤 Voice Interview</span>
              <span>💻 Coding Editor</span>
              <span>📸 Face Analysis</span>
              <span>📊 Detailed Report</span>
            </div>

            <div className="mode-for">
              Best for: Final year students & Job seekers
            </div>

            <button className="mode-btn">Start Interview Prep →</button>
          </div>

          <div className="mode-card viva-card" onClick={() => navigate('/viva-dashboard')}>
            <div className="mode-icon">🎓</div>
            <h3>Viva Preparation</h3>
            <p>Prepare for lab viva exams with subject-specific AI questions, coding practice, and detailed performance analysis.</p>

            <div className="mode-features">
              <span>📚 Subject Specific</span>
              <span>🧪 Lab Focused</span>
              <span>🎤 Voice Answers</span>
              <span>📊 Score Analysis</span>
            </div>

            <div className="mode-for">
              Best for: All year engineering students
            </div>

            <button className="mode-btn">Start Viva Prep →</button>
          </div>
        </div>

        <div className="home-stats-row">
          <div className="home-stat">
            <h4>8+</h4>
            <p>Job Roles</p>
          </div>
          <div className="home-stat">
            <h4>15+</h4>
            <p>Lab Subjects</p>
          </div>
          <div className="home-stat">
            <h4>AI</h4>
            <p>Powered Questions</p>
          </div>
          <div className="home-stat">
            <h4>Real</h4>
            <p>Code Execution</p>
          </div>
        </div>
      </main>
    </div>
  );
}

export default Home;