import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import './Login.css';

function Login({ onLogin }) {
  const navigate = useNavigate();
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: ''
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const url = `http://localhost:8000/api/v1/auth/${isLogin ? 'login' : 'register'}`;

      const payload = isLogin
        ? {
            email: formData.email,
            password: formData.password
          }
        : formData;

      console.log('Sending to:', url);
      console.log('Payload:', payload);

      const response = await axios.post(url, payload);

      console.log('Response:', response.data);

      if (response.data.token) {
        onLogin(response.data.token);
        localStorage.setItem('userName', response.data.user?.name || formData.email.split('@')[0]);
        navigate('/dashboard');
      } else {
        setError('No token received from server');
      }
    } catch (err) {
      console.error('Auth error:', err);
      console.error('Error response:', err.response?.data);
      setError(err.response?.data?.detail || err.message || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-bg-shape shape-one"></div>
      <div className="auth-bg-shape shape-two"></div>

      <div className="auth-layout">
        <div className="auth-left-panel">
          <div className="brand-badge">AI Interview Simulator</div>
          <h1>
            Practice interviews with
            <span> voice, face and answer analysis</span>
          </h1>
          <p>
            Improve confidence, communication, and technical interview performance
            with a smart AI-powered interview experience.
          </p>

          <div className="feature-list">
            <div className="feature-item">
              <div className="feature-icon">🎤</div>
              <div>
                <h3>Voice Interaction</h3>
                <p>Answer naturally with live speech transcription</p>
              </div>
            </div>

            <div className="feature-item">
              <div className="feature-icon">🎭</div>
              <div>
                <h3>Face Analysis</h3>
                <p>Track confidence, eye contact, and interview presence</p>
              </div>
            </div>

            <div className="feature-item">
              <div className="feature-icon">📊</div>
              <div>
                <h3>Detailed Results</h3>
                <p>Review scores, feedback, and communication insights</p>
              </div>
            </div>
          </div>
        </div>

        <div className="auth-right-panel">
          <div className="auth-card">
            <div className="auth-card-header">
              <div className="auth-logo">🤖</div>
              <h2>{isLogin ? 'Welcome Back' : 'Create Account'}</h2>
              <p>
                {isLogin
                  ? 'Login to continue your interview practice'
                  : 'Register to start your AI interview journey'}
              </p>
            </div>

            <div className="auth-switch">
              <button
                type="button"
                className={isLogin ? 'switch-btn active' : 'switch-btn'}
                onClick={() => setIsLogin(true)}
              >
                Login
              </button>
              <button
                type="button"
                className={!isLogin ? 'switch-btn active' : 'switch-btn'}
                onClick={() => setIsLogin(false)}
              >
                Register
              </button>
            </div>

            {error && <div className="auth-error">{error}</div>}

            <form className="auth-form" onSubmit={handleSubmit}>
              {!isLogin && (
                <div className="form-group">
                  <label>Full Name</label>
                  <input
                    type="text"
                    name="name"
                    placeholder="Enter your full name"
                    value={formData.name}
                    onChange={handleChange}
                    required={!isLogin}
                  />
                </div>
              )}

              <div className="form-group">
                <label>Email Address</label>
                <input
                  type="email"
                  name="email"
                  placeholder="Enter your email"
                  value={formData.email}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="form-group">
                <label>Password</label>
                <input
                  type="password"
                  name="password"
                  placeholder="Enter your password"
                  value={formData.password}
                  onChange={handleChange}
                  required
                />
              </div>

              <button type="submit" className="auth-submit-btn" disabled={loading}>
                {loading
                  ? 'Please wait...'
                  : isLogin
                  ? 'Login to Dashboard'
                  : 'Create Account'}
              </button>
            </form>

            <p className="auth-footer-text">
              {isLogin ? "Don't have an account?" : 'Already have an account?'}
              <button
                type="button"
                className="text-link-btn"
                onClick={() => setIsLogin(!isLogin)}
              >
                {isLogin ? ' Register' : ' Login'}
              </button>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Login;