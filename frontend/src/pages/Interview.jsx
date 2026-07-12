import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import Editor from '@monaco-editor/react';
import API from '../services/api';
import './Interview.css';

function Interview() {
  const { interviewId } = useParams();
  const navigate = useNavigate();

  const [question, setQuestion] = useState('');
  const [currentQ, setCurrentQ] = useState(1);
  const [totalQ, setTotalQ] = useState(0);
  const [score, setScore] = useState(null);
  const [feedback, setFeedback] = useState('');
  const [transcribedText, setTranscribedText] = useState('');
  const [voiceAnalysis, setVoiceAnalysis] = useState(null);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [statusText, setStatusText] = useState('Preparing interview...');
  const [loading, setLoading] = useState(false);
  const [cameraError, setCameraError] = useState('');
  const [codeAnswer, setCodeAnswer] = useState('');
  const [editorLanguage, setEditorLanguage] = useState('python');
  const [jobRole, setJobRole] = useState('');

  const videoRef = useRef(null);
  const recognitionRef = useRef(null);
  const faceCaptureIntervalRef = useRef(null);
  const finalTranscriptRef = useRef('');
  const shouldKeepListeningRef = useRef(false);
  const submittingRef = useRef(false);
  const mediaStreamRef = useRef(null);
  const editorRef = useRef(null);

  const roleLanguageMap = {
  "Python Developer": "python",
  "JavaScript Developer": "javascript",
  "Java Developer": "java",
  "Frontend Developer": "javascript",
  "Backend Developer": "python",
  "Full Stack Developer": "javascript",
  "Data Scientist": "python",
  "Data Analyst": "sql"
};

const subjectLanguageMap = {
  "C Programming Lab": "c",
  "Python Programming Lab": "python",
  "Data Structures Lab": "c",
  "Object Oriented Programming Lab": "java",
  "DBMS Lab": "sql",
  "ADA Lab": "c",
  "Web Technology Lab": "javascript",
  "AI/ML Lab": "python",
  "Software Engineering Lab": "python",
  "Machine Learning Lab": "python",
  "DevOps Lab": "python",
  "Cloud Computing Lab": "python",
  "Generative AI Lab": "python",
  "Major Project Viva": "python",
  "Digital Logic Design Lab": "plaintext",
  "Analog and Digital Electronics Lab": "plaintext",
  "Microprocessor and Microcontroller Lab": "c",
  "Computer Networks Lab": "python",
  "Communication Lab": "plaintext",
  "VLSI Design Lab": "plaintext",
  "IoT Lab": "python",
  "Basic Electrical Engineering Lab": "plaintext"
};

  const isCodingQuestion = question?.trim().toLowerCase().startsWith('coding question:');

  const getQuestionCategory = () => {
    const q = question?.trim().toLowerCase() || '';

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

  const questionCategory = getQuestionCategory();

  useEffect(() => {
    fetchInitialQuestion();
    initializeCamera();
    setupSpeechRecognition();

    return () => {
      window.speechSynthesis.cancel();

      if (recognitionRef.current) {
        try {
          recognitionRef.current.stop();
        } catch (e) {}
      }

      if (faceCaptureIntervalRef.current) {
        clearInterval(faceCaptureIntervalRef.current);
      }

      if (mediaStreamRef.current) {
        mediaStreamRef.current.getTracks().forEach((track) => track.stop());
      }
    };
  }, []);

  useEffect(() => {
    const handleKeyDown = (e) => {
      if (loading || isSpeaking || score !== null || isCodingQuestion) return;

      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        submitAnswer();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [loading, isSpeaking, score, isCodingQuestion, transcribedText]);

  const fetchInitialQuestion = async () => {
    try {
      const response = await API.get(`/api/v1/interview/${interviewId}`);
      const data = response.data?.data;

      if (data?.questions_answers?.length > 0) {
        const firstQ = data.questions_answers[0];
        const role = data?.interview?.job_role || '';
        setJobRole(role);
        setEditorLanguage(roleLanguageMap[role] || 'python');

        setQuestion(firstQ.question || '');
        setCurrentQ(1);
        setTotalQ(data?.interview?.total_questions || 0);

        setTimeout(() => {
          speakQuestion(firstQ.question || '');
        }, 1000);
      } else {
        setStatusText('No question found');
      }
    } catch (err) {
      console.error('Error fetching question:', err);
      setStatusText('Failed to load interview');
    }
  };

  const initializeCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: true,
        audio: true
      });

      mediaStreamRef.current = stream;

      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        await videoRef.current.play().catch(() => {});
      }

      if (faceCaptureIntervalRef.current) {
        clearInterval(faceCaptureIntervalRef.current);
      }

      faceCaptureIntervalRef.current = setInterval(() => {
        captureAndSendFaceFrame();
      }, 5000);

    } catch (err) {
      console.error('Camera error:', err);
      setCameraError('Camera access failed');
    }
  };

  const captureAndSendFaceFrame = async () => {
    try {
      if (!videoRef.current) return;
      const video = videoRef.current;

      if (
        video.readyState < 2 ||
        video.videoWidth === 0 ||
        video.videoHeight === 0
      ) {
        return;
      }

      const canvas = document.createElement('canvas');
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;

      const ctx = canvas.getContext('2d');
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

      const imageBase64 = canvas.toDataURL('image/jpeg', 0.7);

      await API.post('/api/v1/face/analyze', {
        interview_id: interviewId,
        image: imageBase64
      });
    } catch (err) {
      console.error('Face frame send error:', err);
    }
  };

  const setupSpeechRecognition = () => {
    try {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SpeechRecognition) return;

      const recognition = new SpeechRecognition();
      recognition.continuous = true;
      recognition.interimResults = true;
      recognition.lang = 'en-US';

      recognition.onstart = () => {
        setIsListening(true);
        setStatusText('Listening... press Enter or Space when done');
      };

      recognition.onresult = (event) => {
        let interimTranscript = '';
        let newFinal = '';

        for (let i = event.resultIndex; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript;
          if (event.results[i].isFinal) {
            newFinal += transcript + ' ';
          } else {
            interimTranscript += transcript;
          }
        }

        if (newFinal.trim()) {
          finalTranscriptRef.current += newFinal;
        }

        const fullText = (finalTranscriptRef.current + interimTranscript).trim();
        setTranscribedText(fullText);
      };

      recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);

        if (event.error === 'no-speech') {
          setStatusText('Waiting for your voice...');
        }
      };

      recognition.onend = () => {
        setIsListening(false);

        if (shouldKeepListeningRef.current && !submittingRef.current && !isCodingQuestion) {
          setTimeout(() => {
            try {
              recognition.start();
            } catch (e) {}
          }, 400);
        }
      };

      recognitionRef.current = recognition;
    } catch (err) {
      console.error('Speech setup error:', err);
    }
  };

  const speakQuestion = (text) => {
    if (!text) return;

    setStatusText('AI is asking the question...');
    setTranscribedText('');
    setCodeAnswer('');
    finalTranscriptRef.current = '';
    shouldKeepListeningRef.current = false;

    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.92;

    utterance.onstart = () => setIsSpeaking(true);

    utterance.onend = () => {
      setIsSpeaking(false);

      if (text.toLowerCase().startsWith('coding question:')) {
        setStatusText('Write your code below');
      } else {
        startListening();
      }
    };

    try {
      window.speechSynthesis.speak(utterance);
    } catch (err) {
      console.error(err);
      setIsSpeaking(false);
      if (!text.toLowerCase().startsWith('coding question:')) {
        startListening();
      }
    }
  };

  const startListening = () => {
    if (!recognitionRef.current || isCodingQuestion) return;

    shouldKeepListeningRef.current = true;
    setStatusText('Listening... press Enter or Space when done');

    try {
      recognitionRef.current.start();
    } catch (err) {
      console.error('Recognition start error:', err);
    }
  };

            
    const submitAnswer = async () => {
      shouldKeepListeningRef.current = false;

      if (recognitionRef.current && !isCodingQuestion) {
        try {
          recognitionRef.current.stop();
        } catch (e) {}
      }

      let answerText = '';

      if (isCodingQuestion) {
        answerText = codeAnswer.trim();
        if (!answerText) {
          alert('Please write your code before submitting.');
          return;
        }
      } else {
        answerText = finalTranscriptRef.current.trim() || transcribedText.trim();
        if (!answerText) {
          answerText = 'I am not sure about this question.';
        }
      }

      submittingRef.current = true;
      setLoading(true);
      setStatusText('Processing your answer...');

      try {
        await captureAndSendFaceFrame();

        const payload = {
          interview_id: interviewId,
          question_number: currentQ,
          answer: answerText,
          coding_language: isCodingQuestion ? editorLanguage : null
        };

        const response = await API.post('/api/v1/interview/answer', payload);
        const data = response.data?.data || response.data;

        setScore(data.score ?? 0);
        setFeedback(data.feedback || 'Answer evaluated');

        setVoiceAnalysis({
          voice_score: data.vocabulary_score || 0,
          filler_words: data.filler_words || 0
        });

        setLoading(false);
        moveToNextQuestionOrEnd(data);
      } catch (err) {
        console.error('Submit error:', err);
        setLoading(false);
        submittingRef.current = false;
        alert('Error submitting answer');
      }
    };

      const skipQuestion = async () => {
      if (submittingRef.current) return;

      shouldKeepListeningRef.current = false;

      if (recognitionRef.current) {
        try {
          recognitionRef.current.stop();
        } catch (e) {}
      }

      submittingRef.current = true;
      setLoading(true);

      try {
        await captureAndSendFaceFrame();

        const response = await API.post('/api/v1/interview/answer', {
          interview_id: interviewId,
          question_number: currentQ,
          answer: 'I am not sure about this question.',
          coding_language: null
        });

        const data = response.data?.data || response.data;

        setScore(data.score ?? 0);
        setFeedback("Question skipped. That's okay.");
        setLoading(false);
        moveToNextQuestionOrEnd(data);
      } catch (err) {
        console.error('Skip error:', err);
        setLoading(false);
        submittingRef.current = false;
      }
    };

    const moveToNextQuestionOrEnd = (data) => {
      submittingRef.current = false;

      if (data.has_next_question && data.next_question) {
        setTimeout(() => {
          setQuestion(data.next_question);
          setCurrentQ(data.next_question_number || currentQ + 1);
          setScore(null);
          setFeedback('');
          setVoiceAnalysis(null);
          setTranscribedText('');
          setCodeAnswer('');
          finalTranscriptRef.current = '';

          setTimeout(() => {
            speakQuestion(data.next_question);
          }, 800);
        }, 3000);
      } else {
        setTimeout(() => {
          endInterview();
        }, 3000);
      }
    };
  const endInterview = async () => {
    try {
      await captureAndSendFaceFrame();
      await API.post(`/api/v1/interview/end?interview_id=${interviewId}`);
      navigate(`/results/${interviewId}`);
    } catch (err) {
      console.error('End interview error:', err);
      navigate(`/results/${interviewId}`);
    }
  };

  const handleEditorDidMount = (editor, monaco) => {
    editorRef.current = editor;

    editor.onKeyDown((e) => {
      const isCtrlOrCmd = e.ctrlKey || e.metaKey;

      if (isCtrlOrCmd && (e.keyCode === monaco.KeyCode.KeyV || e.keyCode === monaco.KeyCode.Insert)) {
        e.preventDefault();
        e.stopPropagation();
      }

      if (e.shiftKey && e.keyCode === monaco.KeyCode.Insert) {
        e.preventDefault();
        e.stopPropagation();
      }
    });

    const domNode = editor.getDomNode();
    if (domNode) {
      domNode.addEventListener('paste', (event) => {
        event.preventDefault();
      });

      domNode.addEventListener('contextmenu', (event) => {
        event.preventDefault();
      });
    }
  };

  return (
    <div className="cinema-interview-page">
      {!cameraError ? (
        <video ref={videoRef} autoPlay muted playsInline className="fullscreen-video" />
      ) : (
        <div className="camera-error-screen">
          <h2>Camera not available</h2>
          <p>{cameraError}</p>
        </div>
      )}

      <div className="video-dark-overlay"></div>
      <div className="ambient-glow glow-one"></div>
      <div className="ambient-glow glow-two"></div>

      <div className="top-overlay-bar">
        <div className="top-chip left">
          <span className="live-dot"></span>
          AI :
        </div>

        <div className="top-chip center">
          Question {currentQ} / {totalQ || 0}
        </div>

        <div className="top-chip right">
          {isSpeaking
            ? 'AI Speaking'
            : isCodingQuestion
            ? 'Coding Mode'
            : isListening
            ? 'Listening'
            : loading
            ? 'Processing'
            : statusText}
        </div>
      </div>

      <div className="question-category-badge">
        {questionCategory}
      </div>

      {!isCodingQuestion && (
        <div className="bottom-subtitles-wrap">
          <div className="subtitle-block ai-subtitle">
            <span className="subtitle-speaker">AI INTERVIEWER</span>
            <p>{question || 'Preparing first question...'}</p>
          </div>

          {score === null && (
            <div className="subtitle-block user-subtitle">
              <span className="subtitle-speaker">YOUR ANSWER</span>
              <p>{transcribedText || 'Your spoken answer will appear here...'}</p>
            </div>
          )}
        </div>
      )}

      {isCodingQuestion && score === null && (
        <div className="coding-layout">
          <div className="coding-question-card">
            <span className="subtitle-speaker">CODING QUESTION</span>
            <h2>{question}</h2>
            <p>Write your code below. Paste is disabled. Use your own logic.</p>
          </div>

          <div className="coding-panel">
            <div className="coding-header">
              <h3>💻 Code Editor</h3>

              <div className="language-select-wrap">
                <label>Language</label>
                <select
                  value={editorLanguage}
                  onChange={(e) => setEditorLanguage(e.target.value)}
                  className="language-select"
                >
                  <option value="c">C</option>
                  <option value="python">Python</option>
                  <option value="javascript">JavaScript</option>
                  <option value="typescript">TypeScript</option>
                  <option value="java">Java</option>
                  <option value="sql">SQL</option>
                  <option value="csharp">C#</option>
                  <option value="go">Go</option>
                  <option value="r">R</option>
                  <option value="plaintext">Pseudocode</option>
                </select>
              </div>
            </div>

            <div className="monaco-wrapper">
              <Editor
                height="360px"
                theme="vs-dark"
                language={editorLanguage}
                value={codeAnswer}
                onChange={(value) => setCodeAnswer(value || '')}
                onMount={handleEditorDidMount}
                options={{
                  fontSize: 15,
                  minimap: { enabled: false },
                  automaticLayout: true,
                  tabSize: 4,
                  insertSpaces: true,
                  wordWrap: 'on',
                  scrollBeyondLastLine: false,
                  contextmenu: false,
                  quickSuggestions: true,
                  suggestOnTriggerCharacters: true,
                  snippetSuggestions: 'inline',
                  acceptSuggestionOnEnter: 'on',
                  autoClosingBrackets: 'always',
                  autoClosingQuotes: 'always',
                  autoIndent: 'full',
                  formatOnPaste: false,
                  formatOnType: true,
                  copyWithSyntaxHighlighting: false
                }}
              />
            </div>

            <div className="coding-actions">
              <button
                className="overlay-btn secondary"
                onClick={skipQuestion}
                disabled={loading}
              >
                Skip Question
              </button>

              <button
                className="overlay-btn primary"
                onClick={submitAnswer}
                disabled={loading || !codeAnswer.trim()}
              >
                {loading ? 'Submitting...' : 'Submit Code'}
              </button>
            </div>
          </div>
        </div>
      )}

      {score !== null && (
        <div className="floating-feedback-card">
          <div className="floating-score">{score}/10</div>
          <div className="floating-feedback-text">
            <h3>Feedback</h3>
            <p>{feedback}</p>

            {voiceAnalysis && !isCodingQuestion && (
              <div className="mini-stats">
                <span>Vocabulary: {voiceAnalysis.voice_score}/100</span>
                <span>Filler Words: {voiceAnalysis.filler_words}</span>
              </div>
            )}
          </div>
        </div>
      )}

      {!isCodingQuestion && score === null && (
        <div className="bottom-controls">
          <div className="voice-controls-row">
            <button
              className="overlay-btn secondary"
              onClick={skipQuestion}
              disabled={loading || isSpeaking}
            >
              Skip Question
            </button>

            <button
              className="overlay-btn primary submit-answer-btn"
              onClick={submitAnswer}
              disabled={loading || isSpeaking}
            >
              {loading ? 'Submitting...' : 'Submit Answer'}
            </button>
          </div>

          <p className="keyboard-hint">
            Press <kbd>Enter</kbd> or <kbd>Space</kbd> to submit
          </p>
        </div>
      )}
    </div>
  );
}

export default Interview;