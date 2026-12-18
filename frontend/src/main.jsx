import React, { useState, useEffect, useRef } from 'react';
import { createRoot } from 'react-dom/client';
import './styles.css';

const API = 'http://127.0.0.1:9200';


/* =========================================================
   AUTH
   ========================================================= */

function Auth({ onLogin }) {

  const [mode, setMode] = useState('login');

  const [form, setForm] = useState({
    name: '',
    email: '',
    password: ''
  });

  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);


  const submit = async (e) => {

    e.preventDefault();

    setBusy(true);
    setError('');

    try {

      const endpoint =
        mode === 'login'
          ? '/api/auth/login'
          : '/api/auth/signup';


      const r = await fetch(
        API + endpoint,
        {
          method: 'POST',

          headers: {
            'Content-Type': 'application/json'
          },

          body: JSON.stringify(form)
        }
      );


      const d = await r.json();


      if (!r.ok) {

        let message = 'Request failed';

        if (typeof d.detail === 'string') {

          message = d.detail;

        } else if (Array.isArray(d.detail)) {

          message = d.detail
            .map(
              item =>
                item.msg ||
                JSON.stringify(item)
            )
            .join(', ');

        } else if (d.detail) {

          message = JSON.stringify(d.detail);

        } else if (d.message) {

          message = d.message;

        }

        throw new Error(message);
      }


      if (!d.user) {

        throw new Error(
          'Account created, but the server did not return user information.'
        );

      }


      localStorage.setItem(
        'user',
        JSON.stringify(d.user)
      );


      localStorage.setItem(
        'token',
        d.token
      );


      onLogin(d.user);


    } catch (e) {

      console.error(
        'Authentication error:',
        e
      );


      setError(
        e.message ||
        'Unable to connect to the server.'
      );


    } finally {

      setBusy(false);

    }
  };


  return (

    <div className="auth">

      <div className="pitch">

        <div className="logo">
          ✦
        </div>

        <p className="eyebrow">
          AI LEARNING PLATFORM
        </p>

        <h1>
          Your knowledge.<br />
          Connected intelligently.
        </h1>

        <p>
          Capture live lectures, process documents,
          create visual learning resources, and build
          a personal memory graph.
        </p>

      </div>


      <div className="card">

        <div className="mini">
          ✦ AI Learning
          <span>Memory Graph</span>
        </div>


        <div className="tabs">

          <button
            className={
              mode === 'login'
                ? 'active'
                : ''
            }
            onClick={() =>
              setMode('login')
            }
          >
            Login
          </button>


          <button
            className={
              mode === 'signup'
                ? 'active'
                : ''
            }
            onClick={() =>
              setMode('signup')
            }
          >
            Sign up
          </button>

        </div>


        <h2>
          {mode === 'login'
            ? 'Welcome back'
            : 'Create account'}
        </h2>


        <p className="muted">
          {mode === 'login'
            ? 'Continue your learning journey.'
            : 'Start your personal learning workspace.'}
        </p>


        <form onSubmit={submit}>

          {mode === 'signup' && (

            <input
              name="name"
              placeholder="Full name"
              required

              onChange={e =>
                setForm({
                  ...form,
                  name: e.target.value
                })
              }
            />

          )}


          <input
            name="email"
            type="email"
            placeholder="Email address"
            required

            onChange={e =>
              setForm({
                ...form,
                email: e.target.value
              })
            }
          />


          <input
            name="password"
            type="password"
            placeholder="Password (6+ characters)"
            minLength="6"
            required

            onChange={e =>
              setForm({
                ...form,
                password: e.target.value
              })
            }
          />


          {error && (

            <div className="error">
              {error}
            </div>

          )}


          <button
            className="primary"
            disabled={busy}
          >
            {busy
              ? 'Please wait...'
              : mode === 'login'
                ? 'Login'
                : 'Create account'}
          </button>

        </form>


        <p className="switch">

          {mode === 'login'
            ? 'New here?'
            : 'Already registered?'}

          <button
            onClick={() =>
              setMode(
                mode === 'login'
                  ? 'signup'
                  : 'login'
              )
            }
          >
            {mode === 'login'
              ? 'Sign up'
              : 'Login'}
          </button>

        </p>

      </div>

    </div>
  );
}


/* =========================================================
   DOCUMENTS
   ========================================================= */

function Documents() {

  const [documents, setDocuments] =
    useState([]);


  const [loading, setLoading] =
    useState(true);


  const [uploading, setUploading] =
    useState(false);


  const [summaryLoading, setSummaryLoading] =
    useState(null);


  const [summary, setSummary] =
    useState(null);


  const [summaryDocument, setSummaryDocument] =
    useState(null);


  const [error, setError] =
    useState('');


  const [success, setSuccess] =
    useState('');


  const fileInputRef =
    useRef(null);


  const getToken = () => {

    return localStorage.getItem(
      'token'
    );

  };


  /* -------------------------------------------------------
     Load documents
     ------------------------------------------------------- */

  const loadDocuments = async () => {

    setLoading(true);
    setError('');

    try {

      const token = getToken();


      if (!token) {

        throw new Error(
          'You are not logged in.'
        );

      }


      const response =
        await fetch(
          API + '/api/resources',
          {
            headers: {
              Authorization:
                `Bearer ${token}`
            }
          }
        );


      const data =
        await response.json();


      if (!response.ok) {

        let message =
          'Failed to load documents.';


        if (
          typeof data.detail ===
          'string'
        ) {

          message =
            data.detail;

        }


        throw new Error(message);

      }


      setDocuments(
        data.resources || []
      );


    } catch (e) {

      console.error(
        'Documents error:',
        e
      );


      setError(
        e.message ||
        'Unable to load documents.'
      );


    } finally {

      setLoading(false);

    }
  };


  useEffect(() => {

    loadDocuments();

  }, []);


  /* -------------------------------------------------------
     Choose PDF
     ------------------------------------------------------- */

  const chooseFile = () => {

    setError('');
    setSuccess('');

    if (fileInputRef.current) {

      fileInputRef.current.click();

    }
  };


  /* -------------------------------------------------------
     Upload PDF
     ------------------------------------------------------- */

  const uploadFile = async (event) => {

    const file =
      event.target.files?.[0];


    if (!file) {

      return;

    }


    setError('');
    setSuccess('');
    setUploading(true);


    try {

      if (
        !file.name
          .toLowerCase()
          .endsWith('.pdf')
      ) {

        throw new Error(
          'Only PDF files are currently supported.'
        );

      }


      const token =
        getToken();


      if (!token) {

        throw new Error(
          'You are not logged in.'
        );

      }


      const formData =
        new FormData();


      formData.append(
        'file',
        file
      );


      const response =
        await fetch(
          API + '/api/documents/upload',
          {
            method: 'POST',

            headers: {
              Authorization:
                `Bearer ${token}`
            },

            body: formData
          }
        );


      const data =
        await response.json();


      if (!response.ok) {

        let message =
          'Document upload failed.';


        if (
          typeof data.detail ===
          'string'
        ) {

          message =
            data.detail;

        }


        throw new Error(message);

      }


      setSuccess(
        `${data.filename} uploaded successfully.`
      );


      await loadDocuments();


    } catch (e) {

      console.error(
        'Upload error:',
        e
      );


      setError(
        e.message ||
        'Unable to upload document.'
      );


    } finally {

      setUploading(false);


      if (fileInputRef.current) {

        fileInputRef.current.value =
          '';

      }

    }
  };


  /* -------------------------------------------------------
     Generate AI summary
     ------------------------------------------------------- */

  const generateSummary = async (
    resource
  ) => {

    setError('');
    setSuccess('');

    setSummaryLoading(
      resource.id
    );


    try {

      const token =
        getToken();


      if (!token) {

        throw new Error(
          'You are not logged in.'
        );

      }


      const response =
        await fetch(
          `${API}/api/resources/${resource.id}/summary`,
          {
            method: 'POST',

            headers: {
              Authorization:
                `Bearer ${token}`
            }
          }
        );


      const data =
        await response.json();


      if (!response.ok) {

        let message =
          'Failed to generate AI summary.';


        if (
          typeof data.detail ===
          'string'
        ) {

          message =
            data.detail;

        }


        throw new Error(message);

      }


      setSummary(
        data.summary || ''
      );


      setSummaryDocument(
        resource
      );


      setSuccess(
        `AI summary generated for ${resource.title}.`
      );


    } catch (e) {

      console.error(
        'AI summary error:',
        e
      );


      setError(
        e.message ||
        'Unable to generate AI summary.'
      );


    } finally {

      setSummaryLoading(null);

    }
  };


  /* -------------------------------------------------------
     Render
     ------------------------------------------------------- */

  return (

    <section className="documents-page">

      <div className="documents-header">

        <div>

          <p className="eyebrow">
            LEARNING RESOURCES
          </p>

          <h2>
            Your Documents
          </h2>

          <p className="muted">
            Upload PDF documents and prepare
            them for AI-powered learning.
          </p>

        </div>


        <div>

          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,application/pdf"
            onChange={uploadFile}

            style={{
              display: 'none'
            }}
          />


          <button
            className="primary"
            onClick={chooseFile}
            disabled={uploading}
          >
            {uploading
              ? 'Uploading...'
              : '+ Upload PDF'}
          </button>

        </div>

      </div>


      {/* --------------------------------------------------
          Messages
          -------------------------------------------------- */}

      {error && (

        <div className="error">
          {error}
        </div>

      )}


      {success && (

        <div
          className="success"
          style={{
            marginBottom: '20px'
          }}
        >
          {success}
        </div>

      )}


      <section className="panels">

        {/* ------------------------------------------------
            Uploaded documents
            ------------------------------------------------ */}

        <section>

          <h3>
            Uploaded Documents
          </h3>


          {loading ? (

            <p className="muted">
              Loading documents...
            </p>

          ) : documents.length === 0 ? (

            <div className="empty-state">

              <div className="logo">
                ✦
              </div>

              <h3>
                No documents yet
              </h3>

              <p className="muted">
                Upload your first PDF to begin
                building your learning memory.
              </p>


              <button
                className="secondary"
                onClick={chooseFile}
                disabled={uploading}
              >
                Upload your first PDF
              </button>

            </div>

          ) : (

            <div className="document-list">

              {documents.map(document => (

                <div
                  className="document-item"
                  key={document.id}
                >

                  <div className="document-icon">
                    📄
                  </div>


                  <div className="document-info">

                    <strong>
                      {document.title}
                    </strong>


                    <small>
                      Type: {document.resource_type}
                    </small>


                    <small>
                      Resource ID: {document.id}
                    </small>


                    <button
                      className="secondary"
                      onClick={() =>
                        generateSummary(
                          document
                        )
                      }

                      disabled={
                        summaryLoading ===
                        document.id
                      }

                      style={{
                        marginTop: '10px'
                      }}
                    >

                      {summaryLoading ===
                      document.id

                        ? 'Generating...'

                        : 'Generate AI Summary'}

                    </button>

                  </div>

                </div>

              ))}

            </div>

          )}

        </section>


        {/* ------------------------------------------------
            AI memory
            ------------------------------------------------ */}

        <section>

          <h3>
            AI Memory
          </h3>

          <p className="muted">
            Your uploaded documents will become
            the foundation for summaries, questions,
            quizzes, flashcards, and knowledge-graph
            connections.
          </p>


          <div className="nodes">

            <span>
              Document
            </span>

            <span>
              Text
            </span>

            <span>
              Concepts
            </span>

            <span>
              Memory
            </span>

          </div>

        </section>

      </section>


      {/* ==================================================
          AI SUMMARY RESULT
          ================================================== */}

      {summary && (

        <section
          className="panels"
          style={{
            marginTop: '24px'
          }}
        >

          <section
            style={{
              gridColumn: '1 / -1'
            }}
          >

            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                gap: '20px',
                marginBottom: '16px'
              }}
            >

              <div>

                <p className="eyebrow">
                  AI GENERATED
                </p>

                <h3>
                  {summaryDocument?.title || 'Document Summary'}
                </h3>

              </div>


              <button
                className="secondary"
                onClick={() => {
                  setSummary(null);
                  setSummaryDocument(null);
                }}
              >
                Close Summary
              </button>

            </div>


            <div
              style={{
                whiteSpace: 'pre-wrap',
                lineHeight: '1.7'
              }}
            >
              {summary}
            </div>

          </section>

        </section>

      )}

    </section>

  );
}

