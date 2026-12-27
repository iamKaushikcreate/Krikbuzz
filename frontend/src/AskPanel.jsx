import { useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const SUGGESTIONS = [
  "What is the current score?",
  "What is the run rate?",
  "How many wickets have fallen?",
];

export default function AskPanel() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function ask(text) {
    const clean = text.trim();
    if (!clean) return;

    setLoading(true);
    setError("");
    setAnswer("");

    try {
      const res = await fetch(`${API}/api/matches/demo/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: clean }),
      });
      const data = await res.json();

      if (!res.ok) {
        // FastAPI validation errors return a list in `detail`, so only show strings
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Please check your question (max 200 characters)"
        );
      }
      setAnswer(data.answer);
    } catch (err) {
      setError(err.message || "Could not connect to the server");
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(e) {
    e.preventDefault();
    ask(question);
  }

  return (
    <section className="card">
      <p className="section-title">Ask the match</p>

      <form onSubmit={handleSubmit} className="chat-form">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          maxLength={200}
          placeholder="Ask about the match..."
          aria-label="Question for the match"
        />
        <button type="submit" disabled={loading || !question.trim()}>
          {loading ? "..." : "Ask"}
        </button>
      </form>

      <div className="suggest-row">
        {SUGGESTIONS.map((s) => (
          <button
            key={s}
            type="button"
            className="suggest-btn"
            onClick={() => {
              setQuestion(s);
              ask(s);
            }}
            disabled={loading}
          >
            {s}
          </button>
        ))}
      </div>

      {loading && <p className="loading">AI is answering...</p>}
      {answer && <p className="ask-answer" role="status">{answer}</p>}
      {error && <p className="auth-error" role="alert">{error}</p>}
    </section>
  );
}