function KnowledgeGraph() {

  const [nodes, setNodes] = useState([]);
  const [edges, setEdges] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadGraph = async () => {

    setLoading(true);
    setError('');

    try {

      const response = await fetch(
        API + '/api/knowledge-graph?user_id=1'
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
          'Failed to load knowledge graph.'
        );
      }

      setNodes(data.nodes || []);
      setEdges(data.edges || []);

    } catch (e) {

      console.error(
        'Knowledge graph error:',
        e
      );

      setError(
        e.message ||
        'Unable to load knowledge graph.'
      );

    } finally {

      setLoading(false);

    }
  };


  useEffect(() => {
    loadGraph();
  }, []);


  return (
    <section className="knowledge-graph-page">

      <div className="knowledge-graph-header">

        <div>
          <p className="eyebrow">
            KNOWLEDGE GRAPH
          </p>

          <h2>
            Your Learning Knowledge Graph
          </h2>

          <p className="muted">
            Concepts and relationships extracted
            from your learning content.
          </p>
        </div>

        <button
          className="secondary"
          onClick={loadGraph}
        >
          Refresh Graph
        </button>

      </div>


      {error && (
        <div className="error">
          {error}
        </div>
      )}


      {loading ? (

        <div className="knowledge-graph-loading">
          Loading knowledge graph...
        </div>

      ) : nodes.length === 0 ? (

        <div className="knowledge-graph-empty">

          <div className="live-notes-icon">
            ✦
          </div>

          <h3>
            No Knowledge Graph Data Yet
          </h3>

          <p className="muted">
            Generate learning content or AI notes
            to create your knowledge graph.
          </p>

        </div>

      ) : (

        <div className="knowledge-graph-container">

          <div className="knowledge-graph-stats">

            <div className="stat">
              <small>
                Concepts
              </small>

              <b>
                {nodes.length}
              </b>
            </div>

            <div className="stat">
              <small>
                Relationships
              </small>

              <b>
                {edges.length}
              </b>
            </div>

          </div>


          <div className="knowledge-graph-visual">

            {nodes.map((node) => (

              <div
                className="knowledge-node"
                key={node.id}
              >

                <div className="knowledge-node-name">
                  {node.name}
                </div>

                <small>
                  {node.node_type}
                </small>

              </div>

            ))}

          </div>


          <div className="knowledge-relationships">

            <h3>
              Relationships
            </h3>

            {edges.length === 0 ? (

              <p className="muted">
                No relationships found.
              </p>

            ) : (

              edges.map((edge) => {

                const source =
                  nodes.find(
                    node =>
                      node.id === edge.source
                  );

                const target =
                  nodes.find(
                    node =>
                      node.id === edge.target
                  );

                return (
                  <div
                    className="knowledge-edge"
                    key={edge.id}
                  >

                    <span>
                      {source?.name || edge.source}
                    </span>

                    <strong>
                      {edge.relationship}
                    </strong>

                    <span>
                      {target?.name || edge.target}
                    </span>

                  </div>
                );

              })

            )}

          </div>

        </div>

      )}

    </section>
  );
}

function Quizzes() {
  const [topic, setTopic] = React.useState('');
  const [questionCount, setQuestionCount] = React.useState(5);
  const [resourceId, setResourceId] = React.useState('');
  const [quiz, setQuiz] = React.useState(null);
  const [history, setHistory] = React.useState([]);
  const [attempts, setAttempts] = React.useState([]);
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState('');
  const [currentQuestion, setCurrentQuestion] = React.useState(0);
  const [selectedAnswer, setSelectedAnswer] = React.useState(null);
  const [score, setScore] = React.useState(0);
  const [quizFinished, setQuizFinished] = React.useState(false);

  const token = localStorage.getItem('token');

  async function loadHistory() {
    try {
      const response = await fetch(`${API}/api/quizzes/`, {
        headers: {
          Authorization: `Bearer ${token}`
        }
      });

      const data = await response.json();

      if (data.success) {
        setHistory(data.quizzes || []);
      }
    } catch (err) {
      console.error(err);
    }
  }

  async function loadAttempts() {
  try {
    const response = await fetch(
      `${API}/api/quizzes/attempts`,
      {
        headers: {
          Authorization: `Bearer ${token}`
        }
      }
    );

    const data = await response.json();

    if (data.success) {
      setAttempts(data.attempts || []);
    }
    } catch (err) {
      console.error(err);
    }
  }

  React.useEffect(() => {
    loadHistory();
    loadAttempts();
  }, []);

  async function generateQuiz() {
    if (!topic.trim()) {
      setError('Please enter a topic.');
      return;
    }

    setLoading(true);
    setError('');
    setQuiz(null);

    try {
      const response = await fetch(
        `${API}/api/quizzes/generate`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`
          },
          body: JSON.stringify({
            topic: topic.trim(),
            question_count: Number(questionCount),
            resource_id: resourceId
              ? Number(resourceId)
              : null
          })
        }
      );

      const data = await response.json();

      if (!response.ok || !data.success) {
        throw new Error(
          data.message || 'Failed to generate quiz.'
        );
      }

      setQuiz(data);
      setCurrentQuestion(0);
      setSelectedAnswer(null);
      setScore(0);
      setQuizFinished(false);
      loadHistory();

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function openSavedQuiz(item) {
    setQuiz({
      success: true,
      quiz_id: item.id,
      topic: item.topic,
      title: item.title,
      questions: item.questions || []
    });

    setCurrentQuestion(0);
    setSelectedAnswer(null);
    setScore(0);
    setQuizFinished(false);
  }

  function handleAnswer(answer) {
  if (selectedAnswer !== null) {
    return;
  }

  const question = quiz.questions[currentQuestion];

  setSelectedAnswer(answer);

  if (answer === question.correct_answer) {
    setScore(prev => prev + 1);
  }
}

async function nextQuestion() {
  if (currentQuestion < quiz.questions.length - 1) {
    setCurrentQuestion(prev => prev + 1);
    setSelectedAnswer(null);
    return;
  }

  const finalScore =
    score +
    (
      selectedAnswer ===
      quiz.questions[currentQuestion].correct_answer
        ? 1
        : 0
    );

  setScore(finalScore);
  setQuizFinished(true);

  try {
    const response = await fetch(
      `${API}/api/quizzes/attempt`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          quiz_id: quiz.quiz_id,
          score: finalScore,
          total_questions: quiz.questions.length
        })
      }
    );

    const data = await response.json();

    if (!response.ok || !data.success) {
      console.error(
        'Failed to save quiz attempt:',
        data.message
      );
      } else {

    console.log(
      'Quiz attempt saved:',
      data
    );

    loadAttempts();

  }

  } catch (err) {
    console.error(
      'Failed to save quiz attempt:',
      err
    );
  }
}

  return (
    <div className="visual-learning-content">

      <section>
        <p className="eyebrow">QUIZZES</p>

        <h2>Test your understanding</h2>

        <p>
          Generate AI-powered quizzes from your learning topics
          and practice what you have learned.
        </p>

        <div className="input-row">

          <input
            type="text"
            placeholder="Enter a topic, e.g. Internet of Things"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
          />

          <input
            type="number"
            placeholder="PDF Resource ID (optional)"
            value={resourceId}
            onChange={(e) =>
              setResourceId(e.target.value)
            }
          />

          <select
            value={questionCount}
            onChange={(e) =>
              setQuestionCount(e.target.value)
            }
          >
            <option value="3">3 Questions</option>
            <option value="5">5 Questions</option>
            <option value="10">10 Questions</option>
          </select>

          <button
            className="primary"
            onClick={generateQuiz}
            disabled={loading}
          >
            {loading ? 'Generating...' : 'Generate Quiz'}
          </button>

        </div>

        {error && (
          <p className="error">
            {error}
          </p>
        )}
      </section>

          {quiz && quiz.questions && quiz.questions.length > 0 && (

        quizFinished ? (

          <div className="quiz-result">

            <p className="eyebrow">
              QUIZ COMPLETED
            </p>

            <h2>
              Your Score: {score} / {quiz.questions.length}
            </h2>

            <button
              className="primary"
              onClick={() => {
                setCurrentQuestion(0);
                setSelectedAnswer(null);
                setScore(0);
                setQuizFinished(false);
              }}
            >
              Restart Quiz
            </button>

          </div>

        ) : (

          <div className="quiz-card">

            <p className="eyebrow">
              QUESTION {currentQuestion + 1} OF {quiz.questions.length}
            </p>

            <h4>
              {quiz.questions[currentQuestion].question}
            </h4>

            <div className="quiz-options">

              {Object.entries(
                quiz.questions[currentQuestion].options
              ).map(([key, value]) => (

                <button
                  key={key}

                  type="button"

                  className={
                    selectedAnswer === key
                      ? key === quiz.questions[currentQuestion].correct_answer
                        ? "quiz-option selected-correct"
                        : "quiz-option selected-wrong"
                      : "quiz-option"
                  }

                  onClick={() => handleAnswer(key)}

                  disabled={
                    selectedAnswer !== null
                  }
                >

                  <strong>
                    {key}
                  </strong>

                  <span>
                    {value}
                  </span>

                </button>

              ))}

            </div>


            {selectedAnswer !== null && (

              <div className="quiz-feedback">

                {selectedAnswer ===
                quiz.questions[currentQuestion].correct_answer ? (

                  <p className="correct-text">
                    ✓ Correct!
                  </p>

                ) : (

                  <p className="wrong-text">
                    ✕ Wrong. Correct answer:{' '}
                    {quiz.questions[currentQuestion].correct_answer}
                  </p>

                )}

                <p>
                  {quiz.questions[currentQuestion].explanation}
                </p>


                <button
                  className="primary"
                  onClick={nextQuestion}
                >
                  {currentQuestion === quiz.questions.length - 1
                    ? 'Finish Quiz'
                    : 'Next Question'}
                </button>

              </div>

            )}

          </div>

        )

      )}

      <section>

        <p className="eyebrow">
          SAVED QUIZZES
        </p>

        <h3>Your previous quizzes</h3>

        <div className="visual-list">

          {history.length === 0 ? (
            <p>
              No saved quizzes yet.
            </p>
          ) : (
            history.map((item) => (
              <button
                className="visual-history-card"
                key={item.id}
                onClick={() =>
                  openSavedQuiz(item)
                }
              >
                <strong>
                  {item.title}
                </strong>

                <span>
                  {item.topic}
                </span>
              </button>
            ))
          )}

        </div>

      </section>

      {attempts.length > 0 && (
        <section className="panel">

          <p className="eyebrow">
            RECENT ATTEMPTS
          </p>

          <h3>
            Your quiz progress
          </h3>

          <div className="quiz-attempt-list">

            {attempts.map((attempt) => (

              <div
                className="quiz-attempt-card"
                key={attempt.id}
              >

                <div>

                  <strong>
                    {attempt.title || attempt.topic}
                  </strong>

                  <span>
                    {attempt.topic}
                  </span>

                </div>

                <div className="quiz-attempt-score">

                  <strong>
                    {attempt.score} / {attempt.total_questions}
                  </strong>

                  <span>
                    {Number(attempt.percentage).toFixed(2)}%
                  </span>

                </div>

              </div>

            ))}

          </div>

        </section>
      )}

    </div>
  );
}



function Flashcards() {
  const [topic, setTopic] = React.useState('');
  const [cardCount, setCardCount] = React.useState(5);
  const [resourceId, setResourceId] = React.useState('');
  const [flashcards, setFlashcards] = React.useState([]);
  const [history, setHistory] = React.useState([]);
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState('');

  const token = localStorage.getItem('token');

  const [currentCard, setCurrentCard] = React.useState(0);
  const [showAnswer, setShowAnswer] = React.useState(false);

  async function loadHistory() {
    try {
      const response = await fetch(
        `${API}/api/quizzes/flashcards`,
        {
          headers: {
            Authorization: `Bearer ${token}`
          }
        }
      );

      const data = await response.json();

      if (data.success) {
        setHistory(data.flashcards || []);
      }
    } catch (err) {
      console.error(err);
    }
  }

  React.useEffect(() => {
    loadHistory();
  }, []);

  async function generateFlashcards() {
    if (!topic.trim()) {
      setError('Please enter a topic.');
      return;
    }

    setLoading(true);
    setError('');
    setFlashcards([]);

    try {
      const response = await fetch(
        `${API}/api/quizzes/flashcards/generate`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`
          },
          body: JSON.stringify({
            topic: topic.trim(),
            card_count: Number(cardCount),
            resource_id: resourceId
              ? Number(resourceId)
              : null
          })
        }
      );

      const data = await response.json();

      if (!response.ok || !data.success) {
        throw new Error(
          data.message ||
          'Failed to generate flashcards.'
        );
      }

      setFlashcards(data.flashcards || []);
      setCurrentCard(0);
      setShowAnswer(false);
      loadHistory();

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="visual-learning-content">

      <section>
        <p className="eyebrow">FLASHCARDS</p>

        <h2>Review what you learned</h2>

        <p>
          Generate AI-powered flashcards from your learning
          topics and quickly revise important concepts.
        </p>

        <div className="input-row">

          <input
            type="text"
            placeholder="Enter a topic, e.g. Internet of Things"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
          />

          <input
            type="number"
            placeholder="PDF Resource ID (optional)"
            value={resourceId}
            onChange={(e) =>
              setResourceId(e.target.value)
            }
          />

          <select
            value={cardCount}
            onChange={(e) =>
              setCardCount(e.target.value)
            }
          >
            <option value="3">3 Cards</option>
            <option value="5">5 Cards</option>
            <option value="10">10 Cards</option>
          </select>

          <button
            className="primary"
            onClick={generateFlashcards}
            disabled={loading}
          >
            {loading
              ? 'Generating...'
              : 'Generate Flashcards'}
          </button>

        </div>

        {error && (
          <p className="error">
            {error}
          </p>
        )}
      </section>

      {flashcards.length > 0 && (
  <section>

    <p className="eyebrow">
      AI GENERATED FLASHCARDS
    </p>

    <h3>{topic}</h3>

    <div className="flashcard-section">

      <div
        className="flashcard"
        onClick={() =>
          setShowAnswer(prev => !prev)
        }
      >

        {!showAnswer ? (

          <div className="flashcard-front">

            <span>
              QUESTION
            </span>

            <h4>
              {flashcards[currentCard].question}
            </h4>

            <p className="flashcard-hint">
              Click the card to reveal the answer
            </p>

          </div>

        ) : (

          <div className="flashcard-back">

            <span>
              ANSWER
            </span>

            <p>
              {flashcards[currentCard].answer}
            </p>

          </div>

        )}

      </div>


      <div className="flashcard-controls">

        <button
          className="secondary"
          disabled={currentCard === 0}
          onClick={() => {
            setCurrentCard(prev => prev - 1);
            setShowAnswer(false);
          }}
        >
          Previous
        </button>


        <span>
          Card {currentCard + 1} of {flashcards.length}
        </span>


        <button
          className="primary"
          disabled={
            currentCard === flashcards.length - 1
          }
          onClick={() => {
            setCurrentCard(prev => prev + 1);
            setShowAnswer(false);
          }}
        >
          Next
        </button>

      </div>

    </div>

  </section>
)}


      <section>

        <p className="eyebrow">
          SAVED FLASHCARDS
        </p>

        <h3>Your previous flashcards</h3>

        <div className="visual-list">

          {history.length === 0 ? (
            <p>
              No saved flashcards yet.
            </p>
          ) : (
            history.map((card) => (
              <div
                className="visual-history-card"
                key={card.id}
              >

                <strong>
                  {card.question}
                </strong>

                <span>
                  {card.answer}
                </span>

              </div>
            ))
          )}

        </div>

      </section>

    </div>
  );
}

/* =========================================================
   DASHBOARD
   ========================================================= */


/* =========================================================
   LIVE AI NOTES
   ========================================================= */

function LiveAINotes() {

  const [sessionId, setSessionId] =
    useState(null);

  const [transcript, setTranscript] =
    useState('');

  const [notes, setNotes] =
    useState(null);

  const [status, setStatus] =
    useState('Not started');

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState('');

  const [history, setHistory] =
  useState([]);

  const [historyLoading, setHistoryLoading] =
  useState(true);

  const loadHistory = async () => {

    setHistoryLoading(true);

    try {

      const response = await fetch(
        API + '/api/live-notes/sessions'
      );

      const data = await response.json();

      if (!response.ok) {

        throw new Error(
          data.detail ||
          'Failed to load live notes history.'
        );

      }

      setHistory(
        data.sessions || []
      );

    } catch (e) {

      console.error(
        'Live notes history error:',
        e
      );

    } finally {

      setHistoryLoading(false);

    }
  };

  useEffect(() => {

  loadHistory();

  }, []);


  /* -------------------------------------------------------
     Start session
     ------------------------------------------------------- */

  const startSession = async () => {

    setLoading(true);
    setError('');

    try {

      const response =
        await fetch(
          API + '/api/live-notes/sessions',
          {
            method: 'POST',

            headers: {
              'Content-Type':
                'application/json'
            },

            body: JSON.stringify({
              title:
                'Live AI Notes Session',

              source_type:
                'live'
            })
          }
        );


      const data =
        await response.json();


      if (!response.ok) {

        throw new Error(
          data.detail ||
          'Failed to create live notes session.'
        );

      }


      setSessionId(
        data.session_id
      );

      setStatus('Active');

      setNotes(null);

      setTranscript('');

      loadHistory();

    } catch (e) {

      console.error(
        'Live notes session error:',
        e
      );

      setError(
        e.message ||
        'Unable to start live notes session.'
      );

    } finally {

      setLoading(false);

    }
  };


  /* -------------------------------------------------------
     Generate AI notes
     ------------------------------------------------------- */

  const generateNotes = async () => {

    if (!sessionId) {

      return;

    }


    if (!transcript.trim()) {

      setError(
        'Please enter a transcript first.'
      );

      return;

    }


    setLoading(true);
    setError('');

    try {

      const response =
        await fetch(
          API +
          `/api/live-notes/sessions/${sessionId}/notes`,
          {
            method: 'POST',

            headers: {
              'Content-Type':
                'application/json'
            },

            body: JSON.stringify({
              transcript:
                transcript
            })
          }
        );


      const data =
        await response.json();


      if (!response.ok) {

        throw new Error(
          data.detail ||
          'Failed to generate AI notes.'
        );

      }


      setNotes(
        data.notes
      );

    } catch (e) {

      console.error(
        'Live notes generation error:',
        e
      );

      setError(
        e.message ||
        'Unable to generate AI notes.'
      );

    } finally {

      setLoading(false);

    }
  };


  /* -------------------------------------------------------
     Finish session
     ------------------------------------------------------- */

  const finishSession = async () => {

    if (!sessionId) {

      return;

    }


    setLoading(true);
    setError('');

    try {

      const response =
        await fetch(
          API +
          `/api/live-notes/sessions/${sessionId}/finish`,
          {
            method: 'POST'
          }
        );


      const data =
        await response.json();


      if (!response.ok) {

        throw new Error(
          data.detail ||
          'Failed to finish session.'
        );

      }


      setStatus('Completed');

      loadHistory();

    } catch (e) {

      console.error(
        'Finish session error:',
        e
      );

      setError(
        e.message ||
        'Unable to finish session.'
      );

    } finally {

      setLoading(false);

    }
  };

  const openHistorySession = async (id) => {

  setLoading(true);
  setError('');

  try {

    const response = await fetch(
      API +
      `/api/live-notes/sessions/${id}`
    );

    const data = await response.json();

    if (!response.ok) {

      throw new Error(
        data.detail ||
        'Failed to load session.'
      );

    }

    setSessionId(data.id);

    setStatus(
      data.status === 'completed'
        ? 'Completed'
        : 'Active'
    );

    if (
      data.entries &&
      data.entries.length > 0
    ) {

      const latestEntry =
        data.entries[
          data.entries.length - 1
        ];

      setNotes({
        summary:
          latestEntry.summary || '',
        key_points:
          latestEntry.key_points || [],
        topics:
          latestEntry.topics || [],
        action_items:
          latestEntry.action_items || []
      });

    } else {

      setNotes(null);

    }

    window.scrollTo({
      top: 0,
      behavior: 'smooth'
    });

  } catch (e) {

    console.error(
      'Open live notes session error:',
      e
    );

    setError(
      e.message ||
      'Unable to open session.'
    );

  } finally {

    setLoading(false);

  }
};


  return (

    <section className="live-notes">

      <div className="live-notes-header">

        <div>

          <p className="eyebrow">
            LIVE AI PROCESSING
          </p>

          <h2>
            Live AI Notes
          </h2>

          <p className="muted">
            Convert live transcripts into
            structured AI-powered notes.
          </p>

        </div>


        <div
          className={
            status === 'Active'
              ? 'live-status active'
              : status === 'Completed'
                ? 'live-status completed'
                : 'live-status'
          }
        >
          ● {status}
        </div>

      </div>


      {error && (

        <div className="error">
          {error}
        </div>

      )}


      {!sessionId && (

        <div className="live-notes-start">

          <div className="live-notes-icon">
            ✦
          </div>

          <h3>
            Start a Live AI Notes Session
          </h3>

          <p className="muted">
            Start a session and provide a live
            transcript to generate AI summaries,
            key points, topics, and action items.
          </p>

          <button
            className="primary"
            onClick={startSession}
            disabled={loading}
          >
            {loading
              ? 'Starting...'
              : 'Start Session'}
          </button>

        </div>

      )}


      {sessionId && (

        <>

          <div className="live-notes-session">

            <div>

              <small>
                Session ID
              </small>

              <strong>
                #{sessionId}
              </strong>

            </div>


            <button
              className="secondary"
              onClick={finishSession}
              disabled={
                loading ||
                status === 'Completed'
              }
            >
              {status === 'Completed'
                ? 'Session Completed'
                : 'Finish Session'}
            </button>

          </div>


          <div className="live-notes-input">

            <h3>
              Live Transcript
            </h3>

            <p className="muted">
              Paste or enter transcript text
              captured from a lecture or meeting.
            </p>


            <textarea
              value={transcript}
              onChange={(e) =>
                setTranscript(
                  e.target.value
                )
              }

              placeholder="Enter live transcript here..."
              rows="8"
            />


            <button
              className="primary"
              onClick={generateNotes}
              disabled={
                loading ||
                status === 'Completed' ||
                !transcript.trim()
              }
            >
              {loading
                ? 'Generating AI Notes...'
                : 'Generate AI Notes'}
            </button>

          </div>


          {notes && (

            <div className="live-notes-results">

              <div className="live-note-card">

                <p className="eyebrow">
                  AI SUMMARY
                </p>

                <h3>
                  Summary
                </h3>

                <p>
                  {notes.summary ||
                    'No summary generated.'}
                </p>

              </div>


              <div className="live-note-card">

                <p className="eyebrow">
                  KEY INFORMATION
                </p>

                <h3>
                  Key Points
                </h3>

                {notes.key_points?.length > 0 ? (

                  <ul>

                    {notes.key_points.map(
                      (point, index) => (

                        <li key={index}>
                          {point}
                        </li>

                      )
                    )}

                  </ul>

                ) : (

                  <p className="muted">
                    No key points generated.
                  </p>

                )}

              </div>


              <div className="live-note-card">

                <p className="eyebrow">
                  DISCUSSION
                </p>

                <h3>
                  Topics
                </h3>

                {notes.topics?.length > 0 ? (

                  <ul>

                    {notes.topics.map(
                      (topic, index) => (

                        <li key={index}>
                          {topic}
                        </li>

                      )
                    )}

                  </ul>

                ) : (

                  <p className="muted">
                    No topics generated.
                  </p>

                )}

              </div>


              <div className="live-note-card">

                <p className="eyebrow">
                  FOLLOW-UP
                </p>

                <h3>
                  Action Items
                </h3>

                {notes.action_items?.length > 0 ? (

                  <ul>

                    {notes.action_items.map(
                      (action, index) => (

                        <li key={index}>
                          {action}
                        </li>

                      )
                    )}

                  </ul>

                ) : (

                  <p className="muted">
                    No action items generated.
                  </p>

                )}

              </div>

            </div>

          )}

        </>

        

      )}

            {/* ==================================================
          SESSION HISTORY
          ================================================== */}

      <section className="panel live-notes-history">

        <p className="eyebrow">
          SESSION HISTORY
        </p>

        <h3>
          Previous Live AI Notes
        </h3>

        {historyLoading ? (

          <p className="muted">
            Loading session history...
          </p>

        ) : history.length === 0 ? (

          <p className="muted">
            No previous live notes sessions yet.
          </p>

        ) : (

          <div className="visual-list">

            {history.map((session) => (

              <button
                className="visual-history-card"
                key={session.id}
                onClick={() =>
                  openHistorySession(session.id)
                }
              >

                <strong>
                  {session.title}
                </strong>

                <span>
                  Session #{session.id}
                  {' • '}
                  {session.status}
                </span>

                <small>
                  {session.source_type}
                  {' • '}
                  {session.updated_at}
                </small>

              </button>

            ))}

          </div>

        )}

      </section>

    </section>

    

    

  );
}

function VisualLearning() {
  const [topic, setTopic] = useState('');
  const [content, setContent] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function loadHistory() {
    try {
      const token = localStorage.getItem('token');

      const response = await fetch(
        `${API}/api/visual-learning/`,
        {
          headers: {
            Authorization: `Bearer ${token}`
          }
        }
      );

      const data = await response.json();

      if (data.success) {
        setHistory(data.content || []);
      }
    } catch (error) {
      console.error(
        'Failed to load visual learning history:',
        error
      );
    }
  }

  useEffect(() => {
    loadHistory();
  }, []);

  async function generateVisualLearning() {
    if (!topic.trim()) {
      setError('Please enter a topic.');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const token = localStorage.getItem('token');

      const response = await fetch(
        `${API}/api/visual-learning/generate`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`
          },
          body: JSON.stringify({
            topic: topic.trim()
          })
        }
      );

      const data = await response.json();

      if (!response.ok || !data.success) {
        throw new Error(
          data.message || 'Failed to generate visual learning content.'
        );
      }

      setContent(data.content);
      setTopic('');
      loadHistory();

    } catch (error) {
      setError(
        error.message ||
        'Something went wrong while generating content.'
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page">
      <section className="section-header">
        <div>
          <p className="eyebrow">VISUAL LEARNING</p>
          <h2>Learn concepts visually.</h2>
          <p>
            Enter a topic and let AI create a structured
            visual learning experience.
          </p>
        </div>
      </section>

      <section className="panel">
        <div className="input-row">
          <input
            type="text"
            value={topic}
            onChange={(event) =>
              setTopic(event.target.value)
            }
            placeholder="Enter a topic, e.g. Machine Learning"
            onKeyDown={(event) => {
              if (event.key === 'Enter') {
                generateVisualLearning();
              }
            }}
          />

          <button
            className="primary"
            onClick={generateVisualLearning}
            disabled={loading}
          >
            {loading
              ? 'Generating...'
              : 'Generate Visual Learning'}
          </button>
        </div>

        {error && (
          <p className="error">
            {error}
          </p>
        )}
      </section>

      {content && (
        <section className="visual-learning-content">

          <div className="panel">
            <p className="eyebrow">TOPIC</p>
            <h2>{content.title}</h2>
            <p>{content.summary}</p>
          </div>

          <div className="panels">

            <section>
              <p className="eyebrow">KEY CONCEPTS</p>
              <h3>Important Concepts</h3>

              <div className="visual-list">
                {content.key_concepts?.map(
                  (concept, index) => (
                    <div
                      className="visual-card"
                      key={index}
                    >
                      <h4>{concept.name}</h4>
                      <p>{concept.description}</p>
                    </div>
                  )
                )}
              </div>
            </section>

            <section>
              <p className="eyebrow">LEARNING FLOW</p>
              <h3>Step-by-Step</h3>

              <div className="visual-list">
                {content.learning_flow?.map(
                  (step, index) => (
                    <div
                      className="visual-card"
                      key={index}
                    >
                      <span className="step-number">
                        {step.step}
                      </span>

                      <div>
                        <h4>{step.title}</h4>
                        <p>{step.description}</p>
                      </div>
                    </div>
                  )
                )}
              </div>
            </section>

          </div>

          <section className="panel">
            <p className="eyebrow">EXAMPLES</p>
            <h3>Real-World Examples</h3>

            <div className="visual-grid">
              {content.examples?.map(
                (example, index) => (
                  <div
                    className="visual-card"
                    key={index}
                  >
                    <h4>{example.title}</h4>
                    <p>{example.description}</p>
                  </div>
                )
              )}
            </div>
          </section>

          <section className="panel">
            <p className="eyebrow">RELATIONSHIPS</p>
            <h3>How Concepts Connect</h3>

            <div className="visual-list">
              {content.relationships?.map(
                (relationship, index) => (
                  <div
                    className="visual-card"
                    key={index}
                  >
                    <h4>
                      {relationship.from}
                      {' → '}
                      {relationship.to}
                    </h4>

                    <p>
                      {relationship.relationship}
                    </p>
                  </div>
                )
              )}
            </div>
          </section>

        </section>
      )}

      {history.length > 0 && (
        <section className="panel">
          <p className="eyebrow">YOUR VISUAL LEARNING</p>
          <h3>Previously Generated Topics</h3>

          <div className="visual-grid">
            {history.map((item) => (
              <button
                className="visual-history-card"
                key={item.id}
                onClick={() => {
                  try {
                    const parsed =
                      typeof item.content === 'string'
                        ? JSON.parse(item.content)
                        : item.content;

                    setContent(parsed);
                  } catch {
                    setError(
                      'Unable to open saved visual content.'
                    );
                  }
                }}
              >
                <strong>{item.title}</strong>
                <span>{item.topic}</span>
              </button>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}


/* =========================================================
   AI ASSISTANT
   ========================================================= */

function AIAssistant() {

  const [question, setQuestion] =
    useState('');

  const [answer, setAnswer] =
    useState('');

  const [sources, setSources] =
    useState([]);

  const [knowledgeGraph, setKnowledgeGraph] =
    useState({
      nodes: [],
      edges: []
    });

  const [history, setHistory] =
    useState([]);

  const [loading, setLoading] =
    useState(false);

  const [historyLoading, setHistoryLoading] =
    useState(false);

  const [error, setError] =
    useState('');


  /* -------------------------------------------------------
     Load conversation history
     ------------------------------------------------------- */

  const loadHistory = async () => {

    try {

      setHistoryLoading(true);

      const token =
        localStorage.getItem('token');

      const response =
        await fetch(
          API + '/api/ai-assistant/history',
          {
            headers: {
              Authorization:
                `Bearer ${token}`
            }
          }
        );

      if (!response.ok) {

        throw new Error(
          'Failed to load conversation history.'
        );

      }

      const data =
        await response.json();

      setHistory(
        data.history || []
      );

    } catch (error) {

      console.error(
        'AI history error:',
        error
      );

    } finally {

      setHistoryLoading(false);

    }

  };


  /* -------------------------------------------------------
     Load history when page opens
     ------------------------------------------------------- */

  useEffect(() => {

    loadHistory();

  }, []);


  /* -------------------------------------------------------
     Ask AI
     ------------------------------------------------------- */

  const askAI = async (event) => {

    event.preventDefault();

    if (!question.trim()) {

      setError(
        'Please enter a question.'
      );

      return;

    }

    try {

      setLoading(true);

      setError('');

      setAnswer('');

      setSources([]);

      setKnowledgeGraph({
        nodes: [],
        edges: []
      });


      const token =
        localStorage.getItem('token');


      const response =
        await fetch(
          API + '/api/ai-assistant/ask',
          {
            method: 'POST',

            headers: {
              'Content-Type':
                'application/json',

              Authorization:
                `Bearer ${token}`
            },

            body: JSON.stringify({
              question:
                question.trim()
            })
          }
        );


      if (!response.ok) {

        throw new Error(
          'Failed to get AI response.'
        );

      }


      const data =
        await response.json();


      if (!data.success) {

        throw new Error(
          data.answer ||
          'AI Assistant request failed.'
        );

      }


      setAnswer(
        data.answer || ''
      );


      setSources(
        data.sources || []
      );


      setKnowledgeGraph(
        data.knowledge_graph || {
          nodes: [],
          edges: []
        }
      );


      setQuestion('');

      await loadHistory();


    } catch (error) {

      console.error(
        'AI Assistant error:',
        error
      );

      setError(
        error.message ||
        'Something went wrong.'
      );

    } finally {

      setLoading(false);

    }

  };


  return (

    <section className="ai-assistant-page">

      {/* =================================================
          HEADER
          ================================================= */}

      <div className="ai-assistant-header">

        <div>

          <p className="eyebrow">
            AI LEARNING ASSISTANT
          </p>

          <h2>
            Ask anything about your learning
          </h2>

          <p className="muted">
            Ask questions using your documents
            and connected knowledge graph.
          </p>

        </div>

        <div className="ai-assistant-icon">
          ✦
        </div>

      </div>


      {/* =================================================
          QUESTION BOX
          ================================================= */}

      <div className="ai-assistant-question">

        <form onSubmit={askAI}>

          <textarea
            value={question}
            onChange={(event) =>
              setQuestion(event.target.value)
            }
            placeholder="Ask your AI learning assistant..."
            rows="4"
            disabled={loading}
          />

          <div className="ai-assistant-question-footer">

            <span className="muted">
              Ask questions about your
              learning material.
            </span>

            <button
              type="submit"
              className="primary"
              disabled={loading}
            >
              {loading
                ? 'Thinking...'
                : 'Ask AI'}
            </button>

          </div>

        </form>

      </div>


      {/* =================================================
          ERROR
          ================================================= */}

      {error && (

        <div className="error ai-assistant-error">

          {error}

        </div>

      )}


      {/* =================================================
          ANSWER
          ================================================= */}

      {answer && (

        <div className="ai-assistant-answer">

          <div className="ai-assistant-card-header">

            <div>

              <p className="eyebrow">
                AI RESPONSE
              </p>

              <h3>
                Answer
              </h3>

            </div>

          </div>


          <div className="ai-answer-text">

            {answer}

          </div>

        </div>

      )}


      {/* =================================================
          SOURCES + KNOWLEDGE GRAPH
          ================================================= */}

      {answer && (

        <div className="ai-assistant-results">

          {/* DOCUMENT SOURCES */}

          <div className="ai-assistant-card">

            <p className="eyebrow">
              DOCUMENT CONTEXT
            </p>

            <h3>
              Sources
            </h3>


            {sources.length > 0 ? (

              <ul className="ai-source-list">

                {sources.map(
                  (source, index) => (

                    <li key={index}>

                      <strong>
                        {source.title ||
                          'Learning Document'}
                      </strong>

                      {source.chunk_index !==
                        null &&
                        source.chunk_index !==
                        undefined && (

                          <small>
                            Chunk {source.chunk_index}
                          </small>

                        )}

                    </li>

                  )
                )}

              </ul>

            ) : (

              <p className="muted">
                No document sources were used
                for this answer.
              </p>

            )}

          </div>


          {/* KNOWLEDGE GRAPH */}

          <div className="ai-assistant-card">

            <p className="eyebrow">
              KNOWLEDGE GRAPH
            </p>

            <h3>
              Connected Concepts
            </h3>


            {knowledgeGraph.nodes?.length > 0 ? (

              <div className="ai-graph-concepts">

                {knowledgeGraph.nodes.map(
                  (node) => (

                    <div
                      className="ai-graph-node"
                      key={node.id}
                    >

                      <strong>
                        {node.name}
                      </strong>

                      <small>
                        {node.node_type}
                      </small>

                    </div>

                  )
                )}

              </div>

            ) : (

              <p className="muted">
                No related knowledge graph
                concepts found.
              </p>

            )}


            {knowledgeGraph.edges?.length > 0 && (

              <div className="ai-graph-relationships">

                <h4>
                  Relationships
                </h4>

              {knowledgeGraph.edges.map(
                (edge) => {

                  const sourceNode =
                    knowledgeGraph.nodes.find(
                      node =>
                        node.id === edge.source_node_id
                    );

                  const targetNode =
                    knowledgeGraph.nodes.find(
                      node =>
                        node.id === edge.target_node_id
                    );

                  return (
                    <div
                      className="ai-graph-relationship"
                      key={edge.id}
                    >

                      <span>
                        {sourceNode?.name ||
                          `Node ${edge.source_node_id}`}
                      </span>

                      <strong>
                        {edge.relationship}
                      </strong>

                      <span>
                        {targetNode?.name ||
                          `Node ${edge.target_node_id}`}
                      </span>

                    </div>
                  );

                }
              )}

              </div>

            )}

          </div>

        </div>

      )}


      {/* =================================================
          CONVERSATION HISTORY
          ================================================= */}

      <div className="ai-assistant-history">

        <div>

          <p className="eyebrow">
            CONVERSATION
          </p>

          <h3>
            Recent Questions
          </h3>

        </div>


        {historyLoading ? (

          <p className="muted">
            Loading conversation history...
          </p>

        ) : history.length > 0 ? (

          <div className="ai-history-list">

            {history.map(
              (conversation) => (

                <div
                  className="ai-history-item"
                  key={conversation.id}
                >

                  <strong>
                    {conversation.question}
                  </strong>

                  <p>
                    {conversation.answer}
                  </p>

                  <small>
                    {conversation.created_at}
                  </small>

                </div>

              )
            )}

          </div>

        ) : (

          <p className="muted">
            No conversations yet.
          </p>

        )}

      </div>

    </section>

  );

}

function Analytics() {
  
  const token = localStorage.getItem('token');

  const [summary, setSummary] = useState({
    total_resources: 0,
    total_quiz_attempts: 0,
    average_quiz_score: 0,
    best_quiz_score: 0,
    total_questions: 0,
    correct_answers: 0
  });

  const [performance, setPerformance] = useState([]);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState('');

  const [quizTrend, setQuizTrend] = React.useState([]);
  const [trendLoading, setTrendLoading] = React.useState(true); 
  const [studyTrends, setStudyTrends] = React.useState({
  total_attempts: 0,
  latest_score: 0,
  previous_score: 0,
  score_change: 0,
  trend: "No data"
  });

const [studyTrendsLoading, setStudyTrendsLoading] = React.useState(true);

  const [resourceStats, setResourceStats] = React.useState({
  total_resources: 0,
  by_type: []
  });

  const [resourceStatsLoading, setResourceStatsLoading] = React.useState(true); 


  useEffect(() => {

    const loadAnalytics = async () => {

      try {

        const token =
          localStorage.getItem('token');


        const headers = {
          Authorization:
            `Bearer ${token}`
        };


        const summaryResponse =
          await fetch(
            API + '/api/analytics/summary',
            { headers }
          );


        const performanceResponse =
          await fetch(
            API + '/api/analytics/quiz-performance',
            { headers }
          );


        if (
          !summaryResponse.ok ||
          !performanceResponse.ok
        ) {

          throw new Error(
            'Failed to load analytics'
          );

        }


        const summaryData =
          await summaryResponse.json();


        const performanceData =
          await performanceResponse.json();


        console.log(
          'Analytics summary:',
          summaryData
        );


        console.log(
          'Quiz performance:',
          performanceData
        );


        setSummary(
          summaryData.summary || {}
        );


        setPerformance(
          performanceData.performance || []
        );


      } catch (err) {

        console.error(
          'Analytics error:',
          err
        );

        setError(
          'Unable to load analytics.'
        );


      } finally {

        setLoading(false);

      }

    };


    loadAnalytics();

  }, []);


  React.useEffect(() => {
  async function loadQuizTrend() {
    try {
      const response = await fetch(
        `${API}/api/analytics/quiz-score-trend`,
        {
          headers: {
            Authorization: `Bearer ${token}`
          }
        }
      );

      const data = await response.json();

      if (data.success) {
        setQuizTrend(data.trend || []);
      }
    } catch (error) {
      console.error("Failed to load quiz score trend:", error);
    } finally {
      setTrendLoading(false);
    }
  }

  loadQuizTrend();
  }, []);

  React.useEffect(() => {
  async function loadStudyTrends() {
    try {
      const response = await fetch(
        `${API}/api/analytics/study-trends`,
        {
          headers: {
            Authorization: `Bearer ${token}`
          }
        }
      );

      const data = await response.json();

      if (data.success) {
        setStudyTrends(data.trends);
      }
    } catch (err) {
      console.error("Failed to load study trends:", err);
    } finally {
      setStudyTrendsLoading(false);
    }
  }

  loadStudyTrends();
}, []);

  
React.useEffect(() => {

  async function loadResourceStats() {

    try {

      const response = await fetch(
        `${API}/api/analytics/resource-statistics`,
        {
          headers: {
            Authorization: `Bearer ${token}`
          }
        }
      );

      const data = await response.json();

      if (data.success) {

        setResourceStats(
          data.statistics || {
            total_resources: 0,
            by_type: []
          }
        );

      }

    } catch (error) {

      console.error(
        "Failed to load resource statistics:",
        error
      );

    } finally {

      setResourceStatsLoading(false);

    }

  }

  loadResourceStats();

}, []);


  return (

    <>

      {/* ================================================
          ANALYTICS OVERVIEW
          ================================================ */}

      <section className="stats">

        <div className="stat">

          <small>
            Total Resources
          </small>

          <b>
            {loading
              ? '...'
              : summary.total_resources}
          </b>

        </div>


        <div className="stat">

          <small>
            Quiz Attempts
          </small>

          <b>
            {loading
              ? '...'
              : summary.total_quiz_attempts}
          </b>

        </div>


        <div className="stat">

          <small>
            Average Quiz Score
          </small>

          <b>
            {loading
              ? '...'
              : `${summary.average_quiz_score}%`}
          </b>

        </div>


        <div className="stat">

          <small>
            Best Quiz Score
          </small>

          <b>
            {loading
              ? '...'
              : `${summary.best_quiz_score}%`}
          </b>

        </div>

      </section>


      {/* ================================================
          QUIZ PERFORMANCE
          ================================================ */}

      <section className="panel">

        <p className="eyebrow">
          QUIZ PERFORMANCE
        </p>

        <h3>
          Your quiz performance
        </h3>

        <p>
          Track your attempts, average scores,
          best scores, and correct answers.
        </p>


        {error && (

          <p>
            {error}
          </p>

        )}


        {!loading &&
         performance.length === 0 && (

          <p>
            No quiz performance data available yet.
          </p>

        )}


        <div className="quiz-performance-list">

          {performance.map((quiz) => (

            <div
              className="quiz-performance-card"
              key={quiz.quiz_id}
            >

              <div className="quiz-performance-info">

                <strong>
                  {quiz.title || quiz.topic}
                </strong>

                <span>
                  {quiz.topic}
                </span>

              </div>


              <div className="quiz-performance-stats">

                <div>

                  <small>
                    Attempts
                  </small>

                  <strong>
                    {quiz.attempts}
                  </strong>

                </div>


                <div>

                  <small>
                    Average
                  </small>

                  <strong>
                    {quiz.average_score}%
                  </strong>

                </div>


                <div>

                  <small>
                    Best
                  </small>

                  <strong>
                    {quiz.best_score}%
                  </strong>

                </div>


                <div>

                  <small>
                    Correct
                  </small>

                  <strong>
                    {quiz.correct_answers}
                    {' / '}
                    {quiz.total_questions}
                  </strong>

                </div>

              </div>

            </div>

          ))}

        </div>

      </section>

    <section className="panel">
      <p className="eyebrow">PROGRESS TREND</p>

      <h3>Quiz score progress</h3>

      {trendLoading ? (
        <p>Loading progress...</p>
      ) : quizTrend.length === 0 ? (
        <p>No quiz attempts yet.</p>
      ) : (
        <div className="analytics-chart">
          {quizTrend.map((item, index) => (
            <div className="analytics-chart-row" key={item.attempt_id}>
              <div className="analytics-chart-label">
                <span>Attempt {index + 1}</span>
                <strong>{item.percentage}%</strong>
              </div>

              <div className="analytics-chart-bar">
                <div
                  className="analytics-chart-fill"
                  style={{
                    width: `${Math.min(item.percentage, 100)}%`
                  }}
                />
              </div>

              <span className="analytics-chart-title">
                {item.title || "Quiz"}
              </span>
            </div>
          ))}
        </div>
      )}
    </section>

    <section className="panel">
  <p className="eyebrow">
    STUDY INSIGHTS
  </p>

  <h3>
    Your learning trend
  </h3>

  {studyTrendsLoading ? (
    <p>Loading study insights...</p>
  ) : (
    <div className="study-insights">

      <div className="study-insight-card">
        <span>Total attempts</span>
        <strong>
          {studyTrends.total_attempts}
        </strong>
      </div>

      <div className="study-insight-card">
        <span>Latest score</span>
        <strong>
          {studyTrends.latest_score}%
        </strong>
      </div>

      <div className="study-insight-card">
        <span>Previous score</span>
        <strong>
          {studyTrends.previous_score}%
        </strong>
      </div>

      <div className="study-insight-card">
        <span>Score change</span>
        <strong>
          {studyTrends.score_change > 0
            ? `+${studyTrends.score_change}%`
            : `${studyTrends.score_change}%`}
        </strong>
      </div>

      <div className="study-insight-trend">
        <span>Current trend</span>
        <strong>
          {studyTrends.trend}
        </strong>
      </div>

    </div>
  )}
</section>

  <section className="panel">

  <p className="eyebrow">
    RESOURCE DISTRIBUTION
  </p>

  <h3>
    Learning resources
  </h3>

  {resourceStatsLoading ? (

    <p>
      Loading resources...
    </p>

  ) : resourceStats.by_type.length === 0 ? (

    <p>
      No learning resources yet.
    </p>

  ) : (

    <div className="analytics-chart">

      {resourceStats.by_type.map((item) => {

        const maxCount = Math.max(
          ...resourceStats.by_type.map(
            resource => resource.count
          ),
          1
        );

        const width =
          (item.count / maxCount) * 100;

        return (

          <div
            className="analytics-chart-row"
            key={item.resource_type}
          >

            <div className="analytics-chart-label">

              <span>
                {item.resource_type}
              </span>

              <strong>
                {item.count}
              </strong>

            </div>

            <div className="analytics-chart-bar">

              <div
                className="analytics-chart-fill"
                style={{
                  width: `${width}%`
                }}
              />

            </div>

          </div>

        );

      })}

    </div>

  )}

</section>


      {/* ================================================
          QUESTION SUMMARY
          ================================================ */}

      <section className="panels">

        <section>

          <p className="eyebrow">
            QUESTIONS
          </p>

          <h3>
            Questions answered
          </h3>

          <p>
            {summary.total_questions}
          </p>

        </section>


        <section>

          <p className="eyebrow">
            CORRECT ANSWERS
          </p>

          <h3>
            Correct answers
          </h3>

          <p>
            {summary.correct_answers}
          </p>

        </section>

      </section>

    </>

  );

}

function Dashboard({ user, onLogout }) {

  const [active, setActive] =
    useState('Dashboard');


  const [stats, setStats] =
    useState({

      total_resources: 0,

      lectures_watched: 0,

      average_quiz_score: 0,

      study_streak: 0

    });


  const [loadingStats, setLoadingStats] =
    useState(true);


  const items = [

    'Dashboard',

    'Live Lectures',

    'Documents',

    'Knowledge Graph',

    'AI Assistant',

    'Visual Learning',

    'Quizzes',

    'Flashcards',

    'Analytics',

    'Settings'

  ];


  /* -------------------------------------------------------
     Dashboard statistics
     ------------------------------------------------------- */

  useEffect(() => {

    const loadDashboard =
      async () => {

        try {

          const token =
            localStorage.getItem(
              'token'
            );


          const response =
            await fetch(
              API + '/api/dashboard',
              {
                headers: {
                  Authorization:
                    `Bearer ${token}`
                }
              }
            );


          if (!response.ok) {

            throw new Error(
              'Failed to load dashboard'
            );

          }


          const data =
            await response.json();


          console.log(
            'Dashboard data:',
            data
          );


          setStats({

            total_resources:
              data.total_resources ??
              0,

            lectures_watched:
              data.lectures_watched ??
              0,

            average_quiz_score:
              data.average_quiz_score ??
              0,

            study_streak:
              data.study_streak ??
              0

          });


        } catch (error) {

          console.error(
            'Dashboard error:',
            error
          );


        } finally {

          setLoadingStats(false);

        }

      };


    loadDashboard();

  }, []);


  /* -------------------------------------------------------
     Logout
     ------------------------------------------------------- */

  const logout = () => {

    localStorage.removeItem(
      'user'
    );

    localStorage.removeItem(
      'token'
    );

    onLogout();

  };


  return (

    <div className="app">

      {/* ==================================================
          SIDEBAR
          ================================================== */}

      <aside>

        <div className="mini">

          ✦ AI Learning

          <span>
            Memory Graph
          </span>

        </div>


        {items.map(x => (

          <button
            key={x}

            className={
              active === x
                ? 'nav active'
                : 'nav'
            }

            onClick={() =>
              setActive(x)
            }
          >
            {x}
          </button>

        ))}


        <div className="account">

          <b>
            {user.name}
          </b>

          <small>
            {user.email}
          </small>

          <button onClick={logout}>
            Log out
          </button>

        </div>

      </aside>


      {/* ==================================================
          MAIN
          ================================================== */}

      <main>

        <header>

          <div>

            <p className="eyebrow">
              AI LEARNING PLATFORM
            </p>

            <h1>
              {active}
            </h1>

          </div>


          <button
            className="primary"
            onClick={() =>
              setActive('Documents')
            }
          >
            + New Resource
          </button>

        </header>


        {/* =================================================
            DASHBOARD
            ================================================= */}

        {active === 'Dashboard' ? (

          <>

            <section className="hero">

              <div>

                <p className="eyebrow">
                  YOUR PERSONAL LEARNING SPACE
                </p>

                <h2>
                  Welcome,
                  {' '}
                  {user.name.split(' ')[0]}.
                </h2>

                <p>
                  Capture lectures, process documents,
  connect concepts, ask questions, and
  learn visually with AI.
                </p>

                <button
                  className="primary"
                  onClick={() => setActive('AI Assistant')}
                >
                  Ask AI Assistant
                </button>

              </div>

              <div className="orb">
                ◎
              </div>

            </section>


            <div className="stats">

              <div className="stat">

                <small>
                  Total Resources
                </small>

                <b>
                  {loadingStats
                    ? '...'
                    : stats.total_resources}
                </b>

              </div>


              <div className="stat">

                <small>
                  Lectures Watched
                </small>

                <b>
                  {loadingStats
                    ? '...'
                    : stats.lectures_watched}
                </b>

              </div>


              <div className="stat">

                <small>
                  Average Quiz Score
                </small>

                <b>
                  {loadingStats
                    ? '...'
                    : `${stats.average_quiz_score}%`}
                </b>

              </div>


              <div className="stat">

                <small>
                  Study Streak
                </small>

                <b>
                  {loadingStats
                    ? '...'
                    : `${stats.study_streak} days`}
                </b>

              </div>

            </div>


            <div className="panels">
              

              <section>

                <h3>
                  Live Lecture Workspace
                </h3>

                <p>
                  Zoom and Google Meet ingestion will
                  be added in the next phase.
                </p>

                <button
                  className="secondary"
                  onClick={() =>
                    setActive('Live Lectures')
                  }
                >
                  Open Lecture Module
                </button>

              </section>


              <section>

                <h3>
                  Knowledge Graph Preview
                </h3>


                <div className="nodes">

                  <span>
                    Operating Systems
                  </span>

                  <span>
                    Processes
                  </span>

                  <span>
                    Memory
                  </span>

                  <span>
                    Synchronization
                  </span>

                </div>


                <button
                  className="secondary"
                  onClick={() =>
                    setActive(
                      'Knowledge Graph'
                    )
                  }
                >
                  Explore Graph
                </button>

              </section>

            </div>

            <div className="panels">
  <section>
    <p className="eyebrow">AI ASSISTANT</p>

    <h3>Learn with your AI Assistant</h3>

    <p>
      Ask questions about your uploaded
      documents and connected knowledge graph.
    </p>

    <button
      className="secondary"
      onClick={() => setActive('AI Assistant')}
    >
      Open AI Assistant
    </button>
  </section>

  <section>
    <p className="eyebrow">AI MEMORY</p>

    <h3>Connected Learning</h3>

    <p>
      Your documents, AI answers, and knowledge
      graph work together to support your learning.
    </p>

    <button
      className="secondary"
      onClick={() => setActive('Documents')}
    >
      View Documents
    </button>
  </section>
</div>

<div className="panels">

  <section>
    <p className="eyebrow">VISUAL LEARNING</p>

    <h3>Learn concepts visually</h3>

    <p>
      Turn your learning material into structured
      explanations, learning flows, examples,
      and connected concepts.
    </p>

    <button
      className="secondary"
      onClick={() => setActive('Visual Learning')}
    >
      Open Visual Learning
    </button>
  </section>

  <section>
    <p className="eyebrow">QUIZZES</p>

    <h3>Test your understanding</h3>

    <p>
      Generate AI-powered quizzes from your learning
      topics and practice important concepts.
    </p>

    <button
      className="secondary"
      onClick={() => setActive('Quizzes')}
    >
      Take a Quiz
    </button>
  </section>

  <section>
    <p className="eyebrow">FLASHCARDS</p>

    <h3>Review important concepts</h3>

    <p>
      Create AI-powered flashcards and quickly
      revise the concepts you have learned.
    </p>

    <button
      className="secondary"
      onClick={() => setActive('Flashcards')}
    >
      Review Flashcards
    </button>
  </section>

  <section>
    <p className="eyebrow">KNOWLEDGE GRAPH</p>

    <h3>Connect your knowledge</h3>

    <p>
      Explore relationships between concepts
      discovered from your learning material.
    </p>

    <button
      className="secondary"
      onClick={() => setActive('Knowledge Graph')}
    >
      Explore Knowledge Graph
    </button>
  </section>

</div>

          </>


        ) : active === 'Documents' ? (

          <Documents />

        ) : active === 'Live Lectures' ? (

          <LiveAINotes />
          
        ) : active === 'Knowledge Graph' ? (
          <KnowledgeGraph />

        ) : active === 'AI Assistant' ? (
          <AIAssistant />

        ) : active === 'Visual Learning' ? (
          <VisualLearning />

        ) : active === 'Quizzes' ? (
          <Quizzes />

        ) : active === 'Flashcards' ? (
          <Flashcards />

        ) : active === 'Analytics' ? (
          <Analytics />

        ) : (

          /* =================================================
             PLACEHOLDER MODULES
             ================================================= */

          <section className="placeholder">

            <div className="logo">
              ✦
            </div>

            <h2>
              {active}
            </h2>

            <p>
              This module is scaffolded and ready
              for the next implementation phase.
            </p>

            <button
              className="primary"
              onClick={() =>
                setActive('Dashboard')
              }
            >
              Back to Dashboard
            </button>

          </section>

        )}

      </main>

    </div>

  );
}


/* =========================================================
   APP
   ========================================================= */

function App() {

  const [user, setUser] =
    useState(

      () =>
        JSON.parse(
          localStorage.getItem(
            'user'
          ) || 'null'
        )

    );


  return user ? (

    <Dashboard
      user={user}

      onLogout={() => {

        localStorage.removeItem(
          'user'
        );

        localStorage.removeItem(
          'token'
        );

        setUser(null);

      }}
    />

  ) : (

    <Auth
      onLogin={setUser}
    />

  );

}


/* =========================================================
   START APPLICATION
   ========================================================= */

createRoot(
  document.getElementById('root')
).render(
  <App />
);